"""Coordinate-descent search for the single-bath candidate.

This module only projects and scores in-memory candidates.  It never writes
layout.json or report files.
"""
import copy
import math

from common import D, candidate_data, openings, overlap, rectangle_in_union, validate_data
from path_geometry import RouteContext, solve


ROUTE_NAMES = ["洗烘", "单卫坐便", "外置洗漱", "淋浴入口", "家政取物"]
WIDTHS = (500, 620)
SEARCH_LIMITS = {"utility_partition_x": 150, "wet_partition_y": 150,
                 "utility_entry_x": 150, "wet_entry_x": 150}


def _edge(changes, edge_id):
    return next(e for e in changes["edges"] if e["id"] == edge_id)


def _opening(changes, opening_id):
    for edge in changes["edges"]:
        for opening in edge["openings"]:
            if opening["id"] == opening_id:
                return edge, opening
    raise KeyError(opening_id)


def _opening_absolute_x(changes, opening_id):
    edge, opening = _opening(changes, opening_id)
    return edge["a"][0] + opening["start"]


def _set_opening_absolute_x(changes, opening_id, absolute_x):
    edge, opening = _opening(changes, opening_id)
    opening["start"] = absolute_x - edge["a"][0]


def _base_geometry(c):
    changes = c["changes"]
    utility_partition = _edge(changes, "utility_partition")
    wet_partition = _edge(changes, "wet_partition")
    utility_room = changes["rooms"]["utility"]["boxes"][0]
    wet_room = changes["rooms"]["wet"]["boxes"][0]
    wash_room = changes["rooms"]["wash"]["boxes"][0]
    return {
        "utility_partition_x": utility_partition["a"][0],
        "wet_partition_y": wet_partition["a"][1],
        "utility_entry_x": _opening_absolute_x(changes, "utility_entry"),
        "wet_entry_x": _opening_absolute_x(changes, "wet_entry"),
        "utility_left": utility_room[0],
        "utility_top": utility_room[1] + utility_room[3],
        "wet_bottom": wet_room[1],
        "wash_top": wash_room[1] + wash_room[3],
        "wet_right": wet_room[0] + wet_room[2],
        "half_wall": utility_partition["thickness"] / 2,
    }


def project(c, offsets, derive_wash=False):
    """Return (patched candidate, resolved data) for one offset set."""
    base = _base_geometry(c)
    patched = copy.deepcopy(c)
    changes = patched["changes"]

    utility_x = base["utility_partition_x"] + offsets["utility_partition_x"]
    wet_y = base["wet_partition_y"] + offsets["wet_partition_y"]
    utility_entry_x = base["utility_entry_x"] + offsets["utility_entry_x"]
    wet_entry_x = base["wet_entry_x"] + offsets["wet_entry_x"]

    utility_partition = _edge(changes, "utility_partition")
    utility_partition["a"][0] = utility_x
    utility_partition["b"][0] = utility_x

    wet_partition = _edge(changes, "wet_partition")
    wet_partition["a"][0] = utility_x + base["half_wall"]
    wet_partition["b"][0] = base["wet_right"]
    wet_partition["a"][1] = wet_y
    wet_partition["b"][1] = wet_y

    _set_opening_absolute_x(changes, "utility_entry", utility_entry_x)
    _set_opening_absolute_x(changes, "wet_entry", wet_entry_x)

    utility_room = changes["rooms"]["utility"]["boxes"][0]
    utility_room[2] = utility_x - base["half_wall"] - base["utility_left"]

    wet_room = changes["rooms"]["wet"]["boxes"][0]
    wet_room[0] = utility_x + base["half_wall"]
    wet_room[2] = base["wet_right"] - wet_room[0]
    wet_room[3] = wet_y - base["half_wall"] - base["wet_bottom"]

    wash_room = changes["rooms"]["wash"]["boxes"][0]
    wash_room[0] = utility_x + base["half_wall"]
    wash_room[2] = base["wet_right"] - wash_room[0]
    wash_room[1] = wet_y + base["half_wall"]
    wash_room[3] = base["wash_top"] - wash_room[1]

    if derive_wash:
        # The target is the real floor between the wall face and basin, rather
        # than a fixed depth that would discard a gain from moving the wall.
        basin = changes['furniture']['wash_basin']['box']
        left = max(wash_room[0], basin[0])
        right = min(wash_room[0]+wash_room[2], basin[0]+basin[2])
        stand = [left, wash_room[1], right-left, basin[1]-wash_room[1]]
        source = '由候选新墙内侧、洗漱台实体及房间交集推导；非实测'
        status = '概念派生可用地面，墙厚与设备尺寸待现场复核'
        changes['operations']['wash_use'].update(box=stand, source=source, status=status)
        changes['routes']['外置洗漱'].update(target_box=list(stand),
            end=[left+(right-left)/2, stand[1]+stand[3]/2], source=source, status=status)
    resolved = candidate_data(patched, validate=False)
    errors = validate_data(resolved, base=D, candidate=patched)
    new_rooms = {"utility", "wash", "wet"}
    for name, item in resolved["furniture"].items():
        if name not in c["changes"].get("furniture", {}):
            continue
        if item.get("room") in new_rooms:
            room_boxes = resolved["rooms"][item["room"]]["boxes"]
            if not rectangle_in_union(item["box"], room_boxes):
                errors.append("家具越出房间 " + name)
    for name, item in resolved["operations"].items():
        if name not in c["changes"].get("operations", {}):
            continue
        if item.get("owner") in resolved["furniture"] and resolved["furniture"][item["owner"]].get("room") in new_rooms:
            room_boxes = resolved["rooms"][resolved["furniture"][item["owner"]]["room"]]["boxes"]
            if not rectangle_in_union(item["box"], room_boxes):
                errors.append("操作区越出房间 " + name)
    return patched, resolved, errors


