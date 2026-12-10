"""Concept workflows with stationary door witnesses and conservative adjacent sweeps."""
import math
from common import rect,overlap,polyhit,door_poly,openings,rectangle_in_union
from path_geometry import RouteContext,solve

def sweep_box(door,a,b,handle=False):
 """Conservative bbox of a <=1 degree sweep, padded for the intervening arc."""
 if abs(b-a)>1.0000001:raise ValueError('相邻门角度必须不超过1度')
 points=door_poly(door,a,handle)+door_poly(door,b,handle)
 radius=door['width']+100
 pad=radius*(1-math.cos(math.radians(abs(b-a))/2))+1e-5
 x=min(p[0] for p in points)-pad;y=min(p[1] for p in points)-pad
 return [x,y,max(p[0] for p in points)-x+pad,max(p[1] for p in points)-y+pad]

def check_step(footprint,obstacles,width,position,door,angle):
 body=[position[0]-width/2,position[1]-width/2,width,width]
 hits=[n for n,b in obstacles.items() if overlap(body,b)]
 if not rectangle_in_union(body,footprint):hits.append('body_outside')
 for handle in (False,True):
  if polyhit(door_poly(door,angle,handle),rect(body)):hits.append('door_handle' if handle else 'door_leaf')
 return {'passed':not hits,'hits':hits,'position':position,'angle':angle,'width_mm':width}

def door_transition(footprint,obstacles,width,position,door,a,b):
 if not all(math.isfinite(v) for v in (a,b)) or not 0<=min(a,b)<=max(a,b)<=90:raise ValueError('门角度必须在0至90度')
 count=max(1,math.ceil(abs(b-a)));angles=[a+(b-a)*i/count for i in range(count+1)]
 hits=[];body=[position[0]-width/2,position[1]-width/2,width,width]
 for angle in angles:
  hits.extend(check_step(footprint,obstacles,width,position,door,angle)['hits'])
 for low,high in zip(angles,angles[1:]):
  for handle in (False,True):
   swept=sweep_box(door,low,high,handle)
   if overlap(body,swept):hits.append('adjacent_handle_sweep' if handle else 'adjacent_leaf_sweep')
   for name,box in obstacles.items():
    if name.startswith(door.get('id','__no_id__')+'_jamb'):continue
    if overlap(box,swept):hits.append(name+'_sweep')
 return {'passed':not hits,'hits':sorted(set(hits)),'from_angle':a,'to_angle':b,'person_position':position,'sampling':'<=1 degree endpoints plus conservative adjacent swept bbox; person holds a demonstrated safe position'}

def _leaf_obstacles(obstacles,door,angle):
 out=dict(obstacles)
 for part,handle in [('leaf',False),('handle',True)]:
  points=door_poly(door,angle,handle);x=min(p[0] for p in points);y=min(p[1] for p in points)
  out['workflow_'+part]=[x,y,max(p[0] for p in points)-x,max(p[1] for p in points)-y]
 return out

def _base(data,door_id):
 from verify_usage import state_obstacles
 obs=state_obstacles(data,'normal4')
 for suffix in ('_leaf','_handle'):obs.pop(door_id+suffix,None)
 return obs

def _route(data,obs,width,start,end,target=None):
 return solve(data['footprint_boxes'],obs,width,start,end,target)

