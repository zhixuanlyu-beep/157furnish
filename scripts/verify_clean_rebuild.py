"""Rebuild from only local source inputs in a fresh temporary workspace."""
import argparse,subprocess,sys,shutil,tempfile
from common import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--blender',required=True);a=p.parse_args();base=(ROOT/'reports').resolve()
 if base.parent!=ROOT.resolve() or base.name!='reports':raise RuntimeError('Unsafe independent rebuild base')
 target=Path(tempfile.mkdtemp(prefix='_clean_rebuild_',dir=base)).resolve()
 if target.parent!=base or not target.name.startswith('_clean_rebuild_'):raise RuntimeError('Unsafe independent rebuild target')
 try:
  for folder in ['scripts','data']:shutil.copytree(ROOT/folder,target/folder,ignore=shutil.ignore_patterns('__pycache__'))
  for n in ['requirements.txt',D['source_image']]:shutil.copy2(ROOT/n,target/n)
  result=subprocess.run([sys.executable,str(target/'scripts/rebuild.py'),'--blender',a.blender],cwd=target,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (ROOT/'reports/clean_rebuild.log').write_bytes(result.stdout)
  differences=[];count=0
  if result.returncode==0:
   expected=stable_artifact_hashes(ROOT);actual=stable_artifact_hashes(target);count=len(actual)
   differences=sorted(n for n in set(expected)|set(actual) if expected.get(n)!=actual.get(n))
  passed=result.returncode==0 and not differences
  failure_path=target/'reports/delivery.json'
  failure_details=json.loads(failure_path.read_text(encoding='utf-8')) if result.returncode and failure_path.exists() else None
  blender_env=blender_environment();snapshots=fuel_projection_snapshot_hashes(target if result.returncode==0 else ROOT)
  dump('reports/clean_rebuild.json',{'revision':REV,'layout_sha256':SHA,'source_fingerprints':source_fingerprints(),'environment':blender_env,'environment_sha256':environment_digest(blender_env),'passed':passed,'build_stage':'clean','subprocess_exit':result.returncode,'compared_files':count,'comparison_manifest_sha256':comparison_manifest_sha256(ROOT),'comparison_manifest_files':len(stable_artifact_hashes(ROOT)),'compared_fuels':['gas','electric'],'stable_reports_compared':True,'fuel_projection_snapshots':snapshots,'blender_environment_sha256':environment_digest(blender_env),'differences':differences,'failure_details':failure_details,'inputs':['scripts/','data/','requirements.txt',D['source_image']],'external_project_files_used':False,'environment_dependencies':'Python+Pillow+NumPy+Blender+system Chinese font'})
  print('CLEAN_REBUILD',passed,'compared',count,'differences',differences)
  if not passed:raise RuntimeError('Clean rebuild failed; see clean_rebuild.log')
  # Bind the newly obtained independent evidence before the read-only final check.
  validation=subprocess.run([sys.executable,str(ROOT/'scripts/validate_delivery.py')],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (ROOT/'reports/clean_delivery.log').write_bytes(validation.stdout)
  if validation.returncode:raise RuntimeError('Final delivery refresh failed; see clean_delivery.log')
 finally:
  # Verify the exact absolute generated target before recursive cleanup; never touch sibling projects.
  if target.parent!=base or not target.name.startswith('_clean_rebuild_'):raise RuntimeError('Unsafe cleanup target')
  shutil.rmtree(target)
if __name__=='__main__':main()