def _local_obstacles(data, envelope):
    from verify_usage import state_obstacles

    obstacles = state_obstacles(data, "normal4")
    expanded = [envelope[0]-1, envelope[1]-1, envelope[2]+2, envelope[3]+2]
    return {name: box for name, box in obstacles.items() if overlap(expanded, box)}


def _route_starts(projected, width):
    utility_entry = openings(projected)["utility_entry"]
    wet_entry = openings(projected)["wet_entry"]
    utility_y = utility_entry["origin"][1] - 60 - width / 2 - 1
    wash_room = projected["rooms"]["wash"]["boxes"][0]
    wet_y = wet_entry["origin"][1] + 60 + width / 2 + 1

    utility_start = [
        utility_entry["box"][0] + utility_entry["box"][2] / 2,
        utility_y,
    ]
    wet_start = [
        wet_entry["box"][0] + wet_entry["box"][2] / 2,
        wet_y,
    ]
    return {"utility": utility_start, "wet": wet_start}


def _route_records(projected, width):
    starts = _route_starts(projected, width)
    records = []
    for name in ROUTE_NAMES:
        route = projected["routes"][name]
        target = route["target_box"]
        center = [target[0] + target[2] / 2, target[1] + target[3] / 2]
        if name in ("洗烘", "家政取物"):
            start = starts["utility"]
        else:
            start = starts["wet"]
        records.append({
            "name": name,
            "start": start,
            "end": center,
            "target_box": target,
            "role": route.get("role", "occupant"),
            "source": route.get("source"),
            "status": route.get("status"),
        })
    return records


def _evaluate_local(projected, envelope):
    footprint = [envelope]
    obstacles = _local_obstacles(projected, envelope)

    results = {}
    contexts = {}
    for width in WIDTHS:
        records = _route_records(projected, width)
        points = []
        targets = []
        for record in records:
            points.extend([record["start"], record["end"]])
            targets.append((record["end"], record["target_box"]))
        context = RouteContext(footprint, obstacles, width, points=points, targets=targets)
        contexts[width] = context

        width_results = []
        for record in records:
            solved = solve(footprint, obstacles, width, record["start"], record["end"],
                           target_box=record["target_box"], context=context)
            width_results.append({
                "name": record["name"],
                "role": record["role"],
                "reachable": solved["reachable"],
                "failure_kind": solved.get("failure_kind"),
                "standing_feasible": solved.get("standing_feasible"),
                "margins": solved.get("margins"),
                "status": solved["status"],
                "source": record["source"],
                "source_status": record["status"],
            })
        results[str(width)] = width_results
    return results


