"""Route adapter, orientation, and mandatory-summary regressions."""
import unittest
from unittest import mock
from common import D
import verify_usage as usage


def wc_data(front, south_gap=300, north_gap=300):
    return {'furniture':{
        'wc':{'kind':'wc','box':[1000,1000,400,700],'front':front},
        'west_block':{'kind':'partition','box':[0,1000,300,700]},
        'south_block':{'kind':'partition','box':[1000,1000-south_gap-100,400,100]},
        'north_block':{'kind':'partition','box':[1000,1700+north_gap,400,100]},
    }}


class RouteReports(unittest.TestCase):
    def test_exact_route_returns_core_semantics(self):
        result=usage.exact_route(None,500,[13900,1850],[11350,7500],[11000,7100,700,800])
        self.assertTrue(result['reachable'])
        self.assertEqual(result['result_class'],'standing')
        self.assertGreaterEqual(result['margins']['target_reserve_mm'],0)
        self.assertGreaterEqual(result['margins']['path_clearance_mm'],0)

    def test_state_obstacles_include_current_state(self):
        self.assertEqual(
            usage.state_obstacles(D,'normal6')['six_e'],
            D['states']['six_extra']['six_e'],
        )

    def test_west_front_uses_west_front_and_north_south_sides(self):
        data=wc_data('west')
        with unittest.mock.patch.object(usage,'fixed',return_value=data['furniture']):
            result=usage.wc_clearances(data)['wc']
        self.assertEqual(result['front_mm'],700)
        self.assertEqual(set(result['side_clearances_mm']),{'south','north'})
        self.assertEqual(result['side_clearances_mm']['south'][0],300)
        self.assertEqual(result['side_clearances_mm']['north'][0],300)

    def test_south_front_uses_south_front_and_west_east_sides(self):
        data=wc_data('south')
        with unittest.mock.patch.object(usage,'fixed',return_value=data['furniture']):
            result=usage.wc_clearances(data)['wc']
        self.assertEqual(result['front_mm'],300)
        self.assertEqual(set(result['side_clearances_mm']),{'west','east'})
        self.assertEqual(result['side_clearances_mm']['west'][0],700)

    def test_failed_side_is_mandatory_in_routine_summary(self):
        data=wc_data('west',south_gap=100)
        with unittest.mock.patch.object(usage,'fixed',return_value=data['furniture']):
            result=usage.wc_clearances(data)['wc']
        self.assertTrue(result['front_required'])
        self.assertTrue(result['side_required'])
        self.assertFalse(result['side_passed'])

        # Prove the required summary cannot turn a false lateral result into pass.
        with mock.patch.object(
            usage,
            'wc_clearances',
            return_value={'synthetic':result},
        ):
            report=usage.verify(D,full=False)
        self.assertFalse(report['required_summary']['mandatory_wc_front_and_side'])
        self.assertFalse(report['routine_baseline_passed'])

if __name__=='__main__':
    unittest.main()
