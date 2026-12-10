import unittest,copy,math
from cabinet_geometry import cabinet_leaves,leaf_polygon,leaf_sweeps,motion_hits,module_access
from single_bath_workflow import cabinet_module_workflow

class CabinetGeometryTests(unittest.TestCase):
 def cabinet(self,mode='hinged_left'):
  return dict(box=[0,0,900,400],front='north',z=0,height=900,kind='cabinet',room='utility',modules=[450,450],door_motion={'mode':mode},source='test concept',status='unmeasured')
 def test_shared_closed_intermediate_open_and_thickness(self):
  leaf=cabinet_leaves(self.cabinet(),0)[0]
  self.assertEqual(leaf['origin'],[11,391]);self.assertEqual(leaf['length'],428)
  for f in (0,.5,1):
   p=leaf_polygon(leaf,f);self.assertAlmostEqual(math.dist(p[0],p[3]),18)
  self.assertEqual(len(leaf_sweeps(leaf)),90)
 def test_sweeps_fixed_obstacles_and_height(self):
  v=self.cabinet();obs={'low':{'box':[100,500,100,100],'z':0,'height':400},'high':{'box':[100,500,100,100],'z':1000,'height':400}}
  self.assertEqual(motion_hits(v,obs,0),['low'])
 def test_narrow_module_has_full_body_target_and_distinct_centres(self):
  v=self.cabinet();a=module_access(v,0,500,[[0,0,1800,2000]]);b=module_access(v,1,500,[[0,0,1800,2000]])
  self.assertGreater(a['target_box'][2],500);self.assertNotEqual(a['aperture_interval_mm'],b['aperture_interval_mm'])
  data={'furniture':{'cab':v},'rooms':{'utility':{'boxes':[[-500,0,2500,2200]]}}}
  step=cabinet_module_workflow(data,'cab',0,500,[1200,1000],{'cab':v['box']})
  self.assertTrue(step['passed'],step)
 def test_sliding_does_not_replace_full_hinge_access(self):
  v=self.cabinet('sliding');a=module_access(v,0,500,[[0,0,1800,2000]])
  self.assertFalse(a['access_preserved']);self.assertLess(a['effective_opening_mm'],a['required_opening_mm'])
 def test_right_hinge_opens_outward(self):
  leaf=cabinet_leaves(self.cabinet('hinged_right'),0)[0]
  self.assertGreater(max(p[1] for p in leaf_polygon(leaf,1)),800)
 def test_placed_basket_blocks_opening_but_upper_leaf_clears_it(self):
  from single_bath_basket import basket_motion_hits
  v=self.cabinet();data={'furniture':{'cab':v}}
  self.assertTrue(basket_motion_hits(data,[100,500,100,100],400))
  data['furniture']['cab']={**v,'z':1400}
  self.assertFalse(basket_motion_hits(data,[100,500,100,100],400))
 def test_module_fixed_sweep_failure_retained(self):
  v=self.cabinet();data={'furniture':{'cab':v,'basket':dict(box=[100,500,100,100],z=0,height=400)},'rooms':{'utility':{'boxes':[[-500,0,2500,2200]]}}}
  step=cabinet_module_workflow(data,'cab',0,500,[1200,1000],{'cab':v['box'],'basket':[100,500,100,100]})
  self.assertFalse(step['passed']);self.assertEqual(step['fixed_motion_hits'],['basket'])

if __name__=='__main__':unittest.main()
