"""R2 documentation: data, usage and onsite outcomes are separate."""
import html,re
from common import *
from build_drawings import table,read_index
def write(n,s):(ROOT/n).write_text(s.strip()+'\n',encoding='utf-8')

def read_report(path):
 report=json.loads((ROOT/path).read_text(encoding="utf-8"))
 try:assert_report_current(report)
 except StaleArtifactError as e:raise RuntimeError("拒绝过期报告 "+path+": "+str(e)) from e
 return report

def evidence(v):
 items=v.get("evidence",[])
 if not items:return "未记录证据"
 if isinstance(items,str):return items
 if isinstance(items,dict):return "；".join(str(k)+"="+str(x) for k,x in items.items())
 return "；".join((str(x) if isinstance(x,str) else str(x.get("id",x.get("topic",x.get("requirement","记录"))))+":"+str(x.get("status","待核"))) for x in items)

def gate_lines(gates):
 return ["- "+g.get("requirement",g.get("required","条件文本未记录"))+"；状态 "+g.get("evaluated_status",g.get("status","待核"))+"；"+evidence(g) for g in gates]

def readable_records(value):
 if isinstance(value,dict):return "；".join(str(k)+"："+readable_records(v) for k,v in value.items() if v) or "无"
 if isinstance(value,(list,tuple)):return "、".join(readable_records(v) for v in value) or "无"
 return str(value)

def onsite_reason(summary):
 if summary["status"]=="受阻":return "R2推荐必要条件不成立："+"、".join(summary["blocked_by"] or [])+"；方案按受阻处理"
 if summary["status"]=="待核":return "R2推荐必要条件待核："+"、".join(summary["pending"] or [])+"；未取得实测或专业确认"
 if summary["status"]=="已确认":return "R2推荐必要条件已有证据记录；仍不自动切换燃料或承诺施工"
 return "R2推荐必要条件状态未记录"

def workflow_data(review):
 value=review.get('workflow') if isinstance(review,dict) else None
 if value is None and isinstance(review,dict):value=review.get('workflow_review')
 return value if isinstance(value,dict) else {'passed':None,'workflows':value if isinstance(value,list) else [],'method':'流程数据未记录','limitations':[]}

def workflow_summary(value):
 if value is None:return "流程检查数据未记录。"
 passed=value.get('passed')
 state="500毫米必要流程："+("通过" if passed else ("存在未通过项" if passed is False else "尚未判定"))
 flows=value.get('workflows') or []
 failures=[str(w.get('label',''))+" / "+str(w.get('width_mm',''))+"mm" for w in flows if not w.get('passed')]
 return state+"；各宽度失败流程："+("、".join(failures) or "无")+"。方法："+str(value.get('method','未记录'))+"。"+("；".join(value.get('limitations',[])) if value.get('limitations') else "")

def workflow_step_lines(workflows):
 lines=[]
 for w in workflows or []:
  lines.append("- "+str(w.get('label',''))+"（"+str(w.get('width_mm',''))+"mm，"+str(w.get('role',''))+"）："+("通过" if w.get('passed') else "未通过——"+str(w.get('status','')))+"；考虑让位站位 "+str(w.get('hold_positions_considered',''))+" 个。")
  for s in w.get('steps',[]):
   margins=s.get('margins',{}) or {}
   detail="通过" if s.get('passed') else "失败"+(("："+readable_records(s.get('reason',s.get('hits','')))) if s.get('reason') or s.get('hits') else "")
   if s.get('required') is False:detail+="；另行试查，必要流程采用先合设备退出"
   if margins:detail+="；路径余量 "+str(margins.get('path_clearance_mm'))+"mm、目标余量 "+str(margins.get('target_reserve_mm'))+"mm"
   if s.get('time_shared'):detail+="；错时："+"；".join(s.get('time_shared',[]))
   lines.append("  - "+str(s.get('step',''))+"："+detail)
  if w.get('time_shared'):lines.append("  - 需要错时："+"；".join(w.get('time_shared',[])))
 return lines

def local_search_data(review):
 for key in ('local_search','search','layout_search'):
  value=review.get(key) if isinstance(review,dict) else None
  if value is not None:return value
 return None

def local_search_lines(value):
 if value is None:return ["局部几何搜索：结果未记录。"]
 if isinstance(value,list):return ["- "+str(x) for x in value]
 if not isinstance(value,dict):return ["局部几何搜索："+str(value)]
 passed=value.get('passed');status=value.get('status') or value.get('conclusion')
 lines=["- 结论："+(str(status) if status else ("找到可核对改善" if passed else ("无改善，保留现有几何" if passed is False else "尚未判定")))]
 for key,label in [('candidate_id','候选'),('delta_mm','移动量mm'),('evaluated','评估对象'),('improved','有改善'),('reason','原因'),('method','方法')]:
  if key in value:lines.append("- "+label+"："+readable_records(value[key]))
 if value.get('iterations') is not None:lines.append("- 迭代："+str(value['iterations']))
 if value.get('accepted') is not None:lines.append("- 采用："+("是" if value['accepted'] else "否"))
 if value.get('baseline') and value.get('best'):
  before=value['baseline']['score'];after=value['best']['score']
  lines.append('- 620毫米局部静态路线：'+str(before['passed_620_count'])+'/5 → '+str(after['passed_620_count'])+'/5；500毫米局部必要路线保持通过；最终完整流程分别核验。')
  lines.append('- 最小局部余量：'+str(before['min_margin_620_mm'])+' → '+str(after['min_margin_620_mm'])+'毫米；零余量仍须产品与现场确认。')
 lines += ['- '+s for s in value.get('search_limitations',[])]
 return lines

