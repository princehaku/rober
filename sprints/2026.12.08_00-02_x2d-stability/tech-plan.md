# X2D 稳定性优化实施计划

**Goal:** 提供窄低斗、内收后轴、双三角雷达架及可拆四柱侧撑的可打印优化版，并与v1量化对比。

**Architecture:** 新目录独立版本，保留v1与N20原始证据。沿用未变的驱动几何，重新验证变更的斗/框/后轴/雷达与侧框；侧撑采用实体可夹装结构，避免只画接触斜杆。

**Tech Stack:** 现有OpenSCAD/Python CAD依赖、STL/PNG/GIF/ZIP；不生成未经实际切片的G-code或专用3MF。

**Spec:** [prd.md](prd.md)。需求、owner、范围、验收清楚，默认实施。

## 分工与范围

- x2d_cad独占新 `docs/hardware/cad/x2d_dump_stable_v2/`（源、verify.py、export.py、README及导出），更新v1 README顶部最新版入口、`docs/hardware/dump_as_built_plan.md` 顶部最新说明及本sprint tech-done.md。
- x2d_review只读咨询/独立计算与机械复核，TEMP可写，不覆盖产品输出；来源可发CAD owner归入新README。
- 主节点维护其余sprint阶段。旧v1源/STL、旧N20、旧生产板、历史sprint与三个既有未跟踪目录不变。

## 实施与验证

- [x] 窄低斗及后轴/外翼同步内收，保持卸料X轮廓和完整壁；实际后轴头/母/垫片模型与BOM一致。主梁宽度不缩，悬臂39→24 mm。
- [x] 雷达降15 mm且双三角支承，运输扫描余23 mm，新web实际相交检查通过。
- [x] 双柱侧框与可拆夹盖有真实孔、紧固件、关闭余量和工具路径；不新增柱顶叠层，提供夹持试片及可换V衬片。
- 用户委托按现有资料设计后，夹口采用固定大座+可换V接触衬片/薄调节片，侧框/夹盖不按每个柱径重打；衬片提供轴向定位并通过试夹选配。兼容范围仅属设计目标；不以柱中心偏移或电子预算缩小换取适配，不再要求用户先测柱。
- [x] 全行程公共包络默认/变参及9个非法输入通过；侧撑/螺丝与电子、相机、车体、驱动间隙通过；实际离散CGAL仅局部零体积端面可接触。
- [x] 新15类及复用9类STL的网格、打印朝向/范围及ZIP通过，未改驱动字节保持，打印支撑/试片顺序已说明。
- [x] 前后结构、载荷包络及全装车打印实体材料体积/世界坐标质心对比完成，独立复算一致；不作整车实际CG或载荷保证。
- [x] 同尺度对比、整车姿态/动画、主件朝向、完整ZIP及README完成，主节点视觉验收通过。限定提交及一次显式push结果由交付回执记录。

命令由CAD owner执行：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_dump_stable_v2/verify.py
python -B docs/hardware/cad/x2d_dump_stable_v2/export.py --openscad E:/rober/tools/openscad/openscad.com
git diff --check
```

验证/图像绑定新源、旧驱动和复用数学脚本哈希；ZIP逐项及CRC一致，中文注释>20%、链接/图像检查。实际切片/打印无法完成时清楚标注。旧N20未改，不重复昂贵牙形配合检查。

## Review focus

1. 斗变小后的上部负担/载荷包络是否有真实可比改善；稳定性不能只凭图好看判断。
2. 后轴内收是否仍有真实转动间隙和标准件装入位置；出口直接竖落风险保留。
3. 侧撑夹盖是否能收紧实际柱，螺丝头/母是否卡电子，相机套脚是否被挤占。
4. 三角雷达web是否干涉斗与允许物品；不能以扩大遮挡豁免通过。
5. 四柱上5 mm短牙名义叠层不被侧撑增厚；PETG夹持蠕变/柱尺寸/防松仍需实配。

## OKR最低优先级核对

OKR.md 4.1最低O10约12%。本轮为CEO指定的机械稳定性优化，提供打印试装及相对比较，未替代AMCL/Nav2/HIL，也不提升任何产品OKR比例。收口回顾该理由。
