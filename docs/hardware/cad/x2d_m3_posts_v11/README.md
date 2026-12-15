# V11：M3铜柱上连接与低耗试装

按用户规格图：**M3×0.5，柱身60 mm、外牙6 mm、对边4.6 mm**。外牙朝上沿用此前说明；**每处单段60为本次建模假设，实车是否叠接待确认**。下端连接未知，本版前提为四柱已可靠固定在车体；没有底盘扩孔、改牙或转接方案。先做小样，勿直接按图把M3拧进原孔。

[完整打印ZIP](v11-m3-petg-print-set.zip)自动排除旧小孔座及旧D4..8衬片，装机仍为 **19类 / 32个**。[可编辑模型](m3_posts.scad)、[图上尺寸依据与边界](POST_REFERENCE.md)、[打印说明](PRINT_GUIDE.txt)、[数量表](print_quantities.json)。V10后向插拔布局与板托保留，V10全部文件冻结。

![同形孔座剖视](m3_top_detail.png)

灰色为与正式座同形的单孔样座半剖；铜柱只截取顶端局部，整根按60构造。原小孔改为 **Ø3.4**，薄台 **2.0**，直井 **Ø9.6**、名义扩口 **Ø11.6 mm**。实际STL顶口约11.567；样片、正式件同形。普通M3母厚最多2.4、垫最多0.55，名义6mm牙余 **1.05mm**。要完整母外多一圈牙，有效牙至少 **5.45mm**，倒角/退刀段需实量。套筒外径预算8.6，需试片验手上工具，装斗前锁紧四颗顶母。

![低耗小样](samples.png)

先试 [单孔座](single_coupon.stl)约 **2.287g**；再试 [外半夹](clamp_outer.stl)+[内半夹](clamp_inner.stl)，约 **2.996g**，两片衬约 **0.54g**。合计约 **5.83g** 即可先测牙长、螺母/垫、套筒与双V。两夹座用原M3×16、普通母、平垫两套。

![四柱孔距样片](mount_coupon_demo.png)

[四孔样片](mount_coupon.stl)约 **10.791g**、孔距 **58×86mm**；只用于柱距/工具/叠层试配，薄桥不承托机器人。四个座与正式孔同形，消除历史试片上井与正式件不同的问题。平行套入，卡住就停，禁止靠螺母拉正四柱。

![双V座内试夹](clamp_trial_demo.png)

双V保留实际Ø10座、Ø9.8衬体、Ø10.6肩、键及0.6合缝；外半补到正式Y53螺头承压面。选 [D5.1](liner_m3_d5p1.stl)、[D5.2](liner_m3_d5p2.stl)、[D5.3](liner_m3_d5p3.stl)各两片试夹。D表示V槽目标包络，**不能按4.6对边直接选档**；图上5.2对角与理论5.312不一致，D5.2仅候选。正式每柱两片、共8片，允许按各柱实际角向选档。

名义D5.2未预紧：单侧首次接触最大约0.116mm；理想双侧消隙总行程约0.232mm，并需柱/衬允许相对移位。外夹固定、内轨单独移动，最坏方向的名义侧隙约0.068、承托重叠约0.768mm，**PETG公差可能吃掉余量**。几何通过不代表夹紧或防转已验证；不要为迁就衬片拧动已固定的柱。轻紧、试滑、确认两边托住，再逐步收紧；卡顿、变形或脱承托立即停，禁止硬拉柱找正。

![装车假设](assembly.png)

上模组相对旧50mm预算整体升10mm：主框、夹轨、板托、翻斗、雷达和侧边收纳段相对位置保持。**相机脚仍落车面Z0，镜头托与相机位置保持**；改为5.7开口脚并让柱孔贯穿球端臂全高，扎带预紧需实配。相机/电源另一端未测，重新留余线。增高后的重心、坡地、急转、颠簸及卸料动态必须重验。

正式[一体底座](integrated_base.stl)包络仍 **188×244×123mm**，同配置实切 **411.109g**；[新相机架](camera_bracket.stl) **23.999g**。九种新件分别水密/单连通与实际离线切片，详见[导出](exports.json)、[实切](slicing.json)、[几何](verification.json)及[包核对](package_check.json)。ZIP包含9新STL与20原样STL，试片/未选档数量为零；支撑仅计耗材，不作机上配重。

金属统一 **M3×16=19、M3×30=4、普通M3母31、名义0.5平垫30**；四根已有M3柱沿用。柱顶母垫已包含在总数中，无额外小规格。先松装夹轨/衬片，上模块从抬高40mm位置平行落入，再装四组顶母垫；装斗前完成套筒锁紧。相机、PCB与线束后装。日常卸料不新增人工动作。

V10四口从车尾插拔继续适用：窄头护套预算16/15/10/9mm，网口薄工具按扣；USB/供电分两侧收纳。网线/HDMI仅静止维护短尾，开车/卸料前拔下收妥。TF/排针仍需断电拔线、卸两横锁，手托后抽125mm。实物插头、工具、PCB、线材弯曲均待验证。

复现（固定STL后不在验证/打包时重导）：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_m3_posts_v11/build.py --export
python -B docs/hardware/cad/x2d_m3_posts_v11/build.py --slice integrated_base camera_bracket mount_coupon single_coupon clamp_outer clamp_inner liner_m3_d5p1 liner_m3_d5p2 liner_m3_d5p3
python -B docs/hardware/cad/x2d_m3_posts_v11/verify.py
python -B docs/hardware/cad/x2d_m3_posts_v11/package.py
```

来源：[本地vendor入口](../../../vendor/VENDOR_INDEX.md)、[M3尺寸](../../../vendor/bambu_x2d/FASTENER_REFERENCE.md)、[X2D/PETG](../../../vendor/bambu_x2d/PRINT_REFERENCE.md)、[固定切片协议](../../../vendor/bambu_x2d/SLICING_REFERENCE.md)。真实柱距/叠柱与下端固定、牙长、夹紧/防松、PETG桥接/支撑拆除/蠕变、雷达防脱、N20带载和整车防翻仍待实测；一体件损坏需整件重打。未发打印或设备动作。
