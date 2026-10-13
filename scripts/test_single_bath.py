"""Single-bathroom workflow regressions with small in-memory fixtures."""
import copy
import unittest
from unittest import mock

from common import D, candidate_data, openings


def base_fixture():
    """A minimal room, occupant, and inward door independent of the project layout."""
    candidate = next(v for v in D["candidates"] if v["id"] == "single_bath_utility")
    data = candidate_data(candidate, validate=False)
    door = copy.deepcopy(openings(data)["wet_entry"])
    obstacles = {
        "wc": [8200, 1000, 400, 700],
        "closed_safety_partition": [6200, 1650, 200, 500],
    }
    return {
        "candidate": candidate,
        "data": data,
        "footprint": [[6200, 700, 2800, 2000]],
        "obstacles": obstacles,
        "door": door,
    }


class SingleBathWorkflowTests(unittest.TestCase):
    def test_check_step_accepts_free_position_and_rejects_obstacle(self):
        from single_bath_workflow import check_step

        fixture = base_fixture()
        free_position = [6900, 1100]
        blocked_position = [8400, 1350]
        self.assertTrue(
            check_step(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                free_position,
                fixture["door"],
                90,
            )
            ["passed"]
        )
        self.assertFalse(
            check_step(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                blocked_position,
                fixture["door"],
                90,
            )
            ["passed"]
        )

    def test_sweep_box_moves_between_adjacent_door_angles(self):
        from single_bath_workflow import sweep_box

        fixture = base_fixture()
        first = sweep_box(fixture["door"], 30, 31)
        second = sweep_box(fixture["door"], 31, 32)
        self.assertNotEqual(first, second)
        self.assertTrue(all(value >= 0 for value in first))

    def test_door_transition_detects_person_swept_by_leaf(self):
        from single_bath_workflow import door_transition

        fixture = base_fixture()
        # This point is clear when the wet door is open, but the leaf reaches it
        # while moving to closed.
        position = [7410, 1900]
        self.assertFalse(
            door_transition(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                position,
                fixture["door"],
                90,
                0,
            )
            ["passed"]
        )

    def test_door_transition_detects_exit_failure(self):
        from single_bath_workflow import door_transition

        fixture = base_fixture()
        fixture["obstacles"]["exit_barrier"] = [6800, 1800, 1000, 500]
        self.assertFalse(
            door_transition(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                [7300, 1400],
                fixture["door"],
                0,
                90,
            )
            ["passed"]
        )

    def test_device_open_envelope_blocks_operation_workflow(self):
        from single_bath_workflow import check_step

        fixture = base_fixture()
        fixture["obstacles"]["laundry_moving"] = [6900, 1300, 720, 600]
        self.assertFalse(
            check_step(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                [7200, 1500],
                fixture["door"],
                0,
            )
            ["passed"]
        )

    def test_workflow_review_reports_each_failed_case(self):
        from single_bath_workflow import workflow_review
        import single_bath_workflow as workflow

        fixture = base_fixture()
        failed_flow = {
            "label": "wet entry / close / use / open / exit",
            "door": "wet_entry",
            "room": "wet",
            "width_mm": 500,
            "role": "occupant",
            "passed": False,
            "status": "route blocked",
            "steps": [{"step": "close", "passed": False, "reason": "route blocked"}],
            "time_shared": [],
            "hold_positions_considered": 1,
            "method": "mocked mandatory workflow",
        }
        passing_flow = {**failed_flow, "width_mm": 900, "passed": True, "status": "pass", "steps": [{"step": "close", "passed": True}]}

        # Per width the review asks for WC and shower workflows, then utility.
        with mock.patch.object(workflow, "door_workflow", side_effect=[failed_flow, passing_flow, failed_flow, passing_flow]):
            with mock.patch.object(workflow, "utility_workflow", return_value=passing_flow):
                result = workflow_review(fixture["candidate"], fixture["data"], widths=(500, 900))

        self.assertIn("passed", result)
        self.assertIn("workflows", result)
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["workflows"]), 6)
        self.assertTrue(any(not item["passed"] for item in result["workflows"]))
        self.assertTrue(any(item["passed"] for item in result["workflows"]))

    def test_mandatory_500_failures_are_retained_when_larger_widths_pass(self):
        from single_bath_workflow import workflow_review
        import single_bath_workflow as workflow

        fixture = base_fixture()
        failed = {
            "width_mm": 500,
            "passed": False,
            "status": "failed",
            "steps": [{"step": "close", "passed": False}],
        }
        passed = {
            "width_mm": 900,
            "passed": True,
            "status": "passed",
            "steps": [{"step": "close", "passed": True}],
        }
        with mock.patch.object(workflow, "door_workflow", side_effect=[failed, failed, passed, passed]):
            with mock.patch.object(workflow, "utility_workflow", return_value=passed):
                result = workflow_review(fixture["candidate"], fixture["data"], widths=(500, 900))

        self.assertFalse(result["passed"])
        self.assertEqual([flow["width_mm"] for flow in result["workflows"]], [500, 500, 900, 900, 900, 900])
        self.assertTrue(any(flow["passed"] for flow in result["workflows"]))

    def test_time_sharing_is_required_when_steps_share_space(self):
        from single_bath_workflow import check_step

        fixture = base_fixture()
        same_position = [7200, 1400]
        fixture["obstacles"]["temporary_person"] = [
            same_position[0] - 250,
            same_position[1] - 250,
            500,
            500,
        ]
        self.assertFalse(
            check_step(
                fixture["footprint"],
                fixture["obstacles"],
                500,
                same_position,
                fixture["door"],
                90,
            )
            ["passed"]
        )

    def test_open_exit_failure_is_retained_with_proved_closed_alternative(self):
        import single_bath_workflow as wf
        fixture=base_fixture();data=fixture['data']
        start=[4730,2575];hold=[5500,2600]
        base={'passed':True,'steps':[{'person_position':hold},{'passed':True},{'person_position':start},{'passed':True}], 'time_shared':[]}
        # Isolate branching: geometric route/cabinet checks are covered separately.
        data['furniture']={n:f for n,f in data['furniture'].items() if f['kind']!='cabinet'}
        success={'reachable':True,'path':[start,hold],'status':'clear','margins':{}}
        blocked={'reachable':False,'path':[],'status':'equipment open blocks exit','margins':{}}
        with mock.patch.object(wf,'door_workflow',return_value=copy.deepcopy(base)),mock.patch.object(wf,'_route',side_effect=[blocked,success,success]):
            result=wf.utility_workflow(data,500)
        self.assertTrue(result['passed'])
        failed=[s for s in result['steps'] if not s.get('passed',True)]
        self.assertEqual(len(failed),1);self.assertFalse(failed[0]['required'])
        with mock.patch.object(wf,'door_workflow',return_value=copy.deepcopy(base)),mock.patch.object(wf,'_route',side_effect=[blocked,success,blocked]):
            result=wf.utility_workflow(data,500)
        self.assertFalse(result['passed'])


if __name__ == "__main__":
    unittest.main()
