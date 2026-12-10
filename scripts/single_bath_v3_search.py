"""Bounded, auditable v3 research. No layout or generated artifact writes here."""
import copy
import json

from common import candidate_data
from cabinet_geometry import module_access
from single_bath_search import SEARCH_LIMITS, _evaluate_local, _score, _score_tuple, project


MODES = ('hinged_left', 'hinged_right', 'paired', 'sliding')
_WET_CACHE = {}
_UTILITY_CACHE = {}
_BASKET_CACHE = {}


def _key(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def geometry_trials(base):
    """Keep every unique legal coordinate trial, including south 20/30 seeds."""
    zero = {key: 0 for key in SEARCH_LIMITS}
    trials = {}
    pruned = {}
    hits = 0

    def evaluate(offsets):
        nonlocal hits
        key = _key(offsets)
        if key in trials:
            hits += 1
            return trials[key]
        patched, resolved, errors = project(base, offsets, derive_wash=True)
        if errors:
            pruned[key] = errors
            return None
        results = _evaluate_local(resolved, base['study']['envelope'])
        record = {'offsets':dict(offsets), 'score':_score(results, offsets),
                  'results':results, 'candidate':patched}
        trials[key] = record
        return record

    initial = evaluate(zero)
    if initial is None:
        raise ValueError('v2 baseline cannot be projected')
    best = initial
    for south in (-20, -30):
        seed = evaluate({**zero, 'wet_partition_y':south})
        if seed and _score_tuple(seed['score']) > _score_tuple(best['score']):
            best = seed
    for _ in range(2):
        for axis, limit in SEARCH_LIMITS.items():
            anchor = dict(best['offsets'])
            choices = [best]
            for offset in range(-limit, limit+1, 10):
                trial = evaluate({**anchor, axis:offset})
                if trial:
                    choices.append(trial)
            best = max(choices, key=lambda trial:_score_tuple(trial['score']))
    return list(trials.values()), [{'offsets':json.loads(key),'errors':errors} for key,errors in pruned.items()], hits


def with_doors(candidate, mode):
    patched = copy.deepcopy(candidate)
    for item in patched['changes']['furniture'].values():
        if item.get('room') == 'utility' and item.get('kind') == 'cabinet':
            item.setdefault('door_motion', {})['mode'] = mode
    return patched


def admitted_score(static, workflow, baskets, complexity):
    mandatory = static['mandatory_500_static_passed'] and workflow['passed']
    passes = {str(width): any(flow['passed'] for flow in baskets if flow['width_mm']==width)
              for width in (600,620)}
    margins = [static['min_margin_620_mm']]
    for flow in workflow.get('workflows', []) + baskets:
        if flow['passed']:
            margins.extend(step['margins']['path_clearance_mm'] for step in flow.get('steps', [])
                           if step.get('margins', {}).get('path_clearance_mm') is not None)
    return {'mandatory_500_passed':mandatory,
            'basket_passed_count':sum(passes.values()), 'basket_620_passed':passes['620'],
            'basket_widths':passes, 'passed_620_count':static['passed_620_count'],
            'conservative_margin_mm':min(margins), 'move_abs_mm':static['move_abs_mm'],
            'door_complexity':complexity}


def ranking(score):
    return (score['mandatory_500_passed'], score['basket_passed_count'],
            score['basket_620_passed'], score['passed_620_count'],
            score['conservative_margin_mm'], -score['move_abs_mm'], -score['door_complexity'])


def improvement(score, baseline):
    # Moving less / changing fewer doors alone is insufficient to save a v3.
    return score['mandatory_500_passed'] and ranking(score)[:5] > ranking(baseline)[:5]


def failed_steps(review):
    return [{'flow':flow.get('label'), 'width_mm':flow.get('width_mm'),
             'steps':[step['step'] for step in flow.get('steps', [])
                      if not step.get('passed', False) and step.get('required', True)],
             'details':[step for step in flow.get('steps', [])
                        if not step.get('passed',False) and step.get('required',True)]}
            for flow in review.get('workflows', []) if not flow['passed']]


def utility_isolation(candidate,data):
    """Block the separate wash/wet enclosure for conservative utility proofs.

    Every removed solid lies inside the added solid, so any resulting path is
    also valid in the original layout. This makes the independence of utility
    use explicit and permits exact reuse across irrelevant wet-wall changes.
    """
    from common import rectangle_in_union, walls
    isolated=copy.deepcopy(data)
    wall=next(e for e in data['edges'] if e['id']=='utility_partition')
    envelope=candidate['study']['envelope']
    left=wall['a'][0]+wall['thickness']/2
    block=[left,envelope[1],envelope[0]+envelope[2]-left,envelope[3]]
    removed={n:v for n,v in data['furniture'].items() if v.get('room') in ('wet','wash')}
    removed.update({n:v for n,v in walls(data).items() if n.startswith('wet_partition_')})
    if not all(rectangle_in_union(v['box'],[block]) for v in removed.values()):
        raise ValueError('不能将未完全覆盖的实体用于家政独立缓存')
    isolated['edges']=[e for e in isolated['edges'] if e['id']!='wet_partition']
    isolated['furniture']={n:v for n,v in isolated['furniture'].items() if v.get('room') not in ('wet','wash')}
    isolated['furniture']['research_closed_wet_wash']={'label':'独立家政核验封闭湿区及洗漱，保守排除借道',
        'kind':'partition','room':'wet','box':block,'height':2700,'z':0,'front':'north',
        'source':'由layout候选外围包络与家政隔墙东侧推导；仅核验添加的保守障碍',
        'status':'计算障碍，非新增设计实体'}
    signature=_key({'edges':isolated['edges'],'footprint':isolated['footprint_boxes'],
        'room':isolated['rooms']['utility'],'furniture':isolated['furniture'],
        'states':isolated['states'],'laundry':isolated['operations']['laundry_use'],
        'laundry_route':isolated['routes']['洗烘'],'storage_route':isolated['routes']['家政取物']})
    return isolated,signature


def _default_evaluator(candidate, resolved):
    from single_bath_workflow import door_workflow, utility_workflow
    from single_bath_basket import basket_workflows, seed_utility_witness
    # Architectural-door workflows consume static furniture geometry, not
    # cabinet motion choices. Their exact inputs are equal for the four modes.
    signature=_key({'edges':resolved['edges'],'footprint':resolved['footprint_boxes'],
        'rooms':resolved['rooms'],'furniture':{n:{k:v.get(k) for k in ('box','z','height','kind')}
            for n,v in resolved['furniture'].items()},'states':resolved['states'],
        'laundry':resolved['operations']['laundry_use'], 'start':resolved['routes']['洗烘']['start'],
        'wc_target':resolved['operations']['single_wc_use']['box'],
        'shower_target':resolved['furniture']['single_shower']['box']})
    if signature not in _WET_CACHE:
        _WET_CACHE[signature]=[
            door_workflow(resolved,'wet_entry','wet',resolved['operations']['single_wc_use']['box'],500,'湿区进入、关门、坐便、开门退出'),
            door_workflow(resolved,'wet_entry','wet',resolved['furniture']['single_shower']['box'],500,'湿区进入、关门、淋浴、开门退出')]
    isolated,utility_key=utility_isolation(candidate,resolved)
    if utility_key not in _UTILITY_CACHE:_UTILITY_CACHE[utility_key]=utility_workflow(isolated,500)
    utility=_UTILITY_CACHE[utility_key]
    flows=_WET_CACHE[signature]+[utility]
    review={'passed':all(flow['passed'] for flow in flows),'workflows':flows,
            'method':'same complete 500 mm workflows; utility proofs add a solid over separate wet/wash enclosure to exclude borrowing its floor; exact unchanged inputs cached'}
    seed_utility_witness(isolated,utility)
    if review['passed']:
        basket_key=(utility_key,_key(candidate['study']['basket']))
        if basket_key not in _BASKET_CACHE:_BASKET_CACHE[basket_key]=basket_workflows(candidate,isolated,widths=(600,620))
        baskets=_BASKET_CACHE[basket_key]
    else:
        baskets=[{'label':'放篮后装卸及逐柜取物','width_mm':width,'orientation':orientation,
            'passed':False,'tested':False,'status':'500毫米必要流程未通过，未进入放篮比选',
            'steps':[{'step':'500毫米必要流程准入','passed':False}]} for width in (600,620) for orientation in ('600×400','400×600')]
    return review,baskets


def _evaluate_trial(trial, evaluator=_default_evaluator):
    records=[]
    for mode in MODES:
        patched=with_doors(trial['candidate'],mode)
        resolved=candidate_data(patched)
        workflow,baskets=evaluator(patched,resolved)
        score=admitted_score(trial['score'],workflow,baskets,MODES.index(mode)+1)
        record={'offsets':trial['offsets'],'mode':mode,'static':trial['score'],
            'score':score,'failed_steps':failed_steps(workflow),
            'module_access':[{'cabinet':name,**module_access(v,i,500,resolved['rooms']['utility']['boxes'])} for name,v in resolved['furniture'].items() if v.get('room')=='utility' and v.get('kind')=='cabinet' for i in range(len(v['modules']))],
            'basket_results':[{'width_mm':f['width_mm'],'orientation':f.get('orientation'),
                'passed':f['passed'],'tested':f.get('tested',True),
                'failed_steps':failed_steps({'workflows':[f]}),
                'failed_placement_attempts':f.get('failed_placement_attempts',[])} for f in baskets]}
        records.append((record,patched,workflow,baskets))
    return records


def search_v3(base, evaluate_workflows=None):
    """Static ranking never stops evaluation after a failed static champion."""
    custom_evaluator=evaluate_workflows is not None
    if evaluate_workflows is None:evaluate_workflows=_default_evaluator
    trials, pruned, cache_hits = geometry_trials(base)
    trials.sort(key=lambda trial:_score_tuple(trial['score']), reverse=True)
    baseline_candidate, baseline_data, errors = project(base, {key:0 for key in SEARCH_LIMITS}, derive_wash=True)
    baseline_static = _score(_evaluate_local(baseline_data,base['study']['envelope']),{key:0 for key in SEARCH_LIMITS})
    flow, baskets = evaluate_workflows(baseline_candidate,baseline_data)
    baseline_score = admitted_score(baseline_static,flow,baskets,0)
    baseline = {'score':baseline_score,'static':baseline_static,'workflow':flow,'basket_workflows':baskets}
    evidence = []
    best = None
    eligible=[]
    for trial in trials:
        if not trial['score']['mandatory_500_static_passed']:
            evidence.append({k:v for k,v in trial.items() if k!='candidate'})
            continue
        eligible.append(trial)
    def consume(batches):
        nonlocal best
        for records in batches:
            for record,patched,workflow,baskets in records:
                evidence.append(record)
                score=record['score']
                if score['mandatory_500_passed'] and (best is None or ranking(score)>ranking(best['score'])):
                    best={**record,'candidate':patched,'workflow':workflow,'basket_workflows':baskets}
    if custom_evaluator:
        consume(_evaluate_trial(trial,evaluate_workflows) for trial in eligible)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=3) as pool:
            consume(pool.map(_evaluate_trial,eligible))
    improved = bool(best and improvement(best['score'],baseline_score))
    winner = best['candidate'] if improved else None
    report = {'base_candidate_id':base['id'],'target_candidate_id':'single_bath_utility_v3',
              'improved':improved,'accepted':improved,'baseline':baseline,
              'best':{k:v for k,v in (best or {}).items() if k!='candidate'},
              'evaluated':len(evidence),'legal_geometry_trials':len(trials),
              'door_mode_trials':sum('mode' in item for item in evidence),
              'static_rejected_geometry_trials':sum('mode' not in item for item in evidence),
              'pruned':len(pruned),'pruned_reasons':pruned,'cache_hits':cache_hits,'trials':evidence,
              'cache_scope':'cache_hits counts duplicate legal geometry evaluations; architectural, utility and basket workflows additionally reuse only identical serialized inputs, without separate hit counts',
              'status':'找到可验证改善，另存独立v3候选' if improved else '本轮未找到可验证改善；保留v2，不证明几何上不可能',
              'search_limitations':['以v2为基准，两轮坐标下降；两新隔墙、两新入口各±150毫米、10毫米步进，非四维全笛卡尔穷举。',
                  '显式验证湿区横墙南移20、30毫米；洗漱站位由墙内侧与台盆间实际地面派生。',
                  '各合法静态500毫米试点再逐一运行完整流程；静态冠军失败后继续其余试点。',
                  '柜门有限比较统一左铰、统一右铰、逐模块对开和双轨推拉；未穷举每个模块的混合组合。',
                  '设备、墙厚、门宽及湿区门内开保持；篮子仅轴向两种摆放，未穷举连续转篮或人门联动。',
                  '篮位使用房间、障碍及装卸目标边界的有限临界位置；路径受篮子影响时重新运行500毫米完整流程，未穷举连续篮位或人门联动。',
                  '家政流程额外封闭独立洗漱和湿区，禁止借道；缓存仅复用封闭后输入相同的结果，所有见证在原布局仍有效。',
                  '篮子假定600×400毫米，放提动作采用保守包络；真实把手、上柜触及、产品与现场仍待核。'],
              'scoring':{'priority':['500必要静态与完整流程准入','600/620放篮通过档数','同数优先620','五条620局部静态路线','保守余量','移动总量','柜门改动复杂度']}}
    return report, winner


