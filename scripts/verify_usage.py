"""Explicit fixed, sampled operation and exact route checks."""
import copy,math,itertools,collections
import numpy as np
from common import *

STATES=['normal4','normal6','chairs_pulled','laundry_open','temporary_drying','cooking','luggage_open','screen_lowered']
ROUTE_WIDTHS=[500,600,620,900]

def state_obstacles(data=None,state='normal4'):
 """Named route obstacles for one state, including doors and jambs."""
 if data is None:data=D
 obs={n:v['box'] for n,v in fixed(data).items()}
 if state=='normal6':obs.update(data['states']['six_extra'])
 if state=='chairs_pulled':
  for n,v in data['operations'].items():
   if n.startswith('dining_pull'):obs[v['owner']]=v['box']
 if state=='laundry_open':obs['laundry_moving']=data['operations']['laundry_use'].get('parts',{}).get('moving',data['operations']['laundry_use']['box'])
 if state in ['temporary_drying','cooking','luggage_open','screen_lowered']:obs.update(data['states'][state])
 for n,o in openings(data).items():
  if o['kind']=='door':
   for suffix,poly in [('_leaf',door_poly(o)),('_handle',door_poly(o,handle=True))]:
    x=min(p[0] for p in poly);y=min(p[1] for p in poly)
    obs[n+suffix]=[x,y,max(p[0] for p in poly)-x,max(p[1] for p in poly)-y]
  if o['kind'] in ('door','sliding','passage'):
   b=o['box'];x,y,w,h=b
   if o['horizontal']:
    obs[n+'_jamb1']=[x,y,30,h];obs[n+'_jamb2']=[x+w-30,y,30,h]
   else:
    obs[n+'_jamb1']=[x,y,w,30];obs[n+'_jamb2']=[x,y+h-30,w,30]
  if o['kind']=='sliding':
   obs[n+'_parked']=slide_box(o,True);obs[n+'_handle']=slide_handle_box(o,1)
   if slide_fixed_box(o):obs[n+'_fixed']=slide_fixed_box(o)
 return obs

def exact_route(data=None,width_mm=500,start=None,end=None,target_box=None,state='normal4',obstacles=None,context=None):
 """Thin adapter to the shared exact orthogonal path solver."""
 if data is None:data=D
 if start is None:raise ValueError('exact_route requires start')
 if end is None:raise ValueError('exact_route requires end')
 from path_geometry import RouteContext,solve
 obstacles=state_obstacles(data,state) if obstacles is None else obstacles
 if context is not None and (not isinstance(context,RouteContext) or context.width!=width_mm or context.obstacles!=obstacles):
  raise ValueError('exact_route context does not match this width/state obstacles')
 if context is None:
  context=RouteContext(data['footprint_boxes'],obstacles,width_mm,points=[start,end],targets=[(end,target_box)])
 return solve(data['footprint_boxes'],obstacles,width_mm,start,end,target_box=target_box,context=context)

def route_context(data,width_mm,state='normal4',obstacles=None):
 from path_geometry import RouteContext
 if data is None:data=D
 obs=state_obstacles(data,state) if obstacles is None else obstacles
 points=[];targets=[]
 for v in data['routes'].values():
  points.extend([v['start'],v['end']]);targets.append((v['end'],v.get('target_box')))
 return RouteContext(data['footprint_boxes'],obs,width_mm,points=points,targets=targets)

def route_grid(data,width,state='normal4'):
 step=50;r=width/2;boxes=data['footprint_boxes'];xs=np.arange(0,math.ceil(max(a+w for a,b,w,h in boxes)/step)*step+1,step);ys=np.arange(0,math.ceil(max(b+h for a,b,w,h in boxes)/step)*step+1,step);xx,yy=np.meshgrid(xs,ys)
 # Union should not shrink at internal seams: test four corners of the square against actual outline.
 free=np.ones(xx.shape,dtype=bool)
 for dx,dy in itertools.product([-r,r],repeat=2):
  x,y=xx+dx,yy+dy
  corner_inside=np.zeros(xx.shape,dtype=bool)
  for bx,by,bw,bh in boxes:corner_inside|=(x>=bx)&(x<=bx+bw)&(y>=by)&(y<=by+bh)
  free &= corner_inside
 obs=state_obstacles(data,state)
 for x,y,w,h in obs.values():free &= ~((xx>x-r+.01)&(xx<x+w+r-.01)&(yy>y-r+.01)&(yy<y+h+r-.01))
 return free,step,obs
