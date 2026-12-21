# 统一M3五金参考

2026-12-08为v4试装采购核对。已读本地VENDOR_INDEX、X2D/Fast-Rite入口；本轮reviewer另对ISO4762:1997原文PDF6页表1和脚注作本地渲染核对。该版本用于尺寸边界，不声称是最新标准修订；实际采购仍看商家牙段、头下长度和尺寸。

| 项目 | 本轮采用的来源值 |
|---|---|
| M3 DIN912/ISO4762圆柱头 | 光头直径最大5.50；含滚花最大5.68；头高最大3.00；内六角2.5；螺距0.5 mm |
| 16名义头下长度 | 15.65..16.35 mm |
| 30名义头下长度 | 29.58..30.42 mm |
| 普通M3六角螺母 | 对边5.32..5.50、厚2.15..2.40 mm |
| M3平垫 | 内径3.20..3.38、外径6.64..7.00、厚0.45..0.55 mm；采购名义0.5 |

来源：[ISO4762:1997原文样张第6页](https://cdn.standards.iteh.ai/samples/24643/0e0df773a11e4ee2abbb22963f67c067/ISO-4762-1997.pdf#page=6)、[RC Fastener厂家ISO4762表](https://www.rcfastener.com/documents/RC_Specs/Metric_Socket_Cap_Screw_ISO4762.pdf)、[Fast-Rite A-36螺母表](https://www.fast-rite.com/wp-content/uploads/Fast-Rite_TechnicalSpecsForFasteners_20181210.pdf#page=38)、同PDF第39页A-37平垫表。

v4新增采购仅M3×16、M3×30两种圆柱头螺钉、普通M3母、名义0.5的M3平垫四SKU。螺钉长度从头下算，不能混入含头长的沉头螺钉。原四柱M2.5母/垫属于用户已有接口。普通母不当作已具防松，后轴及上下铰轴需实物间隙和松动检查。

最短杆配最厚垫检查足牙，最长杆配最薄垫检查侵入；头径按5.68、垫径按7建包络。捕获母窝按AF5.8等属于打印设计余量，需要PETG试片；标准最大值不证明打印窝已匹配实物。

M3×30仅用于上下铰，普通标准DIN912半牙可用。该ISO4762表的M3螺纹长度b18、L30光杆长度lg最大12 mm；本稿上下铰母内端距头底均大于21.9 mm，处在后段牙上。旧“30必须全牙才能进入近端捕获母”属于早期合壳30方案，当前合壳已改16，采购不再要求这一额外条件。仍核商家实际牙段。

## 2026-12-21 M2.5 车柱与三段套筒复核

- 本轮用户确认的是四根铜柱的螺纹。当前对边、柱身长度、外牙有效长度和车面下端连接仍待实量。[Fastenright BRP04-20](https://www.fastenright.com/product/brass-hexagon-male-to-female-spacers-standoff-brass-40mm-l2-6-l3-7m2-5) 标 M2.5、柱身 40、l2 为 6、l3 为 7、对边 4 mm，作为本批外牙朝上的选型参考。[Fast Precision 43626BR25](https://www.fastprecision.com/standoffs-metric/hex-male-female/) 同列 40 mm 黄铜、M2.5×0.45、对边 4.5，仅用于说明六角宽度有差别。不能从螺纹直接推出对边。
- 依据[本地打印参考](PRINT_REFERENCE.md)四柱短螺杆段及 [Fast-Rite A-36 / A-37](https://www.fast-rite.com/wp-content/uploads/Fast-Rite_TechnicalSpecsForFasteners_20181210.pdf#page=38)，普通母对边 4.82..5.00、厚 1.75..2.00，平垫内径 2.70..2.84、外径 5.70..6.00、厚 0.45..0.55。2 mm 挡台配最大垫、最大母再露一牙需完整外牙 5.0 mm。Ø2.9 顶孔、Ø8.6 井及 Ø7.5 薄壁套筒均为设计预算。
- [本地柱位提取记录](../../hardware/cad/ground_dump_v0/mount_reference.json) 中车面图 2DFB、2DFC、2DFD、2E2F 孔径 2.05，扩展板 302、303、311、32E 为 2.60。两组纵横中心距同为 58 × 86。车面图没有给出足以确定装车螺纹或连接方式的标注，不能按 2.05 擅自攻牙。当前接触面、试件和五金清单见 [M2.5 三段套筒](../../hardware/cad/m25_40_stack/README.md)。
