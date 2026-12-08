# v6减料与局部加固交付

## 范围与状态

sprint_type: epic。

状态：CAD/数字结构与离线切片交付完成，等待根节点最终阶段留档与限定Git交付。没有实物打印或HIL承载/防翻证明。Hardware owner x2d_cad单线实现/验证/修复；Software owner slice_material独立切片；x2d_review只读复核，根节点维护其余五阶段。全自动日常目标、0.5kg样机目标、主斗160×150×50、A/B/P及29.364887行程、紧凑板托、已有M2.5短牙及四新增SKU保持。

## 实际改动

- 新独立目录`docs/hardware/cad/x2d_lightweight_v6/`，完整主源/驱动依赖/验证与结构脚本、BOM/采购/35装机数量、32类STL、14图动图、打印及工程ZIP、结构正文与实切报告/预设。旧v5制造源/STL/ZIP冻结。
- 完整base恢复为v5原STL/原实体；16×10双外轨、44下座桥、1.6台与Ø8.6井、后耳/开顶座/轴套/双母、空间侧撑、驱动/PCB/相机等节点不削弱。
- 主斗原内面不动，从外形成2mm连续皮，2.4宽外筋28格距并正搭接厚边带/坡节点。顶沿不增高度，外缘至±80.4；u88连续14×2宽翼横筋Z−1..1直接接皮，跨全Y±72。坡壳2.4为Z向厚、法向约2.098。
- 雷达架3mm边框/十字骨架、原5mm槽条/双4mmweb及脚保持；实际接板位只在框岛和十字，不把整条上沿算接触。
- 新入口仅追加v5 README、实车安装方案与vendor索引。Software独占slice_compare.py、slicing_profiles、slicing报告及SLICING_REFERENCE；未被Hardware覆盖。
- 工作树为`C:/Users/haku/.codex/worktrees/lightweight-dump-v6/rober`、分支`codex/lightweight-dump-v6`，未改E原产品、旧三个无关目录、ROS、电气或OKR百分比。当前未commit/push。

## 实际命令与结果

环境：`PYTHONPATH=E:/rober/tools/cad-python`、`PYTHONIOENCODING=utf-8`；OpenSCAD直接使用原安装绝对路径，未用会触发Boost失败的exe junction。

| 命令 | 实际退出 / 结果 |
|---|---|
| `python -B docs/hardware/cad/x2d_lightweight_v6/verify.py --openscad E:/rober/tools/openscad/openscad.com` | 0；322姿态、默认/变参/26非法、BOM逐实体/螺长极限及足牙、未变制造证明 |
| `python -B docs/hardware/cad/x2d_lightweight_v6/drive_verify.py` | 0；默认/变参/4非法；14mm牙啮合与导向，7.635mm牙前余，1.6469mm轴端余；cargo-only前缘44.694N保持 |
| `python -B docs/hardware/cad/x2d_lightweight_v6/export.py --openscad E:/rober/tools/openscad/openscad.com --parts-only` | 0；最终两件规范化重新导出，30件逐字节复用；32网格闭合/正体积/单连通/Z0/主床+5mm边 |
| `python -B docs/hardware/cad/x2d_lightweight_v6/structural_check.py` | 0；实际两U/11横向最弱截面、节点穿线、关键根相同、35几何质心、205有符号反力与守恒、801角两侧条件CG |
| export模块`actual_checks`完整批次 | 0；22项=19正常+3修前控制，status complete；0/20/40六类邻接18+整斗扩界上装1通过；3控制正体积25.257591/23.369274/0.723206mm³ |
| `python -B docs/hardware/cad/x2d_lightweight_v6/export.py --openscad E:/rober/tools/openscad/openscad.com` | 0；同批22证据按当前依赖key复用，未再次跑旧77；最终14图动图、两ZIP完成，冻结STL字节保持 |
| Software `slice_compare.py --slicer <官方便携BambuStudio绝对路径> --baseline .../x2d_structural_v5 --candidate .../x2d_lightweight_v6 --quantity-map .../printed_bom.json --output .../exports/slicing_comparison.json` | 0；官方2.9.2.65/X2D0.4/GenericPETG，同朝向同配置，35数量实际累加，最终两变件实切，其余缓存共同指纹核验 |
| Software `slice_compare.py --self-test` | 0；9守护及实际篡改/缓存负例/期间输入变化拒绝，详见Software报告 |
| AST/技术注释/链接/哈希/ZIP及空格末次审计 | 0；6Python AST、全部12新Python/SCAD中文有意义技术注释>20%，60本地链接；逐文件字节/CRC/无缓存/当前依赖一致 |
| `git diff --check` | 0；旧制造源及旧ZIP哈希保持，原无关目录未暂存 |