def door_workflow(data,door_id,room,target,width,label):
 """Exhibit a complete reversible sequence, or retain a conservative failure."""
 door=openings(data)[door_id];obs=_base(data,door_id);opened=_leaf_obstacles(obs,door,90);closed=_leaf_obstacles(obs,door,0)
 start=data['routes']['洗烘']['start'];center=[target[0]+target[2]/2,target[1]+target[3]/2]
 if min(target[2:])<width or door['width']-60<width:
  reason='站位不足：目标包络不足' if min(target[2:])<width else '路线受阻：概念门框后净宽不足'
  return {'label':label,'door':door_id,'room':room,'width_mm':width,'role':'occupant','passed':False,'status':reason,'steps':[{'step':'进入或使用','passed':False,'reason':reason}],'time_shared':[],'hold_positions_considered':0,'method':'finite target and doorway width bound'}
 local_boxes=data['rooms'][room]['boxes'];sweeps=dict(obs);all_sweeps=[]
 for angle in range(90):
  for handle in (False,True):all_sweeps.append(sweep_box(door,angle,angle+1,handle))
 # A conservative union bbox chooses stationary witnesses cheaply; every chosen
 # witness is subsequently checked against each adjacent sweep independently.
 sx=min(b[0] for b in all_sweeps);sy=min(b[1] for b in all_sweeps)
 sweeps['whole_door_motion']=[sx,sy,max(b[0]+b[2] for b in all_sweeps)-sx,max(b[1]+b[3] for b in all_sweeps)-sy]
 safe=RouteContext(local_boxes,sweeps,width,points=[center],targets=[(center,target)])
 candidates=[]
 for iy,ix in zip(*safe.free.nonzero()):
  p=[float(safe.xs[ix]),float(safe.ys[iy])]
  candidates.append((abs(p[0]-center[0])+abs(p[1]-center[1]),p))
 candidates.sort(key=lambda item:(item[0],item[1]))
 if candidates:
  motion=door_transition(data['footprint_boxes'],obs,width,candidates[0][1],door,90,0)
  fixed_hits=[h for h in motion['hits'] if h.endswith('_sweep') and not h.startswith('adjacent_')]
  if fixed_hits:
   return {'label':label,'door':door_id,'room':room,'width_mm':width,'role':'occupant','passed':False,'status':'相邻门扫掠保守包络命中固定实体','steps':[{'step':'关门','passed':False,'hits':fixed_hits}],'time_shared':[],'hold_positions_considered':len(candidates),'method':motion['sampling']}
 # Prove access from the house to the outside of this door once, then use a
 # cropped subset of the same source footprint for the local door/person motion.
 gate=[door['origin'][0]+door['width']/2,door['origin'][1]+door['box'][3]/2+width/2+1]
 outer=_route(data,opened,width,start,gate)
 if not outer['reachable']:
  return {'label':label,'door':door_id,'room':room,'width_mm':width,'role':'occupant','passed':False,'status':outer['status'],'steps':[{'step':'接近门外','passed':False,'reason':outer['status']}],'time_shared':[],'hold_positions_considered':len(candidates),'method':outer['method']}
 x=min(b[0] for b in local_boxes);y=min(b[1] for b in local_boxes);right=max(b[0]+b[2] for b in local_boxes);top=max(b[1]+b[3] for b in local_boxes)
 crop=[x-width,y-width,right-x+2*width,max(top,gate[1]+width)-y+2*width]
 local_fp=[]
 for a,b,w,h in data['footprint_boxes']:
  lo=max(a,crop[0]);bottom=max(b,crop[1]);hi=min(a+w,crop[0]+crop[2]);upper=min(b+h,crop[1]+crop[3])
  if hi>lo and upper>bottom:local_fp.append([lo,bottom,hi-lo,upper-bottom])
 local_open={n:b for n,b in opened.items() if overlap(b,crop)}
 local_closed={n:b for n,b in closed.items() if overlap(b,crop)}
 opening_context=RouteContext(local_fp,local_open,width,points=[gate]+[p for _,p in candidates],targets=[(center,target)])
 using_context=RouteContext(local_fp,local_closed,width,points=[p for _,p in candidates],targets=[(center,target)])
 failed=[];witness=None
 for _,p in candidates:
  if not using_context.target_reachable(p,center,target):continue
  transition=door_transition(data['footprint_boxes'],obs,width,p,door,90,0)
  if not transition['passed']:continue
  entry=solve(local_fp,local_open,width,gate,p,context=opening_context)
  if not entry['reachable']:continue
  use=solve(local_fp,local_closed,width,p,center,target,context=using_context)
  if not use['reachable']:failed.append(use['status']);continue
  witness=(p,entry,use,transition);break
 steps=[]
 if witness:
  p,entry,use,transition=witness
  entry['path']=outer['path']+entry['path'][1:]
  steps=[{'step':'进入并让位','passed':True,'door_angle':90,'path':entry['path'],'person_position':p},
   {'step':'关门','passed':True,**transition},
   {'step':'使用','passed':True,'door_angle':0,'path':use['path'],'person_position':use['path'][-1],'margins':use['margins']},
   {'step':'返回让位站位','passed':True,'door_angle':0,'path':list(reversed(use['path'])),'person_position':p},
   {'step':'开门','passed':True,**door_transition(data['footprint_boxes'],obs,width,p,door,0,90)},
   {'step':'退出','passed':True,'door_angle':90,'path':list(reversed(entry['path'])),'person_position':start}]
  reason='找到完整进入、让位、关门、使用、开门退出的概念路径'
 else:
  steps=[{'step':'进入并让位后关门','passed':False,'reason':'未找到可达的固定让位站位，或相邻扫掠与实体冲突；需更丰富联动轨迹或几何调整'}]
  reason=failed[0] if failed else steps[0]['reason']
 return {'label':label,'door':door_id,'room':room,'width_mm':width,'role':'carrier' if room=='utility' and width>=600 else 'occupant','passed':bool(witness),'status':reason,'steps':steps,'time_shared':['门运动时先让位，门停后移动；进出与使用分时'] if witness else [],'hold_positions_considered':len(candidates),'method':'critical-coordinate stationary holding witness; failed search is unproved workflow, not impossibility of all human/door coordinated motion'}

