"""Shared mm geometry and source binding. No external project dependencies."""
import json,hashlib,math,itertools,copy,os,sys,platform,importlib.metadata,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'data/layout.json').read_text(encoding='utf-8'))
SHA=hashlib.sha256((ROOT/'data/layout.json').read_bytes()).hexdigest()
REV=D['revision']
FUEL=os.environ.get('FURNISH_FUEL','gas')
MODEL_STEM='157furnish_'+REV+'_'+FUEL
def model_dependencies():
 return {n:hashfile(ROOT/'scripts'/n) for n in ['build_model.py','verify_model.py','common.py']}

class StaleArtifactError(RuntimeError):
 """A saved result cannot be used with the current source inputs."""

def source_fingerprints():
 paths=[ROOT/'data/layout.json',ROOT/'requirements.txt',ROOT/D['source_image']]
 paths+=sorted((ROOT/'scripts').glob('*.py'))
 return {p.relative_to(ROOT).as_posix():hashfile(p) for p in paths}

def runtime_environment():
 packages={}
 for package in ['Pillow','numpy']:
  try:packages[package]=importlib.metadata.version(package)
  except importlib.metadata.PackageNotFoundError:packages[package]='not installed in this interpreter'
 env={'python':platform.python_version(),'implementation':platform.python_implementation(),'platform':platform.platform(),'packages':packages,'optimized':sys.flags.optimize}
 if 'bpy' in sys.modules:env['blender']=sys.modules['bpy'].app.version_string
 return env

def stable_artifact_hashes(root=ROOT):
 """Compare both fuels and stable reports, without binary model byte promises."""
 paths=[p for folder in ['drawings','tables','docs'] for p in (root/folder).rglob('*') if p.is_file()]
 paths+=[root/n for n in ['README.md','AGENTS.md','data/layout.json']]
 paths+=sorted((root/'model').glob('projection_snapshot*.json'))+sorted((root/'model').glob('scene_config*.json'))
 paths+=sorted(p for p in (root/'reports').glob('*.json') if p.name not in ('delivery.json','manifest.json','repeatability.json','clean_rebuild.json'))
 out={}
 for p in paths:
  if p.suffix=='.json':
   obj=json.loads(p.read_text(encoding='utf-8'))
   if p.name.startswith('model_verification'):
    for field in ['blend_sha256','glb_sha256']:obj.pop(field,None)
   out[p.relative_to(root).as_posix()]=hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()
  else:out[p.relative_to(root).as_posix()]=hashfile(p)
 return out

def assert_report_current(report):
 if report.get('layout_sha256')!=SHA:raise StaleArtifactError('拒绝过期报告：布局已变更')
 if report.get('source_fingerprints')!=source_fingerprints():raise StaleArtifactError('拒绝过期报告：生成、核验脚本或依赖已变更')
 expected=hashlib.sha256(json.dumps(report.get('environment'),sort_keys=True).encode('utf-8')).hexdigest()
 if not report.get('environment') or report.get('environment_sha256')!=expected:raise StaleArtifactError('拒绝缺失或损坏的运行环境指纹')

def assert_projection_current(snapshot):
 if snapshot.get('layout_sha256')!=SHA:raise StaleArtifactError('拒绝过期模型投影：布局已变更')
 if snapshot.get('dependencies')!=model_dependencies():raise StaleArtifactError('建模或核验脚本、依赖已变更，拒绝过期投影')
 assert_report_current(snapshot)

def candidate_data(c,data=D,validate=True):
 out=copy.deepcopy(data);changes=c['changes']
 allowed={'rooms','furniture','operations','routes','states','edges','services','hvac','restore_original_edges','remove_rooms','remove_operations','remove_routes','remove_edges','remove_furniture'}
 unknown=set(changes)-allowed
 if unknown:raise ValueError('未知候选补丁字段 '+', '.join(sorted(unknown)))
 for field in ['rooms','operations','routes']:
  for n in changes.get('remove_'+field,[]):out[field].pop(n,None)
 out['edges']=[e for e in out['edges'] if e['id'] not in changes.get('remove_edges',[])]
 for e in changes.get('edges',[]):
  out['edges']=[old for old in out['edges'] if old['id']!=e['id']]+[copy.deepcopy(e)]
 for field in ['services','hvac']:
  if field in changes:out[field]=copy.deepcopy(changes[field])
 for n in changes.get('remove_furniture',[]):
  out['furniture'].pop(n,None)
  out['operations']={k:v for k,v in out['operations'].items() if v['owner']!=n}
 for field in ['rooms','furniture','operations','routes','states']:
  for n,v in changes.get(field,{}).items():out[field][n]={**out[field].get(n,{}),**copy.deepcopy(v)}
 for n in changes.get('restore_original_edges',[]):
  e=next((e for e in out['original']['edges'] if e['id']==n),None)
  if e is None:raise ValueError('失效原墙引用 '+n)
  out['edges'].append(copy.deepcopy(e))
 # Components must follow changed equipment envelopes; regenerate in a candidate, never reuse R1 positions.
 for n,v in out['operations'].items():
  if n in changes.get('operations',{}) and 'box' in changes['operations'][n] and 'parts' not in changes['operations'][n]:v.pop('parts',None)
 if validate:
  errors=validate_data(out,base=data,candidate=c)
  if errors:raise ValueError('Invalid candidate '+c['id']+': '+'; '.join(errors))
 return out