def v3_research_lines(review,candidate):
 value=review.get('v3_research')
 if value is None:return ["### v3研究","","报告未记录；等待全量重建生成。"]
 status=value.get('status','状态未记录')
 accepted=value.get('accepted')
 improved=value.get('improved')
 lines=["### v3研究（本轮搜索）","","- 结论："+status+"。","- 改善："+("是" if improved else "否")+"；采用为独立v3候选："+("是" if accepted else "否")+"；结果候选："+str(value.get('candidate_id','未记录'))+"。",
  "- 评估对象："+str(value.get('evaluated','未记录'))+"；合法几何试点 "+str(value.get('legal_geometry_trials','未记录'))+"，剪枝 "+str(value.get('pruned','未记录'))+"，缓存复用 "+str(value.get('cache_hits','未记录'))+"。",
  "- 证据：["+value.get('evidence_path','reports/single_bath_v3_search.json')+"](../"+value.get('evidence_path','reports/single_bath_v3_search.json')+")。"]
 if value.get('basket_summary'):
  b=value['basket_summary'];lines.append("- 放篮流程：通过 "+str(b.get('passed_count',0))+"/"+str(b.get('total_count',0))+"；按宽度 "+readable_records(b.get('by_width',{}))+"。")
 baseline=value.get('baseline') or {};best=value.get('best') or {}
 if baseline and best:
  bscore=baseline.get('score',{});sscore=best.get('score',{})
  lines.append("- 500必要流程：基准 "+("通过" if bscore.get('mandatory_500_passed') else "未通过")+" → 最佳 "+("通过" if sscore.get('mandatory_500_passed') else "未通过")+"。")
  lines.append("- 放篮通过档数："+str(bscore.get('basket_passed_count','未记录'))+" → "+str(sscore.get('basket_passed_count','未记录'))+"；620放篮："+("通过" if bscore.get('basket_620_passed') else "未通过")+" → "+("通过" if sscore.get('basket_620_passed') else "未通过")+"。")
  lines.append("- 五条620局部静态路线："+str(bscore.get('passed_620_count','未记录'))+"/5 → "+str(sscore.get('passed_620_count','未记录'))+"/5；保守余量："+str(bscore.get('conservative_margin_mm','未记录'))+" → "+str(sscore.get('conservative_margin_mm','未记录'))+"毫米。")
  if best.get('offsets') is not None:lines.append("- 最佳移动："+readable_records(best.get('offsets',{}))+"；柜门模式："+str(best.get('mode','未记录'))+"。")
 lines += ["- 搜索边界与取舍："+readable_records(value.get('scoring',{}).get('priority',[]))]
 lines += ["- "+s for s in value.get('search_limitations',[])]
 return lines

def basket_workflows_lines(review):
 flows=review.get('basket_workflows')
 if flows is None:return ["### 放篮操作流程","","报告未记录；等待全量重建生成。"]
 if not flows:return ["### 放篮操作流程","","本候选未定义概念篮。"]
 lines=["### 放篮操作流程","","- 600×400毫米概念篮：两个轴向摆放、600/620毫米分别核验；篮子落地后持续作为实体障碍，重新提取后才恢复携篮包络。"]
 for f in flows:
  identity=str(f.get('width_mm',''))+"mm / "+str(f.get('orientation',''))
  if f.get('passed'):
   box=f.get('basket_box');lines.append("- "+identity+"：通过；篮位 X"+str(box[0])+" Y"+str(box[1])+" "+str(box[2])+"×"+str(box[3])+"。")
  else:
   failures=f.get('failed_placement_attempts',[]);reasons=[]
   for a in failures:
    reason=a.get('failure') or a.get('reason') or '未记录'
    if reason not in reasons:reasons.append(reason)
   lines.append("- "+identity+"：未通过；有限放篮位置失败类型："+("、".join(reasons) or "未记录")+"。不证明连续位置或联动动作不可能。")
 source=flows[0].get('source') if flows else None;status=flows[0].get('dimension_status') if flows else None
 if source:lines.append("- 来源："+str(source)+"；状态："+str(status or '未记录')+"。")
 return lines

def candidate_site_summary_lines(c,data):
 gates=candidate_site_summary(c,data)
 lines=["状态："+gates["status"]+"；必要条件待核："+("、".join(gates["pending"]) if gates["pending"] else "无")+"；不成立："+("、".join(gates["blocked_by"]) if gates["blocked_by"] else "无")+"。任一必要条件不成立即方案受阻。共同条件、候选局部条件与燃料条件分别判断；燃气和电灶不要求同时成立。"]
 lines.append("- 范围汇总："+readable_records(gates.get("scope_summaries",{})))
 if gates.get("excluded_items"):lines.append("- 未纳入范围的条件："+readable_records(gates["excluded_items"]))
 lines += gate_lines(gates["items"])
 return lines