def find_path(grid,step,start,end,target_box=None,width=0):
 s=(round(start[1]/step),round(start[0]/step));t=(round(end[1]/step),round(end[0]/step));ny,nx=grid.shape
 if not(0<=s[0]<ny and 0<=s[1]<nx) or not grid[s]:return [],'起点包络受阻'
 if target_box:
  x,y,w,h=target_box;r=width/2
  targets={(iy,ix) for iy in range(max(0,math.ceil((y+r)/step)),min(ny,math.floor((y+h-r)/step)+1)) for ix in range(max(0,math.ceil((x+r)/step)),min(nx,math.floor((x+w-r)/step)+1)) if grid[iy,ix]}
 else:targets={t} if 0<=t[0]<ny and 0<=t[1]<nx and grid[t] else set()
 if not targets:return [],'目标区域无完整可站立包络（含墙/家具/当前开启件）'
 q=collections.deque([s]);prev={s:None}
 while q:
  p=q.popleft()
  if p in targets:t=p;break
  for dy,dx in [(0,1),(1,0),(0,-1),(-1,0)]:
   v=(p[0]+dy,p[1]+dx)
   if 0<=v[0]<ny and 0<=v[1]<nx and grid[v] and v not in prev:prev[v]=p;q.append(v)
 else:return [],'目标区可站立但50mm网格路线受阻；非连续空间不可达证明'
 path=[];p=t
 while p is not None:path.append([p[1]*step,p[0]*step]);p=prev[p]
 path.reverse();simple=[path[0]]
 for i in range(1,len(path)-1):
  if (path[i][0]-path[i-1][0],path[i][1]-path[i-1][1])!=(path[i+1][0]-path[i][0],path[i+1][1]-path[i][1]):simple.append(path[i])
 simple.append(path[-1]);return simple,'该方形包络可达；门全开，操作区另查'

def wc_clearances(data):
 """Front and both lateral gaps follow the toilet orientation, all mandatory."""
 out={};obs=fixed(data)
 for n,v in data['furniture'].items():
  if v['kind']!='wc':continue
  x,y,w,h=v['box'];front=v['front'];gaps={side:[] for side in ['west','east','south','north']}
  for k,f in obs.items():
   if k==n:continue
   a,b,c,d=f['box']
   if min(y+h,b+d)>max(y,b):
    if a+c<=x:gaps['west'].append((x-a-c,k))
    if a>=x+w:gaps['east'].append((a-x-w,k))
   if min(x+w,a+c)>max(x,a):
    if b+d<=y:gaps['south'].append((y-b-d,k))
    if b>=y+h:gaps['north'].append((b-y-h,k))
  closest={side:min(values) if values else None for side,values in gaps.items()}
  gap,limiter=closest[front] or (None,None)
  sides={s:closest[s] for s in (('south','north') if front in ('west','east') else ('west','east'))}
  out[n]=dict(front_mm=gap,limiter=limiter,minimum_mm=600,target_mm=750,passed=gap is not None and gap>=600,front_required=True,side_clearances_mm=sides,side_minimum_concept_mm=150,side_passed=all(v is not None and v[0]>=150 for v in sides.values()),side_required=True,side_and_wipe='左右各150仅概念擦洗目标；产品侧向使用与排污迁移仍待核')
 return out