def dump(path,obj): (ROOT/path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def bound(obj):
 env=runtime_environment()
 return {'revision':REV,'layout_sha256':SHA,'source_fingerprints':source_fingerprints(),'environment':env,'environment_sha256':hashlib.sha256(json.dumps(env,sort_keys=True).encode('utf-8')).hexdigest(),**obj}
def hashfile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def rectangle_in_union(box,boxes,eps=1e-7):
 """Cover the entire rectangle, including concave seams, rather than four corners."""
 x,y,w,h=box;right=x+w;top=y+h
 cuts=sorted({x,right,*[v for a,b,c,d in boxes for v in (a,a+c) if x<v<right]})
 for lo,hi in zip(cuts,cuts[1:]):
  mid=(lo+hi)/2;intervals=sorted((max(y,b),min(top,b+d)) for a,b,c,d in boxes if a-eps<=mid<=a+c+eps and min(top,b+d)>max(y,b)-eps)
  covered=y
  for start,end in intervals:
   if start>covered+eps:break
   covered=max(covered,end)
  if covered<top-eps:return False
 return True

def site_gate_summary(gates):
 """Necessary false gates block; confirmation needs attributable evidence."""
 def has_evidence(value):
  if isinstance(value,str):return bool(value.strip())
  if isinstance(value,list):return any(has_evidence(v) for v in value)
  if isinstance(value,dict):return any(has_evidence(value.get(k)) for k in ('reference','source','url','document','record'))
  return False
 evaluated=[]
 for gate in gates:
  g=copy.deepcopy(gate);raw=g.get('status','待核')
  status='不成立' if raw in ('不成立','失败','failed','blocked') else '已确认' if raw in ('已确认','confirmed') and has_evidence(g.get('evidence')) else '待核'
  g['evaluated_status']=status
  # Legacy site items use `required` for the requirement text; study gates use a bool.
  flag=g.get('required') if isinstance(g.get('required'),bool) else True
  g['required_gate']=g.get('required_gate',flag);evaluated.append(g)
 required=[g for g in evaluated if g['required_gate']]
 failed=[g['id'] for g in required if g['evaluated_status']=='不成立'];pending=[g['id'] for g in required if g['evaluated_status']=='待核']
 return {'passed':bool(required) and not failed and not pending,'status':'受阻' if failed else '待核' if pending or not required else '已确认','blocked_by':failed,'pending':pending,'items':evaluated}

def validate_data(data,base=None,candidate=None):
 """One finite/positive/reference/boundary validator shared by every scheme."""
 errors=[]
 def fail(message):errors.append(message)
 def finite_tree(value,path):
  if isinstance(value,float) and not math.isfinite(value):fail('非有限数值 '+path)
  elif isinstance(value,dict):
   for k,v in value.items():finite_tree(v,path+'.'+str(k))
  elif isinstance(value,(list,tuple)):
   for i,v in enumerate(value):finite_tree(v,path+'['+str(i)+']')
 finite_tree(data,'layout')
 if data.get('units')!='mm':fail('唯一布局坐标单位必须为毫米')
 for field in ['rooms','furniture','operations','routes']:
  if not isinstance(data.get(field),dict) or not data[field]:fail('缺少必要对象集合 '+field)
 ids=[c.get('id') for c in data.get('candidates',[])]
 if len(ids)!=len(set(ids)) or ids.count('recommended')!=1:fail('候选ID重复或推荐身份不唯一')
 for c in data.get('candidates',[]):
  if not isinstance(c.get('id'),str) or not re.fullmatch(r'[A-Za-z0-9_]+',c['id']):fail('候选ID无效')
  if c.get('id')=='recommended' and c.get('changes'):fail('候选补丁不得覆盖推荐状态')
 def number(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
 def vector(v,n):return isinstance(v,(list,tuple)) and len(v)==n and all(number(q) for q in v)
 def positive(v,path):
  if not number(v) or v<=0:fail('尺寸必须为有限正数 '+path)
 def box(v,path):
  if not vector(v,4):fail('无效矩形 '+path);return False
  positive(v[2],path+'.width');positive(v[3],path+'.depth')
  return v[2]>0 and v[3]>0
 fp=data.get('footprint_boxes',[])
 if not fp:fail('外围包络不得为空')
 for i,v in enumerate(fp):box(v,'footprint_boxes.'+str(i))
 rooms=data.get('rooms',{});furniture=data.get('furniture',{});operations=data.get('operations',{})
 for n,v in rooms.items():
  if not v.get('boxes'):fail('缺少房间包络 '+n)
  for b in v.get('boxes',[]):
   if box(b,'rooms.'+n) and fp and not rectangle_in_union(b,fp):fail('房间包络越界 '+n)
 edge_ids=[];opening_ids=[]
 for e in data.get('edges',[]):
  n=e.get('id','?');edge_ids.append(n);positive(e.get('thickness'),'edge.'+n+'.thickness')
  if not vector(e.get('a'),2) or not vector(e.get('b'),2):fail('无效墙端点 '+n);continue
  if e['a'][0]!=e['b'][0] and e['a'][1]!=e['b'][1]:fail('墙必须正交 '+n)
  if e['b'][0]<e['a'][0] or e['b'][1]<e['a'][1]:fail('墙参考方向必须递增 '+n)
  length=math.dist(e['a'],e['b']);positive(length,'edge.'+n+'.length');at=0
  for o in sorted(e.get('openings',[]),key=lambda q:q.get('start',0)):
   name=o.get('id','?');opening_ids.append(name)
   positive(o.get('width'),'opening.'+name+'.width');positive(o.get('height'),'opening.'+name+'.height')
   start=o.get('start');width=o.get('width');sill=o.get('sill')
   if not number(start) or not number(width) or start<at or start+width>length:fail('洞口越界或重叠 '+name)
   else:at=start+width
   if not number(sill) or sill<0 or not number(o.get('height')) or sill+o['height']>2700:fail('洞口标高越界 '+name)
   if o.get('kind')=='door' and (o.get('hinge') not in (0,1) or o.get('sign') not in (-1,1)):fail('门方向无效 '+name)
   if o.get('kind') in ('door','sliding','passage') and number(width) and width<=60:fail('洞口小于概念门框扣量 '+name)
 for ids,label in [(edge_ids,'墙'),(opening_ids,'洞口')]:
  if len(ids)!=len(set(ids)):fail('重复'+label+'ID')
 for n,v in furniture.items():
  valid=box(v.get('box'),'furniture.'+n);positive(v.get('height'),'furniture.'+n+'.height')
  if not number(v.get('z')) or v['z']<0:fail('无效家具标高 '+n)
  if v.get('room') not in rooms:fail('失效房间引用 '+n)
  if v.get('front') not in ('north','south','east','west'):fail('无效朝向 '+n)
  if valid and fp and not rectangle_in_union(v['box'],fp):fail('家具包络越界 '+n)
  if 'modules' in v:
   if len(v['modules'])!=len(v.get('contents',[])):fail('柜体模块/内容数量不匹配 '+n)
   for m in v['modules']:positive(m,'furniture.'+n+'.module')
   if valid and all(number(m) for m in v['modules']) and sum(v['modules'])>v['box'][2 if v['front'] in ('north','south') else 3]+1e-7:fail('柜模块超出实体包络 '+n)
  if 'mattress' in v:
   if not vector(v['mattress'],2) or any(q<=0 for q in v['mattress']):fail('无效床垫尺寸 '+n)
 for n,v in operations.items():
  box(v.get('box'),'operations.'+n)
  if v.get('owner') not in furniture:fail('失效设备引用 '+n)
  for part,b in v.get('parts',{}).items():box(b,'operations.'+n+'.'+part)
  if not number(v.get('travel_mm',0)) or v.get('travel_mm',0)<0:fail('无效操作行程 '+n)
 for n,v in data.get('routes',{}).items():
  for field in ['start','end']:
   if not vector(v.get(field),2):fail('无效路线坐标 '+n+'.'+field)
  if 'target_box' in v:box(v['target_box'],'routes.'+n+'.target_box')
  if 'owner' in v and v['owner'] not in furniture:fail('失效路线设备引用 '+n)
  if 'operation' in v and v['operation'] not in operations:fail('失效路线操作引用 '+n)
  for state,actor in v.get('actor_obstacle_by_state',{}).items():
   if actor not in data.get('states',{}).get(state,{}):fail('失效路线本人占位引用 '+n+'.'+state)
 for state,values in data.get('states',{}).items():
  if 'owner' in values and values['owner'] not in furniture:fail('失效状态设备引用 '+state)
  for n,b in values.items():
   if isinstance(b,list):box(b,'states.'+state+'.'+n)
 for v in data.get('services',[]):
  n=v.get('id','?');owner=v.get('attached_to')
  if owner not in furniture:fail('失效接口引用 '+n);continue
  if not all(number(v.get(q)) for q in ['x','y','z']):fail('无效接口坐标 '+n);continue
  if not vector(furniture[owner].get('box'),4):continue
  x,y,w,h=furniture[owner]['box']
  if math.hypot(max(x-v['x'],0,v['x']-x-w),max(y-v['y'],0,v['y']-y-h))>350:fail('接口未随设备移动 '+n)
 for v in data.get('hvac',[]):
  if v.get('room') not in rooms:fail('失效空调房间引用 '+v.get('room','?'))
  if not vector(v.get('point'),3):fail('无效空调坐标')
 for fuel,v in data.get('fuel_variants',{}).items():
  if 'appliance' in v:
   box(v['appliance'].get('box'),'fuel.'+fuel);positive(v['appliance'].get('height'),'fuel.'+fuel+'.height')
 if candidate and base:
  if data.get('footprint_boxes')!=base.get('footprint_boxes'):fail('候选改动外围包络')
  old={e['id']:e for e in base['edges'] if e['external']};new={e['id']:e for e in data['edges'] if e['external']}
  if old!=new:fail('候选改动外围墙')
  study=candidate.get('study')
  if study and box(study.get('envelope'),'study.envelope'):
   envelope=study['envelope'];new_rooms=set(candidate['changes'].get('rooms',{}))-set(base['rooms'])
   for n in new_rooms:
    for b in rooms[n]['boxes']:
     if not rectangle_in_union(b,[envelope]):fail('候选房间超出研究边界 '+n)
   for n,v in furniture.items():
    if v['room'] in new_rooms and not rectangle_in_union(v['box'],[envelope]):fail('候选设备超出研究边界 '+n)
   for n in candidate['changes'].get('operations',{}):
    v=operations[n]
    if v['owner'] in furniture and furniture[v['owner']]['room'] in new_rooms and not rectangle_in_union(v['box'],[envelope]):fail('候选操作超出研究边界 '+n)
 return errors
def rect(b):x,y,w,h=b;return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def overlap(a,b,eps=0.1):return min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])>eps and min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])>eps
def polyhit(a,b):
 for p in (a,b):
  for u,v in zip(p,p[1:]+p[:1]):
   nx,ny=-(v[1]-u[1]),v[0]-u[0];aa=[x*nx+y*ny for x,y in a];bb=[x*nx+y*ny for x,y in b]
   if min(max(aa),max(bb))-max(min(aa),min(bb))<=0.01:return False
 return True
