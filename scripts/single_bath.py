"""Independent candidate study; every layout coordinate comes from layout.json."""
from common import *

ID='single_bath_utility'

def shower_interior_routes(data):
 from verify_usage import exact_route
 b=data['furniture']['single_shower']['box'];entry=data['operations']['shower_entry_use']['box']
 start=[entry[0]+entry[2]/2,entry[1]+entry[3]/2];end=[b[0]+b[2]/2,b[1]+b[3]/2]
 routes=[]
 for width in [500,600,620,900]:
  solved=exact_route(data,width,start,end,b)
  routes.append(dict(solved,width_mm=width,start=start,target_box=b,scope='淋浴前站位至淋浴内；不代表全屋路线',source=data['operations']['shower_entry_use']['source'],dimension_status=data['operations']['shower_entry_use']['status']))
 return routes

def layout_description(c,data):
 sizes=lambda b:'×'.join(map(str,b[2:]))
 edges={e['id']:e for e in data['edges']};rooms=data['rooms'];f=data['furniture']
 return ('外围'+sizes(c['study']['envelope'])+'；西侧家政'+str(rooms['utility']['boxes'][0][2])+'宽、新墙'+str(edges['utility_partition']['thickness'])+'、东侧'+str(rooms['wet']['boxes'][0][2])+'宽。外置洗漱'+str(rooms['wash']['boxes'][0][3])+'深、新墙'+str(edges['wet_partition']['thickness'])+'，南湿区'+str(rooms['wet']['boxes'][0][3])+'深。家政南端叠放洗烘、'+str(f['utility_sink']['box'][2])+'宽小水池默认项、封闭下柜和上柜；不设两侧深柜。洗漱台'+sizes(f['wash_basin']['box'])+'及镜柜，站位在区内。湿区淋浴'+sizes(f['single_shower']['box'])+'，坐便朝西，门内开。原套卫门与储物侧门封闭。单位均为毫米，尺寸由候选数据生成。')

def review(c,data,result):
 from single_bath_workflow import workflow_review
 workflow=workflow_review(c,data)
 from single_bath_search import search
 base=next(v for v in D['candidates'] if v['id']=='single_bath_utility')
 local_search=search(base,candidate_data(base))
 adopted=next((v for v in D['candidates'] if v['id']=='single_bath_utility_v2'),None)
 accepted=bool(adopted) and adopted['study'].get('local_adjustment',{}).get('offsets')==local_search['offsets'] and local_search['improved']
 local_search.update(candidate_id=adopted['id'] if accepted else base['id'],accepted=accepted,status='改善另存独立v2候选，R2推荐及原候选保留' if accepted else '未采用新的几何；保留原候选与剩余限制',delta_mm=local_search['offsets'],method='两轮坐标下降，±150毫米、10毫米步进；非四维穷举',reason='620静态路线数量优先改善，500完整流程另核；余量仍可为零；600深洗漱站位限制保留')
 result['static_baseline_passed']=result['routine_baseline_passed']
 result['routine_baseline_passed']=result['routine_baseline_passed'] and workflow['passed']
 result['usage_passed']=result['usage_passed'] and workflow['passed']
 result['limitations']=[v for v in result['limitations'] if '800mm名义入口' not in v]
 entry_width=min(data['operations']['shower_entry_use']['box'][2:])
 result['limitations'].append('本候选淋浴名义入口'+str(entry_width)+'mm；扣框五金后实际净宽待核。')
 errors=[]
 ids=[e['id'] for e in data['edges']]
 if len(ids)!=len(set(ids)):errors.append('重复墙ID')
 for e in data['edges']:
  at=0
  for o in sorted(e['openings'],key=lambda v:v['start']):
   if not at<=o['start'] or o['start']+o['width']>math.dist(e['a'],e['b']):errors.append('洞口越界 '+o['id'])
   at=o['start']+o['width']
 for n,v in data['furniture'].items():
  if v['room'] not in data['rooms']:errors.append('旧房间引用 '+n)
 for n,v in data['operations'].items():
  if v['owner'] not in data['furniture']:errors.append('旧设备引用 '+n)
 for s in data['services']:
  if s['attached_to'] not in data['furniture']:errors.append('旧接口引用 '+s['id'])
  else:
   x,y,w,h=data['furniture'][s['attached_to']]['box']
   if math.hypot(max(x-s['x'],0,s['x']-x-w),max(y-s['y'],0,s['y']-y-h))>350:errors.append('接口未随设备移动 '+s['id'])
 if any(e['external'] and e not in D['edges'] for e in data['edges']):errors.append('外围边界被改动')
 moving=data['operations']['laundry_use']['parts']
 component_hits=[]
 for a,b in itertools.combinations(moving,2):
  if overlap(moving[a],moving[b]):component_hits.append([a,b])
 # Compare cabinet motion to both occupied operator and equipment door envelopes.
 from cabinet_geometry import motion_hits
 cabinet_hits={n:motion_hits(v,{part:{'box':box,'z':0,'height':1800} for part,box in moving.items()}) for n,v in data['furniture'].items() if v['room']=='utility' and v['kind']=='cabinet'}
 door_ops={}
 for n in ['utility_entry','wet_entry']:
  o=openings(data)[n];hits={}
  for angle in range(91):
   for part in ['leaf','handle']:
    poly=door_poly(o,angle,part=='handle')
    for k,v in data['operations'].items():
     if polyhit(poly,rect(v['box'])):hits.setdefault(k+'_'+part,[]).append(angle)
  door_ops[n]={k:[min(a),max(a)] for k,a in hits.items()}
 wash=data['rooms']['wash']['boxes'][0];stand=data['operations']['wash_use']['box']
 inside_wash=all(wash[0]<=x<=wash[0]+wash[2] and wash[1]<=y<=wash[1]+wash[3] for x,y in rect(stand))
 cooking={f:{'status':candidate_site_summary(c,fuel=f)['status'],'site_gates':candidate_site_summary(c,fuel=f),'fuel_only_site_gates':site_gate_summary(v['site_gates']),'scope':'common + candidate-local + this fuel; other fuel is evaluated separately','requirements':v['requirements'],'routes':[r for r in result['routes'] if r['name']=='阳台烹饪' and r['state'] in ['normal4','laundry_open','cooking','temporary_drying']]} for f,v in D['fuel_variants'].items()}
 shower=shower_interior_routes(data)
 gates=candidate_site_summary(c,data)
 return dict(local_search=local_search,workflow=workflow,workflow_passed=workflow['passed'],data_consistency_passed=not errors,errors=errors,site_conditions_passed=gates['passed'],site_status=gates['status'],site_status_scope='common + candidate-local; fuel undecided; see balcony_recheck for each composed fuel result',site_gates=gates['items'],site_scope_summaries=gates.get('scope_summaries',{}),site_excluded_items=gates.get('excluded_items',[]),wash_standing_inside=inside_wash,laundry_component_hits=component_hits,cabinet_vs_laundry=cabinet_hits,door_vs_operations=door_ops,shower_interior_routes=shower,balcony_recheck=cooking,limitations=c['study']['usage_limits']+['家政门开启途中扫过装卸站位，进出与装卸需分时','新增淋浴名义侧入口'+str(entry_width)+'，五金后净宽及现场进入体验待核','柜门与人体按平面保守包络；上柜需另核高度及碰头','静态路线门全开；关门使用另有概念流程见证，真实把手触及及厂家轨迹待核'])
