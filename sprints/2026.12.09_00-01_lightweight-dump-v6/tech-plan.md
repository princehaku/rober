# v6轻量加固 Implementation Plan

> **For agentic workers:** 按已分工子agent执行与复验。项目授权技术方案完成后自动实施，用户本轮明确要求更新模型。

**Goal:** 在已有接口和装载空间下，减少完整装机套件的估计用料，并以实际筋/截面证据完成局部加固。

**Architecture:** 独立v6目录保留v5作冻结基线；Hardware owner修改三大件与相关验证，Software owner提供同设置离线切片比较，顾问只读核关键截面和最终证据。

**Tech Stack:** OpenSCAD、Python/trimesh、官方Bambu Studio离线CLI；PETG/X2D主喷嘴0.4预算。

**Spec:** [prd.md](prd.md)。状态：方案完成，立即进入实施；具体非接口尺寸由Hardware owner依据截面和切片反馈迭代。

## Owner与文件范围

1. `x2d_cad`：新`docs/hardware/cad/x2d_lightweight_v6/`主源、网格/导出/结构比较、BOM/README/图/ZIP，独占`printed_bom.json`及本轮`tech-done.md`。可更新v5 README顶部、实车方案顶部、vendor索引当前机械入口；旧制造源/证据/ZIP冻结。
2. `slice_material`：独占新目录内`slice_compare.py`、`slicing_profiles/**`、`exports/slicing_*.json`及必要小日志、`docs/vendor/bambu_x2d/SLICING_REFERENCE.md`。不改CAD/export/README/BOM；官方工具留本机忽略目录，不能入Git。
3. `x2d_review`：只读独立截面、切片边界和交付复核，TEMP小探针可用，不修改仓库。
4. 根节点：其余五阶段sprint文档、范围和验收；不写产品代码或运行实现/测试命令。

工作树`C:/Users/haku/.codex/worktrees/lightweight-dump-v6/rober`、分支`codex/lightweight-dump-v6`。E:/rober三个无关目录、其他工作树及软件/电气/OKR比例不动。两位实现owner文件不重叠，不回滚对方改动。

## 设计约束与路径

- 主斗160×150×50装载预算、内载面/后坡/导流面连续，薄化不侵占容量。外筋/边框连入底部或端部节点，新增过渡不得挂袋。
- A/B/P、35装机实体、四SKU、1.6短牙台/360°环、后耳6/U座2.75、上下套/帽/轴向间隙、前托/40止挡、小PCB托和传感器预算保持。齿形/螺纹不重新设计。
- 冻结选型：保留原16×10外主梁、44 mm下座到两主梁桥及全部关键节点，放弃细I梁整条替换。首轮底座非节点通窗被真实切片否决：体积虽降4.69%，料却增加0.2753g；恢复v5完整底座制造几何/原STL，不扩大孔或削至更薄横梁。斗内面不变，从背面形成2 mm连续皮、2.4 mm外肋约24–30 mm格距，节点/边框保原厚度，底肋下伸不超过2 mm且避开托面/驱动，坡壳可2.4 mm并保原三承托筋；雷达台3 mm骨架/横脊、原5 mm槽条和双4 mm支撑筋连接。实际局部尺寸允许为守护截面/接触/切片反馈调整。
- 梁和窗口过渡必须同时记录两向和成对指标。不得只按单梁竖I上升得出全框加固。
- 下根实截面A/S至少52.457/114.656，后根至少139.897/543.646，侧框原切面板外I至少279.712（用v5原精度与小数公差判定）。新口袋/筋根/槽座过渡再取最小截面，节点不可仅共面相接。
- 新梁材料减量若削弱整体某方向，必须报告并优先调整，不把指标兑换成材料安全系数。下眼1.8中央韧带与两侧绕行路径不削弱。
- 实施期截面反例：首稿薄皮浅筋的两处整斗U形竖I/S约下降20%，局部T条带的I虽升而最小S下降，不能据此称整斗加固。须将底筋正搭接完整边带，并增加实际帽型横筋/连续顶边带，优先恢复主竖向U截面I/S，再量化横向/扭转代价。允许为有效补强少省几克，5%属于本轮设想，不凌驾用户结构要求。
- 估计用料比较不得改变两版墙数、填充、支持或朝向以制造收益。目标按PRD，未达到先迭代几何；无切片时仅报几何，不报已节省克重。

## 软件接口

Hardware输出`printed_bom.json`：`{total_entities:35,parts:[{id:"base",path:"new_parts/base.stl",quantity:1},...]}`。只计装机指定d7×8、board_clip×4、打印止推片washer×2等，试片和其余衬片不计。STL路径沿用v5目录习惯，导出清单为输入哈希来源。

Software消费两版根目录、数量表与正式导出网格，输出`slicing_comparison.json`：工具版本/配置哈希、每件输入/朝向/数量、模型/支持/附着估计与总量、缓存与重切说明、误差/未知边界。未变件可按STL+解析配置+工具版本共同指纹复用，不按文件名猜相同。

