# v7 延长底座与直立雷达支撑 Implementation Plan

> **For agentic workers:** 由已指定Hardware owner单线实现、验证、修复；按项目Tech Plan自动执行规则，方案完成即实施。

**Goal:** 将用户图中的主底座延长到雷达台下，取消大三角斜侧板，以直立中空支撑和前后双排四点连接改善局部承托路径。

**Architecture:** 新独立`x2d_upright_v7`制造版，改base及lidar_bracket两件，其他零件按依赖与字节证据复用。原前梁保留，两条外延实轨接回原框；抬高的底桥让过相机，直立箱柱接原70 mm雷达平台。

**Tech Stack:** OpenSCAD、Python/trimesh/PIL、已安装官方Bambu Studio固定配置离线CLI；PETG/X2D主喷嘴预算。

**Spec:** [prd.md](prd.md)。用户已指定延长底座/去三角架方向；下列数值为工程选择及模型预算，均未冒充厂家实物尺寸。

## Owner及文件边界

Hardware owner `upright_cad`独占新`docs/hardware/cad/x2d_upright_v7/**`及本轮`tech-done.md`，负责设计、脚本、导出、材料比较、README/采购/打印说明。可在`docs/hardware/dump_as_built_plan.md`顶部追加v7入口，在vendor索引机械节最小追加v7样机链接；默认25件减件版入口保持。根节点维护其它五阶段文件并验收。

新树`C:/Users/haku/.codex/worktrees/upright-lidar-v7/rober`，分支`codex/upright-lidar-v7`，基点84d7906。旧v6/配色/减件版全部冻结，E原7个无关文件及其它分支/工作树不动。无ROS、电气或固件改动。

## 几何与接口约定

| 项目 | 本轮采用值及理由 |
|---|---|
| 原前梁 | X71..87/Z50..60保留；不能把整梁搬到相机包络中 |
| 延长两轨 | X75..128，Y40..56及−56..−40，Z50..60；与原梁交叠12 mm，距相机侧预算8 mm |
| 可用前横连 | 实际候选采用X122..128/Y±56/Z55..60；由原Z54最小抬高1 mm，给包含口径的保守视锥留量，实际求交通过后保留 |
| 四脚孔 | X96/120、Y±48，前后24 mm、横向96 mm；四孔/螺母座均有真实承托 |
| 足垫/立边 | 足垫X90..128、两侧Y40..56/−56..−40、Z60..64；矩形立边在内缘约Y40..43/−43..−40连至桥顶，使用正体积交叠 |
| 跨相机桥 | 下表面Z66、顶Z72，中央20×26 mm通口连柱腔；让过相机预算顶Z60，保留清支撑入口 |
| 直柱 | 轴X115/Y0，外26×32 mm、壁3 mm，X102..128/Y±16，Z71.8..142.2，分别与桥和顶板实接；无旧大三角侧板 |
| 顶部 | 原70×70平台及Z145顶面保留；可加36×32矩形环领，Y不越±16，让开Y±22槽下紧固件/工具 |
| 紧固 | 继续M3×16，足垫4+有效梁7.1+厚垫0.55+厚普通母2.4=14.05 mm，最短15.65余1.60；最长/薄垫尖端Z48.10，需查真实位置侵入 |
| 打印预算 | 原base X[-116,87]，新前端128则模型长244；实际制造已采用床面Rz90，原生打印188×244×46、带双5 mm边198×254。Studio排床/实切另验，不能只凭256尺寸表通过 |

边缘圆角、桥局部框化/壁厚过渡由owner在上述承托/工具/网格守护下定；若实交发现问题允许最小调整并记录，不扩大传感器/斗/驱动布局。不能把足桥降到相机Z60顶面或削薄短牙台追求省料。

预计新增M3×16数量27、M3×30数量4、普通母35、平垫34；必须由实体位置与BOM核对后写最终值。仍35装机打印实体、32类STL。四柱58×86/M2.5约5 mm露牙、1.6薄台/工具井，A/B/P与29.364887行程、斗和相机/板托预算保持。

