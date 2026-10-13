"""Fail closed on stale input, wrong geometry, missing assets or local links."""
import argparse,ast,csv,re,collections,xml.etree.ElementTree as ET
from PIL import Image
from common import *
def validate(check_only=False):
 errors=[];evidence={}
 def check(ok,label):
  if not ok:errors.append(label)
 def current(v,label):
  try:assert_report_current(v)
  except StaleArtifactError as e:errors.append(label+': '+str(e))
 schemes={}
 check(not validate_data(D),'recommended source validation: '+str(validate_data(D)))
 for c in D['candidates']:
  source=candidate_data(c,validate=False);source_errors=validate_data(source,base=D,candidate=c)
  check(not source_errors,'candidate source '+c['id']+': '+str(source_errors))
  path='reports/usage.json' if c['id']=='recommended' else 'reports/usage_'+c['id']+'.json'
  v=json.loads((ROOT/path).read_text(encoding='utf-8'));current(v,'stale candidate '+c['id'])
  review=v.get('study_review',{});base_gates=[g for g in D['site_conditions'] if g['id']!='16' and (g['id']!='09' or c['id']=='wet_island')]
  gates=site_gate_summary(c.get('study',{}).get('site_gates',base_gates))
  schemes[c['id']]={'data_consistency_passed':not source_errors and review.get('data_consistency_passed',True),'usage_all_states_passed':v['usage_passed'],'routine_baseline_passed':v['routine_baseline_passed'],'width_summaries':v.get('width_summaries',{}),'workflow_passed':review.get('workflow_passed'),'site_conditions_passed':gates['passed'],'site_status':gates['status'],'blocked_by':gates['blocked_by']}
  check(review.get('data_consistency_passed',True),'candidate consistency '+c['id'])
  evidence[c['id']]=schemes[c['id']]
 dims={v['id']:v['value'] for v in D['dimensions']}
 check(sum(dims['chain_x_north'])==sum(dims['chain_x_south'])==15077,'X chain');check(sum(dims['chain_y_west'])==sum(dims['chain_y_east'])==10074,'Y chain')
 degree=collections.Counter(tuple(p) for e in D['edges'] if e['external'] for p in [e['a'],e['b']]);check(all(n==2 for n in degree.values()),'external boundary closed')
 openings_review=[]
 for e in D['edges']:
  total=math.dist(e['a'],e['b']);at=0;parts=0
  for o in sorted(e['openings'],key=lambda o:o['start']):
   check(o['start']>=at and o['start']+o['width']<=total,'opening range '+o['id']);parts+=o['start']-at+o['width'];at=o['start']+o['width'];openings_review.append([o['id'],o['width'],o['width']-60])
  parts+=total-at;check(abs(parts-total)<.001,'wall opening partition '+e['id'])
 evidence['boundary_closed']=all(n==2 for n in degree.values());evidence['openings_nominal_and_frame_deducted_mm']=openings_review
 service_offsets={}
 for v in D['services']:
  x,y,w,h=D['furniture'][v['attached_to']]['box'];distance=math.hypot(max(x-v['x'],0,v['x']-x-w),max(y-v['y'],0,v['y']-y-h));service_offsets[v['id']]=round(distance,1);check(distance<=350,'service detached from furniture '+v['id'])
 evidence['service_offsets_mm']=service_offsets;evidence['original_photo_sha256']=hashfile(ROOT/D['source_image'])
 check(evidence['original_photo_sha256']==D.get('source_image_sha256'),'original photograph changed from handoff hash')
 for fuel in D['fuel_variants']:
  model=json.loads((ROOT/('reports/model_verification_'+fuel+'.json')).read_text(encoding='utf-8'));check(model['passed'],'model actual geometry '+fuel);check(model['layout_sha256']==SHA,'stale model '+fuel);check(model['dependencies']==model_dependencies(),'stale model dependencies '+fuel)
  current(model,'stale model '+fuel)
  for ext in ['blend','glb']:check(model[ext+'_sha256']==hashfile(ROOT/('model/157furnish_'+REV+'_'+fuel+'.'+ext)),ext+' changed '+fuel)
  try:assert_projection_current(json.loads((ROOT/('model/projection_snapshot_'+fuel+'.json')).read_text(encoding='utf-8')))
  except StaleArtifactError as e:errors.append(str(e)+' '+fuel)
 for path in ['model/projection_snapshot.json','model/scene_config.json','reports/usage.json','reports/comparison.json','reports/solar.json','reports/onsite_conditions.json']:
  v=json.loads((ROOT/path).read_text(encoding='utf-8'));current(v,'stale '+path)
 idx=json.loads((ROOT/'reports/drawing_index.json').read_text(encoding='utf-8'));check(len(idx)==len(set(n for n,t in idx)),'duplicate sheet')
 png=json.loads((ROOT/'reports/png_state.json').read_text(encoding='utf-8'));current(png,'stale png report')
 footprint_count=0
 for n,t in idx:
  svg=ROOT/'drawings/svg'/n;image=ROOT/'drawings/png'/n.replace('.svg','.png');root=ET.parse(svg).getroot();check(root.attrib.get('data-layout-sha256')==SHA,'stale svg '+n)
  # Candidates intentionally differ; recommended and room sheets must equal current source.
  for r in root.iter():
   candidate_id=root.attrib.get('data-candidate-id')
   if not candidate_id and (n.startswith('06-single-') or n=='06-candidate-single_bath_utility.svg'):candidate_id='single_bath_utility'
   if not candidate_id and n.startswith('06-candidate-'):candidate_id=n[len('06-candidate-'):-len('.svg')]
   if 'data-object' in r.attrib and (not n.startswith('06-') or candidate_id):
    source=candidate_data(next(c for c in D['candidates'] if c['id']==candidate_id)) if candidate_id else D
    object_id=r.attrib['data-object'];expected_box=source['furniture'][object_id]['box']
    if n=='03-chairs_pulled.svg' and object_id.startswith('dining'):expected_box=D['operations']['dining_pull'+object_id[-1]]['box']
    vals=list(map(float,r.attrib['data-mm'].split(',')));check(vals==expected_box,'svg object '+n);footprint_count+=1
    ox,oy,s,cx,top=map(float,r.attrib['data-transform'].split(','));x,y,w,h=vals;expected=[ox+(x-cx)*s,oy+(top-y-h)*s,w*s,h*s];actual=[float(r.attrib[k]) for k in ['x','y','width','height']];check(max(abs(a-b) for a,b in zip(expected,actual))<.001,'actual SVG geometry '+n)
  check(hashfile(svg)==png['assets'][n]['svg_sha256'],'png source '+n);check(hashfile(image)==png['assets'][n]['png_sha256'],'png bytes '+n)
  with Image.open(image) as im:check(im.size==(1800,1250),'png size '+n);im.verify()
 check(footprint_count>len(D['furniture']),'svg coverage')
 for p in (ROOT/'tables').glob('*.csv'):
  with p.open(encoding='utf-8-sig',newline='') as f:
   for row in csv.DictReader(f):check(row['revision']==REV and row['layout_sha256']==SHA,'stale CSV '+p.name)
 with (ROOT/'tables/家具尺寸.csv').open(encoding='utf-8-sig',newline='') as f:
  rows=list(csv.DictReader(f));check(len(rows)==len(D['furniture']),'furniture table count')
  for row in rows:check([float(row[k]) for k in ['X','Y','宽','深']]==D['furniture'][row['ID']]['box'],'furniture CSV '+row['ID'])
 # Source coverage and numerical dimensions are checked independently of the generator.
 expected_dimensions={}
 def dimension(key,numbers):expected_dimensions.setdefault(key,set()).add(tuple(float(v) for v in numbers))
 for c in D['candidates']:
  data=candidate_data(c);cid=c['id']
  for e in data['edges']:
   dimension((cid,'墙',e['id']),[e['thickness'],round(math.dist(e['a'],e['b']))])
   for o in e['openings']:dimension((cid,'洞口',o['id']),[o['width'],o['height'],o['sill']])
  for n,v in data['furniture'].items():dimension((cid,'家具',n),v['box']+[v['z'],v['height']])
  for n,v in data['operations'].items():
   dimension((cid,'操作包络',n),v['box'])
   for part,b in v.get('parts',{}).items():dimension((cid,'操作分量',n+'.'+part),b)
  for n,v in data['routes'].items():dimension((cid,'路线目标',n),v['start']+v['target_box'])
  for n,v in data['rooms'].items():
   for b in v['boxes']:dimension((cid,'空间',n),b)
 seen=set();seen_values=set();baseline_seen=set()
 with (ROOT/'tables/尺寸来源.csv').open(encoding='utf-8-sig',newline='') as f:
  for row in csv.DictReader(f):
   key=(row['方案'],row['类型'],row['对象'] if row['类型']=='路线目标' else row['对象'].split(' ',1)[0])
   check(bool(row['来源'].strip()) and bool(row['状态'].strip()),'dimension source/status missing '+str(key))
   if key in expected_dimensions:
    numbers=tuple(float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',row['尺寸/坐标']))
    check(numbers in expected_dimensions[key],'candidate dimension CSV differs '+str(key));seen.add(key);seen_values.add((key,numbers))
   elif row['类型']=='基准尺寸':
    check(row['方案']=='recommended' and row['对象'] in dims,'unknown baseline dimension row');baseline_seen.add(row['对象'])
    try:check(ast.literal_eval(row['尺寸/坐标'].split('；',1)[0])==dims.get(row['对象']),'baseline dimension CSV differs '+row['对象'])
    except (ValueError,SyntaxError):check(False,'invalid baseline dimension CSV '+row['对象'])
   else:check(False,'unknown candidate dimension row '+str(key))
 check(seen==set(expected_dimensions),'candidate dimension source coverage incomplete')
 check(seen_values=={(key,values) for key,items in expected_dimensions.items() for values in items},'candidate dimension envelope coverage incomplete')
 check(baseline_seen==set(dims),'baseline dimension source coverage incomplete')
 evidence['candidate_dimension_objects']=len(seen)
 links=0
 for p in [ROOT/'README.md',ROOT/'AGENTS.md',*(ROOT/'docs').glob('*.md'),*(ROOT/'docs').glob('*.html')]:
  content=p.read_text(encoding='utf-8');urls=re.findall(r'(?:href|src)="([^"]+)"',content) if p.suffix=='.html' else re.findall(r'\]\(([^)]+)\)',content)
  for url in urls:
   if url.startswith(('http:','https:','#','data:')):continue
   path=(p.parent/url.split('#')[0]).resolve();generated_here={(ROOT/'reports'/n).resolve() for n in ['delivery.json','manifest.json']};check(path.exists() or path in generated_here,'broken link '+str(p.name)+' '+url);links+=1
 evidence.update(drawings=len(idx),tables=len(list((ROOT/'tables').glob('*.csv'))),svg_footprints=footprint_count,local_links=links,model_reopened=True,rendered_3d=False)
 for name in ['repeatability','clean_rebuild']:
  p=ROOT/'reports'/(name+'.json');v=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {};evidence[name+'_passed']=v.get('passed',False) and v.get('layout_sha256')==SHA and v.get('source_fingerprints')==source_fingerprints()
 usage=json.loads((ROOT/'reports/usage.json').read_text(encoding='utf-8'))
 regression=json.loads((ROOT/'reports/regressions.json').read_text(encoding='utf-8'));check(regression['passed'],'regression checks');current(regression,'regression checks')
 onsite=json.loads((ROOT/'reports/onsite_conditions.json').read_text(encoding='utf-8'))
 report=bound({'data_consistency_passed':not errors,'usage_all_states_passed':usage['usage_passed'],'routine_baseline_passed':usage['routine_baseline_passed'],'site_conditions_passed':onsite['passed'],'schemes':schemes,'fuels':{f:site_gate_summary(v['site_gates']) for f,v in D['fuel_variants'].items()},'legacy_fields':'top-level usage and site fields describe R2; data_consistency does not imply usable or construction-ready','errors':errors,'evidence':evidence})
 manifest=delivery_manifest()
 if check_only:
  saved=json.loads((ROOT/'reports/manifest.json').read_text(encoding='utf-8'));current(saved,'manifest')
  check(saved.get('sha256')==manifest,'manifest inventory or file hash differs')
  delivered=json.loads((ROOT/'reports/delivery.json').read_text(encoding='utf-8'));current(delivered,'delivery report')
  stable=lambda r:{k:v for k,v in r.items() if k not in ('environment','environment_sha256')}
  check(stable(delivered)==stable(report),'saved delivery summary differs from current read-only checks')
  check(evidence['repeatability_passed'] and evidence['clean_rebuild_passed'],'current repeated and independent rebuild evidence required')
 else:
  dump('reports/delivery.json',report)
  dump('reports/manifest.json',bound({'sha256':manifest}))
 print(json.dumps({**report,'check_only':check_only,'errors':errors,'data_consistency_passed':not errors},ensure_ascii=False))
 if errors:raise RuntimeError('Delivery failed: '+'; '.join(errors))
 return report

def delivery_manifest():
 manifest={p.relative_to(ROOT).as_posix():hashfile(p) for folder in ['data','scripts','drawings','tables','model','docs'] for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in str(p) and not p.name.endswith('.blend1')}
 for n in ['README.md','AGENTS.md','requirements.txt',D['source_image']]:manifest[n]=hashfile(ROOT/n)
 for p in (ROOT/'reports').glob('*.json'):
  if p.name not in ('delivery.json','manifest.json'):manifest[p.relative_to(ROOT).as_posix()]=hashfile(p)
 return manifest

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true',help='只读检查已有报告、清单与产物，不重写任何文件')
 validate(parser.parse_args().check)
if __name__=='__main__':main()
