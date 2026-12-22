# Orange Pi Zero 3 四孔核验

2026-12-21。**厂家手册证实外形 50 × 55 mm、四个 Ø3.0 mm 定位孔。孔距约 45.1 × 49.9 mm 可用于试配，尚无本批实板孔中心测量。** 本小框适用 Zero 3 / H618，未套用 Zero 3W、Zero 2W 或树莓派孔位。

## 一手资料

| 来源 | 可以确认 | 无法确认 |
|---|---|---|
| [仓库手册 v1.6](../../../vendor/orangepizero3/OrangePi_Zero3_H618_用户手册_v1.6.pdf) PDF 第 11–14 页 | 11 页板形，12 页正反面，13 页接口，14 页即印刷第 5 页明确四孔均 Ø3.0 | 未给孔距、边距及公差 |
| 同手册 PDF 第 16、19、20 页 | 宽 Micro-HDMI 转接头可能妨碍 Type-C，散热片接触 H618，官网资源入口 | 散热片、线头外形仍需试装 |
| [仓库原理图](../../../vendor/orangepizero3/OrangePi-ZERO3_电路图.pdf) 共 7 页 | 第 4 页供电和 Type-C，第 5 页 TF、USB、HDMI、排针，第 6 页 RJ45 | 全册未标注四孔坐标 |
| [英文官网](http://www.orangepi.org/html/hardWare/computerAndMicrocontrollers/service-and-support/Orange-Pi-Zero-3.html) 与 [中文官网](http://www.orangepi.cn/html/hardWare/computerAndMicrocontrollers/service-and-support/Orange-Pi-Zero-3.html) | 两个下载页均找到机械图入口，英文的 [Mechanical 文件](https://drive.google.com/file/d/1u6ZHJhu55JgIeD060Urg-WepkxOvwAaa/view?usp=sharing) 显示 ZERO3 PCBA-0920.rar | 英文下载返回 Quota exceeded，中文网盘分享页受浏览器策略限制。未直接解读原厂机械包 |

手册 SHA256 `38340b32d931f02dbef6820b0cff29392c8aab305b1f16858c0991097b4465e5`。原理图 SHA256 `8ff9b4c0c3c24ad96ee29c2eb57ebf7f128645cb555b7110fb7bb7409a280a03`。未从图片像素、针脚间距或目测对称性反推孔距。

## 两套几何旁证

下表保留模型原始数字便于复算，末位不代表加工精度。以翻斗车四柱矩形中心为原点，四口朝车尾 −X，26 针排针朝 +Y，板外框 X −50..0、Y −27.5..27.5。四个中心为各行 X 与 Y 的组合，轴向孔距顺序为沿车长 × 沿车宽，单位 mm。

| 参考物 | 两列 X | 两行 Y | 中心距 | 板厚 |
|---|---|---|---|---|
| [FreeCAD 工程](https://bintianqi.com/blog/posts/opi-case/OPiCase.FCStd) 中的 PCB-Z3 | −47.489287、−2.426639 | −24.988647、24.951563 | 45.062648 × 49.940210 | 1.3 |
| [MotorBottle 手量模型](https://github.com/MotorBottle/OrangePi-Zero3-CAD-3D-Model) | −47.55、−2.45 | −24.95、24.95 | 45.10 × 49.90 | 1.2 |

1. [工程作者](https://bintianqi.com/blog/posts/opi-case/)称导入官网下载的 STP。工程 SHA256 `0ef31426d8852ab3ee3ebf77b3cc004aec1757c836f8a5cc0a83050fa86a6f6d`。按 ZIP 只读解压，Document.xml 中确认第一个对象 PCB-Z3。读 Part__Feature.Shape.brp 的 Curves 段，筛类型 2、半径 1.5 的 16 段圆弧，取前三个位置数值 u、v、w，按 X=−25−u、Y=−v 去重。板两面各得 4 点，面间 1.3。组件须叠加各自 Placement 及父级装配变换。该工程属于第三方导入副本，未核对与官网原包字节一致性。
2. [手量 STEP](https://raw.githubusercontent.com/MotorBottle/OrangePi-Zero3-CAD-3D-Model/main/OrangePiZero3.stp) SHA256 `40b49c9bf3f8f4143b4059c19354b5de4f7178bf8577bca65d7f07cbc413a4e9`。只在此版本沿 FACE_BOUND #139 至 #146 递归追到 VERTEX_POINT，每圈两端点相距 3，取中点。按 X=v−25、Y=−u 转换，正反面孔心投影一致。手量板一边约 50.2，和手册名义 50 有差异。两份原模型均未随仓库分发。

## 设计取值与风险

以下孔位和器件坐标供局部复核。低位版将整个板框沿 X 正方向平移 30 mm，车体坐标请用[现行纸样](../m25_low/board-fit.svg)。

- 实物先对照 [A4 纸样](../m25_low/board-fit.svg)。框槽长 5.4、宽 3.4，直段长 2。杆中心建议区 X −48.5..−46.5 或 −3.5..−1.5，|Y| 24.7..25.1。此建议仅核 Ø2.5 杆通过。两套模型的杆距实际 STL 槽壁分别至少 0.361、0.400。空隙不能代替打印公差或周边器件核对。
- [M2.5×14 柱头螺钉规格参考](https://www.fastenright.com/product/micro-socket-cap-screws-din-912-14mmm2-5)。采购限制为头外径不超过 4.5、高不超过 2.5，内六角工具 2。拒用超径滚花头。上下压框各一片 Ø7×0.5、板上 Ø4.5×0.5 绝缘垫、板下 Ø5×5 绝缘通孔柱均为设计选型，先核实际外径和孔环。
- 派生工程 HDMI 包含焊耳的大包围盒到 Ø4.5 头仅余约 0.17。焊耳约位于 X −45.65..−44.65，和螺钉轴线错开。按壳体与耳分开、另纳入无线模块等预算，三组坐标在 [验证脚本](geometry.py) 中头部最小余量约 0.42。粗包围盒和局部模型均不覆盖板厂差异。先试 HDMI 角，再试无线模块、排针、背面 TF 和网口定位柱。
- 已把手册第 12 页背面翻转到同一车体坐标，TF 在 +X、−Y，向车头抽出。两个竖装的 USB-A 和 Type-C 以派生工程为旁证，重新分配插拔窗口。新 [查看件](../m25_low/M25-low-VIEW-ONLY.stl) 已替换旧示意插头和旧无孔板块。
