# v6：减料与局部加固 / X2D PETG

保留160×150×50mm主斗、四壁/固定后坡、全自动日常流程和紧凑Orange Pi托。底座、柱顶、耳根、空间侧撑和传动按v5原件保留；材料集中从斗背面和雷达台去除，再补连续顶沿与宽翼横筋。**可打印试装；实际PETG承载、防翻、N20带载及断电保持均未认证。**

[完整可编辑工程包](exports/x2d-lightweight-v6-complete-project.zip) · [32类STL打印小包](exports/x2d-lightweight-v6-petg-parts.zip) · [主源](lightweight_dump.scad) · [驱动源](drive_v6.scad) · [装机数量](printed_bom.json) · [采购CSV](purchase.csv) · [结构与用料比较](STRUCTURAL_REPORT.md) · [打印/装配说明](PRINT_README.md)

![收斗与40°整车](exports/overview.png)

## 实际改变与代价

- **底座完整保留**：16×10外轨、44mm下座桥、1.6短牙台/Ø8.6井、后耳/U座和关键节点没有减料。非节点通窗初试令同设置切片材料增加0.275g，已全部恢复。
- **斗连续薄皮**：外侧口袋保2mm连续皮、内底仍Z3，2.4宽外筋28mm格距，端部正搭接旧厚边带/坡节点。后坡2.4为Z向厚，法向约2.098mm；承托内面不动、无漏口。
- **真实补强**：顶沿Z47..50外伸到Y±80.4，仍在原耳±85外包络内；中横筋u88的14×2宽翼Z−1..1整条接皮，11处横向采样最弱I/S均超过同28宽原底板。两处完整U竖向I/S恢复并超过v5。**完整U横向I/S仍下降，扭转与薄皮局部性能未认证。**
- **雷达骨架台**：3mm边框/十字骨架，原5mm长槽带、双4mmweb和脚保持。web通过边框岛与十字实连；不把未接板的整条上沿算承压面积。

![v5与v6同视角](exports/comparison.png)
![斗外筋与连续横筋](exports/material_detail.png)

## 同设置离线实切

官方Bambu Studio2.9.2.65，X2D0.4/Generic PETG、0.2mm、6墙6顶底、15%gyroid、床面normal支撑、5mm brim、Textured PEI。两版沿用原STL朝向，排床仅平移，逐输出3MF核单位旋转。22类按35实体累计；30类未变STL逐字节复用，变化件按最终字节重切。

| 估计材料 / g | v5 | v6 |
|---|---:|---:|
| 模型 | 520.005 | 495.659 |
| 支撑 | 112.947 | 111.110 |
| 附着 | 3.331 | 3.129 |
| 总量 | **636.283** | **609.898** |

同口径省 **26.385g / 4.147%**。35实体CAD实心几何体积548501.897→521579.356mm³（-4.908%）；它与填充、支撑后的切片克数分别报告，均不充当实物称重。前期目标5%为结构守护让步；最终连续补强后的当前结果如上。

[切片完整数据](exports/slicing_comparison.json) · [官方工具/配置依据](../../../vendor/bambu_x2d/SLICING_REFERENCE.md) · [支撑局部检查](exports/slicing_support_review.json)。最后连续宽翼消除了早期帽腔，旧坐标窗支撑端点0；整斗仍有约12.558g支撑，拆除和表面质量须试打，端点扫描不能认证可拆性。没有G-code交付、连接打印机或发送任务。

## 安装与打印

32类STL包含22类装机件、10类试片/备用档；装机35实体以[数量JSON](printed_bom.json)为准。压片4、选定d7衬片8、打印止推washer2、后筒/后帽各2；其它装机件各1。五档衬片只选一档，不叠装。所有件原朝向/毫米/Z0，不缩放，X2D主床另核5mm附着边。

先打夹轴/螺纹/柱夹/铰套试片，再试传动空载，最后打印大斗。宽翼局部可在Studio中裁u74..102、沿Y约20mm保留原朝向先试外肋支撑及层间连接；裁片不计装机BOM。详见[完整打印装配次序](PRINT_README.md)。这些属于首次试装，日常卸料仍以全自动为目标。

四新增SKU保持：M3×16装机25/建议28，M3×30装机4/建议7，普通M3母33/建议39，0.5mmM3平垫32/建议42。原M2.5母垫各4沿用。后轴/上下铰通过定距套绕过动耳锁紧、双普通母对锁；不能将螺母松放当自由转轴，也不认证防松寿命。

原上板由底座替换，四薄台1.6；短牙最差栈4.6mm，实际约5mm须先试。V衬4–8档表示柱截面外包络，柱形/预紧未实测。Orange Pi真实PCB50×55，主托60×72/含耳64×75、四外侧压片和SD/抽拉路径保持；其它连接器、热沉和线缆均属设计余量。相机一层、雷达二层固定。

## 验证与复算

- 322姿态、默认/变参、26非法配置，四SKU实体数与螺长两端/足牙，原驱动默认/变参/4非法通过。
- 32网格闭合、正体积、单连通、打印Z0/主床+5mm边；两改件重新导出、30类制造依赖/字节复用，未重建原牙形。
- 改形邻接在0/20/40及整斗上装实际CGAL；原77接口保持v5证据与依赖证明，数量不冒充本次重跑。当前结果见[接触记录](exports/contact_check.json)。
- [实际截面/35几何质心/205静力/801角条件CG](exports/structural_check.json)及[正文](STRUCTURAL_REPORT.md)均区分几何守护与真实性能未知。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_lightweight_v6/verify.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_lightweight_v6/drive_verify.py
python -B docs/hardware/cad/x2d_lightweight_v6/structural_check.py
python -B docs/hardware/cad/x2d_lightweight_v6/export.py --openscad E:/rober/tools/openscad/openscad.com
```

数字验证需要完整仓库的冻结历史数学/vendor资料及本地Python CAD依赖。工程ZIP保留仓库相对目录，含当前可编辑SCAD、驱动/套源、STL、数量、报告、切片配置与厂家参照车模；源内车模引用可沿原路径打开。打印小包仅含打印文件与数量/装配说明。

## 真实边界

主斗外包络1.2L，固定后坡下散料level28的理想几何容量约0.48384L；50mm壁高不能当散料可装深50mm。袋子/散料摩擦、挂袋、导流端仍被支承时的重心需要实物观察。

A/B/P未变，0.5kg货物离座条件推力前缘44.694N、后高点会转拉，斗和传动自重/堵转冲击另计。3V60RPM不代表持续扭矩够用。实际PETG层向强度、薄皮局部挠曲、蠕变、夹柱滑移/双母防退、轮胎接地及实车CG未知。

同货物位置的前后稳定条件与v5相同；前雷达去料也可能减少后向恢复矩。先静止空载检查全角、标记螺母/夹柱位移，再逐级试载记录实际质量和轮胎接触；裂纹、卡涩、退转、滑移或轮胎离地时停止该级试验。没有实车稳定、500g承载或安全坡度认证。