原77接口保留v5标签与制造依赖证明，未冒充本轮全重跑。22项本轮实际CGAL原始记录已完成；最终export只复用同批同key，避免无变化重建。30复用STL不含两件改形斗/雷达。

## 可复算结果与取舍

- 同配置离线总估计636.282886699→609.898273662g，省26.384613037g/4.146679659%。模型520.004558→495.659081g、支撑112.946936→111.110222、附着3.331368→3.128962。斗204.594055g、雷达96.969009g、base153.277786g。没有把支撑或附着忽略；实际品牌/流量/清料/失败不包含，未连接或下发打印。
- 35实体CAD体积548501.897→521579.356mm³，降4.908377%。几何质心0°Z75.8295→73.8234、40°95.1425→92.8309mm，X也后移；均匀实体几何指标不当实重或实车CG。
- 两完整U场面u70.1/105.1：竖I160599.410→162275.978(+1.044%)、竖S4131.828→4373.412(+5.847%)；横I−18.865%/横S−24.315%，扭转与局部板格性能未认证。
- 连续横筋同28宽带，在Y±68/±40/±16.1/±15.9/±8/0共11面，实际单loop最弱I63→102.667、S42→44，A84保持；未用Y0原纵筋额外材料冒充全条最弱。原下根/后根/侧撑/双轨实截面不退。
- cargo-only最大条件推力44.694N与桶内/沿端条件CG区间均保持v5。前置雷达去料可能减少后恢复矩；未声称整车更稳。0.7kg固定质量不能补出未知CG，执行器及铰反力内力不二次当整车外推。
- 初设5%材料与8–12%CAD为本轮想定；为保主竖向截面及连续横筋接受当前4.147%/4.908%结果。用户没有硬百分比，主节点已裁定以真实双目标优先。

## 失败定位与修复

1. 初试非节点base窗CAD体积虽降，同设置切片反增约0.275g；恢复v5整个base，没有继续扩窗削薄。
2. 旧u120底横肋与驱动实穿25.25759；保护岛后扩至112，保原内面和驱动路径。
3. 首薄皮浅筋的完整U竖向约降20%、局部I升但S降；增连续外顶沿并重新设计实际横筋。
4. 旧帽翼中央遗漏原限位块，actual正体积0.723206；局部去翼虽避碰，整根最弱不成立，未交付该方案。最终整条14×2宽翼/腹统一抬1mm、直接接皮，11截面与0/20/40/0.5mm空片通过。旧96帽翼不足净空控制仍检出23.369274。
5. 外肋特写图被画布底裁，图边界守卫拒绝；只改该CLI镜头，最终图通过，不改制造字节。
6. 末次静态审计区分shebang/SCAD Customizer数值指令与技术注释，链接解析解码%20后核本地真实路径；未为通过审计改历史源或填无意义注释。

## 打包、哈希及范围