def edge_box(e,start,length):
 x,y=e['a'];horizontal=e['a'][1]==e['b'][1];t=e['thickness']
 return [x+start,y-t/2,length,t] if horizontal else [x-t/2,y+start,t,length]
def walls(data=D):
 out={}
 for e in data['edges']:
  length=math.dist(e['a'],e['b']);at=0
  for i,o in enumerate(sorted(e['openings'],key=lambda o:o['start'])):
   start=o['start'];w=o['width']
   if start>at:out[e['id']+'_'+str(i)]=dict(box=edge_box(e,at,start-at),z=0,height=2700,edge=e['id'])
   if o['sill']:out[e['id']+'_'+str(i)+'_sill']=dict(box=edge_box(e,start,w),z=0,height=o['sill'],edge=e['id'])
   top=o['sill']+o['height']
   if top<2700:out[e['id']+'_'+str(i)+'_lintel']=dict(box=edge_box(e,start,w),z=top,height=2700-top,edge=e['id'])
   at=start+w
  if at<length:out[e['id']+'_end']=dict(box=edge_box(e,at,length-at),z=0,height=2700,edge=e['id'])
 return out
def openings(data=D):
 out={}
 for e in data['edges']:
  for o in e['openings']:
   horizontal=e['a'][1]==e['b'][1];x,y=e['a'];start=o['start']
   b=edge_box(e,start,o['width']);out[o['id']]={**o,'edge':e['id'],'box':b,'horizontal':horizontal,'origin':[x+start,y] if horizontal else [x,y+start]}
 return out
