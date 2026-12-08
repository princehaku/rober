# 结构稳定性专项审查

## 范围与状态

sprint_type: micro。owner x2d_cad；只读v4源/网格，新增可复算结构报告、脚本和JSON；README只加入口/结论。不改几何、四SKU、旧证据、OKR、电气或ROS。专项审查完成，实物性能保持待验。

根节点与独立review验收：数值一致性与口径复核通过，真实承载/稳定未知。

## 计划与验收

- [x] 实际STL截面/几何质心、载荷链和局部条件应力；未知材料/质量不造强度认证。
- [x] 有符号推拉、后轴侧偏分配、四柱约束与整车内力抵消；集成独立轮胎候选支撑域。
- [x] 反力/力矩守恒、等比响应和错误分配负例，未知CG与临界输入不可包装已知。
- [x] 最小实物验证顺序、哈希/AST/注释>20%/链接/diff检查。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_simple_fasteners_v4/structural_check.py
git diff --check
```

## 结果与风险

实际新增 [STRUCTURAL_REVIEW.md](../../docs/hardware/cad/x2d_simple_fasteners_v4/STRUCTURAL_REVIEW.md)、[structural_check.py](../../docs/hardware/cad/x2d_simple_fasteners_v4/structural_check.py)、[JSON](../../docs/hardware/cad/x2d_simple_fasteners_v4/exports/structural_check.json)，README仅加审查入口/结论。无CAD修改或新增采购项。

- 复算命令退出0，输出`PASS statics consistency/negative controls; geometry sections/CG extracted; capacity=unknown, real stability=unknown`。205个条件载荷姿态与力/矩守恒通过；载荷加倍、错把两后轴各半、错将执行器力作为整车外力、未知/临界CG均有反例或状态断言。
- 放平落座与刚离座分开：中部0.5 kg/前托X36/零预紧场景前托3.130 N、后轴1.774 N；离座中部28.252 N、前缘56.504 N，仅条件需求，不含自重/卡料/堵转。40°后高载荷转为−2.721 N拉力，侧偏场景可有一侧后轴拉住需求。
- 实际梁/下驱动耳/后轴根截面A分别320/36.862/98.876 mm²；指定对称工况名义轴向+弯曲正应力需求3.338/4.367/2.562 MPa。非等效强度/许用值，孔边/单搭接力偶/层向另列。薄台实厚1.6、短牙预算4.60 mm；后耳局部5.4/5.7、合壳工具井边1.1与中段3.1分开测。
- 四轮最低点候选支撑使用斜边法向；车壳前端未当支撑边。历史固定0.7 kg/货0.5 kg且忽略附件的条件CG约束：前缘Xcg≤−15.499、40°后高Xcg≥−28.041 mm。假设固定CG位于四候选最低点均值时后边仅约1.022 mm/0.0120 Nm；未套成实车余量。
- 实际29打印实体V538595.216 mm³；均匀体积几何CG的Z为78.032→102.322 mm（0→40°），未推断实际质量。复用丝杆/止推片XY原心映射已用真实bounds断言；侧框上平耳只取80 mm²一loop，下座单耳施力取实际Y8.5，修正计算口径后重跑退出0。
- 审查结果维持`structural_capacity_and_real_stability_unknown`。无PETG牌号/切片/实重/E，不给安全系数或额定承载。先做薄台/夹柱试装与空载保持，再量推杆力/称重/轮载，最后受控分级静止试载；松动、位移、轮胎卸载、裂纹、压陷、夹死或不能保持即停止定位。

## 验证范围与来源

本地vendor已读VENDOR_INDEX、Bambu/X2D与Fast-Rite/ISO4762紧固件资料和厂家车模。独立reviewer补充最低接触域/桶质心，脚本直接读本地厂家STL复算，交付不依赖TEMP。原47碰撞/28STL未重跑，原所有CAD/STL/BOM/ZIP字节保持；新脚本/JSON绑定实际输入哈希。

- simple_dump：`b01c2c6770417eccc33c2cbf62391e85ad8bd8a56290196e451221ccbe837276`
- drive_v4：`0b64546ed550fd42714e5025d9ea5406e15081641118cc4fb61318a8ca614aff`
- 原ZIP：`d65d78f90a0e18121f27a37b15884cf4c42905d777407dc88ab0273c3cf7a52a`

静态审计实际退出0：Python AST通过，中文技术注释76/375行=20.267%；23个输入SHA256与磁盘匹配，3份Markdown的24个本地链接均存在；原SCAD/驱动/ZIP哈希保持。`git diff --check`退出0。厂家低平面裁剪δ0/.05/.5/1/2的完整凸包已留JSON，表格与独立reviewer的敏感性结果一致。

- 新脚本SHA256：`4789771eca4c4005cc6acdc9ec4b02fd37247b2d565ed9f085e09c999b0d1e44`
- 新JSON SHA256：`29fbf3a476b69e0bfbd92cbf2db10c737917bb4b472f20ac1f46ebdeb62e215b`

本轮保留几何和四SKU；无明确必须改图项，真实硬件是否需加强取决于上述试验。OKR不提升完成度，专项审查为样机实测验收提供输入。原三个无关未跟踪目录保持，本轮提交范围仅限五份审查文件。

## Git交付

五文件限定暂存与`git diff --cached --check`通过，已完成中文conventional本地提交。仅尝试一次显式分支推送：

```text
git push origin HEAD:refs/heads/codex/control-status-performance
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
```

push退出1；`git rev-list --left-right --count 'HEAD...@{upstream}'`为`5 0`（ahead 5、behind 0）。失败记录仅修订本地同一提交，不再推送、不改凭据或remote。工作区只余原三个无关未跟踪目录；真实承载与稳定验证仍待实物。