- 打印小包：`docs/hardware/cad/x2d_lightweight_v6/exports/x2d-lightweight-v6-petg-parts.zip`，36条=32STL+BOM/CSV/数量/打印说明。
- 完整工程包：`.../exports/x2d-lightweight-v6-complete-project.zip`，80条，仓库相对目录，含当前可编辑源、32STL、README/结构及实际切片报告/配置、14图动图和厂家参照车模。该车模为额外第33个STL，不当用户打印件。
- 两包CRC/逐文件哈希/包内外字节一致；`exports/static_audit.json`和`project_package_check.json`保留完成清单。
- `first.png`、`exports/first_mesh.json`、`rib_fix_evidence.json`仅精确删除本轮中间件；最终修前控制留在当前22记录，不混旧source哈希作当前通过证据。

哈希如下：

- `lightweight_dump.scad`：`5d0cb6bb31ac03d94d0c0f5a3e1450d0b78b2aff6d3ca5b495a0e364e29a8c7a`。
- `drive_v6.scad`：`a136554397ec2a1404b829014f197065912e9e4b365c4927fcc307aec1377d8b`。
- `exports/new_parts/bucket.stl`：`35c2e2cbd3901dddd0a076c7a4e3ee2e9bb6cbf0468f25e693e495bc3ffcab15`。
- `exports/new_parts/lidar_bracket.stl`：`5fb59fb30373f1b5fc642e6b70a4b8de7105698691ccd13d2b4523afe34c9cfa`。
- `exports/x2d-lightweight-v6-petg-parts.zip`：`4fa39b4da852524b6087197d6ae21bb0b0fb3a1a99ef480e80ca8ab780900554`。
- `exports/x2d-lightweight-v6-complete-project.zip`：`9b3e5e0a658b84da9e7a0774fc3d2b00a9ef9ce8bb9f2a86d0c8d80d0b69fe22`。

## 未验证与后续动作

实际PETG牌号/层向强度、局部薄皮挠曲、蠕变、防退与夹柱滑移、N20持续/堵转扭矩和失电保持、真实分组重量/CG/轮胎接地、袋子摩擦/挂袋均未知。新宽翼填合了早期帽腔；原旧窗口支撑端点0仅是局部提示，整桶12.558g支撑的实际拆除仍需逐层预览/小试片。先夹轴/螺纹/短牙/套孔与宽翼局部，再静止传动空载，随后分级试载记录；裂纹、卡涩、退转、滑移或轮胎离地时停止该级。首次试装步骤不变成日常卸料人工操作，无新增手动支脚或金属条。

根节点和顾问最终图文/包审计后统一Git交付；本owner没有提前commit/push。OKR保持原百分比，本轮由CEO明确指定机械任务，不消费原软件blocker。

## Git发布前字节守护补充

主节点完成图文对照验收，顾问最终只读核两包/32类STL/35实体/实际切片汇总，未发现阻断。Software owner发布前额外发现：`core.autocrlf=true`会把唯一LF脚本`slice_compare.py`转为CRLF，使parser SHA从`b8b1a976…1e1b19`变为`3b0ec25e…89ef9`，造成冻结证据失效。

已仅新增v6目录`.gitattributes`，使用中文说明和`* -text whitespace=cr-at-eol`保留字节并声明CR行尾。原85个文件哈希全部不变；TEMP真实`git add`和`checkout-index`在autocrlf=true下核86/86文件字节一致，原仓库`git check-attr`确认text=unset；暂存后默认空白检查将CR行尾误报，加入局部cr-at-eol声明后`git diff --cached --check`退出0。TEMP真实尾空格与文件末尾多余空行反例均退出2并报出对应错误，合法CRLF正例退出0，未关闭真实空白检查。探针位于`TEMP/rober-v6-final-git-bytes-vhk_utzg`；不改全局配置、旧v5或制造几何。source/script、STL、JSON和两ZIP保持上述原值，无需重切或重建包。新属性文件服务Git checkout，ZIP中原制造及证据字节继续有效。随后由交付owner进行限定提交、发布与E主项目安全快进，并读回核验。