def door_poly(o,angle=90,handle=False):
 x,y=o['origin'];w=o['width']-60;hinge=o['hinge'];h=o['horizontal']
 x+= (30+hinge*w) if h else 0;y+=0 if h else (30+hinge*w)
 a=(0 if h else math.pi/2)+hinge*math.pi+math.radians(angle*o['sign'])
 ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
 s,t=(max(0,w-160),w-60) if handle else (0,w);lo,hi=(20,70) if handle else (-20,20)
 return [(x+ux*k+vx*j,y+uy*k+vy*j) for k,j in [(s,lo),(t,lo),(t,hi),(s,hi)]]
def slide_box(o,opened=False):
 x,y=o['origin'];w=o.get('slide_panel_width',o['width']-60);shift=o.get('slide_shift',o['width']*o.get('slide_dir',1));offset=o.get('slide_offset',80)
 if o['horizontal']:return [x+30+shift*float(opened),y+offset,w,35]
 return [x+offset,y+30+shift*float(opened),35,w]

def slide_fixed_box(o):
 if not o.get('fixed_panel'):return None
 b=slide_box(o,True);b[1 if o['horizontal'] else 0]+=40;return b

def slide_handle_box(o,fraction):
 b=slide_box(o,fraction)
 off=-50 if o.get('slide_offset',80)<0 else 35
 return [b[0]+b[2]-100,b[1]+off,60,50] if o['horizontal'] else [b[0]+off,b[1]+b[3]-100,50,60]