## 文件与命令接口

新目录采用`upright_dump.scad`主源，驱动/fasteners/joints为本地明确依赖；可保持沿用驱动文件名，但必须说明几何复用及颜色变更。脚本入口`verify.py`、`export.py`、`structural_check.py`，以及可复用或本地复制的`slice_compare.py`/`slicing_profiles`。

- `verify.py --openscad <exe>`：参数/尺寸/四点承托、螺长/BOM/不变量守护，含旧两孔方案不能通过新四点条件的实际反例。
- `export.py --openscad <exe> --parts-only`：实际新base/lidar导出；30件按明确依赖和原字节继承，32网格/主床+附着边检查。
- `structural_check.py`：旧/新实际STL截面、接触/支点/力臂、桥/柱/轨连接、固定打印件几何CG及条件载荷说明。
- `export.py --openscad <exe>`：变形邻接/工具/装配检查、整车收斗/40°及底脚特写、STL小包与完整源包及包内外字节证明。
- 材料比较保持已有CLI参数，`--baseline ../x2d_lightweight_v6 --candidate <v7> --quantity-map <v7>/printed_bom.json --output <v7>/exports/slicing_comparison.json`；不得向旧baseline目录写入。

输出路径沿用`exports/new_parts/base.stl`、`lidar_bracket.stl`及其它30类原路径；`printed_bom.json`保持`total_entities`与`parts[{id,path,quantity}]`契约。所有新source/JSON/包按真实依赖哈希冻结，局部`.gitattributes`保存Git checkout字节。

## 执行任务及验收

### 1. 新结构与早期预览

- [x] 新目录读取旧v6/配色及vendor，记录冻结输入；新增两轨、四孔与直立箱柱，删除旧大三角侧板，保其他接口。
- [x] 先以旧base/支架网格证明新四点承托条件会失败，再验证新实件支持四座、正交叠和两排孔。核箱柱多个高度的实际轮廓与桥/立边连通，防止仅画相切面。
- [x] 先出真实整车收斗/40°和底脚预览供根查看；灰结构/橙斗/黑壳，雷达圆柱仍标占位和本体锁固未定。

### 2. 实体、运动和装配

- [x] 新两件水密、正体积、单连通及X2D包络；30旧件的模块/参数依赖与STL字节证明。新零件数量及金属BOM逐实体重算。
- [x] 验新底座/直柱与相机盒、镜头、70°/50°模型视锥、线缆预算及工具间隙；采用前横连时必须包含镜头口径近场，不只查镜头实体。
- [x] 验0/20/40°斗/固定架/驱动邻接及相关扫掠。已分离的变化区可用严格包络/依赖证明复用，接近处做实际布尔；原77/22记录保原标签，不当本轮全重跑。
- [x] 检四螺丝最大头/垫/母包络、Ø8工具通路、最短杆足牙和最长杆侵入、螺母预装及整套装入；如需预装顺序写清且不增加日常手动步骤。

### 3. 截面、材料与风险

- [x] 比较关键旧根/短牙环/原主轨守护；对新轨根、孔净截面、桥及直柱取实际两向I/S、最小连接，不用理想空心截面替代开孔过渡。
- [x] 台中心对螺钉组偏心由34变7 mm，柱轴虽对台中心，四孔组中点仍X108；报告前后24/横96及真实接触面。分开单位重力/水平力系数，不能把局部力矩改善当整车外力矩消失。
- [x] 统计35实体实际CAD体积/几何CG，对新base/lidar真实同配置离线切片；其余20装机类型共同指纹缓存重验。原材料609.898 g/减4.147%属于v6，不直接沿用。朝向改变须明确，支持/附着算总耗材但不当车上配重。
- [x] 核箱柱/桥的支撑入口，报告实际支撑量与可拆性边界；不得虚构PETG许用强度/安全系数、实际雷达质量/安装孔、整车CG或已安全承载500 g。

### 4. 冻结、交付与留档

