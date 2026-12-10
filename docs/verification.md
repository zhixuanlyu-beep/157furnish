# R2 核验摘要

版本 `R2`；布局 SHA256 `b77684bfe77f06ba00d49bc48229ccb6c6cf49fae42fe9ae328b68c129256ef4`。

**数据一致性、使用检查、现场条件分别报告。** 见[交付核验](../reports/delivery.json)及[校验清单](../reports/manifest.json)。

- 固定实体冲突：0 项，明细：无。
- 坐便前距：wcB 903.0mm；wcA 1241.0mm（概念几何，目标750／底线600）。
- 房门把手采样命中：0 扇；推拉未通过：无。
- 柜门／抽屉外部命中：无。柜内真实五金仍须深化。
- 日常500基线：通过概念检查；全部状态及宽度：未全部通过。
- 两燃料 Blender／GLB 独立重开：True；实际世界网格误差阈值0.1mm。
- 现场条件：待核；阳台燃气：待核；阳台电灶：待核。两个燃料分别判断，不自动切换。

路线分别检查500毫米单人、600毫米携篮、620毫米目标和900毫米拓展；角色与适用状态逐条保留。用精确起点、合法目标中心域和障碍临界坐标构成正交路径图，完整方形包络必须连续通过并落入目标区域。50毫米网格仅作辅助图示，不再作为可达性判定。400站位仅原地站立概念，不代替500通路。入户路线从玄关内起算；楼外搬入未核。路径余量为已发射路线的保守可放宽半径下限（含目标适配），不是连续空间最优值；目标余量为目标中心域内可再偏移半径。

宽度汇总：500_mm 存在适用失败（适用128项，失败5项）；600_mm 存在适用失败（适用128项，失败39项）；620_mm 存在适用失败（适用128项，失败48项）；900_mm 存在适用失败（适用128项，失败121项）。

