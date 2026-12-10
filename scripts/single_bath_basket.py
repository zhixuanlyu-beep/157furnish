"""Concept basket set-down/pick-up witnesses with a persistent physical obstacle."""
import copy
import json
import math

from common import openings, overlap, rectangle_in_union
from path_geometry import RouteContext, solve

_USE_CACHE = {}
_PLACED_CACHE = {}
_CARRY_CACHE = {}


def _use_key(data):
    return json.dumps({key:data[key] for key in ('edges','rooms','furniture','operations','routes')},
                      sort_keys=True,ensure_ascii=False)


def seed_utility_witness(data,flow):
    _USE_CACHE[_use_key(data)]=flow


def _bbox(boxes):
    x=min(b[0] for b in boxes); y=min(b[1] for b in boxes)
    return [x,y,max(b[0]+b[2] for b in boxes)-x,max(b[1]+b[3] for b in boxes)-y]


def action_clear(data, obstacles, width, position, basket_box):
    """Cover the carried square, stationary body, and entire lowering translation."""
    envelope=_bbox([[position[0]-width/2,position[1]-width/2,width,width],basket_box])
    hits=[name for name,box in obstacles.items() if overlap(envelope,box)]
    if not rectangle_in_union(envelope,data['rooms']['utility']['boxes']):
        hits.append('action_outside_utility')
    return {'passed':not hits,'hits':hits,'envelope':envelope,
            'method':'conservative bbox of carried square and placed basket; body stays at position during lowering/lifting; conceptual reach and vertical handling pending'}


def placed_witness_clear(data, flow, basket, height):
    """Reuse a proved 500 mm sequence only after rechecking all its swept paths.

    Cabinet bounds deliberately enclose every permitted shared motion. A hit is
    an unproved witness, never evidence that every other operation is impossible.
    """
    if not flow['passed']:return False
    for step in flow['steps']:
        for name in ('path','return_path','return_after_operations_path','closed_approach_path','closed_return_path'):
            path=step.get(name,[])
            for p in path:
                if overlap([p[0]-250,p[1]-250,500,500],basket):return False
            for a,b in zip(path,path[1:]):
                if overlap([min(a[0],b[0])-250,min(a[1],b[1])-250,
                            abs(a[0]-b[0])+500,abs(a[1]-b[1])+500],basket):return False
        for name in ('person_position','person_position_before_and_after'):
            if name in step:
                p=step[name]
                if overlap([p[0]-250,p[1]-250,500,500],basket):return False
    if basket_motion_hits(data,basket,height):return False
    return True


def placement_trials(data, size, carrier_width, gap):
    """Finite critical positions from source room/fixed edges, both basket axes."""
    from verify_usage import state_obstacles
    room=data['rooms']['utility']['boxes'][0]
    obstacles=state_obstacles(data,'normal4')
    w,h=size
    xs={room[0],room[0]+room[2]-w}
    ys={room[1],room[1]+room[3]-h}
    # Include body-compatible corner offsets and laundry target boundaries.
    # These positions would be missed by basket/solid edges alone.
    body_width=max(620,carrier_width)
    xs.update((room[0]+max(0,(body_width-w)/2),room[0]+room[2]-w-max(0,(body_width-w)/2)))
    ys.update((room[1]+max(0,(body_width-h)/2),room[1]+room[3]-h-max(0,(body_width-h)/2)))
    operator=data['operations']['laundry_use']['parts']['operator']
    moving=data['operations']['laundry_use']['parts']['moving']
    ys.update((operator[1]+500+gap,operator[1]+operator[3]-500-h-gap,moving[1]+moving[3]+gap))
    xs.update((operator[0]+500+gap,operator[0]+operator[2]-500-w-gap))
    for x,y,bw,bh in obstacles.values():
        if overlap([x,y,bw,bh],room):
            xs.update((x-w-gap,x+bw+gap))
            ys.update((y-h-gap,y+bh+gap))
    # Include the central free-floor axes as well as exact obstacle contacts.
    xs.add(room[0]+(room[2]-w)/2)
    ys.add(room[1]+(room[3]-h)/2)
    trials=[]
    for x in sorted(xs):
        for y in sorted(ys):
            basket=[x,y,w,h]
            if not rectangle_in_union(basket,[room]):continue
            if any(overlap(basket,b) for b in obstacles.values()):continue
            for position in ([x+w/2,y+h+250+gap], [x+w/2,y-250-gap],
                             [x+w+250+gap,y+h/2], [x-250-gap,y+h/2]):
                body=[position[0]-carrier_width/2,position[1]-carrier_width/2,carrier_width,carrier_width]
                if rectangle_in_union(body,[room]):trials.append((basket,position))
    # A deterministic witness order, independent of report or hash iteration.
    return sorted(trials,key=lambda t:(t[0][1],t[0][0],t[1]))