def main():
    import argparse
    from common import D, ROOT
    parser=argparse.ArgumentParser(description='Research bounded v3; layout changes only with --adopt and a proved strict improvement')
    parser.add_argument('--adopt',action='store_true')
    args=parser.parse_args()
    base=next(c for c in D['candidates'] if c['id']=='single_bath_utility_v2')
    report,winner=search_v3(base)
    if args.adopt and winner:
        winner.update(id='single_bath_utility_v3',label='单卫与家政v3：墙门及柜门完整流程改善候选',
                      status='独立概念改善候选，未实测；R2推荐不变')
        winner['study']['base_candidate_id']=base['id']
        winner['study']['local_adjustment']={'offsets':report['best']['offsets'],
            'baseline_score':report['baseline']['score'],'best_score':report['best']['score'],
            'door_mode':report['best']['mode'],'search_limits_mm':150,'step_mm':10,
            'source':'v2有界两轮坐标搜索及全部合法试点完整流程比选；尺寸来自layout.json，非照片像素',
            'status':'500毫米必要路线及完整流程准入，使用能力或余量严格改善；未晋升推荐'}
        source=copy.deepcopy(D)
        source['candidates']=[c for c in source['candidates'] if c['id']!='single_bath_utility_v3']+[winner]
        (ROOT/'data/layout.json').write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'improved':report['improved'],
        'saved':bool(args.adopt and winner),'legal_geometry_trials':report['legal_geometry_trials'],
        'evaluated':report['evaluated'],'baseline':report['baseline']['score'],
        'best':{k:report['best'].get(k) for k in ('offsets','mode','score')}},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
