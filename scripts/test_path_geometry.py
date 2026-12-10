"""Continuous body and segment geometry regressions, independent of house layout."""
import unittest
from unittest.mock import patch
from path_geometry import RouteContext,solve

class GeometryRoutes(unittest.TestCase):
 def test_registered_target_partly_outside_floor_reuses_context(self):
  fp=[[0,0,2000,1200]];start=[400,600];target=[1400,200,1000,800];end=[1900,600]
  context=RouteContext(fp,{},500,points=[start],targets=[(end,target)])
  with patch('path_geometry.RouteContext',side_effect=AssertionError('registered target rebuilt')):
   result=solve(fp,{},500,start,end,target,context=context)
  self.assertTrue(result['reachable']);self.assertLessEqual(result['path'][-1][0],1750)

 def test_target_connectivity_respects_continuous_barriers(self):
  fp=[[0,0,2000,1200]];obs={'thin':[995,0,10,1200]};start=[400,600];end=[1600,600]
  context=RouteContext(fp,obs,400,points=[start,end])
  self.assertFalse(context.target_reachable(start,end))
  self.assertTrue(context.target_reachable(end,end))
  self.assertEqual(context.target_reachable(start,end),solve(fp,obs,400,start,end,context=context)['reachable'])

 def test_equal_and_narrow_target_center_domains(self):
  for target in ([1733,911,600,600],[1733,911,605,613]):
   result=solve([[0,0,3000,3000]],{},600,[700,700],[0,0],target)
   self.assertTrue(result['reachable'])
   x,y=result['path'][-1]
   self.assertGreaterEqual(x,target[0]+300);self.assertLessEqual(x,target[0]+target[2]-300)
   self.assertGreaterEqual(y,target[1]+300);self.assertLessEqual(y,target[1]+target[3]-300)

 def test_translation_preserves_result_and_margin(self):
  fp=[[0,0,3000,2200]];obs={'partial':[1300,0,150,1300]};start=[500,600];end=[2500,600];target=[2200,300,600,600]
  original=solve(fp,obs,500,start,end,target)
  dx,dy=13,27
  translate=lambda b:[b[0]+dx,b[1]+dy,*b[2:]]
  moved=solve([translate(b) for b in fp],{n:translate(b) for n,b in obs.items()},500,translate(start),translate(end),translate(target))
  self.assertTrue(original['reachable']);self.assertEqual(original['reachable'],moved['reachable'])
  self.assertEqual(original['margins'],moved['margins'])

 def test_full_barrier_keeps_feasible_target_but_blocks_route(self):
  result=solve([[0,0,3000,1800]],{'barrier':[1400,0,20,1800]},500,[700,700],[2400,700],[2100,400,600,600])
  self.assertTrue(result['standing_feasible']);self.assertEqual(result['failure_kind'],'route_blocked')

 def test_segment_middle_collision_is_not_endpoint_clearance(self):
  fp=[[0,0,2000,1000]];obs={'thin':[995,0,10,1000]}
  context=RouteContext(fp,obs,400,points=[[400,500],[1600,500]])
  result=solve(fp,obs,400,[400,500],[1600,500],context=context)
  self.assertEqual(result['failure_kind'],'route_blocked')

 def test_full_body_interior_void_and_boundary(self):
  # All four corners of this body lie in the union, its middle intersects a void.
  fp=[[0,0,600,300],[0,300,200,300],[400,300,200,300],[0,600,600,300]]
  result=solve(fp,{},600,[300,450],[300,450])
  self.assertFalse(result['reachable']);self.assertEqual(result['failure_kind'],'standing_insufficient')
  result=solve([[0,0,2000,1000]],{},500,[100,500],[1400,500],[1100,200,600,600])
  self.assertEqual(result['failure_kind'],'start_blocked')

 def test_context_reuse_cannot_hide_geometry_mutation(self):
  fp=[[0,0,2000,1000]];obs={};start=[400,500];end=[1600,500]
  context=RouteContext(fp,obs,400,points=[start,end])
  self.assertTrue(solve(fp,obs,400,start,end,context=context)['reachable'])
  obs['barrier']=[995,0,10,1000]
  self.assertFalse(solve(fp,obs,400,start,end,context=context)['reachable'])

if __name__=='__main__':unittest.main()