| 状态 | 角色 | 包络mm | 功能 | 失败类型 | 站位可行 | 具体限制 | 路径余量mm | 目标余量mm | 目标附近实体 |
| --- | --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| normal4 | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| normal4 | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| normal4 | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| normal4 | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| normal4 | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| normal4 | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| normal4 | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| normal4 | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| normal4 | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| normal4 | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| normal4 | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| normal4 | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| normal4 | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| normal4 | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| normal4 | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| normal4 | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| normal4 | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal4 | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| normal4 | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| normal4 | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| normal4 | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| normal4 | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal4 | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| normal4 | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 500 | 就餐 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 175.0 | store_e_0, store_e_end, table, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 500 | 岛台至餐桌 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 175.0 | store_e_0, store_e_end, table, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| normal6 | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| normal6 | occupant | 600 | 就餐 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 125.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| normal6 | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| normal6 | occupant | 600 | 岛台至餐桌 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 125.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 600 | 储物取物 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 50.0 | bath_north_end, store_e_0, store_e_end, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| normal6 | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| normal6 | occupant | 620 | 就餐 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 115.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| normal6 | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| normal6 | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| normal6 | occupant | 620 | 岛台至餐桌 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 115.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 620 | 储物取物 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 40.0 | bath_north_end, store_e_0, store_e_end, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| normal6 | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| normal6 | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| normal6 | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| normal6 | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| normal6 | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| normal6 | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| normal6 | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| normal6 | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| normal6 | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| normal6 | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| normal6 | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| normal6 | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| normal6 | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, six_w, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| chairs_pulled | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| chairs_pulled | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| chairs_pulled | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| chairs_pulled | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| chairs_pulled | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| chairs_pulled | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| chairs_pulled | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| chairs_pulled | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| chairs_pulled | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| chairs_pulled | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| chairs_pulled | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| chairs_pulled | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| chairs_pulled | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| chairs_pulled | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| chairs_pulled | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| chairs_pulled | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| chairs_pulled | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| chairs_pulled | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| chairs_pulled | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| chairs_pulled | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| chairs_pulled | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| chairs_pulled | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| chairs_pulled | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| chairs_pulled | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| laundry_open | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| laundry_open | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| laundry_open | carrier | 600 | 洗烘 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | north_balcony_0_sill, laundry_moving |
| laundry_open | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| laundry_open | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| laundry_open | occupant | 600 | 阳台烹饪 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 150.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| laundry_open | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| laundry_open | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| laundry_open | carrier | 620 | 洗烘 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | north_balcony_0_sill, laundry_moving |
| laundry_open | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| laundry_open | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| laundry_open | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| laundry_open | occupant | 620 | 阳台烹饪 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 140.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| laundry_open | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| laundry_open | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| laundry_open | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| laundry_open | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| laundry_open | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| laundry_open | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| laundry_open | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| laundry_open | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| laundry_open | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, laundry_moving, living_balcony_parked, living_balcony_fixed |
| laundry_open | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| laundry_open | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| laundry_open | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| laundry_open | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| laundry_open | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| laundry_open | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| temporary_drying | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| temporary_drying | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| temporary_drying | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| temporary_drying | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| temporary_drying | occupant | 600 | 阳台烹饪 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 150.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| temporary_drying | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| temporary_drying | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| temporary_drying | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| temporary_drying | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| temporary_drying | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| temporary_drying | occupant | 620 | 阳台烹饪 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 140.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| temporary_drying | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| temporary_drying | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| temporary_drying | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| temporary_drying | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| temporary_drying | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| temporary_drying | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| temporary_drying | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| temporary_drying | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| temporary_drying | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, drying, living_balcony_parked, living_balcony_fixed |
| temporary_drying | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| temporary_drying | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| temporary_drying | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| temporary_drying | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| temporary_drying | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| temporary_drying | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| cooking | second_person | 500 | 阳台烹饪 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 200.0 | north_balcony_0_sill, balcony_s_1, hob, cook, kitchen_balcony_jamb1 |
| cooking | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| cooking | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| cooking | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| cooking | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| cooking | second_person | 600 | 阳台烹饪 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 150.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, cook, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| cooking | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| cooking | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| cooking | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| cooking | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| cooking | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| cooking | second_person | 620 | 阳台烹饪 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 140.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, cook, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked |
| cooking | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| cooking | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| cooking | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| cooking | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| cooking | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| cooking | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| cooking | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| cooking | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| cooking | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| cooking | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| cooking | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| cooking | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| cooking | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| cooking | second_person | 900 | 阳台烹饪 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, cook, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| cooking | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| luggage_open | occupant | 500 | 客房睡眠 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 5.0 | C_east_end, bedC |
| luggage_open | occupant | 500 | 客房到窗 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC |
| luggage_open | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| luggage_open | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| luggage_open | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| luggage_open | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| luggage_open | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| luggage_open | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| luggage_open | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| luggage_open | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| luggage_open | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| luggage_open | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table |
| luggage_open | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| luggage_open | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| luggage_open | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| luggage_open | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| luggage_open | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| luggage_open | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| luggage_open | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| luggage_open | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| luggage_open | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| luggage_open | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| luggage_open | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| luggage_open | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| luggage_open | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| luggage_open | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| screen_lowered | occupant | 600 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -45.0 | C_east_end, bedC, sofa |
| screen_lowered | occupant | 600 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 25.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| screen_lowered | occupant | 600 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | west_AB_0_sill, bedA, toys |
| screen_lowered | occupant | 600 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | balcony_w_0, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| screen_lowered | occupant | 620 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -55.0 | C_east_end, bedC, sofa |
| screen_lowered | occupant | 620 | 主卫 | route_blocked | True | 路线受阻：目标可站立，但完整包络无法沿连续正交路径到达 | None | 15.0 | AB_east_0, AB_east_1, wcB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked |
| screen_lowered | occupant | 620 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | west_AB_0_sill, bedA, toys |
| screen_lowered | occupant | 620 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -35.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa |
| screen_lowered | occupant | 620 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -10.0 | south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| screen_lowered | occupant | 620 | 岛台至餐桌 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 115.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| screen_lowered | occupant | 900 | 会客 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | coffee_table, screen |
| screen_lowered | occupant | 900 | 儿童睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | bedA, chairA |
| screen_lowered | occupant | 900 | 主卧睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -75.0 | AB_east_0, AB_east_1, bath_north_0, bedB, basinB, bathB_entry_jamb1, bathB_entry_jamb2, B_entry_jamb1 |
| screen_lowered | occupant | 900 | 客房睡眠 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -195.0 | C_east_end, bedC, sofa |
| screen_lowered | occupant | 900 | 主卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | AB_east_0, AB_east_1, wcB, basinB, glassB, bathB_entry_jamb1, bathB_entry_jamb2, bathB_entry_parked, bathB_entry_handle |
| screen_lowered | occupant | 900 | 公卫 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | wcA, basinA, glassA |
| screen_lowered | occupant | 900 | 备餐 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | island, sink, dishwasher, prep, fridge |
| screen_lowered | occupant | 900 | 就餐 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| screen_lowered | carrier | 900 | 洗烘 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -125.0 | north_balcony_0_sill, living_balcony_parked, living_balcony_fixed |
| screen_lowered | occupant | 900 | 儿童到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | west_AB_0, west_AB_0_sill, A_south_0, bedA, toys |
| screen_lowered | occupant | 900 | 客房到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -175.0 | balcony_w_0, balcony_w_0_sill, north_C_0_sill, north_C_end, C_east_end, balcony_s_0, bedC, sofa, laundry |
| screen_lowered | occupant | 900 | 主卧到窗 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -150.0 | south_B_0, south_B_0_sill, south_B_end, B_step_e_end, south_main_0, wardB |
| screen_lowered | occupant | 900 | 备餐至岛台 | standing_insufficient | False | 站位不足：合法目标中心域被实体或边界完全占用 | None | 25.0 | island, screen |
| screen_lowered | occupant | 900 | 岛台至餐桌 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -25.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |
| screen_lowered | occupant | 900 | 阳台烹饪 | start_blocked | True | 起点受阻：完整人体包络碰撞或越界 | None | 0.0 | north_balcony_0_sill, balcony_s_1, balcony_s_end, hob, kitchen_balcony_jamb1, kitchen_balcony_jamb2, kitchen_balcony_parked, kitchen_balcony_handle |
| screen_lowered | occupant | 900 | 储物取物 | standing_insufficient | False | 站位不足：目标区不能容纳完整方形包络 | None | -100.0 | bath_north_end, store_e_0, store_e_end, table, dining1, dining3, storage, store_entry_jamb1, store_entry_jamb2, store_entry_parked, store_entry_handle |

