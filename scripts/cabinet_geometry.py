"""Shared conceptual cabinet leaves, in millimetres; no architectural-door offsets."""
import math,json
from functools import lru_cache
from common import D, overlap

DEFAULTS={'thickness_mm':18,'gap_mm':11,'bottom_offset_mm':82,'top_offset_mm':20,'track_spacing_mm':22,'sliding_gap_mm':2,'body_height_mm':1800,'max_access_center_distance_mm':600}

def specification(v):
 return {**DEFAULTS,**D.get('model_setup',{}).get('cabinet_motion',{}),**v.get('door_motion',{})}

def default_mode(v,span):
 return 'sliding' if v.get('door_type')=='sliding' else 'paired' if span>650 else 'hinged_left'

def cabinet_leaves(v,module_index=None):
 s=specification(v);x,y,w,h=v['box'];front=v['front'];across=(1,0) if front in ('north','south') else (0,1)
 t=s['thickness_mm'];gap=s['gap_mm'];u=0;out=[]
 for i,span in enumerate(v.get('modules',[w if across==(1,0) else h])):
  mode=s.get('mode',default_mode(v,span))
  if mode not in ('hinged_left','hinged_right','paired','sliding'):raise ValueError('Unknown cabinet door mode '+mode)
  for j in range(2 if mode in ('paired','sliding') else 1):
   right=mode=='hinged_right' or mode=='paired' and j==1
   portion=span/2 if mode in ('paired','sliding') else span
   offset=u+(j*portion if mode in ('paired','sliding') else 0)
   if mode=='sliding':start=offset+s['sliding_gap_mm'];length=portion-2*s['sliding_gap_mm'];inset=t/2+j*s['track_spacing_mm']
   else:start=offset+(portion-gap if right else gap);length=portion-2*gap;inset=t/2
   origin={'north':[x+start,y+h-inset],'south':[x+start,y+inset],'east':[x+w-inset,y+start],'west':[x+inset,y+start]}[front]
   angle=(math.pi if right else 0) if across==(1,0) else (-math.pi/2 if right else math.pi/2)
   sign={'north':1,'south':-1,'east':-1,'west':1}[front]*(-1 if right else 1)
   out.append({'id':str(i+1)+'_'+str(j+1),'module':i,'origin':origin,'length':length,'thickness':t,'z':v['z']+s['bottom_offset_mm'],'height':v['height']-s['bottom_offset_mm']-s['top_offset_mm'],'angle0':angle,'sign':0 if mode=='sliding' else sign,'travel':[-portion*across[0],-portion*across[1]] if mode=='sliding' and j==1 else [0,0],'mode':mode})
  u+=span
 return [leaf for leaf in out if module_index is None or leaf['module']==module_index]

def leaf_polygon(leaf,fraction):
 if not 0<=fraction<=1:raise ValueError('Cabinet fraction must be in [0,1]')
 a=leaf['angle0']+leaf['sign']*math.pi/2*fraction;c=math.cos(a);s=math.sin(a)
 x=leaf['origin'][0]+leaf['travel'][0]*fraction;y=leaf['origin'][1]+leaf['travel'][1]*fraction
 return [(x+c*k-s*t,y+s*k+c*t) for k,t in [(0,-leaf['thickness']/2),(leaf['length'],-leaf['thickness']/2),(leaf['length'],leaf['thickness']/2),(0,leaf['thickness']/2)]]

def polygon_box(points,pad=0):
 x=min(p[0] for p in points)-pad;y=min(p[1] for p in points)-pad
 return [x,y,max(p[0] for p in points)-x+pad,max(p[1] for p in points)-y+pad]

def leaf_sweeps(leaf):
 return _cached_sweeps(json.dumps(leaf,sort_keys=True))

@lru_cache(maxsize=2048)
def _cached_sweeps(encoded):
 leaf=json.loads(encoded)
 count=90 if leaf['sign'] else 100
 pad=(leaf['length']+leaf['thickness'])*(1-math.cos(math.pi/360))+1e-6 if leaf['sign'] else 1e-6
 return [polygon_box(leaf_polygon(leaf,i/count)+leaf_polygon(leaf,(i+1)/count),pad) for i in range(count)]

def height_overlap(leaf,z,height):
 return leaf['z']<z+height and z<leaf['z']+leaf['height']

def motion_hits(v,obstacles,module_index=None):
 hits=set()
 for leaf in cabinet_leaves(v,module_index):
  sweeps=leaf_sweeps(leaf)
  for name,item in obstacles.items():
   if height_overlap(leaf,item.get('z',0),item.get('height',1800)) and any(overlap(b,item['box']) for b in sweeps):hits.add(name)
 return sorted(hits)

def module_access(v,index,width,room_boxes):
 """Body centre corresponds to free aperture; full body is checked on actual floor."""
 s=specification(v);front=v['front'];axis=0 if front in ('north','south') else 1
 x,y,w,h=v['box'];span=v['modules'][index];start=v['box'][axis]+sum(v['modules'][:index]);end=start+span
 intervals=[(start,end)]
 for leaf in cabinet_leaves(v,index):
  p=leaf_polygon(leaf,1);lo=min(q[axis] for q in p);hi=max(q[axis] for q in p)
  intervals=[part for a,b in intervals for part in ((a,min(b,lo)),(max(a,hi),b)) if part[1]-part[0]>1e-5]
 aperture=max(intervals,key=lambda p:p[1]-p[0]) if intervals else (start,start)
 # Preserve the original module's effective opening as the necessary use capability.
 original=default_mode(v,span);required=span/2-s['sliding_gap_mm'] if original=='sliding' else span-2*s['gap_mm']-(s['thickness_mm'] if original=='paired' else s['thickness_mm']/2)
 lo,hi=aperture;face={'north':y+h,'south':y,'east':x+w,'west':x}[front]
 floor_lo=min(b[1-axis] for b in room_boxes);floor_hi=max(b[1-axis]+b[3-axis] for b in room_boxes)
 reach=s['max_access_center_distance_mm']+width/2
 near,far=(face,min(floor_hi,face+reach)) if front in ('north','east') else (max(floor_lo,face-reach),face)
 target=[lo-width/2,near,hi-lo+width,far-near] if axis==0 else [near,lo-width/2,far-near,hi-lo+width]
 mode=s.get('mode',original);track=s['thickness_mm']+(s['track_spacing_mm'] if mode=='sliding' else 0)
 old_track=s['thickness_mm']+(s['track_spacing_mm'] if original=='sliding' else 0)
 depth=h if axis==0 else w
 return {'module':index+1,'target_box':target,'aperture_interval_mm':[lo,hi],'effective_opening_mm':hi-lo,'required_opening_mm':required,'access_preserved':hi-lo+1e-5>=required and track<=old_track,'track_occupation_mm':track,'nominal_storage_depth_mm':depth-track,'storage_depth_change_mm':old_track-track,'capacity_preserved':track<=old_track,'source':v.get('source'),'dimension_status':v.get('status'),'motion_source':s.get('source'),'motion_status':s.get('status'),'rule':'body centre within open aperture and <=600 mm from front; complete square body on available floor; reach and upper-cabinet height pending'}
