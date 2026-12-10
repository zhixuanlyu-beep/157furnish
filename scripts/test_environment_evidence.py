"""Environment fingerprint and evidence-binding regressions."""
import copy,json,subprocess,sys,unittest
from unittest.mock import patch
from common import *

class EnvironmentEvidenceChecks(unittest.TestCase):
 def test_environment_digest_is_canonical(self):
  env=runtime_environment('host')
  self.assertEqual(environment_digest(env),environment_digest(copy.deepcopy(env)))

 def test_optimization_is_not_host_environment_change(self):
  report=bound({'marker':'host'})
  self.assertEqual(report['environment']['stage'],'host')
  code=(
   "import sys;sys.path.insert(0,'scripts')\n"
   "from common import *\n"
   "r="+json.dumps(report,ensure_ascii=False)+"\n"
   "try: assert_report_current(r)\n"
   "except StaleArtifactError: raise RuntimeError('optimized run rejected current evidence')\n"
  )
  result=subprocess.run([sys.executable,'-B','-O','-c',code],cwd=ROOT,capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)

 def test_dependency_change_rejects_report(self):
  report=bound({'marker':'host'});changed=source_fingerprints();changed['scripts/common.py']='obsolete'
  with patch('common.source_fingerprints',return_value=changed):
   self.assertRaises(StaleArtifactError,assert_report_current,report)

 def test_normal_and_optimized_reject_self_consistent_stale_environment(self):
  report=bound({'marker':'stale host'});report['environment']['font']['sha256']='obsolete-font'
  report['environment_sha256']=environment_digest(report['environment'])
  code="import sys;sys.path.insert(0,'scripts')\nfrom common import *\nr="+repr(report)+"\ntry: assert_report_current(r)\nexcept StaleArtifactError: pass\nelse: raise RuntimeError('stale environment accepted')\n"
  for flags in ([],['-O']):
   result=subprocess.run([sys.executable,'-B',*flags,'-c',code],cwd=ROOT,capture_output=True,text=True)
   self.assertEqual(result.returncode,0,result.stdout+result.stderr)

 def test_stage_missing_or_corrupt_rejected(self):
  report=bound({'marker':'host'});report['environment']['stage']='unknown'
  report['environment_sha256']=environment_digest(report['environment'])
  self.assertRaises(StaleArtifactError,assert_report_current,report)
  report['environment_sha256']='corrupt'
  self.assertRaises(StaleArtifactError,assert_report_current,report)

 def test_blender_stage_requires_saved_current_toolchain(self):
  report=bound({'marker':'blender-stage'})
  report['environment']={'stage':'blender'}
  report['environment_sha256']=environment_digest(report['environment'])
  with patch('common.blender_environment',side_effect=StaleArtifactError('no current Blender environment')):
   self.assertRaises(StaleArtifactError,assert_report_current,report)

 def test_evidence_binding_requires_stage_manifest_and_both_fuels(self):
  base={'build_stage':'repeat','compared_fuels':['gas','electric'],'stable_reports_compared':True,'comparison_manifest_sha256':'manifest','fuel_projection_snapshots':{'gas':'hash','electric':'hash'},'blender_environment_sha256':environment_digest({'stage':'blender','blender':'fixture'})}
  with patch('common.blender_environment',return_value={'stage':'blender','blender':'fixture'}),patch('common.comparison_manifest_sha256',return_value='manifest'),patch('common.fuel_projection_snapshot_hashes',return_value={'gas':'g','electric':'e'}),patch('common.hashfile',return_value='hash'):
   self.assertEqual(evidence_binding_errors(base),[])
   cases=[('build_stage','bad'),('compared_fuels',['gas']),('stable_reports_compared',False)]
   for field,value in cases:
    broken=dict(base);broken[field]=value
    self.assertTrue(evidence_binding_errors(broken),field)
   broken=dict(base);broken['comparison_manifest_sha256']='old'
   self.assertTrue(evidence_binding_errors(broken))
   broken=dict(base);broken['fuel_projection_snapshots']={'gas':'g'}
   self.assertTrue(evidence_binding_errors(broken))
   broken=dict(base);broken['blender_environment_sha256']='old'
   self.assertTrue(evidence_binding_errors(broken))

 def test_font_change_rejected_within_same_interpreter(self):
  report=bound({'marker':'host'});env=report['environment']
  self.assertIn('sha256',env['font'])
  changed=copy.deepcopy(env);changed['font']['sha256']='changed'
  changed['environment_sha256']=environment_digest(changed)
  with patch('common.host_runtime_environment',return_value=changed):
   self.assertRaises(StaleArtifactError,assert_report_current,report)

if __name__=='__main__':unittest.main()
