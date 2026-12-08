# X2D 一体打印翻斗实施计划

**Goal:** 把现有整车布局转为X2D的一体斗、一体底座及可拆支架打印试装版。

**Architecture:** 新目录隔离设计；读取本地厂家车体和旧N20驱动模块。采用完整可打印实体、真实孔/耳/销配合与清晰装配顺序。几何验证和STL/图像导出统一绑定源及依赖哈希。

**Tech Stack:** 现有OpenSCAD、Python CAD依赖、STL/PNG/GIF/ZIP；Bambu Studio为导入目标，不编造专用配置3MF或G-code。

**Spec:** [prd.md](prd.md)。计划完成后默认实施。

## 分工与文件范围

- CAD owner独占 `docs/hardware/cad/x2d_dump_v1/` 全部源、验证、导出和README；可更新 `docs/hardware/dump_as_built_plan.md` 及 `docs/hardware/cad/compact_dump_v2/README.md` 顶部最新入口，记录本sprint tech-done.md。
- 资料/复核 owner独占 `docs/vendor/bambu_x2d/PRINT_REFERENCE.md` 与 VENDOR_INDEX.md 末尾索引；只读复核CAD，其余源不改。
- 主节点维护pre_start/prd/tech-plan/side2side/final。保留旧N20源/导出、旧生产底板、历史sprint及三个既有未跟踪目录。无ROS/控制/电气修改。

## 任务

- [x] 核官方X2D范围与打印要求，归档资料。CAD owner确定一体件/可拆件和四柱、后轴真实接口后实施。
- [x] 实现一体斗及承力底座，后坡采用薄壳/筋和检修窗，保持闭合斗壁，取消小打印床导致的拼接。
- [x] 后轴采用真实通孔及可拆短螺栓，传感器提供通用固定界面；1.6mm薄台需要至少4.60mm有效露牙，先试片确认。
- [x] 复用N20驱动并给出来源清单；新件实际STL水密/正体积/单连通、Z0、打印床及附着边预算通过，双喷嘴交集单独记录。
- [x] 0–40°公共包络去回检查与新版后轴/斗耳五姿态CGAL完成；正常端面仅局部零体积接触可接受。保留真实载荷与落料限制。
- [x] 导出整车图、动画、打印件朝向图及完整STL ZIP；README提供PETG设置起点、试片、BOM与装配说明，明确未实际切片。
- [x] 独立复核问题修复并重验，主节点已看图验收。限定提交与显式推送由交付回执记录。

## 验收命令

CAD owner运行，根节点仅核证据：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_dump_v1/verify.py
python -B docs/hardware/cad/x2d_dump_v1/export.py --openscad E:/rober/tools/openscad/openscad.com
git diff --check
```

源/依赖哈希、ZIP逐项一致及CRC、STL连通与尺寸、图像无裁切、本地链接有效。参数有意义变更和实质非法配置必须覆盖；旧N20几何不变可复用已通过的CAD配合证据，PETG实物配合仍需试片，避免无原因重跑耗时CGAL。若实际Bambu Studio可用，可进行主喷嘴PETG排版/切片检查并另记证据；不可用则明确网格检查边界，不伪造已切片。

## Review focus

1. 新底座真能连接四根短螺杆，螺母和工具能进入；板厚/柱高/原板处理口径一致。
2. 后轴有真实转动间隙和装入路径；塑料轴/金属螺栓方案与BOM一致。
3. 大件不因支撑、裙边或双喷嘴可用区而超界，完整斗壁与卸料坡面保留。
4. 一体件减小拼接同时没有把机构封死，电机与后轴能拆装，电子检修可达。
5. 仅报告条件质量和几何检查，未知真实电机能力/总CG保持待实测。

## OKR最低优先级核对

OKR.md 4.1最低为O10约12%。本轮为CEO指定新打印机下的机械试装交付，未替代AMCL/Nav2/HIL主线，不调整任何OKR完成比例。收口时回顾该理由。
