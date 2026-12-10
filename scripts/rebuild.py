"""Standalone full rebuild, never render. Repeat check compares semantic model and deterministic assets."""
import argparse,subprocess,sys,json,hashlib,os
from pathlib import Path
R=Path(__file__).resolve().parents[1]
from common import SHA,REV,source_fingerprints,stable_artifact_hashes,comparison_manifest_sha256,fuel_projection_snapshot_hashes
from common import environment_digest,dump,blender_environment,StaleArtifactError
def hashes():
 return stable_artifact_hashes(R)
def toolchain_snapshot(blender):
 result=subprocess.run([blender,'--background','--factory-startup','--python-exit-code','1','--python','scripts/toolchain_probe.py'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (R/'reports/toolchain.log').write_bytes(result.stdout)
 if result.returncode:
  print(result.stdout.decode('utf-8',errors='replace')[-2500:]);raise RuntimeError('Blender toolchain probe failed')
 return json.loads((R/'reports/blender_environment.json').read_text(encoding='utf-8'))
def validate_current_blender_environment(record):
 env=record.get('environment') if isinstance(record,dict) else None
 if not isinstance(env,dict) or env.get('stage')!='blender':raise StaleArtifactError('Blender环境快照缺失或阶段错误')
 if record.get('layout_sha256')!=SHA or record.get('source_fingerprints')!=source_fingerprints():raise StaleArtifactError('Blender环境快照源输入已变化')
 if record.get('environment_sha256')!=environment_digest(env):raise StaleArtifactError('Blender环境快照指纹损坏')
 if env!=blender_environment():raise StaleArtifactError('Blender程序或运行环境已变化')
def main():
 p=argparse.ArgumentParser();p.add_argument('--blender',default='blender');p.add_argument('--repeat',action='store_true');a=p.parse_args();first=None
 for folder in ['drawings/svg','drawings/png','tables','model','reports','docs']:(R/folder).mkdir(parents=True,exist_ok=True)
 for i in range(2 if a.repeat else 1):
  if i==0:toolchain_snapshot(a.blender)
  elif a.repeat:validate_current_blender_environment(toolchain_snapshot(a.blender))
  jobs=[('test_regressions.py',None),('verify_usage.py',None)]+[(s,f) for f in ['gas','electric'] for s in ['build_model.py','verify_model.py']]+[('build_drawings.py',None),('publish_docs.py',None)]
  for script,fuel in jobs:
   args=[a.blender,'--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python','scripts/'+script] if script in ['build_model.py','verify_model.py'] else [sys.executable,'scripts/'+script]
   env=os.environ.copy();env['PYTHONIOENCODING']='utf-8'
   if fuel:env['FURNISH_FUEL']=fuel
   result=subprocess.run(args,cwd=R,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(R/'reports'/(script[:-3]+('_'+fuel if fuel else '')+'.log')).write_bytes(result.stdout)
   print('pass'+str(i+1),script,result.returncode,flush=True)
   if result.returncode:print(result.stdout.decode('utf-8',errors='replace')[-2500:]);raise SystemExit(result.returncode)
  current=hashes()
  if first is None:first=current
  else:
   diff=[n for n in set(first)|set(current) if first.get(n)!=current.get(n)]
   blender_env=blender_environment()
   dump('reports/repeatability.json',{'revision':REV,'layout_sha256':SHA,'source_fingerprints':source_fingerprints(),'environment':blender_env,'environment_sha256':environment_digest(blender_env),'passed':not diff,'build_stage':'repeat','repeat_stage':'repeat','compared_files':len(current),'comparison_manifest_sha256':comparison_manifest_sha256(R),'comparison_manifest_files':len(current),'differences':sorted(diff),'compared_fuels':['gas','electric'],'stable_reports_compared':True,'fuel_projection_snapshots':fuel_projection_snapshot_hashes(R),'blender_environment_sha256':environment_digest(blender_env),'model_method':'both-fuel geometry snapshots plus independently reopened blend/GLB semantic reports; no binary repeatability claim'})
   if diff:raise RuntimeError('Repeat differs '+str(diff))
  validation=subprocess.run([sys.executable,'scripts/validate_delivery.py'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
  (R/'reports/validate_delivery.log').write_bytes(validation.stdout)
  if validation.returncode:
   print(validation.stdout.decode('utf-8',errors='replace'));raise SystemExit(validation.returncode)
 print('REBUILD_COMPLETE',flush=True)
if __name__=='__main__':main()
