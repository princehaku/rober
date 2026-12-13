# v7 延长底座与直立雷达支撑 · 实施完成

## 1. 状态与范围

`sprint_type: epic`。Hardware owner `upright_cad`已在隔离树完成实现、验证、失败修复及交付包；根节点已完成对照验收/收口，并授权限定Git交付。精确提交SHA、远端非force更新和E安全快进结果以交付owner回读及本轮最终回复为准，不向提交自身嵌入循环SHA。证据边界为CAD/条件几何/官方离线切片，无实物打印、带载运行或HIL证明。

工作树`C:/Users/haku/.codex/worktrees/upright-lidar-v7/rober`，分支`codex/upright-lidar-v7`，新鲜远端基点`84d790622226a562411fd29ce841b23c4bfc8f99`。未回滚他人改动。旧v6 86文件、配色13文件和默认25件版66文件清单及逐字节SHA全部保持，原E树的无关文件未操作。

已读本地来源：`AGENTS.md`、`OKR.md`、`docs/vendor/VENDOR_INDEX.md`，X2D `PRINT_REFERENCE.md`/`SLICING_REFERENCE.md`/`FASTENER_REFERENCE.md`、Orange Pi机械参考及原车厂家STL/既有孔位资料。实际打印范围和标准件极限采用本地资料；所有新增结构尺寸均明确为本轮设计预算，未猜雷达专用孔或外壳。

## 2. 实际改动

新目录`docs/hardware/cad/x2d_upright_v7/`共77文件：

- 制造源：`upright_dump.scad`、`drive_v7.scad`、`joints.scad`、`fasteners.scad`。只有base和雷达支架实体改变；驱动改显示色，30类STL沿冻结v6字节继承。
- BOM及说明：`bom.json`、`bom_tools.py`、`printed_bom.json`、`purchase.csv`、`README.md`、`PRINT_README.md`、`STRUCTURAL_REPORT.md`、`PARTS.md`，局部`.gitattributes`保护制造证据字节。
- 核验入口：`common.py`、`verify.py`、`export.py`、`structural_check.py`、`contact_check.py`、`tool_probe.scad`、`views.scad`、`slice_compare.py`和4个固定切片配置文件。
- 派生交付：32类STL、参数/BOM/网格/接触/截面/材料/朝向/图像/静态/ZIP清单JSON，实际两姿态和根部侧/俯视，打印小包、可编辑完整工程包和离线切片日志包。

范围外只在`docs/hardware/dump_as_built_plan.md`顶部、`docs/vendor/VENDOR_INDEX.md`机械段各追加v7入口；25件版仍为默认入口。旧v6、配色和减件目录未改。根维护的pre_start/prd/tech-plan独立保留。

底座新轨X75..128/Y40..56与负侧/Z50..60，12 mm接回旧梁；横连X122..128/Z55..60。四孔X96/120、Y±48，真实脚厚4/有效轨7.1，桥底66/顶72，外26×32/壁3直柱，台顶145和70 mm台保持。填实旧X81/Y±22孔；两侧矩形立边连桥，柱口20×26与桥下连通，取消大三角斜板。相机、小板托、斗、A/B/P及29.364887行程未动。

五金仍四SKU：27颗M3×16、4颗M3×30、35普通M3母、34片0.5平垫；沿用M2.5母/垫各4。新增两颗16及母垫，不新增类型。最短15.65杆配4脚+7.1轨+0.55垫+2.4母仍完整母外露1.60；最长杆薄垫尾Z48.10，Y±48对相机侧Y±32分离。薄母顶面始终贴Z52.9，不能因母厚变化留下夹紧空隙。

## 3. 验证命令与结果

环境`PYTHONPATH=E:/rober/tools/cad-python`、`PYTHONIOENCODING=utf-8`，下面命令均在新工作树执行，退出0：

```powershell
python -B docs/hardware/cad/x2d_upright_v7/verify.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_upright_v7/export.py --openscad E:/rober/tools/openscad/openscad.com --parts-only
python -B docs/hardware/cad/x2d_upright_v7/structural_check.py
python -B docs/hardware/cad/x2d_upright_v7/slice_compare.py --slicer E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe --baseline docs/hardware/cad/x2d_lightweight_v6 --candidate docs/hardware/cad/x2d_upright_v7 --quantity-map docs/hardware/cad/x2d_upright_v7/printed_bom.json --output docs/hardware/cad/x2d_upright_v7/exports/slicing_comparison.json
python -B docs/hardware/cad/x2d_upright_v7/export.py --openscad E:/rober/tools/openscad/openscad.com
git diff --check
```

关键末行输出：

```text
PASS v7 parameters / actual 27x16+4x30+35 nuts+34 washers / 4 positions / 8 fastener extremes / 6 invalid / 30-part reuse definitions
PASS world transforms /4 through holes /16 bearing rings /old scheme rejected /bridge+rails continuity /real sections /35 geometric entities
PASS changed camera/aperture FOV/cable/tools/8 hardware extremes/3 bucket booleans/continuous delta envelopes
PASS 0/40 whole vehicle + side/top four-anchor details / image edge audit
PASS complete editable CAD package /32 print +1 reference STL /CRC/all bytes
PASS v7 32 STL /35 entities /current changed contacts+sections+slice /images /two ZIPs
```