切片工具可行性已跑通：官方BambuStudio 2.9.2.65，X2D0.4/0.20 Standard/Generic PETG预设；TEMP雷达件真实切片退出0。固定6墙、6顶底、0.2 mm、15%gyroid、自动普通支持仅从床起、5 mm外brim、Textured PEI作为本轮比较输入，非用户实机最优预设。首测v5雷达件含支持约110.407g，支持量可能很大。主要比较先保持两版相同朝向；若优化交付打印朝向，须额外给两版同优化朝向的对照，将几何收益和朝向收益分开，不把相机/模型旋转混称结构减重。不能调用自动orient制造不可复现差异。

## Review Focus

- 减料截面看似竖向更好但横向/成对I或节点变差：同位置实STL切片、双向/成对指标与过渡点检。
- 外筋堵驱动、双母工具、整斗装入或PCB抽出：变化件用真实几何运动/装入检查，不给整块接口豁免。
- 连续壳被挖穿或支持困在盲腔：承托面/最薄线守护、网格与切片支持分项/朝向记录。
- STL减量但6墙/支撑让耗材反增：固定配置真实切片、支持/附着纳总量；配置不一致应拒绝对比。
- 减轻前部/低部改变恢复矩：沿用货物包络和内力抵消，分组几何CG/质量敏感性单列，不能宣称必稳。

## 执行与验收

- [x] 1. Hardware把v5关键面和节点写为守护条件/反例，在TEMP可行性基础上实现最小变化，先出三大件与整车预览供窄review。
- [x] 2. Software跑通官方X2D/PETG切片基线，归档工具/预设来源；所有设置显式解析，禁止自动orient。双方同步数量表与文件接口。
- [x] 3. Hardware实际导出变化件并做截面/连续性/网格/装配检查；未变件按原字节和依赖证明复用，保持v5不变。
- [x] 4. Software对全部装机数量给同设置总量，变化件重切；Hardware根据对比修不省料或支撑不可取的设计，再只复验受影响项。
- [x] 5. 冻结源与全部验证/图/ZIP/配置，顾问独立核；Hardware写tech-done，根节点按顺序验收/复盘；交付owner随后执行限定提交发布并读回核验。

Windows命令入口（由对应owner运行，工具仅绝对路径，避免已知junction启动失败）：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_lightweight_v6/verify.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_lightweight_v6/drive_verify.py
python -B docs/hardware/cad/x2d_lightweight_v6/export.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_lightweight_v6/structural_check.py
python -B docs/hardware/cad/x2d_lightweight_v6/slice_compare.py --slicer <官方便携exe绝对路径> --baseline docs/hardware/cad/x2d_structural_v5 --candidate docs/hardware/cad/x2d_lightweight_v6 --quantity-map docs/hardware/cad/x2d_lightweight_v6/printed_bom.json --output docs/hardware/cad/x2d_lightweight_v6/exports/slicing_comparison.json
git diff --check
```

预期：接口数值/非法输入、真实变化件接触和装入、32类完整网格/35数量/打印范围、关键截面与负例、同设置切片比较、包内外字节/哈希/链接/中文注释>20%全部通过。实际条数按运行结果写，不沿用v5的77作为新做检查数。源冻结后任何变化都刷新受影响证据，失效缓存不得回填哈希冒充重验。

### 最终制造冻结与已验结果

制造源冻结为`5d0cb6bb…8c7a`；底座恢复v5，最终仅斗体和雷达台改变。宽翼横筋整体抬高并连续接皮，修复原限位块0.723206 mm³交集；0/20/40°邻接、0.5 mm净空及扩界整斗上装共19正常项通过，3修前控制均检出正体积。完整22项结果为`exports/contact_check.json`的`complete`。

11个横向实际截面取最弱I/S为102.666667/44，对照原底板63/42；两处主U竖向I/S分别增加1.044%/5.847%，横向I/S下降18.865%/24.315%，作为明确取舍保留。关键旧根座/侧撑不变。35实体CAD体积下降4.908%；相同切片设置、朝向及数量下总用料636.282887→609.898274 g，减少26.384613 g/4.146680%。最初5%设想为连续补强让步，实际正收益与结构守护优先。最终文件打包及留档审计仍由第5步收口。

## OKR 最低优先级核对

新鲜master `OKR.md` 4.1记录O5约85%为最低，O1/O6/O7约95%/93%/93%；旧特性分支O10约12%的口径已过时。本轮由CEO明确指定机械用料与结构，不消费O5 production evidence的既有2/2 blocker，不做网络/ROS/HIL动作，不更改任何百分比。

## 计划自检

用户双目标分别对应同设置材料量和实际局部结构证据；接口/数量/owner文件边界明确，两项可并行。真实PETG性能、N20能力与实车防翻不由几何或切片认证。本轮无待用户再次批准的实施门。