def basket_flow(candidate,data,width,size,orientation):
    from single_bath_workflow import (_base,_leaf_obstacles,door_transition,door_workflow,utility_workflow)
    config=candidate['study']['basket']
    door=openings(data)['utility_entry']
    base=_base(data,'utility_entry')
    opened=_leaf_obstacles(base,door,90)
    closed=_leaf_obstacles(base,door,0)
    start=data['routes']['洗烘']['start']
    attempts=[]
    def failed(kind,**detail):attempts.append({'failure':kind,**detail})
    signature=_use_key(data)
    if signature not in _USE_CACHE:_USE_CACHE[signature]=utility_workflow(data,500)
    original_use=_USE_CACHE[signature]
    carry_key=(signature,width)
    if carry_key not in _CARRY_CACHE:
        carrier_target=_bbox(data['rooms']['utility']['boxes'])
        _CARRY_CACHE[carry_key]=door_workflow(data,'utility_entry','utility',
            carrier_target,width,'携篮门运动让位见证')
    carry_door=_CARRY_CACHE[carry_key]
    carrier_hold=carry_door['steps'][0].get('person_position') if carry_door['passed'] else None
    if not carrier_hold:
        return {'label':'放篮后装卸及逐柜取物','door':'utility_entry','room':'utility','role':'carrier',
            'width_mm':width,'orientation':orientation,'basket_size_mm':list(size),'passed':False,
            'status':'完整家政地面内未找到携篮开门让位见证；未限定为装卸目标',
            'steps':[{'step':'携篮开门让位准入','passed':False,'reason':carry_door['status']}],
            'carrier_door_evidence':carry_door,'failed_placement_attempts':[],
            'hold_positions_considered':0,'time_shared':[],
            'source':config['source'],'dimension_status':config['status'],
            'method':'carrier target is the utility floor, not the 500 mm loading target; finite stationary door witness required for retrieval and exit'}
    placements=placement_trials(data,size,width,config['handling_gap_mm'])
    original_hold=original_use['steps'][0].get('person_position') if original_use['passed'] else None
    carry_context=RouteContext(data['footprint_boxes'],opened,width,
        points=[start]+[p for _,p in placements]+([carrier_hold] if carrier_hold else []))
    for basket,p in placements:
        if not carrier_hold:
            failed('携篮门运动尚无可用让位见证',basket_box=basket,reason=carry_door['status']);continue
        basket_center=[basket[0]+basket[2]/2,basket[1]+basket[3]/2]
        if math.dist(p,basket_center)>config['max_center_offset_mm']:
            failed('放提中心偏移超过概念触及界',basket_box=basket);continue
        if overlap(basket,data['operations']['laundry_use']['parts']['moving']):
            failed('篮子占用设备开启包络',basket_box=basket);continue
        if basket_motion_hits(data,basket,config['height_mm']):
            failed('篮子阻碍柜门共享运动扫掠',basket_box=basket);continue
        if original_hold:
            motion=door_transition(data['footprint_boxes'],{'placed_basket':basket},500,original_hold,door,90,0)
            if 'placed_basket_sweep' in motion['hits']:
                failed('篮子阻碍入口门运动',basket_box=basket);continue
        put=action_clear(data,opened,width,p,basket)
        pick=action_clear(data,closed,width,p,basket)
        if not put['passed'] or not pick['passed']:
            failed('放提包络与实体冲突',basket_box=basket,put_hits=put['hits'],pick_hits=pick['hits']);continue
        use=original_use
        if not placed_witness_clear(data,use,basket,config['height_mm']):
            obstacle_closed={**closed,'placed_basket':basket}
            target=data['operations']['laundry_use']['parts']['operator']
            center=[target[0]+target[2]/2,target[1]+target[3]/2]
            preflight=solve(data['rooms']['utility']['boxes'],obstacle_closed,500,p,center,target)
            if not preflight['reachable']:
                failed('篮子阻断500毫米装卸目标或提篮站位',basket_box=basket,reason=preflight['status']);continue
            placed=copy.deepcopy(data)
            placed['furniture']['concept_basket']={'label':'已放下的概念篮','kind':'basket','room':'utility',
                'box':basket,'height':config['height_mm'],'z':0,'front':'north',
                'source':config['source'],'status':config['status']}
            placed_key=_use_key(placed)
            if placed_key not in _PLACED_CACHE:_PLACED_CACHE[placed_key]=utility_workflow(placed,500)
            use=_PLACED_CACHE[placed_key]
            if not use['passed']:
                failed('放篮后重新核验的500毫米完整操作流程受阻',basket_box=basket,
                    failed_steps=[s for s in use['steps'] if not s.get('passed',False) and s.get('required',True)]);continue
        carry_in=solve(data['footprint_boxes'],opened,width,start,p,context=carry_context)
        if not carry_in['reachable']:
            failed('携篮进入受阻',basket_box=basket,reason=carry_in['status']);continue
        hold=use['steps'][0]['person_position']
        obstacle_open={**opened,'placed_basket':basket}
        obstacle_closed={**closed,'placed_basket':basket}
        reach_hold=solve(data['rooms']['utility']['boxes'],obstacle_open,500,p,hold)
        retrieve=solve(data['rooms']['utility']['boxes'],obstacle_closed,500,hold,p)
        if not reach_hold['reachable'] or not retrieve['reachable']:
            failed('无法让位或重新提篮',basket_box=basket,
                   hold_status=reach_hold['status'],retrieve_status=retrieve['status']);continue
        # Basket remains present for closure and all use/return routes. It is
        # removed only after the separately checked retrieval and lifting action.
        close=door_transition(data['footprint_boxes'],{**base,'placed_basket':basket},500,hold,door,90,0)
        carrying_hold=solve(data['rooms']['utility']['boxes'],closed,width,p,carrier_hold)
        reopening=door_transition(data['footprint_boxes'],base,width,carrier_hold,door,0,90)
        exit_route=solve(data['footprint_boxes'],opened,width,carrier_hold,start,context=carry_context)
        if not all((close['passed'],carrying_hold['reachable'],reopening['passed'],exit_route['reachable'])):
            failed('提篮后无法开门退出',basket_box=basket,close_hits=close['hits'],open_hits=reopening['hits'],
                   carrying_return=carrying_hold['status'],exit_status=exit_route['status']);continue
        # Preserve the verified closed-door use and cabinet sequence, stopping
        # before its old open/exit steps: this sequence lifts the basket first.
        middle=[]
        for step in use['steps'][2:]:
            if step['step']=='开门':break
            middle.append({**step,'basket_present':True,'basket_box':basket})
        steps=[{'step':'携篮进入','passed':True,'width_mm':width,'path':carry_in['path'],'margins':carry_in['margins']},
            {'step':'放下篮子并切换500毫米人体','passed':True,'person_position':p,'basket_box':basket,'basket_present':True,**put},
            {'step':'篮子留地、500毫米让位','passed':True,'path':reach_hold['path'],'basket_present':True},
            {'step':'篮子留地、让位关门','passed':True,'basket_present':True,**close}]+middle+[
            {'step':'篮子留地、返回提篮站位','passed':True,'path':retrieve['path'],'margins':retrieve['margins'],'basket_present':True},
            {'step':'重新提篮并恢复携篮包络','passed':True,'basket_box':basket,'person_position':p,**pick},
            {'step':'携篮返回开门让位站位','passed':True,'width_mm':width,'path':carrying_hold['path'],'margins':carrying_hold['margins']},
            {'step':'携篮让位开门','passed':True,**reopening},
            {'step':'携篮退出','passed':True,'width_mm':width,'path':exit_route['path'],'margins':exit_route['margins']}]
        return {'label':'放篮后装卸及逐柜取物','door':'utility_entry','room':'utility','role':'carrier',
            'width_mm':width,'orientation':orientation,'basket_size_mm':list(size),'basket_box':basket,
            'passed':True,'status':'完整携入、放篮、关门、500毫米装卸取物、重新提篮、开门退出概念流程通过',
            'steps':steps,'time_shared':use['time_shared']+['先放篮再以500毫米人体使用；篮子持续作为实体，完成取回才恢复携篮'],
            'hold_positions_considered':len(placements),'failed_placement_attempts':attempts,
            'source':config['source'],'dimension_status':config['status'],
            'method':put['method']+'; revalidate every 500 mm witness path and stationary position plus conservative cabinet motion bound with basket present'}
    return {'label':'放篮后装卸及逐柜取物','door':'utility_entry','room':'utility','role':'carrier',
        'width_mm':width,'orientation':orientation,'basket_size_mm':list(size),'passed':False,
        'status':'本轮有限放篮位置未找到完整流程见证；不证明连续位置或联动动作不可能',
        'steps':[{'step':'放篮、取回及完整顺序','passed':False,'reason':'见failed_placement_attempts'}],
        'time_shared':[],'hold_positions_considered':len(placements),'failed_placement_attempts':attempts,
        'source':config['source'],'dimension_status':config['status'],
        'method':'critical-edge finite placement witnesses; reuse only unchanged collision-free 500 mm witnesses, otherwise rerun the full 500 mm utility workflow with the persistent basket'}


def basket_workflows(candidate,data,widths=(600,620)):
    if 'basket' not in candidate['study']:
        raise ValueError('概念篮尺寸和来源必须在layout.json中明确')
    size=candidate['study']['basket']['size_mm']
    return [basket_flow(candidate,data,width,axis,label)
            for width in widths for axis,label in ((size,'600×400'),(list(reversed(size)),'400×600'))]


def basket_motion_hits(data,basket,height):
    from cabinet_geometry import motion_hits
    return {name:hits for name,item in data['furniture'].items()
            if item.get('room')=='utility' and item.get('kind')=='cabinet'
            and (hits:=motion_hits(item,{'placed_basket':{'box':basket,'z':0,'height':height}}))}