- [x] 完成README/结构比较/打印装配/BOM/采购/数量、32类STL包与完整可编辑工程包、当前验证JSON/来源/输入哈希。先冻结制造源，再更新受影响证据，不回填哈希冒充复验。
- [x] 实际渲染/图片边界/中文技术注释>20%/AST/本地链接/ZIP CRC与逐文件一致、限定暂存和`git diff --check`通过。源包额外车模不计打印类数，不包含工具、缓存或G-code。
- [x] Hardware写tech-done，根按顺序完成对照验收和复盘，并授权按用户偏好限定中文conventional提交发布。发布程序必须远端CAS非force，读回后安全ff E并核旧版本与原7无关文件；实际提交SHA与发布回读结果由交付owner在最终回复提供，避免向提交自身写入循环SHA。

Windows执行入口（工具用真实绝对路径，避免旧exe junction错误）：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_upright_v7/verify.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_upright_v7/export.py --openscad E:/rober/tools/openscad/openscad.com --parts-only
python -B docs/hardware/cad/x2d_upright_v7/structural_check.py
python -B docs/hardware/cad/x2d_upright_v7/export.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_upright_v7/slice_compare.py --slicer E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe --baseline docs/hardware/cad/x2d_lightweight_v6 --candidate docs/hardware/cad/x2d_upright_v7 --quantity-map docs/hardware/cad/x2d_upright_v7/printed_bom.json --output docs/hardware/cad/x2d_upright_v7/exports/slicing_comparison.json
git diff --check
```

若复用原slice脚本入口，允许将该条脚本路径指向冻结v6，输出仍只在v7，必须核无旧目录写入。其它CLI如因实际代码结构需小调，由owner给出等效精确命令和原因并记录。

## Review Focus

- 延长轨没有接回主梁、四孔下方悬空：实际交叠/接触范围与净截面核验。
- 加梁遮住相机或工具：实体+口径视锥、四个Ø8工具路径和装配顺序核验。
- 底座超床或孔靠边：最终STL实际朝向+双5 mm边、孔/母窝周围最小余肉核验。
- 新盒柱/桥内部困支撑或薄弱搭接：多截面/单连通/下通口与实际切片核验。
- 将局部承托改进当成全车防翻或持续N20能力：保持原条件静力和未知边界，不改变OKR百分比。

## OKR 最低优先级核对

当前master `OKR.md` 4.1快照更新时间2026-07-28，O5约85%最低，O1/O6/O7约95%/93%/93%。CEO明确指定当前机械布局，本轮不消费O5旧production evidence blocker，理由在本轮应保持；全部证据为CAD/条件计算/离线切片，无真实运动或HIL完成度上调。

## 计划自检与执行状态

用户提出的底座延长、取消大三角、直立真实承托已覆盖；对应两个改件由同一owner实现，接口/范围/命令/风险已明确。打印、镜头近场、工具、支撑和全局力矩五类缺口均有对应检查。前置两阶段已完成，本计划完成后**立即进入实施**，不再等待用户再次批准已指定方向。

实施期记录：两姿态真实OpenSCAD候选图及根部裁图已退出0，根节点已目视并向用户展示，完整制造验收仍在执行。只读顾问复核计划坐标：从X118、Ø18口径出发的70°/50°预算，在X128上沿Z53.6631；梁底Z55名义净空1.3369 mm。Ø8工具对Y43立边名义1 mm、对平台9 mm，夹紧栈14.05及露牙1.60 mm一致。该复核未替代最终实体/圆角/打印公差与实物验收。四点图另补俯视，让实际前后两排固定可读。

制造朝向修复：244×188几何预算通过，但实际Studio初次自动排床拒绝base（plate=-50）。owner将仅v7/base原生制造姿态显式绕Z转90，禁自动旋转仍保持；世界装配不变，base打印转为188×244×46。common为v7/base单独逆Rz90并使用实测native_min，v6/base基线仍R0，四孔/世界包络已再核。30类复用件与柱件姿态未因此改变。最终官方实切通过，材料比较如实说明新base原生朝向改变，采用同配置推荐朝向结果；总639.250 g，较v6增加29.352 g（4.813%）。完整证据见tech-done及制造目录报告。