def utility_workflow(data,width):
 target=data['operations']['laundry_use']['parts']['operator'];flow=door_workflow(data,'utility_entry','utility',target,width,'家政进入、装卸、取物、退出')
 if not flow['passed']:return flow
 door=openings(data)['utility_entry'];obs=_base(data,'utility_entry');p=flow['steps'][2]['person_position'];hold=flow['steps'][0]['person_position']
 moving=data['operations']['laundry_use']['parts']['moving'];active=_leaf_obstacles({**obs,'laundry_moving':moving},door,0)
 load=not overlap([p[0]-width/2,p[1]-width/2,width,width],moving)
 load_step={'step':'设备开启站位概念检查','passed':load,'person_position':p,'moving_box':moving,'source':data['operations']['laundry_use']['source'],'dimension_status':data['operations']['laundry_use']['status']}
 exit_open=_route(data,active,width,p,hold)
 load_step['exit_with_equipment_open']=exit_open['reachable']
 if not exit_open['reachable']:
  flow['time_shared'].append('设备开启阻碍离开时，先合设备，再走回让位站位；开启态失败保留')
  load_step['open_exit_failure']=exit_open['status']
 route=data['routes']['家政取物'];take=_route(data,_leaf_obstacles(obs,door,0),width,p,route['end'],route['target_box'])
 cabinet_steps=[]
 for name,v in data['furniture'].items():
  if v['room']!='utility' or v['kind']!='cabinet':continue
  for i in range(len(v['modules'])):
   step=cabinet_module_workflow(data,name,i,width,p,_leaf_obstacles(obs,door,0))
   cabinet_steps.append(step)
   if step['passed']:flow['time_shared'].append(name+'/'+str(i+1)+'：先合洗烘，分模块让位开柜、取物、返回并合柜')
 closed_return=_route(data,_leaf_obstacles(obs,door,0),width,p,hold)
 flow['steps'][3:3]=[load_step,{'step':'设备保持开启时退出','passed':exit_open['reachable'],'required':False,'path':exit_open['path'],'reason':exit_open['status']},
  {'step':'先合设备，核查作业后回位路径','passed':load and closed_return['reachable'],'required':True,'person_position':p,'return_after_operations_path':closed_return['path'],'reason':'整设备概念扫掠包络与人体分离，仍在装卸站位；作业后回位路径另有证据，真实轨迹待厂家核实'},
  {'step':'取物接近并返回装卸站位','passed':take['reachable'],'path':take['path'],'return_path':list(reversed(take['path'])),'reason':take['status']}]+cabinet_steps
 flow['passed']=flow['passed'] and load and closed_return['reachable'] and take['reachable'] and all(s['passed'] for s in cabinet_steps)
 if not flow['passed']:flow['status']='流程有未通过步骤；原始失败与可分时步骤分别保留'
 return flow

