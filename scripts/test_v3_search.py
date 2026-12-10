"""Admission, continued search, and derived-floor regressions."""
import copy
import unittest
from unittest.mock import patch

from common import D, candidate_data
from single_bath_search import project, SEARCH_LIMITS
from single_bath_v3_search import search_v3, improvement, utility_isolation


class V3SearchTests(unittest.TestCase):
    def test_wash_floor_gains_wall_movement_without_moving_equipment(self):
        base = next(c for c in D['candidates'] if c['id']=='single_bath_utility_v2')
        before = copy.deepcopy(base)
        source = candidate_data(base)
        offsets = {key:0 for key in SEARCH_LIMITS}
        for south, depth in ((-20,620),(-30,630)):
            patched, data, errors = project(base,{**offsets,'wet_partition_y':south},derive_wash=True)
            self.assertFalse(errors)
            self.assertEqual(data['operations']['wash_use']['box'][3],depth)
            self.assertEqual(data['routes']['外置洗漱']['target_box'],data['operations']['wash_use']['box'])
            self.assertEqual(data['furniture'],source['furniture'])
        self.assertEqual(base,before)

    def test_static_champion_failure_does_not_stop_other_trials(self):
        base = next(c for c in D['candidates'] if c['id']=='single_bath_utility_v2')
        zero={key:0 for key in SEARCH_LIMITS}
        champion=project(base,{**zero,'wet_partition_y':-20},True)[0]
        runner=project(base,{**zero,'wet_partition_y':-30},True)[0]
        static={'mandatory_500_static_passed':True,'passed_620_count':5,'min_margin_620_mm':0,'move_abs_mm':20}
        trials=[{'candidate':champion,'offsets':{**zero,'wet_partition_y':-20},'score':static},
                {'candidate':runner,'offsets':{**zero,'wet_partition_y':-30},'score':{**static,'move_abs_mm':30}}]
        def evaluator(c,data):
            y=next(e['a'][1] for e in data['edges'] if e['id']=='wet_partition')
            ok=y==2170
            return {'passed':ok,'workflows':[{'passed':ok,'width_mm':500,'steps':[{'step':'close','passed':ok}]}]}, []
        with patch('single_bath_v3_search.geometry_trials',return_value=(trials,[],0)):
            report,winner=search_v3(base,evaluator)
        self.assertTrue(report['improved'])
        self.assertIsNotNone(winner)
        self.assertEqual(report['best']['offsets']['wet_partition_y'],-30)
        self.assertEqual(report['evaluated'],8)
        self.assertTrue(report['trials'][0]['failed_steps'])

    def test_movement_tie_alone_cannot_save_candidate(self):
        score={'mandatory_500_passed':True,'basket_passed_count':0,'basket_620_passed':False,
               'passed_620_count':4,'conservative_margin_mm':0,'move_abs_mm':10,'door_complexity':1}
        self.assertFalse(improvement(score,{**score,'move_abs_mm':20}))
        self.assertTrue(improvement({**score,'passed_620_count':5},score))

    def test_utility_cache_excludes_only_enclosure_covered_by_added_solid(self):
        from verify_usage import state_obstacles
        from common import rectangle_in_union
        base=next(c for c in D['candidates'] if c['id']=='single_bath_utility_v2')
        zero={key:0 for key in SEARCH_LIMITS}
        a=project(base,zero,True)[1]
        b=project(base,{**zero,'wet_partition_y':-30,'wet_entry_x':10},True)[1]
        isolated,ka=utility_isolation(base,a)
        _,kb=utility_isolation(base,b)
        self.assertEqual(ka,kb)
        block=isolated['furniture']['research_closed_wet_wash']['box']
        original=state_obstacles(a)
        new=state_obstacles(isolated)
        for name,box in original.items():
            if name not in new:self.assertTrue(rectangle_in_union(box,[block]),name)
        c=project(base,{**zero,'utility_entry_x':10},True)[1]
        self.assertNotEqual(ka,utility_isolation(base,c)[1])


if __name__=='__main__':unittest.main()
