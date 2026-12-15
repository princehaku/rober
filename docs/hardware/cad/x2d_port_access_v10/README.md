# Orange Pi 后向插拔 V10

双击 [demo.html](demo.html) 播放实际 CAD 插拔关键帧；滑块可逐步查看。[可编辑模型](port_access.scad) 默认打开近景装配，修改顶部预算后可重新检查。

![完整整车对照](whole_car.png)

四接口朝车尾 **−X**，26Pin 朝 **+Y**，13Pin 朝 **−Y**。按本地手册重画了原模型的接口左右镜像。原 V9 一体主框、四柱 M2.5、夹轨、相机和翻斗机构保持原位置；只换 [board_tray.stl](board_tray.stl) 一件，四个原压片换到新托盘对应位置。

![装车近景](ports_on_car.png)

装车近景隐藏斗、驱动、相机和雷达，便于观察主框下的接口。完整障碍仍参加通道校核。图中线束仅为后插头至侧边收纳段的设计预算，未测量的相机/供电另一端需实配。

![四口近景](ports_cutaway.png)

上图额外隐藏车壳、线束，并剖去主框 Z48 以上。金色为原铜柱，浅灰为新托盘，灰色为原夹持结构，绿色为 PCB。颜色识别：橙色 RJ45、黑色 USB-A、白色 Type-C、红色 Micro-HDMI。插座与插头均为预算外形。

| 从 −Y 到 +Y | 中心 Y / mm | 插座壳宽 / mm | 插头护套宽 × 高 / mm | 护套长度 / mm |
|---|---:|---:|---:|---:|
| RJ45 | −19 | 16 | 16 × 15 | 30 |
| USB-A | −2 | 14 | 15 × 8 | 29 |
| Type-C | 12 | 8 | 10 × 7 | 24 |
| Micro-HDMI | 22 | 6 | 9 × 6 | 22 |

以上中心、壳高、突出量、护套和 PCB 厚度均为可调设计输入，未获厂家机械尺寸。Type-C 与 Micro-HDMI 护套仅留 **0.5 mm**；需窄头线。手册明确警告宽 HDMI 转接头可能挡住供电口，实物过宽须调整预算重验，不能硬挤。

![网口薄工具按扣](latch_tool.png)

绿色为演示扁工具，宽 6 / 厚 2 mm，沿预留的 10 × 6 mm 通道触及突出卡扣；主体顶 Z41、卡扣顶 Z43，工具起 Z42.8。此处没有证明手指能按扣。每口另校核 6 mm 宽的窄夹具从上下抓住护套后半段，仍需实物手感验证。

日常 **USB 与供电各走一侧**，先向后低位下弯，再接侧边扎带收纳区，移除原横挡四口的后横线。两个其它口仅展示静止维护短尾；网线/HDMI 的运行路线未定，开车和卸料前拔下收妥。检查覆盖其余插头在位及两条日常线对插拔通路的影响；弯曲半径、实际长度和另一端接头仍待配线。

TF、排针、散热器和压片维护：**断电 → 拔四口及排针外线 → 卸下两侧横锁 → 手托板托向车尾抽出 125 mm**。抽出后失去轨道承托，需放稳再操作；全部接线不得带线硬抽。TF 位于四接口相对边的 +X，图中卡座位置只是预算。底面开放窗口和抽出后的 +X 服务区均检查，真实卡座版本/排针插头需试装。

![抽盘维护](drawer_service.png)

## 打印与替换

下载 [V10 全套打印包](v10-petg-print-set.zip)，已在 V9 的 29 类 STL 中仅替换板托，装机仍为 **19 类 / 32 个**；[数量表](print_quantities.json)、[打印说明](PRINT_GUIDE.txt) 和 [包核对](package_check.json) 随附。V9 已打印好的其它件继续使用，新旧板托各装一块会重复。

新板托导出包络 **64 × 75 × 9 mm**，保持导出朝向；与历史同 X2D / 0.4 / PETG 配置实际离线切片 **7.601 g**，其中模型 **5.327 g**、支撑 **2.273 g**。底部螺母座下方和锁耳通孔支撑从开放底面/外侧移除，先清干净再试滑轨。实际 PETG 打印及拆撑未验证，未发送打印任务。

压片 XY 为 **(−47,30)、(−3,30)、(−31,−30)、(−3,−30)**；仍用原四压片、原 M3×16。先在车外放母并安装 PCB，确认安全空白板边后轻锁。厂家未提供精确孔距/元件高度，压片接触区、板厚与散热器必须用实板复核。

## 复核和来源

[实际几何报告](verification.json) 记录四口 130 mm 连续直进/直出、相邻插头、薄工具、窄夹具、两日常线束、锁工具、板卡/底面、TF 与整托抽出；过宽护套和未卸横锁为拒绝反例，卡扣接触为真阳性。承托面接触只允许已声明零厚度面，任何正体积干涉仍拒绝。运动构件按真实冻结网格的连续保守下界与低位端口区分离。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --export
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --check
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --slice
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --images --deliver
node docs/hardware/cad/x2d_port_access_v10/check_demo.js
```

- [本地 Orange Pi 机械参考](../../../vendor/orangepizero3/MECHANICAL_REFERENCE.md)：手册 PDF13 正反面图、PDF16 宽插头警告；50×55 PCB 轮廓有来源，其余预算明确单列。
- [本地 X2D 打印参考](../../../vendor/bambu_x2d/PRINT_REFERENCE.md)、[同配置切片来源](../../../vendor/bambu_x2d/SLICING_REFERENCE.md)。
- 原车和夹持继承 [V9](../x2d_integrated_v9/README.md) 冻结源码与实际 STL；原四柱顶端仍为 M2.5，主框下沉通孔 Ø2.9、薄台 1.6、上方 Ø8.6 工具井保持。

本轮只验证可调 CAD 预算与单件离线切片。真实手指/插头、线缆弯曲、PCB 元件、PETG 配合、夹持预紧、N20 带载和整车防翻均未获实物认证；主框一体件损坏仍需整件重打。