def cabinet_module_workflow(data,name,index,width,start,closed):
 from cabinet_geometry import cabinet_leaves,leaf_sweeps,leaf_polygon,polygon_box,height_overlap,motion_hits,module_access,specification
 v=data['furniture'][name];leaves=cabinet_leaves(v,index);room=data['rooms'][v['room']]['boxes']
 body_height=specification(v)['body_height_mm']
 access=module_access(v,index,width,room);target=access['target_box'];center=[target[0]+target[2]/2,target[1]+target[3]/2]
 physical={n:{'box':b,'z':data['furniture'].get(n,{}).get('z',0),'height':data['furniture'].get(n,{}).get('height',2700)} for n,b in closed.items() if n!=name}
 physical.update({n:item for n,item in data['furniture'].items() if n!=name and item.get('kind') not in ('shower','screen')})
 hits=motion_hits(v,physical,index)
 step={'step':'让位开柜、取物、退回并合柜 '+name+'/'+str(index+1),'passed':False,**access,'fixed_motion_hits':hits,'source':v.get('source'),'dimension_status':v.get('status'),'trajectory':'shared cabinet leaves; one module at a time; closed approach, stationary opening, open access and reverse, stationary closure, closed return; real reach pending'}
 if hits or not access['access_preserved']:
  step['reason']='柜门扫掠命中固定实体' if hits else '有效取物开口小于原有必要能力';return step
 safe=dict(closed)
 for leaf in leaves:
  if not height_overlap(leaf,0,body_height):continue
  boxes=leaf_sweeps(leaf);x=min(b[0] for b in boxes);y=min(b[1] for b in boxes)
  safe['cabinet_sweep_'+leaf['id']]=[x,y,max(b[0]+b[2] for b in boxes)-x,max(b[1]+b[3] for b in boxes)-y]
 open_obs=dict(closed)
 for leaf in leaves:
  if height_overlap(leaf,0,body_height):open_obs['open_cabinet_'+leaf['id']]=polygon_box(leaf_polygon(leaf,1))
 context=RouteContext(room,safe,width,points=[start,center],targets=[(center,target)])
 candidates=[]
 for iy,ix in zip(*context.free.nonzero()):
  q=[float(context.xs[ix]),float(context.ys[iy])];candidates.append((abs(q[0]-center[0])+abs(q[1]-center[1]),q))
 candidates.sort(key=lambda item:(item[0],item[1]))
 approach_context=RouteContext(room,closed,width,points=[start]+[q for _,q in candidates])
 opened_context=RouteContext(room,open_obs,width,points=[q for _,q in candidates],targets=[(center,target)])
 for _,q in candidates:
  if not opened_context.target_reachable(q,center,target):continue
  approach=solve(room,closed,width,start,q,context=approach_context)
  if not approach['reachable']:continue
  taken=solve(room,open_obs,width,q,center,target,context=opened_context)
  if not taken['reachable']:continue
  step.update(passed=True,path=taken['path'],return_path=list(reversed(taken['path'])),closed_approach_path=approach['path'],closed_return_path=list(reversed(approach['path'])),person_position_before_and_after=q,reason=taken['status'],margins=taken.get('margins'));return step
 step['reason']='未找到独立让位、开柜后接近及返回的完整路径';return step

def workflow_review(c,data,widths=(500,600,620,900)):
 flows=[]
 for width in widths:
  flows.append(door_workflow(data,'wet_entry','wet',data['operations']['single_wc_use']['box'],width,'湿区进入、关门、坐便、开门退出'))
  flows.append(door_workflow(data,'wet_entry','wet',data['furniture']['single_shower']['box'],width,'湿区进入、关门、淋浴、开门退出'))
  flows.append(utility_workflow(data,width))
 mandatory=[f for f in flows if f['width_mm']==500]
 return {'passed':bool(mandatory) and all(f['passed'] for f in mandatory),'workflows':flows,'method':'1 degree door states; conservative bbox of every adjacent sweep (arc padded), full square body and continuous route segments; stationary witnesses chosen outside whole-door-motion bbox; failure does not prove all coupled motion impossible','limitations':['真实把手触及、上柜高度、防夹、设备及柜门厂家轨迹仍待核；概念流程不供施工或下单。','人员与门同步运动未穷举，找不到静止让位见证时保留尚未证实的流程失败。','required=False步骤为另行试查的开启态退出；其失败保留，必要退出顺序先合设备再走，必须有独立路径证据。']}
