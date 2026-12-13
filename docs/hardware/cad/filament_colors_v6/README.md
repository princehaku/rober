# v6耗材配色展示

[可直接打开的OpenSCAD配色入口](palette_preview.scad) · [展示用驱动副本](palette_drive.scad) · [32类逐件耗材CSV](filament_colors.csv) · [数量/颜色JSON](filament_colors.json) · [配色等价与冻结验证](previews/verification.json)

本页针对已发布v6的32类STL、22类装机/35实体；远端另外的25件减件版保持原样。**本轮仅调整显示颜色。雷达本体防脱与高支架根部结构仍待修改，黑灰圆柱仅为设备占位。**

![收斗配色](previews/transport.png)
![40度翻斗配色](previews/dump.png)

## 耗材规则

- 灰：底座、承重支架、雷达台、板托/压片、衬片、轴套/帽、打印螺杆与止推片。
- 橙：斗体。
- 黑：电机座所在的传动壳、滑块、输入齿轮、D轴夹盖；渲染采用不透明黑壳。
- 白：六类试片。红/绿可留作今后小标记，本轮没有新增标记零件。

铜柱、金属螺钉/电机、真实PCB沿用参照色，不计打印耗材。灰色机身为厂家车体参照。仅用用户已有颜色安排打印件，没有默认购买其它颜色。

**STL不包含耗材分配。** 在Bambu Studio按下表逐件选对应PETG耗材，或按颜色分批打印/逐盘换料；不假设AMS或自动换料功能。本轮没有修改制造尺寸、重切片、重导STL、重新打工程ZIP或发送打印。

## 32类逐件耗材表

默认装机数只统计35实体；试片按实际试打需要，备用衬片只替换所选档，不能把五档全装。

| STL | 耗材颜色 | 默认装机数 | 类别 |
|---|---|---:|---|
| [base](../x2d_lightweight_v6/exports/new_parts/base.stl) | 灰 | 1 | 装机 |
| [bucket](../x2d_lightweight_v6/exports/new_parts/bucket.stl) | 橙 | 1 | 装机 |
| [lidar_bracket](../x2d_lightweight_v6/exports/new_parts/lidar_bracket.stl) | 灰 | 1 | 装机 |
| [camera_bracket](../x2d_lightweight_v6/exports/new_parts/camera_bracket.stl) | 灰 | 1 | 装机 |
| [mount_coupon](../x2d_lightweight_v6/exports/new_parts/mount_coupon.stl) | 白 | 0 | 试片 |
| [hinge_coupon](../x2d_lightweight_v6/exports/new_parts/hinge_coupon.stl) | 白 | 0 | 试片 |
| [side_frame_right](../x2d_lightweight_v6/exports/new_parts/side_frame_right.stl) | 灰 | 1 | 装机 |
| [side_frame_left](../x2d_lightweight_v6/exports/new_parts/side_frame_left.stl) | 灰 | 1 | 装机 |
| [carrier_right](../x2d_lightweight_v6/exports/new_parts/carrier_right.stl) | 灰 | 1 | 装机 |
| [carrier_left](../x2d_lightweight_v6/exports/new_parts/carrier_left.stl) | 灰 | 1 | 装机 |
| [board_tray](../x2d_lightweight_v6/exports/new_parts/board_tray.stl) | 灰 | 1 | 装机 |
| [board_clip](../x2d_lightweight_v6/exports/new_parts/board_clip.stl) | 灰 | 4 | 装机 |
| [brace_coupon](../x2d_lightweight_v6/exports/new_parts/brace_coupon.stl) | 白 | 0 | 试片 |
| [liner_d4](../x2d_lightweight_v6/exports/new_parts/liner_d4.stl) | 灰 | 0 | 备用衬片 |
| [liner_d5](../x2d_lightweight_v6/exports/new_parts/liner_d5.stl) | 灰 | 0 | 备用衬片 |
| [liner_d6](../x2d_lightweight_v6/exports/new_parts/liner_d6.stl) | 灰 | 0 | 备用衬片 |
| [liner_d7](../x2d_lightweight_v6/exports/new_parts/liner_d7.stl) | 灰 | 8 | 装机 |
| [liner_d8](../x2d_lightweight_v6/exports/new_parts/liner_d8.stl) | 灰 | 0 | 备用衬片 |
| [rear_barrel](../x2d_lightweight_v6/exports/new_parts/rear_barrel.stl) | 灰 | 2 | 装机 |
| [rear_nut_cap](../x2d_lightweight_v6/exports/new_parts/rear_nut_cap.stl) | 灰 | 2 | 装机 |
| [lower_sleeve](../x2d_lightweight_v6/exports/new_parts/lower_sleeve.stl) | 灰 | 1 | 装机 |
| [upper_sleeve](../x2d_lightweight_v6/exports/new_parts/upper_sleeve.stl) | 灰 | 1 | 装机 |
| [lower_shell](../x2d_lightweight_v6/exports/drive_new/lower_shell.stl) | 黑 | 1 | 装机 |
| [upper_shell](../x2d_lightweight_v6/exports/drive_new/upper_shell.stl) | 黑 | 1 | 装机 |
| [slider](../x2d_lightweight_v6/exports/drive_new/slider.stl) | 黑 | 1 | 装机 |
| [input_gear](../x2d_lightweight_v6/exports/drive_new/input_gear.stl) | 黑 | 1 | 装机 |
| [shaft_cap](../x2d_lightweight_v6/exports/drive_new/shaft_cap.stl) | 黑 | 1 | 装机 |
| [shaft_coupon](../x2d_lightweight_v6/exports/drive_new/shaft_coupon.stl) | 白 | 0 | 试片 |
| [screw](../x2d_lightweight_v6/exports/drive_reused/screw.stl) | 灰 | 1 | 装机 |
| [washer](../x2d_lightweight_v6/exports/drive_reused/washer.stl) | 灰 | 2 | 装机 |
| [thread_coupon](../x2d_lightweight_v6/exports/drive_reused/thread_coupon.stl) | 白 | 0 | 试片 |
| [male_coupon](../x2d_lightweight_v6/exports/drive_reused/male_coupon.stl) | 白 | 0 | 试片 |

## 展示与制造边界

palette_preview.scad和palette_drive.scad是明确标记的自动生成展示副本。旧v6全部86文件、源5d0cb6…8c7a及原工程/打印ZIP完全冻结；颜色内容剥离并把引用还原后，几何代码逐字相同。fasteners、joints和厂家车模仍解析到同一文件/同一SHA；没有硬链接回旧源。原始CAD图片保存在previews/raw_*.png，成图只另加画布图注/图例，CAD像素没有重染。

本轮通过颜色/依赖/文件哈希、两姿态真实OpenSCAD渲染、数量表和图片边界核查。旧322姿态、CGAL、实切和结构证据没有重新运行；配色不改变它们的原证据范围，也不增加任何承载、防翻、防松或雷达固定保证。

首次打印与试装仍参考[原v6打印说明](../x2d_lightweight_v6/PRINT_README.md)；机器/PETG依据为本地[X2D资料](../../../vendor/bambu_x2d/PRINT_REFERENCE.md)。雷达尚未选定拆机型号，当前65×40占位不当实际尺寸。

## 复现

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/filament_colors_v6/render_palette.py --openscad E:/rober/tools/openscad/openscad.com
```

入口可在OpenSCAD直接打开，修改dump_angle查看收斗/翻斗；实际制造与打印继续使用冻结v6 STL。不要把展示副本当成已完成雷达整改的新制造版。
