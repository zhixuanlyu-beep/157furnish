"""A local confirmation cannot erase a shared or selected-fuel blocker."""
import copy,unittest
from common import D,candidate_site_summary

class ScopedSiteConditions(unittest.TestCase):
 def fixture(self):
  data=copy.deepcopy(D);candidate=copy.deepcopy(next(c for c in D['candidates'] if c['id']=='single_bath_utility_v2'))
  evidence=[{'reference':'attributable regression fixture'}]
  for g in data['site_conditions']:
   if g['id'] in candidate['study']['site_composition']['common_site_ids']:g.update(status='confirmed',evidence=evidence)
  for g in candidate['study']['site_gates']:g.update(status='confirmed',evidence=evidence)
  for fuel in data['fuel_variants'].values():
   for g in fuel['site_gates']:g.update(status='confirmed',evidence=evidence)
  return candidate,data

 def test_shared_local_and_single_fuel_blockers_have_the_right_scope(self):
  for scope in ('common','candidate-local','gas'):
   with self.subTest(scope=scope):
    candidate,data=self.fixture()
    gate=next(g for g in data['site_conditions'] if g['id']=='01') if scope=='common' else candidate['study']['site_gates'][0] if scope=='candidate-local' else data['fuel_variants']['gas']['site_gates'][0]
    gate['status']='blocked'
    gas=candidate_site_summary(candidate,data,fuel='gas');electric=candidate_site_summary(candidate,data,fuel='electric')
    self.assertEqual(gas['status'],'受阻');self.assertIn(gate['id'],gas['blocked_by'])
    self.assertEqual(electric['status'],'已确认' if scope=='gas' else '受阻')
    if scope!='gas':self.assertEqual(gas['scope_summaries'][scope]['status'],'受阻')

 def test_confirmed_local_does_not_hide_pending_common(self):
  candidate,data=self.fixture();next(g for g in data['site_conditions'] if g['id']=='01')['status']='pending'
  summary=candidate_site_summary(candidate,data,fuel='electric')
  self.assertFalse(summary['passed']);self.assertEqual(summary['status'],'待核');self.assertIn('01',summary['pending'])
  self.assertEqual(summary['scope_summaries']['candidate-local']['status'],'已确认')

if __name__=='__main__':unittest.main()
