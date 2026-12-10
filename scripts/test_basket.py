"""Physical basket, lowering envelope and retrieval regressions."""
import unittest
from single_bath_basket import action_clear
from path_geometry import solve


class BasketTests(unittest.TestCase):
    def test_lowering_requires_entire_union_not_just_person_and_basket_endpoints(self):
        data={'rooms':{'utility':{'boxes':[[0,0,2000,1500]]}}}
        # Both final boxes are individually free; an obstacle between the
        # carried body and final basket is hit by the translation envelope.
        result=action_clear(data,{'low_stool':[805,550,20,100]},600,[500,800],[850,600,600,400])
        self.assertFalse(result['passed'])
        self.assertIn('low_stool',result['hits'])
        self.assertTrue(action_clear(data,{},600,[500,800],[850,600,600,400])['passed'])

    def test_put_basket_stays_an_obstacle_for_return_and_retrieval(self):
        floor=[[0,0,1500,600]]
        self.assertTrue(solve(floor,{},500,[250,300],[1250,300])['reachable'])
        basket={'placed_basket':[600,100,400,400]}
        self.assertFalse(solve(floor,basket,500,[250,300],[1250,300])['reachable'])
        self.assertFalse(solve(floor,basket,500,[1250,300],[250,300])['reachable'])

    def test_lifting_requires_current_obstacles_and_full_room(self):
        data={'rooms':{'utility':{'boxes':[[0,0,2000,1500]]}}}
        body=[500,800];basket=[850,600,600,400]
        self.assertTrue(action_clear(data,{},620,body,basket)['passed'])
        self.assertFalse(action_clear(data,{'closed_door':[1000,500,40,600]},620,body,basket)['passed'])
        self.assertFalse(action_clear(data,{},620,[100,800],basket)['passed'])


if __name__=='__main__':unittest.main()