def _score(results, offsets):
    routes_500 = results["500"]
    routes_620 = results["620"]
    passed_500 = all(route["reachable"] for route in routes_500)
    passed_620 = sum(1 for route in routes_620 if route["reachable"])
    margins_620 = [
        route["margins"]["path_clearance_mm"]
        for route in routes_620
        if route["reachable"] and route.get("margins") and route["margins"].get("path_clearance_mm") is not None
    ]
    min_margin = min(margins_620) if margins_620 else -1.0
    move_abs = sum(abs(value) for value in offsets.values())
    return {
        "mandatory_500_static_passed": passed_500,
        "passed_620_count": passed_620,
        "min_margin_620_mm": min_margin,
        "move_abs_mm": move_abs,
    }


def _score_tuple(score):
    return (
        1 if score["mandatory_500_static_passed"] else 0,
        score["passed_620_count"],
        score["min_margin_620_mm"],
        -score["move_abs_mm"],
    )


def _offsets_from_score(score):
    return score


def search(c, data, static_result=None):
    """Two-round coordinate descent over four wall/entry offsets."""
    baseline_offsets = {key: 0 for key in SEARCH_LIMITS}
    baseline_projection = project(c, baseline_offsets)
    if baseline_projection[2]:
        raise ValueError("Baseline candidate invalid: " + "; ".join(baseline_projection[2]))

    envelope = c["study"]["envelope"]
    baseline_results = _evaluate_local(baseline_projection[1], envelope)
    baseline_score = _score(baseline_results, baseline_offsets)

    best_offsets = dict(baseline_offsets)
    best_score = dict(baseline_score)
    best_results = baseline_results
    best_projection = baseline_projection

    evaluated = 1
    pruned = 0
    pruned_reasons = {}
    keys = list(SEARCH_LIMITS)

    for _round in range(2):
        for key in keys:
            current_best_score = best_score
            current_best_offsets = dict(best_offsets)
            for offset in range(-SEARCH_LIMITS[key], SEARCH_LIMITS[key] + 1, 10):
                trial_offsets = dict(best_offsets)
                trial_offsets[key] = offset
                patched, resolved, errors = project(c, trial_offsets)
                if errors:
                    pruned += 1
                    pruned_reasons["; ".join(errors)] = pruned_reasons.get("; ".join(errors), 0) + 1
                    continue
                results = _evaluate_local(resolved, envelope)
                score = _score(results, trial_offsets)
                evaluated += 1
                if _score_tuple(score) > _score_tuple(current_best_score):
                    current_best_score = score
                    current_best_offsets = trial_offsets
                    best_projection = (patched, resolved, errors)
                    best_results = results
            best_score = current_best_score
            best_offsets = current_best_offsets

    return {
        "baseline": {
            "offsets": baseline_offsets,
            "score": baseline_score,
            "results": baseline_results,
        },
        "best": {
            "offsets": best_offsets,
            "score": best_score,
            "results": best_results,
        },
        "offsets": best_offsets,
        "evaluated": evaluated,
        "pruned": pruned,
        "pruned_reasons": pruned_reasons,
        "improved": _score_tuple(best_score)[:3] > _score_tuple(baseline_score)[:3],
        "search_limitations": [
            "两轮坐标下降，非4维全笛卡尔穷举；每轮每维31个10mm偏移，共248次投影评估。",
            "局部exact_route纯solve，未运行动态workflow_review；胜出几何仍需root全量verify，动态mandatory=False不得晋升候选。",
            "±150mm固定搜索界；未搜索墙厚、门宽、设备位置。",
            "局部footprint为study envelope；路线起点为门口概念站位，非全屋入口。",
        ],
        "scoring": {
            "priority": [
                "mandatory_500_static_passed",
                "passed_620_count",
                "min_margin_620_mm",
                "move_abs_mm",
            ],
            "note": "前3项提升才接受新best；move_abs仅作并列时的偏好项。",
        },
    }
