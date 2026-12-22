# WAVE ROVER 低位后卸布局

[整车及试装说明](cad/m25_low/README.md) · [整车查看模型](cad/m25_low/M25-low-VIEW-ONLY.stl) · [拓竹 X2D 工程](cad/m25_low/x2d/README.md) · [分件包](cad/m25_low/M25-low-X2D-PETG.zip)

![低位版整车与前置相机，雷达为占位](cad/m25_low/vehicle.png)

四根 M2.5 铜柱贯穿下轨、一体式 Orange Pi 中框和上盖。主板向车头移 30 mm，四口朝车尾，TF 朝车头。相机粘在前梁，低塔顶部预留雷达位置。尺寸与实际安装顺序见[试装指南](cad/m25_low/PRINT_GUIDE.txt)和[爆炸图](cad/m25_low/exploded.png)。

翻斗向车尾卸料。N20 带动打印丝杆，电机按用户确认的 3 V、60 RPM 选型，实际带载能力待测。两只固定防倾脚在车头抬起后才接地。[稳定性对照](cad/m25_low/stability/README.md)显示 500 g 袋子挂在出口且车尾低 5° 时已接近抬头。先在平地加独立防倾保护做空斗试验。

[早期照片层级示意](../images/dump_as_built_plan.svg)仅用于了解改造前布局。打印尺寸请用上方低位版资料。

机械接口来源为本地 [VENDOR_INDEX.md](../vendor/VENDOR_INDEX.md)、[车体DXF](../vendor/waveshare_wave_rover/WAVE%20ROVER%20DXF.dxf)、[平台DXF](../vendor/waveshare_wave_rover/WAVE%20ROVER-EP%20DXF.dxf) 和 [厂家STL](../vendor/waveshare_wave_rover/WAVE%20ROVER_MODEL_STL.stl)。双铰接与避免侧载的通用原则参考 [执行器安装说明](https://www.thomsonlinear.com/en/training/precision_linear_actuators/mounting)，该说明只作受力方向参考，当前采用用户N20和打印传动，未套用任何商用执行器尺寸。