def _single_bath_doc(c):
 candidate=c["id"];legacy=candidate=="single_bath_utility";data=candidate_data(c);u=read_report("reports/usage_"+candidate+".json");r=u["study_review"];wc=u["wc_clearances"]["single_wc"]
 from single_bath import layout_description
 gates=candidate_site_summary(c,data)
 required_hits={n:v for n,v in u["operation_fixed_hits"].items() if v and data["operations"][n].get("required",True)}
 optional_hits={n:v for n,v in u["operation_fixed_hits"].items() if v and not data["operations"][n].get("required",True)}
 route_states=["normal4","laundry_open","cooking","temporary_drying"];route_names=list(c["changes"]["routes"])+["阳台烹饪"]
 def sheet_name(kind):return ("06-single-"+kind+".svg" if legacy else "06-"+candidate+"-"+kind+".svg")
 def table_name(kind):
  prefix="单卫候选" if kind in ("路线","宽度汇总") else "单卫"
  return (prefix+kind if legacy else prefix+kind+"_"+candidate)+".csv"
 lines=["# 单卫＋家政收纳：独立候选","","候选ID："+candidate+"。R2推荐及两燃料模型保留。本候选仅二维研究，不代表已选定或可施工。所有尺寸来源与状态见[尺寸来源表](../tables/尺寸来源.csv)。","","[新分区图](../drawings/svg/"+sheet_name("zones")+") · [拆改图](../drawings/svg/"+sheet_name("demolition")+") · [内开门图](../drawings/svg/"+sheet_name("doors")+") · [洗烘装卸图](../drawings/svg/"+sheet_name("laundry")+") · [阳台复核图](../drawings/svg/"+sheet_name("balcony")+")","",layout_description(c,data),"","## 数据一致性","",("通过" if r["data_consistency_passed"] else "未通过"),"","问题："+("无" if not r["errors"] else "；".join(r["errors"])),"","## 使用检查","","以下为候选自身结果；全屋继承限制仍保留，不能把数据一致性当作使用通过。","","固定实体命中 "+str(len(u["fixed_hits"]))+" 项"+(("："+"、".join("/".join(x) for x in u["fixed_hits"])) if u["fixed_hits"] else "")+"。门扇命中实体 "+str(sum(len(v) for v in u["door_sweep"].values()))+" 项。","","坐便前方 "+str(wc["front_mm"])+"mm，最低 "+str(wc["minimum_mm"])+"mm，目标 "+str(wc["target_mm"])+"mm，限制实体 "+wc["limiter"]+"；前方"+("达到最低" if wc["passed"] else "未达最低")+"。侧向：南 "+str(wc["side_clearances_mm"]["south"][0])+"mm（"+wc["side_clearances_mm"]["south"][1]+"），北 "+str(wc["side_clearances_mm"]["north"][0])+"mm（"+wc["side_clearances_mm"]["north"][1]+"）；"+wc["side_and_wipe"]+"。",""]
 lines += ["| 候选路线 | 状态 | 500 | 600 | 620 | 900 |","| --- | --- | ---: | ---: | ---: | ---: |"]
 for state in route_states:
  for name in route_names:
   rr=[next(v for v in u["routes"] if v["name"]==name and v["state"]==state and v["width_mm"]==w) for w in [500,600,620,900]]
   lines.append("| "+" | ".join([name,state]+[(str(v["width_mm"])+"通过" if v["reachable"] else str(v["width_mm"])+"失败") for v in rr])+" |")
 lines += ["","完整失败原因、角色、适用状态、站位判定和两类余量见[路线表](../tables/"+table_name("路线")+")；按宽度汇总见[宽度汇总表](../tables/"+table_name("宽度汇总")+")；本人取得操作站位见[本人取得路线表](../tables/"+table_name("本人取得路线")+")；淋浴局部路线见[淋浴表](../tables/"+table_name("淋浴内部路线")+")及[核验JSON](../reports/usage_"+candidate+".json)。","","路径余量为已发射路线的保守可放宽半径下限（含目标适配），不是连续空间最优值；目标余量为目标中心域内可再偏移半径。第二人接近失败保留在主路线表，本人可取得路线不能替代它。","","淋浴局部路线："+"；".join(str(v["width_mm"])+"mm "+("通过" if v["reachable"] else "失败（"+v["status"]+"）") for v in r["shower_interior_routes"])+"。",""]
 if r["door_vs_operations"]:
  lines += ["门扇与使用区："]
  for door,parts in r["door_vs_operations"].items():lines.append("- "+door+"："+"；".join(part+" "+str(span[0])+"–"+str(span[1])+"°" for part,span in parts.items())+"。需先让位或分时。")
 else:lines.append("门扇与使用区：无角度冲突。")
 lines += ["","洗烘开启件与操作者："+("无互撞" if not r["laundry_component_hits"] else "、".join("/".join(x) for x in r["laundry_component_hits"]))+"。家政柜门对装卸包络："+("无命中" if not any(r["cabinet_vs_laundry"].values()) else readable_records(r["cabinet_vs_laundry"]))+"。","必要操作实体命中："+readable_records(required_hits)+"。非必要操作实体命中（保留限制）："+readable_records(optional_hits)+"。","洗漱站位完全在洗漱区："+("是" if r["wash_standing_inside"] else "否"),""]
 lines += ["使用限制与错时："] + ["- "+x for x in r["limitations"]]
 flow=workflow_data(r);lines += ["","### 操作流程与让位","",workflow_summary(flow),"","逐步结果："]+workflow_step_lines(flow.get('workflows'))+["","完整步骤、失败原因、余量、来源与轨迹说明见[操作流程表](../tables/"+table_name("操作流程")+");失败表示未找到静态让位或路线见证，不证明所有联动动作不可能。"]
 lines += [""] + basket_workflows_lines(r)+["","完整放篮流程、失败位置、来源与状态见[放篮流程表](../tables/"+("单卫放篮流程.csv" if legacy else "单卫放篮流程_"+candidate+".csv")+")。"]
 lines += ["","### 局部几何搜索（历史v1→v2）",""]+local_search_lines(local_search_data(r))
 lines += [""] + v3_research_lines(r,candidate)+["","完整搜索证据见[单卫v3研究表](../tables/"+("单卫v3研究.csv" if legacy else "单卫v3研究_"+candidate+".csv")+")及[核验JSON](../reports/single_bath_v3_search.json)。"]
 lines += ["","## 专业与现场条件",""]+candidate_site_summary_lines(c,data)
 lines += ["","## 阳台迁灶复核","","洗烘和关联水电接口已迁入家政。迁出释放西端设备及装卸空间，东端烹饪与晾晒仍按各状态重新计算，结果见上表。端窗、合法排烟、燃气许可或电灶容量等既有条件仍未确认；不默认迁出洗烘即允许迁灶。"]
 for fuel,v in D["fuel_variants"].items():
  composed=r["balcony_recheck"][fuel];summary=composed["site_gates"]
  lines.append("- "+v["label"]+"（共同＋候选局部＋本燃料）："+summary["status"]+"；待核 "+"、".join(summary["pending"])+"；不成立 "+"、".join(summary["blocked_by"])+"。")
  fuel_only=composed.get("fuel_only_site_gates",{});lines.append("  - 仅燃料自身条件："+fuel_only.get("status","未记录")+"；范围为 "+composed.get("scope","燃料条件")+"。另一燃料分别判断，不要求同时成立。")
 lines += ["","布局 SHA256："+SHA]
 (ROOT/('docs/single-bath.md' if legacy else 'docs/single-bath-'+candidate+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')

def single_bath_docs():
 for c in D["candidates"]:
  if c.get("study"):_single_bath_doc(c)

def single_bath_comparison_doc():
 lines=["# 单卫候选集中比较（v1 / v2 / v3）","","三者均为独立研究候选，不覆盖R2推荐。数据一致性、使用检查与现场条件分别判断；错时顺序与完整证据见各候选页。","","| 候选 | 数据一致性 | 静态500 | 流程500 | 600放篮 | 620放篮 | 五条620局部 | 保守余量mm | 移动量mm | 现场条件 | 失败步骤/条件 |","| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |"]
 for cid in ('single_bath_utility','single_bath_utility_v2','single_bath_utility_v3'):
  c=next((x for x in D['candidates'] if x['id']==cid),None)
  if c is None:continue
  usage=read_report('reports/usage_'+cid+'.json');r=usage['study_review'];flow=workflow_data(r);metrics=r.get('candidate_metrics') or {};static=metrics.get('static') or {};score=metrics.get('score') or {}
  static500='通过' if static.get('mandatory_500_static_passed') else '未通过/未记录'
  flow500='通过' if flow.get('passed') else '存在失败'
  baskets=r.get('basket_summary') or {};by_width=baskets.get('by_width',{})
  site=candidate_site_summary(c);site_status=site['status']
  failed='；'.join(s.get('step','') for w in flow.get('workflows',[]) for s in w.get('steps',[]) if not s.get('passed') and s.get('required',True)) or '无'
  if site['blocked_by']:failed+='；现场不成立：'+'、'.join(site['blocked_by'])
  elif site['pending']:failed+='；现场待核：'+'、'.join(site['pending'])
  link='[详情](single-bath.md)' if cid=='single_bath_utility' else '[详情](single-bath-'+cid+'.md)'
  lines.append('| '+' | '.join([c['label']+link,'通过' if r.get('data_consistency_passed') else '未通过',static500,flow500,'通过' if by_width.get('600') else '未通过/未记录','通过' if by_width.get('620') else '未通过/未记录',str(score.get('passed_620_count','未记录'))+'/5',str(score.get('conservative_margin_mm','未记录')),str(static.get('move_abs_mm','未记录')),site_status,failed])+' |')
 lines += ['','移动量：v1、v2相对v1，v3相对v2；不是全案累计移动量。','[v3搜索与放篮完整证据](../reports/single_bath_v3_search.json)；[核验清单](../reports/manifest.json)。']
 lines += ['','移动量口径：v1为自身基准；v2相对v1；v3相对v2（见candidate_metrics.offset_basis）。']
 write('docs/single-bath-comparison.md','\n'.join(lines))
def main():
 single_bath_docs()
 single_bath_comparison_doc()
 U=read_report('reports/usage.json');I=read_index();C=read_report('reports/comparison.json')['candidates']
 models={f:json.loads((ROOT/('reports/model_verification_'+f+'.json')).read_text(encoding='utf-8')) for f in D['fuel_variants']}
 conditions=[
 ('01','实测与原始边界','尺寸链参考面、墙厚、梁柱、凹凸角、门窗标高及北向复测','未作现场实测；不得按项目名或照片像素推算面积'),
 ('02','拟拆改','厨房西侧与南入口隔墙及旧门，结构性质书面核实','梁柱、阳台分界墙、外墙和烟道保留；不允许拆则回退原厨房'),
 ('03','阳台燃气','迁移许可、管阀路径、可关闭空间、通风、灶后不燃材料','未落实则燃气迁灶受阻；不自动改选电灶'),
 ('04','阳台电灶','总配电容量、专用回路、散热、接地及设备防护','未落实则电灶迁灶受阻；电灶也须排烟'),
 ('05','排烟与端窗','合法烟道接入、压损、防火止回与检修；端窗开启、窗台、防水保温、支承和窗厂家节点','不默认外立面直排；条件不成立则阳台主案受阻，回退单列'),
 ('06','洗烘','叠放套件、荷载、防倾倒、污水接管、防冻防晒和独立电源','装卸、晾晒与携篮分状态；洗衣路线不穿灶前'),
 ('07','两卫','坐便朝西的坑距及排污迁移、地漏坡度、防水、隔断入口和擦洗','750目标／600底线须实测；保持原湿区，不作防水施工图'),
 ('08','门窗五金','推拉轨道、框、把手、固定扇、停放、密封与应急开启','房门1度、推拉101位置采样不等于连续运动认证'),
 ('09','岛槽与主槽','主槽留原厨房东侧；岛槽排水坡度、污水接管和检修未知','推荐干岛，不默认抬地、穿梁或接雨水'),
 ('10','设备','冰箱、洗碗、蒸烤、微波及基站安装图、散热、门、检修和搬入','600开启件加450人员为概念，须厂家替换；不锁型号'),
 ('11','衣柜与鞋衣','床架头板、踢脚线、衣物高度、挂杆、抽屉与板件五金','400深鞋柜仅正面挂钩；1800以上季节性，不计普通横挂'),
 ('12','储物间','入口外正面取物、300深单元、门净宽及伸手试验','深处不计容量；扩大侧开口仅结构条件候选'),
 ('13','空调新风','负荷、回风、冷凝水、排风、外机、穿梁、吊顶净高及噪声','风量仅讨论值，厨房排烟不接新风'),
 ('14','日照与投影','北京气候假设、图示北向、外遮挡、窗帘、投射比及眼点','二维点射线非日照合规、照度或投影选型承诺'),
 ('15','家庭与预算','儿童防夹防坠、锚固圆角及桌椅试坐；165cm主厨为继承参数','其他身高、预算及产品型号未核，不补造'),
 ('16','独立单卫候选','三空间整体重分；拟拆两卫中隔墙与储物西墙、新家政入口、套卫及储物侧门封闭；排污立管、洗烘接口排风噪声检修待核','原储物纳入湿区须确认防水、楼板和楼下条件；任一必要条件不成立则方案受阻；R2推荐保持不变，详见single-bath.md')]
 recommended=next(c for c in D['candidates'] if c['id']=='recommended')
 # Modern common-only summary; fuels are composed separately and never required
 # together. Legacy raw lists remain visible for compatibility.
 onsite=candidate_site_summary(recommended)
 fuel_results={f:candidate_site_summary(recommended,fuel=f) for f in D['fuel_variants']}
 legacy_recommended=site_gate_summary([g for g in D['site_conditions'] if g['id'] not in ('03','04','09','16')])
 dump('reports/onsite_conditions.json',bound({'passed':onsite['passed'],'status':onsite['status'],'reason':onsite_reason(onsite),'items':onsite['items'],'blocked_by':onsite['blocked_by'],'pending':onsite['pending'],'scope':'common only; fuel results are separate','fuel_results':{f:{'status':v['status'],'passed':v['passed'],'blocked_by':v['blocked_by'],'pending':v['pending']} for f,v in fuel_results.items()},'legacy_raw_summary':legacy_recommended}))
 table('现场待核.csv',['编号','专题','所需确认','条件不成立时','状态','证据','来源','适用范围'],[[v['id'],v.get('original_topic',v['topic']),v.get('requirement',v['required']),v['decision'],v.get('evaluated_status',v['status']),evidence(v),v.get('source','未记录来源'),v.get('scope_reason','R2推荐共同必要条件')] for v in onsite['items']])
 write('docs/constraints.md','# R2 现场条件与使用边界\n\n用于设计深化，不作施工、拆墙或柜体下单依据。\n\n'+'\n\n'.join('## '+v['id']+' '+v['topic']+'\n\n'+v['required']+'。'+v['decision']+'。状态：'+v.get('evaluated_status',v['status'])+'；'+evidence(v)+'。' for v in D['site_conditions']))
 improvements=[('客餐厨','独立厨房、共享桌挤岛前','拟拆两隔墙；干岛＋常规餐桌兼学习'),('阳台','标签框与实际墙内侧不同、设备中置','墙内侧净深'+str(D['balcony']['net_box'][3])+'毫米；两端设备、两入口、可关闭分隔'),('坐便','原南向前距不足','朝西；前方目标、侧向和擦洗分别核验'),('主卧','原床尾空间不足','调整床位，含头板床架，实测及使用另核'),('客房','固定行李架挤床侧','撤架；床下收起与床尾展开分状态'),('储物间','深架容量误导','入口浅储物；深处不计容量'),('儿童成长','换床后旧终点失效','床、桌椅、活动及目标区一起变更'),('检查','单点路线、推拉只核停放','目标区域、坐便前距、推拉全过程、设备与人员分开')]
 table('R1到R2改进.csv',['专题','R1','R2'],improvements)
 table('燃料条件.csv',['变体','状态','条件','范围'],[[v['label'],fuel_results[f]['status'],'；'.join(v['requirements']),'共同＋候选局部＋本燃料；另一燃料分别判断'] for f,v in D['fuel_variants'].items()])
 table('功能站位.csv',['操作','必要','400站位可达','状态','目标区'],[[n,v['required'],v['reachable'],v['status'],str(v['box'])] for n,v in U['function_access'].items()])
 table('坐便前距.csv',['坐便','前距mm','最低mm','目标mm','限制实体','达到最低'],[[n,v['front_mm'],600,750,v['limiter'],v['passed']] for n,v in U['wc_clearances'].items()])
 table('推拉全过程.csv',['门','实体命中','越界样本','停放框'],[[n,str(v['hits']),str(v['outside_samples']),str(v['parked_box'])] for n,v in U['sliding_sweep'].items()])
 table('操作分解.csv',['操作','分量','范围','固定命中','来源','状态'],[[n,p,str(v['box']),str(v['fixed_hits']),D['operations'][n].get('source','R2布局源继承或尺寸链推导；未新增实测'),D['operations'][n].get('status','未实测或概念参数；产品/现场待核')] for n,parts in U['operation_components'].items() for p,v in parts.items()])
 table('具体路线限制.csv',['状态','角色','宽mm','功能','失败类型','站位可行','失败原因','路径余量mm','目标余量mm','目标附近障碍'],[[r['state'],r.get('role','occupant'),r['width_mm'],r['name'],r.get('failure_kind') or '',r.get('standing_feasible'),r['status'],r.get('margins',{}).get('path_clearance_mm'),r.get('margins',{}).get('target_reserve_mm'),'、'.join(r.get('near_target_obstacles',[]))] for r in U['routes'] if not r['reachable']])
 table('路线宽度汇总.csv',['宽度','适用记录全通过','适用记录数','失败记录','保留记录数'],[[key,str(v.get('applied')),v.get('applicable_record_count'),'；'.join(v.get('failures',[])),v.get('records_retained')] for key,v in (U.get('route_summaries') or {}).items()])
 table('本人取得路线.csv',['路线','状态','宽mm','可达','失败类型','站位可行','路径余量mm','目标余量mm','说明'],[[r.get('name',''),r.get('state',''),r.get('width_mm'),r.get('reachable'),r.get('failure_kind') or '',r.get('standing_feasible'),r.get('margins',{}).get('path_clearance_mm'),r.get('margins',{}).get('target_reserve_mm'),r.get('note','')] for r in (U.get('operator_access_routes') or [])])
 details=['# R2 核验摘要','',f'版本 `{REV}`；布局 SHA256 `{SHA}`。','', '**数据一致性、使用检查、现场条件分别报告。** 见[交付核验](../reports/delivery.json)及[校验清单](../reports/manifest.json)。','',
 f'- 固定实体冲突：{len(U["fixed_hits"])} 项，明细：'+readable_records(U['fixed_hits'])+'。',
 '- 坐便前距：'+'；'.join(n+' '+str(v['front_mm'])+'mm' for n,v in U['wc_clearances'].items())+'（概念几何，目标750／底线600）。',
 f'- 房门把手采样命中：{sum(bool(v) for v in U["door_sweep"].values())} 扇；推拉未通过：'+readable_records([n for n,v in U['sliding_sweep'].items() if v['hits'] or v['outside_samples']])+'。',
 '- 柜门／抽屉外部命中：'+readable_records(U['cabinet_motion_hits'])+'。柜内真实五金仍须深化。',
 f'- 日常500基线：{"通过概念检查" if U["routine_baseline_passed"] else "存在未通过项"}；全部状态及宽度：{"通过" if U["usage_passed"] else "未全部通过"}。',
 f'- 两燃料 Blender／GLB 独立重开：{all(v["passed"] for v in models.values())}；实际世界网格误差阈值0.1mm。',
 '- 现场条件：'+onsite['status']+'；'+'；'.join(v['label']+'：'+site_gate_summary(v['site_gates'])['status'] for v in D['fuel_variants'].values())+'。两个燃料分别判断，不自动切换。','',
  '路线分别检查500毫米单人、600毫米携篮、620毫米目标和900毫米拓展；角色与适用状态逐条保留。用精确起点、合法目标中心域和障碍临界坐标构成正交路径图，完整方形包络必须连续通过并落入目标区域。50毫米网格仅作辅助图示，不再作为可达性判定。400站位仅原地站立概念，不代替500通路。入户路线从玄关内起算；楼外搬入未核。路径余量为已发射路线的保守可放宽半径下限（含目标适配），不是连续空间最优值；目标余量为目标中心域内可再偏移半径。','',
  '宽度汇总：'+'；'.join(key+' '+('适用记录全通过' if v.get('applied') else '存在适用失败')+'（适用'+str(v.get('applicable_record_count',0))+'项，失败'+str(len(v.get('failures',[])))+'项）' for key,v in (U.get('route_summaries') or {}).items())+'。','',
  '| 状态 | 角色 | 包络mm | 功能 | 失败类型 | 站位可行 | 具体限制 | 路径余量mm | 目标余量mm | 目标附近实体 |','| --- | --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |']
 for r in U['routes']:
  if not r['reachable']:details.append(f'| {r["state"]} | {r.get("role","occupant")} | {r["width_mm"]} | {r["name"]} | {r.get("failure_kind","")} | {r.get("standing_feasible")} | {r["status"]} | {r.get("margins",{}).get("path_clearance_mm")} | {r.get("margins",{}).get("target_reserve_mm")} | {", ".join(r.get("near_target_obstacles",[]))} |')
 details+=['','### 本人取得操作站位','','本人路线仅排除本人占位后复核，不排除墙、家具或开启设备；第二人接近失败仍保留在主路线表。见[本人取得路线表](../tables/本人取得路线.csv)。']
 details+=['','## 操作与错时','','固定实体命中：'+readable_records(U['operation_fixed_hits'])+'。儿童床西侧不是必要照护边，东侧为照护入口；其余必要操作命中不能用错时掩盖。','', '必要站位未通过：'+readable_records([n for n,v in U['function_access'].items() if not v['reachable'] and v['required']])+'，见[功能站位表](../tables/功能站位.csv)。','', '共享包络需错时／避让：'+'；'.join(' / '.join(p) for p in U['time_shared'])+'。同设备重复包络不算两人并用。','', '洗烘开启只把开启部件加入路线障碍；烹饪状态将灶前操作者加入障碍后核第二人。临时晾晒、行李展开、餐椅拉出、六人及幕布放下分别核验。设备动画是600服务空间示意，非真实厂家轨迹。','', '回归覆盖旧坐便、推拉越界、行李架堵床侧、成长床目标、洗烘误判及模型依赖过期。重复与独立重建见reports/repeatability.json和reports/clean_rebuild.json，不承诺模型二进制逐字节相同。']
 write('docs/verification.md','\n'.join(details))
 def furniture_dimensions(data,name):
  v=data['furniture'][name];return '×'.join(map(str,v['box'][2:]))+'毫米，高'+str(v['height'])+'毫米'
 wall_candidate=candidate_data(next(c for c in D['candidates'] if c['id']=='wall_prep'))
 design=['# R2 设计取舍','','推荐研究：干岛＋高'+str(D['furniture']['table']['height'])+'毫米独立餐桌兼学习，原厨房西隔墙、南入口墙及旧门拟拆。阳台净深'+str(D['balcony']['net_box'][3])+'毫米，东端烹饪朝西、西端洗烘朝东，分隔及两入口可关闭；燃气、电灶并列。结构、端窗、排烟与安装条件未落实时主案受阻。所有尺寸由布局数据生成，来源与未实测状态见[尺寸来源表](../tables/尺寸来源.csv)。','','## R1 → R2','','| 专题 | 原问题 | 改进 |','| --- | --- | --- |']+['| '+' | '.join(row)+' |' for row in improvements]
 design+=['','## 完整布局比较','','干岛'+furniture_dimensions(D,'island')+'；靠南墙候选'+furniture_dimensions(wall_candidate,'wallprep')+'，与南餐椅就座重叠。两案均保留餐桌、东侧主槽／冰箱／蒸烤、玄关及阳台主研究条件。按固定冲突、必要通路、操作、收纳、拆改依次比较，保留干岛；辅助槽仅排水落实后可选。','','| 方案 | 固定冲突 | 操作命中 | 500路线 | 拆改序 |','| --- | --- | --- | ---: | ---: |']
 for c in C:design.append(f'| {c["label"]} | {len(c["fixed_hits"])}项 | '+('、'.join(c['operation_hits']) or '无')+f' | {c["single_routes_passed"]}/{c["route_count"]} | {c["cost_rank"]} |')
 design += ['','| 方案 | 数据一致性 | 500日常基线（含单卫流程） | 全状态全宽度使用 | 现场条件 |','| --- | --- | --- | --- | --- |']
 for c in C:
  usage=read_report('reports/usage.json' if c['id']=='recommended' else 'reports/usage_'+c['id']+'.json')
  consistency=usage.get('study_review',{}).get('data_consistency_passed',True)
  site=candidate_site_summary(c)
  design.append('| '+' | '.join([c['label'],'通过' if consistency else '未通过','通过概念检查' if usage['routine_baseline_passed'] else '存在失败','通过' if usage['usage_passed'] else '存在失败',site['status']])+' |')
 design += ['','## 单卫候选集中比较（v1 / v2 / v3）','','| 候选 | 数据一致性 | 500必要流程 | 600/620放篮 | 五条620局部 | 保守余量mm | 移动量mm | 失败步骤/条件 |','| --- | --- | --- | --- | ---: | ---: | ---: | --- |']
 for c in C:
  if c['id'] not in ('single_bath_utility','single_bath_utility_v2','single_bath_utility_v3'):continue
  usage=read_report('reports/usage_'+c['id']+'.json');r=usage['study_review'];flow=workflow_data(r);metrics=r.get('candidate_metrics') or {};static=metrics.get('static') or {};score=metrics.get('score') or {}
  failed_steps='；'.join(s.get('step','') for w in flow.get('workflows',[]) for s in w.get('steps',[]) if not s.get('passed') and s.get('required',True)) or '无'
  baskets=r.get('basket_summary') or {}
  basket_text=(str(baskets.get('by_width',{}).get('600',0))+'/'+str(baskets.get('by_width',{}).get('620',0))+'档') if baskets else '未记录'
  site=candidate_site_summary(next(x for x in D['candidates'] if x['id']==c['id']))
  if site['blocked_by']:failed_steps+='；现场不成立：'+'、'.join(site['blocked_by'])
  elif site['pending']:failed_steps+='；现场待核：'+'、'.join(site['pending'])
  design.append('| '+' | '.join([c['label'],'通过' if r.get('data_consistency_passed') else '未通过','通过' if flow.get('passed') else '存在失败',basket_text,str(score.get('passed_620_count','未记录'))+'/5',str(score.get('conservative_margin_mm','未记录')),str(static.get('move_abs_mm','未记录')),failed_steps])+' |')
 design += ['','v1为原始整体重分，v2为湿区入口微调，v3为采用搜索结果后的独立候选；三者均不覆盖R2推荐。移动量：v1、v2相对v1，v3相对v2。错时顺序、完整步骤与证据见各候选页及[核验清单](../reports/manifest.json)。']
 growth=candidate_data(next(c for c in D['candidates'] if c['id']=='A_growth'))
 design += ['', '## 逐室使用', '', 'B床架'+furniture_dimensions(D,'bedB')+'，床垫'+str(D['furniture']['bedB']['mattress'])+'毫米。衣柜'+furniture_dimensions(D,'wardB')+'；日常挂衣、床品及季节性收纳分别计容量，床头抽屉单列。实际床尾与侧边使用余量见图表并须实测。', '', 'A床架'+furniture_dimensions(D,'bedA')+'。成长候选床架'+furniture_dimensions(growth,'bedA')+'、学习桌'+furniture_dimensions(growth,'deskA')+'；照护、拉椅、活动及窗路一起核，西床侧不作为必要照护边。', '', 'C床架'+furniture_dimensions(D,'bedC')+'。行李床下收起与床尾展开分状态，与取衣及床尾操作错时；站位和连续包络路线分别报告。', '', '两卫淋浴：'+furniture_dimensions(D,'showerA')+' / '+furniture_dimensions(D,'showerB')+'。坐便朝西，前方、两侧和擦洗分别核验；坑距、排污迁移、地漏、防水与隔断五金仍待核。', '', '入口储物'+furniture_dimensions(D,'storage')+'，深处不可达空间不计容量。鞋柜'+furniture_dimensions(D,'shoe')+'按鞋层板与正面挂钩计，普通横挂容量不计。', '', '卷幕、窗路、咖啡柜学习用品与电源位置见尺寸来源及操作图表；眼点、投射比和使用姿势须试验。', '', '## 阳台及回退', '', '长边连续设备深度'+str(D['furniture']['laundry']['box'][2])+'毫米时，概念通道为'+str(D['balcony']['net_box'][3]-D['furniture']['laundry']['box'][2])+'毫米，不采用连续排满。端窗不燃内衬、支承、防水保温、排烟接管与检修均待专业确认。燃气和电灶分别核条件，不默认外立面直排。', '', '回退保留原厨房附近灶与关闭隔墙，撤岛、冰箱及高柜回原区；其错时和专业条件另列，不替代主方向。', '', '暖白、木色、少量绿色。模型保留材质、灯光、相机和概念动画，不执行三维渲染，不供施工或下单。']
 write('docs/design.md','\n'.join(design))
 ml=' · '.join(f'[{v["label"]} Blender](model/157furnish_R2_{f}.blend) / [GLB](model/157furnish_R2_{f}.glb)' for f,v in D['fuel_variants'].items())
 write('README.md',f'''# 157furnish · R2

三房两卫、客餐厨一体化及阳台迁灶条件研究。[原单卫候选](docs/single-bath.md)、[入口微调v2候选](docs/single-bath-single_bath_utility_v2.md)与[采用搜索结果的v3候选](docs/single-bath-single_bath_utility_v3.md)独立保留，集中比较见[单卫候选比较](docs/single-bath-comparison.md)。R2继续推荐。先打开[离线方案册](docs/方案册.html)、[设计取舍](docs/design.md)、[核验摘要](docs/verification.md)及[现场条件](docs/constraints.md)。

- {len(I)}张可编辑SVG及同源PNG：[图纸](drawings/svg)，按实际内容编索引。
- {ml}。
- [表格](tables)、[唯一布局源](data/layout.json)、[接手重建](docs/handoff.md)。R1保留于Git历史，原始概念边界存layout.original。

数据一致性、使用检查与现场条件分别判断。500毫米单人、600毫米携篮、620毫米目标和900毫米拓展逐项披露失败；两个燃料均附条件，未锁定。未实测参数明确来源及状态，不供施工或下单。未执行三维渲染，原照片和参考项目保持原样。

布局 SHA256：`{SHA}`。
''')
 write('docs/handoff.md','''# 接手与独立重建

唯一坐标源data/layout.json，毫米、X东Y北Z上，模型除1000转米。original保留R1原始概念边界，edges/furniture为R2，fuel_variants并列燃料；candidates补丁同时变更家具、操作和目标区域，states为使用状态。候选不能覆盖推荐。

```powershell
python scripts/rebuild.py --blender D:/Users/11171344/blender/blender.exe --repeat
python scripts/verify_clean_rebuild.py --blender D:/Users/11171344/blender/blender.exe
python scripts/validate_delivery.py
python scripts/validate_delivery.py --check
```

依赖Python、requirements.txt内Pillow/NumPy、Blender及中文msyh.ttc。无网络与兄弟参考项目依赖。顺序：回归、使用检查（含single_bath_v3_search.py搜索与single_bath_basket.py放篮流程）、两燃料模型及独立重开Blender/GLB、二维图表、文档、交付核验。clean_rebuild仅复制scripts、data、requirements及原照片至本项目reports隔离目录，检查绝对路径后清理。

重复构建比较SVG/PNG/CSV/文档及实际模型投影快照，不承诺二进制逐字节相同。投影校验包含build_model.py、verify_model.py、common.py及cabinet_geometry.py依赖，绑定全源指纹与分阶段环境指纹（宿主与Blender分别记录，python -O不算环境变化），过期拒绝。所有修改后须全量rebuild；不手改生成产物。保留使用失败与现场条件，不能用一致性通过覆盖使用失败。仍禁止三维渲染。

FURNISH_FUEL选择燃料，正常重建自动生成两套。Blender保留材质、灯光、7相机、动画及隐藏Inspection_Envelopes/Ceilings/Dining_6_extra。帧1关闭、90开启，柜门转动、推拉分轨、抽屉450、设备面板600为概念服务空间，非厂家轨迹。GLB四人静态实体不含六人加椅、检查层和顶棚。模型验证临时启用隐藏层，不另存；读取实际网格世界包围盒，不复制JSON冒充验证。

禁止三维渲染。门窗五金、柜内板件、支承节点需厂家深化。原图只用于尺寸链与拓扑，照片不加工，不以像素冒充实测。北京40N/116.5E、图示北仅研究假设；165cm主厨为继承参数。没有其他可靠身高、预算或产品型号。模型与操作演示均不供施工或下单。
''')
 write('AGENTS.md','''# 接手约定

先读README.md、docs/handoff.md及docs/constraints.md。唯一布局坐标源data/layout.json，所有生成毫米转米。不得修改兄弟参考项目。不得执行三维渲染。原始照片保持原样。

所有未实测尺寸须标明来源与状态；禁止按照片像素冒充实测或按项目名推算面积。候选不得覆盖推荐状态，过期模型投影必须拒绝。

修改后运行scripts/rebuild.py全量核验。保留失败与现场条件；数据一致性、使用检查和专业/现场核实分别报告。读图与操作演示仅概念，不生成施工或下单承诺。
''')
 write('docs/drawing-visual-review.md','''# 二维图面复核

R2使用中文微软雅黑，SVG/PNG共用二维原语与裁剪范围。总图编号、逐室中文名称对应家具表；使用1000mm比例尺，不能按屏幕物理尺寸下单。

重点抽查推荐总图、两卫、阳台燃料、端窗高度关系、拆改、柜体和水电，检查中文、说明边界和标注避让。本地链接和SVG实际坐标由交付核验检查。两引擎字体基线可能不同，不作逐像素相同声明。没有执行三维渲染。
''')
 page=(ROOT/'docs/方案册.html').read_text(encoding='utf-8');links=''.join(f'<li><a href="../tables/{html.escape(p.name)}">{html.escape(p.name)}</a></li>' for p in sorted((ROOT/'tables').glob('*.csv')))
 page=re.sub(r'<h2>表格</h2><ul>.*?</ul>','<h2>表格</h2><ul>'+links+'</ul>',page,flags=re.S).replace('三房两卫 · 可关闭厨房 · 无水岛台 · 两处淋浴','三房两卫 · 客餐厨一体 · 阳台两燃料并列条件案').replace('固定实体及500单人基线通过不等于全部使用通过','数据一致性通过不等于使用通过')
 intro='<section><p><a href="single-bath.md">新增单卫＋家政整体重分候选：二维图、使用核验及现场条件</a>；<a href="single-bath-comparison.md">v1/v2/v3集中比较</a>；R2推荐与模型保持独立。</p><h2>R1 → R2 改进</h2><table><tr><th>专题</th><th>R1</th><th>R2</th></tr>'+''.join('<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in row)+'</tr>' for row in improvements)+'</table><p>固定实体冲突 '+str(len(U['fixed_hits']))+' 项；日常500基线'+('通过概念检查' if U['routine_baseline_passed'] else '存在未通过项')+'；全状态使用'+('通过' if U['usage_passed'] else '未全部通过')+'；现场条件见状态表。</p>'
 intro+='<p>现场条件：'+onsite['status']+'；必要待核 '+('、'.join(onsite['pending']) if onsite['pending'] else '无')+'；不成立 '+('、'.join(onsite['blocked_by']) if onsite['blocked_by'] else '无')+'。</p>'
 intro+=''.join(f'<p>{v["label"]}：<a href="../model/157furnish_R2_{f}.blend">Blender</a> · <a href="../model/157furnish_R2_{f}.glb">GLB</a>；'+html.escape('、'.join(v['requirements']))+'</p>' for f,v in D['fuel_variants'].items())+'</section>'
 page=page.replace('<details>',intro+'<details>',1).replace('li{margin:5px}','li{margin:5px}td,th{border:1px solid #bbc7b8;padding:10px;text-align:left}table{border-collapse:collapse;width:100%}figure#06-single-demolition{break-before:page}')
 (ROOT/'docs/方案册.html').write_text(page,encoding='utf-8');print('DOCS_COMPLETE')
if __name__=='__main__':main()
