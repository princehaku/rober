# M2.5 低位后卸试装版 · 工程交付

## 实际改动

sprint_type: epic

上盖与中框由硬件主责整合，斗体、固定后脚和稳定性分别独立核验。旧版目录保持原样。交付 [整车与安装说明](../../docs/hardware/cad/m25_low/README.md)、[查看 STL](../../docs/hardware/cad/m25_low/M25-low-VIEW-ONLY.stl)、[打印 ZIP](../../docs/hardware/cad/m25_low/M25-low-X2D-PETG.zip)及[总览入口](../../docs/hardware/dump_as_built_plan.md)。

- 四柱仍按 M2.5×40+6 对边 4 试配。中框 72×100×9，板与四槽、四口和隔柱向车头同移 30 mm，双孔下条不变。前塔降 8 mm、接梁根部加宽，后叉添一体耳板。上盖 188×244×126。合斗无雷达高 215.52，含占位高 255.52，举至 40° 高 311.17。
- [新斗](../../docs/hardware/cad/m25_low/bucket/geometry.json)主坡增至 64 mm，升高 27.5，导流舌 20.25。40° 时坡面向下 16.75°。到末唇水平溢出的理论容量从约 0.751 L 减至 0.704 L。两侧[固定后脚](../../docs/hardware/cad/m25_low/skid/README.md)共用一种单件，新增 M3×16 四颗、普通母四个、平垫八片。后脚未着地时不算支点。
- [资料入口](../../docs/vendor/VENDOR_INDEX.md)及 [WAVE ROVER 车模](../../docs/vendor/waveshare_wave_rover/WAVE%20ROVER_MODEL_STL.stl)、[孔组](../../docs/hardware/cad/ground_dump_v0/mount_reference.json)、[主板手册核对](../../docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md)、[紧固件](../../docs/vendor/bambu_x2d/FASTENER_REFERENCE.md)、[N20](../../docs/vendor/n20_reference/REFERENCE.md)、[X2D](../../docs/vendor/bambu_x2d/SLICING_REFERENCE.md)用于硬件与配置取值。

## 验证结果

仓库根执行。上盖及中框按固定 X2D 参数实切。最终斗再作避让后，主件保持冻结，重跑后脚、整车出图、默认发布和独立复核。未向设备发送打印任务。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/m25_low/release.py --build --preview
python -B docs/hardware/cad/m25_low/bucket/check.py
python -B docs/hardware/cad/m25_low/skid/check.py
python -B docs/hardware/cad/m25_low/release.py --preview
python -B docs/hardware/cad/m25_low/release.py
python -B docs/hardware/cad/m25_low/stability/check.py
```

- [主验收记录](../../docs/hardware/cad/m25_low/verification.json)通过。四个新印件各为封闭正体积单体。两张 A4 纸样、原厂上下两组 DXF 孔、三段落座、前后梁、脚垫、工具井、插拔与装配路径已核。四柱 58×86，顶孔名义径向余量 0.198，板下螺尖至厂家凸起保守最小 2.2，四口相邻最小 0.67，网口工具余 1.5，底盘控件工具最小余量 3.21。TF 至 X67 服务盒通过。
- 401 个姿态及解析包络核塔和料斗。立柱根部截线 24 → 55.99，雷达占位与斗投影纵向下界 7.473，运动件到车面高度保守下界 42.70。斗组每 0.5° 核 81 个姿态，上、下铰、止挡和传动通过，40.5° 超程能检出相交。防倾脚四颗螺钉的 16 个孔口通过，距轮 7.75 / 7.85，离地 4.002，后仰约 4.21° 触地，前轮已离地约 7.1。
- 查看件 634046 面，SHA256 前缀 `f215cf7bd5fe`。打印包 33 个条目，16 类 21 件装机，7 类样件，摘要前缀 `35a63326d761`。默认复验两份散列保持相同。各 STL 与实切记录、数量及归档字节一致。模型估重 573.005 g，另支撑 228.009 g、附着 3.015 g，全套约 804.03 g，不含试样。
- [独立复核](../../docs/hardware/cad/m25_low/stability/results.json)覆盖两版 1722 个状态及成品 STL、ZIP 分组。500 g 外探挂袋时，平地 / 后低 5° / 同坡叠加前向 0.05g 的前轴分担约 12.92% / 0.45% / −6.70%。250 g 同口径约 30.87% / 19.47% / 12.93%。负数表示四轮接地平衡不成立。

## 偏差、修复和剩余风险

- 新中框槽边三角片的包围盒伸入空槽，旧筛选误报。改为六面精裁并用穿入孔壁的探针验证拒绝路径。底筋在转动初期向前超出前墙约 0.027，已计入扫掠界。内坡横梁原有局部台阶已削平。复核发现斗底与外壳、滑块局部仅约 0.175 / 0.22，外侧让位后按采样切片复核至少 0.85 / 0.44，仍须试打。
- 仅完成机械模型和仿真。四柱、安装下端、实际板卡及插头待量，雷达仅占位。后脚触地强度、轮胎形变、袋子摩擦、线材、N20 持续扭矩和实车重心未测。首试为平地停稳、有独立防倾保护的空斗，再按实测逐级轻载。停止坡地带载试卸，500 g 不定额。未操作硬件或更新 OKR 进度。
