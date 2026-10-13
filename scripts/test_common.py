"""Isolation, fail-closed source validation and provenance regressions."""
import copy,subprocess,sys,unittest
from unittest.mock import patch
from common import *

class CommonChecks(unittest.TestCase):
 def test_nested_candidate_copy_does_not_mutate_patch_or_baseline(self):
  c=copy.deepcopy(next(c for c in D['candidates'] if c['id']=='single_bath_utility'))
  original=copy.deepcopy(c);baseline=copy.deepcopy(D);a=candidate_data(c);b=candidate_data(c)
  a['operations']['laundry_use']['parts']['operator'][0]+=20
  a['rooms']['utility']['boxes'][0][0]+=20
  a['furniture']['utility_upper']['contents'].append('changed')
  a['routes']['洗烘']['target_box'][0]+=20
  self.assertEqual(c,original);self.assertEqual(D,baseline);self.assertEqual(b,candidate_data(c))

 def test_every_candidate_uses_one_validation(self):
  for c in D['candidates']:
   with self.subTest(candidate=c['id']):self.assertEqual(validate_data(candidate_data(c),base=D,candidate=c),[])

 def test_negative_glass_and_nonfinite_are_rejected(self):
  c=copy.deepcopy(next(c for c in D['candidates'] if c['id']=='single_bath_utility'))
  c['changes']['furniture']['shower_east_glass']['box'][2]=-10
  with self.assertRaisesRegex(ValueError,'有限正数'):candidate_data(c)
  c['changes']['furniture']['shower_east_glass']['box'][2]=float('nan')
  with self.assertRaises(ValueError):candidate_data(c)

 def test_references_openings_and_study_boundary_fail_closed(self):
  original=next(c for c in D['candidates'] if c['id']=='single_bath_utility')
  for mutation in ['owner','opening','boundary']:
   c=copy.deepcopy(original)
   if mutation=='owner':c['changes']['operations']['laundry_use']['owner']='deleted'
   if mutation=='opening':next(e for e in c['changes']['edges'] if e['openings'])['openings'][0]['width']=99999
   if mutation=='boundary':c['changes']['furniture']['single_wc']['box'][0]=9500
   with self.subTest(mutation=mutation),self.assertRaises(ValueError):candidate_data(c)

 def test_union_containment_checks_middle_not_just_corners(self):
  outline=[[0,0,200,100],[0,100,50,100],[150,100,50,100]]
  self.assertFalse(rectangle_in_union([0,0,200,200],outline))
  self.assertTrue(rectangle_in_union([0,0,200,100],outline))

 def test_necessary_site_failure_and_evidence(self):
  gates=copy.deepcopy(D['candidates'][-1]['study']['site_gates'])
  self.assertEqual(site_gate_summary(gates)['status'],'待核')
  gates[0].update(status='不成立',evidence=[{'reference':'regression fixture','finding':'not allowed'}])
  self.assertEqual(site_gate_summary(gates)['status'],'受阻');self.assertFalse(site_gate_summary(gates)['passed'])
  for gate in gates:gate.update(status='已确认',evidence=[])
  self.assertEqual(site_gate_summary(gates)['status'],'待核')
  for gate in gates:gate['evidence']=[{'reference':'regression fixture'}]
  self.assertTrue(site_gate_summary(gates)['passed'])

 def test_verifier_change_invalidates_reports_and_projections(self):
  report=bound({'dependencies':model_dependencies()});changed=source_fingerprints();changed['scripts/verify_usage.py']='changed'
  with patch('common.source_fingerprints',return_value=changed):
   with self.assertRaises(StaleArtifactError):assert_report_current(report)
   with self.assertRaises(StaleArtifactError):assert_projection_current(report)

 def test_optional_condition_and_fuels_are_independent(self):
  required={'id':'required','required':True,'status':'已确认','evidence':[{'reference':'fixture'}]}
  optional={'id':'optional','required':'optional requirement text','required_gate':False,'status':'不成立','evidence':[]}
  self.assertTrue(site_gate_summary([required,optional])['passed'])
  fuels=copy.deepcopy(D['fuel_variants']);fuels['gas']['site_gates'][0]['status']='不成立'
  self.assertEqual(site_gate_summary(fuels['gas']['site_gates'])['status'],'受阻')
  self.assertEqual(site_gate_summary(fuels['electric']['site_gates'])['status'],'待核')
  self.assertEqual(D['fuel_variants']['gas']['site_gates'][0]['status'],'待核')

 def test_optimized_python_still_rejects_stale_projection(self):
  code="from common import *\ns=bound({'dependencies':model_dependencies()});s['layout_sha256']='obsolete'\ntry: assert_projection_current(s)\nexcept StaleArtifactError: pass\nelse: raise RuntimeError('stale accepted under optimization')"
  result=subprocess.run([sys.executable,'-B','-O','-c',code],cwd=ROOT/'scripts',capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)

 def test_failed_site_condition_document_summary_is_blocked(self):
  from publish_docs import onsite_reason
  gate={'id':'fixture','required':True,'status':'不成立','evidence':[{'reference':'memory-only regression'}]}
  reason=onsite_reason(site_gate_summary([gate]))
  self.assertIn('不成立',reason);self.assertIn('受阻',reason)

 def test_search_projection_preserves_equipment_and_person_envelopes(self):
  from single_bath_search import project
  c=next(c for c in D['candidates'] if c['id']=='single_bath_utility')
  before=copy.deepcopy(c);original=candidate_data(c)
  patched,resolved,errors=project(c,{'utility_partition_x':-10,'wet_partition_y':-10,'utility_entry_x':10,'wet_entry_x':-10})
  self.assertFalse(errors);self.assertEqual(c,before)
  self.assertEqual(resolved['furniture'],original['furniture'])
  self.assertEqual(resolved['operations'],original['operations'])
  self.assertEqual(resolved['routes'],original['routes'])

if __name__=='__main__':unittest.main()