- 32网格水密、正体积、单连通，主床加双5 mm边预算通过。底座显式CAD Rz90，打印188×244×46；柱件70×112×85。base逆矩阵`[[0,1,0,-116],[-1,0,0,94],[0,0,1,50],[0,0,0,1]]`。世界base[-116,-94,50]..[128,94,96]，柱[80,-56,60]..[150,56,145]；v6基线独立R0仍止X87。四孔及16承压射线、原根剖面均正确。
- 17项本轮实体布尔：相机、含Ø18近口径的70/50视锥、候选相机后接线区、板线、四Ø8工具；8螺长/垫/母极限；斗0/20/40；+3 mm偏移视锥正控制。正常项无穿透，极限五金只在指定Z64/Z52.9面接触，正控制抓到实际穿透。
- 连续变化区证明161角度样本、0.25°步距，并加样本间导数上界：斗X≤60.40724、驱动≤68.53808，新正材料X≥75；原运动/接口保持。原77、22等历史记录保持原标签，未当成本轮重跑。
- 实际横连底55，X128视锥上缘53.66308，名义净1.33692；桥对相机顶6，轨侧8，工具对立边1/对台边9 mm。真实相机FOV、插头和工具外形仍待实配。
- 实测截面包含轨孔及母窝、桥两向、独立立边和柱过渡。单轨孔处A119.04/S弱向182.865；一侧立边A78/S弱向39；局部桥A156/S弱向156；健康柱A312/I29536、41704。报告对分离路径不假定组合梁效率，不给PETG许用强度或安全系数。
- 支架设备轴对螺钉组仍有7 mm偏心，单位质量重力矩由0.333426降为0.068647 N·m/kg，水平力系数0.105 N·m/N仍在。局部改善不能替代整车倾覆计算。
- 实际35实体CAD体积554087.791 mm³，比v6增32508.435（6.233%）。均匀体积CG仅为几何指标，不含真实底盘/设备/垃圾质量。
- 新两变件官方实切成功，20装机未变类型以共同配置/STL指纹缓存重新解析。v7总639.250294 g，对v6 609.898274增29.352020（4.812609%）。模型524.643957/支撑111.259227/附着3.347076。底座166.561615、柱113.037201 g；柱支撑59.660905 g，需预览和试拆。
- AST、本地CAD/Markdown链接、技术中文注释比例均通过。比例按非空物理行，均>20%；shebang解释器声明单列，切片解析协议/代码未因翻译改变。切片脚本和4配置保持既有解析契约，未改工具或边沿降低标准。
- 最终只读依赖抽核`joints.scad`与冻结v6逐字节相同，SHA `7f0ab0f1f607e2b4afb7af0d21d7774de7245bc05f836ddef0116b9d9e342b5d`；驱动几何除显示颜色归一后一致，实际新两STL在最终包装中未再重导。
- 小包32STL、完整工程包32打印STL+1厂家参照STL，CRC和逐文件字节校验通过。工程CAD本地依赖可编辑；数值复算明确需要完整仓库历史数学定义。

未暂存新目录另以`git diff --no-index --check <TEMP空目录> <v7目录>`覆盖空白检查，输出和错误均为空；差异退出1仅代表新文件存在。最后逐项读回当前报告/脚本/接触缓存几何key/工程包字节和旧目录冻结清单均通过，防止`git diff --check`只检查tracked文件遗漏新目录。

只读顾问`palette_delivery`独立TEMP核验四孔、射线、世界坐标、实际横连及工具净空，通过；Rz90后再次独立推导两版逆矩阵，并确认v6未被误旋。其证据作为交叉核对，未替代上述本轮检查。

## 4. 失败定位与修复

1. X剖面二维坐标为Y/Z，单轨负侧初版选择器错取Z，改用Y；连到横梁的截面只报整体，不强行拆成两轨。结构重跑通过。
2. 244×188原生朝向虽满足256主床加双5边几何预算，官方CLI返回plate−50“没有完全在盘内的对象”。CAD显式Rz90为188×244后同设定成功；禁止自动rotate，未改边沿/支撑。官方解析配置`printable_area`为0..256，`extruder_printable_area`分别0..256和X20.5..256，`filament_map=[1]`；排床内部原因未核明，未宣称误选喷头。错误与最终正式STL/实切hash见`orientation_evidence.json`。
3. 镜头局部只筛已有顶点会漏掉大横梁中央；trimesh便捷裁切又依赖未安装SciPy，改为纯NumPy逐三角面半空间裁切，取实际底55。正常实体布尔原已通过；不改变几何，只刷新受影响后处理。
4. 首次包装前静态链接发现README目标ZIP尚未生成，改先形成两包、再审链接并重包纳最终审计；shebang识别为解释器声明，全部技术注释有中文。最终全流程退出0。

制造源最终SHA `b954f69258e69b4133d8b122ceb5fee4dcf71191a24b7648828c69f07d9ca738`；底座STL `a02552b4ecb254a8eec06162f6cd5da7b1ac9ea3950322e380499f9549089841`；柱件 `4a184bf910a518b0b9bf2db615db7077cfbd3f0c1edc2368cfc3165f005f37ef`。最终包SHA见当前`project_package_check.json`/`export_check.json`，避免重复手写与后续包装时间戳混淆。

## 5. 未验证与下一步

真实雷达型号、质量、壳体安装及本体防脱尚未确定；Ø65×40占位和通用槽不能作为可靠固定接口。PETG实际印件的支撑拆除、层间性能、3 mm立边/6 mm桥、预紧/蠕变、现有铜柱截面和约5 mm露牙、实际相机/端口/工具均需试配。N20 3V60RPM的持续带载、传动效率和失电保持未知；700 g历史车重不足以确定加装后整车CG及500 g卸料防翻。没有新增日常手动支脚步骤，也没有下发打印或机器人动作。

根节点对照验收及阶段收口已完成，接续限定Git发布与E同步；真实打印先试片和支撑拆除/空载动作，再分级载荷实测。CEO已明确本轮机械优先级，因此本轮不处理最低O5约85%的旧production evidence blocker，OKR数字不因CAD/离线切片上调。