### 本人取得操作站位

本人路线仅排除本人占位后复核，不排除墙、家具或开启设备；第二人接近失败仍保留在主路线表。见[本人取得路线表](../tables/本人取得路线.csv)。

## 操作与错时

固定实体命中：bedA_west：west_AB_0_sill、west_AB_end。儿童床西侧不是必要照护边，东侧为照护入口；其余必要操作命中不能用错时掩盖。

必要站位未通过：无，见[功能站位表](../tables/功能站位.csv)。

共享包络需错时／避让：wardA_use / child_play；shoe_use / robot_use；shoe_use / robot_service；basinB_use / dryB；basinB_use / wcB_use；child_play / child_pull；child_play / bedA_east；dryA / wcA_use；dryB / wcB_use；bedsideB_use / bedB_west。同设备重复包络不算两人并用。

洗烘开启只把开启部件加入路线障碍；烹饪状态将灶前操作者加入障碍后核第二人。临时晾晒、行李展开、餐椅拉出、六人及幕布放下分别核验。设备动画是600服务空间示意，非真实厂家轨迹。

回归覆盖旧坐便、推拉越界、行李架堵床侧、成长床目标、洗烘误判及模型依赖过期。重复与独立重建见reports/repeatability.json和reports/clean_rebuild.json，不承诺模型二进制逐字节相同。