def verify(data=D,full=True):
 out=bound({'fixed_hits':furniture_hits(data),'door_sweep':{},'sliding_sweep':{},'operation_fixed_hits':{},'operation_components':{},'time_shared':[],'routes':[],'route_summaries':{}})
 obs=fixed(data)
 for n,o in openings(data).items():
  if o['kind']=='sliding':
   hits={};outside=[]
   for fraction in range(101):
    for part,b in [('leaf',slide_box(o,fraction/100)),('handle',slide_handle_box(o,fraction/100))]:
     if not all(any(a<=x<=a+w and c<=y<=c+h for a,c,w,h in data['footprint_boxes']) for x,y in rect(b)):outside.append(fraction)
     for k,v in obs.items():
      if overlap(b,v['box']):hits.setdefault(k+'_'+part,[]).append(fraction)
   out['sliding_sweep'][n]={'hits':{k:[min(a),max(a)] for k,a in hits.items()},'outside_samples':sorted(set(outside)),'parked_box':slide_box(o,True),'sampling':'101 positions; leaf + 50mm handle; jamb allowance 30mm'}
  if o['kind']!='door':continue
  hits={}
  for angle in range(91):
   for part in ['leaf','handle']:
    poly=door_poly(o,angle,part=='handle')
    for k,v in obs.items():
     if polyhit(poly,rect(v['box'])):hits.setdefault(k+'_'+part,[]).append(angle)
  out['door_sweep'][n]={k:[min(a),max(a)] for k,a in hits.items()}
 for n,v in data['operations'].items():
  excluded={v['owner']}
  if n=='child_pull':excluded.add('deskA')
  out['operation_fixed_hits'][n]=[k for k,f in obs.items() if k not in excluded and overlap(v['box'],f['box'])]
  out['operation_components'][n]={part:{'box':b,'fixed_hits':[k for k,f in obs.items() if k not in excluded and overlap(b,f['box'])]} for part,b in v.get('parts',{'operator':v['box']}).items()}
 out['time_shared']=[[a,b] for a,b in itertools.combinations(data['operations'],2) if data['operations'][a]['owner']!=data['operations'][b]['owner'] and overlap(data['operations'][a]['box'],data['operations'][b]['box'])]
 states=[s for s in STATES if s in data.get('states',{}) or s.startswith('normal') or s=='chairs_pulled' or s=='laundry_open']
 for state in (states if full else ['normal4']):
  for width in ROUTE_WIDTHS:
   obstacles=state_obstacles(data,state)
   from path_geometry import RouteContext
   points=[];targets=[]
   for v in data['routes'].values():
    points.extend([v['start'],v['end']]);targets.append((v['end'],v.get('target_box')))
   context=RouteContext(data['footprint_boxes'],obstacles,width,points=points,targets=targets)
   for name,v in data['routes'].items():
    solved=exact_route(data,width,v['start'],v['end'],v.get('target_box'),state,obstacles=obstacles,context=context)
    near_target_obstacles=[]
    if not solved['reachable'] and v.get('target_box'):
     x,y,w,h=v['target_box'];probe=[x-width/2,y-width/2,w+width,h+width]
     near_target_obstacles=[n for n,b in obstacles.items() if overlap(probe,b)]
    default_role='carrier' if name=='洗烘' or '洗烘' in name else 'occupant'
    if name=='阳台烹饪' and state=='cooking':default_role='second_person'
    out['routes'].append(dict(name=name,width_mm=width,state=state,reachable=solved['reachable'],path=solved['path'],status=solved['status'],failure_kind=solved.get('failure_kind'),standing_feasible=solved.get('standing_feasible'),margins=solved.get('margins'),method=solved.get('method','exact_orthogonal'),target_box=v.get('target_box'),target_center=v.get('end'),role=v.get('role_by_state',{}).get(state,v.get('role',default_role)),applicable_states=v.get('applicable_states',[state]),source=v.get('source'),source_status=v.get('status'),near_target_obstacles=near_target_obstacles))
 out['operator_access_routes']=[]
 for name,v in data['routes'].items():
  for state,actor in v.get('actor_obstacle_by_state',{}).items():
   if not full:continue
   operator_obstacles=state_obstacles(data,state);operator_obstacles.pop(actor,None)
   for width in ROUTE_WIDTHS:
    solved=exact_route(data,width,v['start'],v['end'],v.get('target_box'),state,obstacles=operator_obstacles)
    out['operator_access_routes'].append(dict(solved,name=name,width_mm=width,state=state,role='occupant',applicable_states=[state],excluded_actor_only=actor,source=v['source'],source_status=v['status'],note='本人取得操作站位；仅排除本人占位，不排除开启设备、墙或家具。第二人接近失败保留于routes。'))
 out['function_access']={}
 approach_obstacles=state_obstacles(data,'normal4')
 approach_boxes=[]
 for v in data['operations'].values():
  approach_boxes.append(data['operations']['dining_pull'+v['owner'][-1]]['box'] if v.get('component')=='seated' else v['box'])
 from path_geometry import RouteContext
 approach_start=next(iter(data['routes'].values()))['start']
 approach_points=[approach_start]
 approach_targets=[([b[0]+b[2]/2,b[1]+b[3]/2],b) for b in approach_boxes]
 approach_context=RouteContext(data['footprint_boxes'],approach_obstacles,400,points=approach_points,targets=approach_targets)
 for n,v in data['operations'].items():
  b=v['box'];required=v.get('required',True)
  # Seated chair owns its occupied seat; approach region is the pulled position.
  if v.get('component')=='seated':b=data['operations']['dining_pull'+v['owner'][-1]]['box']
  solved=exact_route(data,400,approach_start,[b[0]+b[2]/2,b[1]+b[3]/2],b,'normal4',obstacles=approach_obstacles,context=approach_context)
  out['function_access'][n]=dict(reachable=solved['reachable'],required=required,status=solved['status'],failure_kind=solved.get('failure_kind'),standing_feasible=solved.get('standing_feasible'),margins=solved.get('margins'),method=solved.get('method','exact_orthogonal'),box=b,path=solved['path'],standing_envelope_mm=400,note='400为原地站位概念，不代替500单人、600携篮、620目标或900拓展路线')
 out['wc_clearances']=wc_clearances(data)
 # Cabinet leaves sampled at 1 degree; drawer swept rectangles include 450mm extension.
 out['cabinet_motion_hits']={}
 for n,v in data['furniture'].items():
  if v['kind']!='cabinet':continue
  x,y,w,h=v['box'];front=v['front'];span=w if front in ['north','south'] else h;u=0;hits=set()
  for ww,use in zip(v.get('modules',[]),v.get('contents',[])):
   if v.get('door_type')=='sliding':
    shift=ww*.5*(1 if u+ww*1.5<=span else -1)
    for fraction in range(101):
     off=u+2+shift*fraction/100
     b=[x+off,y,ww-4,18] if front=='south' else [x+off,y+h-18,ww-4,18] if front=='north' else [x,y+off,18,ww-4] if front=='west' else [x+w-18,y+off,18,ww-4]
     if off<0 or off+ww-4>span:hits.add('outside_cabinet_track')
     for k,f in obs.items():
      if k!=n and overlap(b,f['box']):hits.add(k+'_sliding')
   else:
    leaves=2 if ww>650 else 1
    for j in range(leaves):
     start=u+j*ww/leaves+11;length=ww/leaves-22
     if front in ['south','north']:px,py=x+start,y+9 if front=='south' else y+h-9;a0=0;sgn=-1 if front=='south' else 1
     else:px,py=x+9 if front=='west' else x+w-9,y+start;a0=math.pi/2;sgn=1 if front=='west' else -1
     for angle in range(91):
      a=a0+math.radians(sgn*angle);ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux;poly=[(px+ux*k+vx*t,py+uy*k+vy*t) for k,t in [(0,-9),(length,-9),(length,9),(0,9)]]
      for k,f in obs.items():
       if k!=n and f['z']<v['z']+v['height'] and f['z']+f['height']>v['z']+82 and polyhit(poly,rect(f['box'])):hits.add(k+'_door')
   if '三抽' in use or '抽屉' in use:
    b={'south':[x+u,y-450,ww,450],'north':[x+u,y+h,ww,450],'west':[x-450,y+u,450,ww],'east':[x+w,y+u,450,ww]}[front]
    for k,f in obs.items():
     if k!=n and f['z']<v['z']+650 and f['z']+f['height']>v['z']+120 and overlap(b,f['box']):hits.add(k+'_drawer')
   u+=ww
  out['cabinet_motion_hits'][n]=sorted(hits)
 applicable_required_routes=[r for r in out['routes'] if r['width_mm']==500 and r['state']=='normal4' and r['state'] in r['applicable_states']]
 out['required_summary']=dict(mandatory_500_routes=applicable_required_routes,mandatory_wc_front_and_side=all(v['passed'] and v['side_passed'] for v in out['wc_clearances'].values()) if out['wc_clearances'] else False,mandatory_operations=all(not hits for n,hits in out['operation_fixed_hits'].items() if data['operations'][n].get('required',True)),mandatory_function_access=all(v['reachable'] for v in out['function_access'].values() if v['required']))
 out['routine_baseline_passed']=not out['fixed_hits'] and not any(out['door_sweep'].values()) and not any(v['hits'] or v['outside_samples'] for v in out['sliding_sweep'].values()) and not any(out['cabinet_motion_hits'].values()) and all(r['reachable'] for r in applicable_required_routes) and all(v['passed'] and v['side_passed'] for v in out['wc_clearances'].values()) and out['required_summary']['mandatory_operations'] and out['required_summary']['mandatory_function_access']
 out['usage_passed']=out['routine_baseline_passed'] and all(r['reachable'] for r in out['routes'] if r['state'] in r['applicable_states']) and not out['time_shared']
 out['limitations']=['墙、门、家具为概念包络；固定相交按三维高度过滤，床采用含外伸床架。','门扇与50mm把手按1°采样；非连续运动认证。推拉停放包络已计路线；真实轨道/叠片待核。','路线为精确正交图判据，轴对齐方形包络，含门框及全开门；900为目标，不作为强制合格线。','矩形操作区包含人员和门抽屉行程；命中与共享分别披露，不能把所有命中自动当作错时可解。','玻璃隔断入口为名义尺寸；扣框五金后净宽待核。','路线角色按数据注释优先；未注释时默认occupant，洗烘相关为carrier。']
 for width in ROUTE_WIDTHS:
  key=str(width)+'_mm';applicable=[r for r in out['routes'] if r['width_mm']==width and r['state'] in r['applicable_states']]
  summary=dict(applied=bool(applicable) and all(r['reachable'] for r in applicable),applicable_record_count=len(applicable),failures=[r['name']+' / '+r['state']+' / '+r['failure_kind'] for r in applicable if not r['reachable']],records_retained=sum(r['width_mm']==width for r in out['routes']))
  out['route_summaries'][key]=summary;out['width_summaries']=out.get('width_summaries',{});out['width_summaries'][key]=summary
 return out