def fixed(data=D):return {**{n:v for n,v in walls(data).items() if v['z']<1800},**{n:v for n,v in data['furniture'].items() if v['kind'] not in ('shower','screen') and v['z']<1800}}
def inside(x,y):
 return any(a<=x<=a+w and b<=y<=b+h for a,b,w,h in D['footprint_boxes'])
def furniture_hits(data=D):
 f=data['furniture'];w=walls(data);hits=[]
 for a,b in itertools.combinations(f,2):
  x,y=f[a],f[b]
  if min(x['z']+x['height'],y['z']+y['height'])<=max(x['z'],y['z']):continue
  if overlap(x['box'],y['box']):hits.append([a,b])
 for a,v in f.items():
  for b,u in w.items():
   if min(v['z']+v['height'],u['z']+u['height'])>max(v['z'],u['z']) and overlap(v['box'],u['box']):hits.append([a,b])
 return hits
def capacity(n,v):
 if v['kind']!='cabinet':return []
 out=[];depth=v['box'][3] if v['front'] in ('north','south') else v['box'][2]
 for i,(width,use) in enumerate(zip(v.get('modules',[]),v.get('contents',[]))):
  net=width-36;rail=net*(2 if '双层' in use else 1) if '挂' in use and depth>=550 and '挂钩' not in use else 0;drawers=3 if '三抽' in use else (2 if '抽屉' in use else 0)
  excluded=any(s in use for s in ['水槽','净水','灶下','蒸烤'])
  litres=round(net*(depth-38)*max(0,min(v['height'],1800)-100)/1e6,1) if not rail and not excluded else 0
  seasonal=round(net*(depth-38)*max(0,v['height']-1800)/1e6,1) if not excluded else 0
  levels=cabinet_levels(v['height'],use)[1] if rail else []
  daily=net*sum(z<=D['assumptions']['daily_rail_height_mm'] for z in levels)
  out.append(dict(cabinet=n,module=i+1,use=use,width=width,net_width=net,net_depth=depth-38,rail_mm=rail,daily_rail_mm=daily,high_rail_mm=rail-daily,rail_heights_mm=str(levels),drawers=drawers,shelf_litres=litres,seasonal_litres=seasonal,access='入口外正面浅取；深处未计' if n=='storage' else '挂杆1700为概念可达高度须试取；1800以上季节性',note='扣设备但未扣活动层板的几何上限；取物可达另查，不承诺实际件数'))
 return out
def cabinet_levels(height,use):
 """Shared interior heights, keeping fixed shelves out of drawer boxes."""
 drawers=[120+180*j for j in range(3 if '三抽' in use else 2 if '抽屉' in use else 0)]
 if '挂' in use:
  top=min(height-180,D['assumptions']['daily_rail_height_mm'])
  shelves=[height-140]+([top/2+50] if '双层' in use else [])
  rails=[top]+([top/2] if '双层' in use else [])
  if '挂钩' in use:rails=[]
 else:
  base=max(100,drawers[-1]+200 if drawers else 100);available=height-120-base
  shelves=[base+available*j/3 for j in range(3)] if available>100 else []
  rails=[]
 return shelves,rails,drawers