def candidate_review(c):
 data=candidate_data(c);result=verify(data,True)
 if 'study' in c:
  from single_bath import review
  result['study_review']=review(c,data,result)
 return result

def main():
 from concurrent.futures import ProcessPoolExecutor
 # Every candidate is checked through the same complete state/width evaluator.
 # Workers only return values; the parent writes each artifact once in source order.
 with ProcessPoolExecutor(max_workers=3) as pool:
  results=list(pool.map(candidate_review,D['candidates']))
 out=next(r for c,r in zip(D['candidates'],results) if c['id']=='recommended')
 dump('reports/usage.json',out)
 comparison=[]
 for c,result in zip(D['candidates'],results):
  data=candidate_data(c)
  if c['id']!='recommended':dump('reports/usage_'+c['id']+'.json',result)
  comparison.append({**c,'fixed_hits':result['fixed_hits'],'single_routes_passed':sum(r['reachable'] for r in result['routes'] if r['width_mm']==500 and r['state']=='normal4'),'route_count':len(data['routes']),'storage_rail_mm':sum(v['rail_mm'] for n,f in data['furniture'].items() for v in capacity(n,f)),'operation_hits':{k:v for k,v in result['operation_fixed_hits'].items() if v},'function_access':result['function_access'],'routes':result['routes'],'note':'完整候选：家具、操作及目标区一起变更；不覆盖推荐'})
 dump('reports/comparison.json',bound({'priority':['固定实体','必要路线','操作','容量','拆改代价'],'candidates':comparison}))
 print(json.dumps({'fixed':out['fixed_hits'],'door':out['door_sweep'],'operations':{k:v for k,v in out['operation_fixed_hits'].items() if v},'normal500_fail':[r['name'] for r in out['routes'] if not r['reachable'] and r['width_mm']==500 and r['state']=='normal4']},ensure_ascii=False))
if __name__=='__main__':main()
