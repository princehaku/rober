# WAVE ROVER 三段套筒 · 四柱 M2.5 版

[整车查看 STL](M25-40-stack-VIEW-ONLY.stl) · [X2D PETG 打印包](M25-40-stack-X2D-PETG.zip) · [安装顺序和五金](PRINT_GUIDE.txt) · [数量表](print_quantities.json) · [可编辑 OpenSCAD](stack.scad)

![车头向右前，灰色为上盖，黑色圆柱为雷达占位](vehicle.png)

**依据用户复查，四根车柱按 M2.5 设计。** 这套打印件按六角对边 4 mm、车面至柱肩 40 mm、外牙向上 6 mm 选型。请先量这三处，尤其不要沿用之前 60 mm 长商品图中的对边。解压后在 Bambu Studio 中选择 X2D，打开单件 STL。整车文件包含原厂底盘、四柱、母垫、矩形脚垫、软环、电子件、插头和运动机构，只用于查看。

## 先试一根，再试四根

![一根实切样件与铜柱、挡台和母垫的剖面](shoulder.png)

1. [车体 A4 纸样](footprint.svg)按 100% 实际大小打印，确认 50 mm 刻度。前后孔距 58，左右 86。纸上 Ø6 圆仅剪开让柱，不能据此钻孔。原车两份 [厂家 DXF](../ground_dump_v0/mount_reference.json) 的上板耳孔 Ø2.60、车面孔 Ø2.05 均与该孔组吻合。车面孔未明确标出螺纹，沿用实车已可靠固定的下端，不凭孔径直接拧入或扩孔。
2. 对边 4 先打 [单柱样件](coupon.stl)，约 7.77 g。清除孔内支撑，逐根确认能滑入、柱肩坐实且螺杆能自由穿过。再打 [四孔试板](mount_coupon.stl)，约 11.42 g。四柱裸露时同时试落、套入四组母垫和工具，取下试板再安装正式件。柱间位置、平行度和打印偏差合计受顶孔限制，居中径向预算仅 0.198 mm。
3. 对边实测 4.5 时，只先试 [另一档 Ø6.0 样件](coupon_af45.stl)。该样件不代表包中的 Ø5.4 主件兼容。更改对边须同时重导上、中、下三件，方法见末尾。其它规格需按实测复核。
4. 顶孔 Ø2.9、挡台厚 2、井 Ø8.6。柱顶配普通 M2.5 母、名义 Ø6×0.5 平垫。5 mm 对边薄壁套筒外径预算 ≤7.5，先确认能伸入井内且有空间容纳露牙。按垫厚 0.55、母厚 2、再露一牙 0.45 计，所需完整外牙为 **5.00 mm**。约 5 mm 已无加工余量，端部倒角及不完整牙需扣除。6 mm 足牙时螺母外余 1.45 mm。

## 其余三段

![从下到上是双孔下条、一体中框、绝缘软环和一体上盖](exploded.png)

| X2D PETG 印件 | 数量 | 尺寸 mm | 单件总估算 |
|---|---:|---|---:|
| [绿色下条](bottom.stl) | 2 | 78 × 14 × 8 | 2.82 g |
| [橙色中框](middle.stl) | 1 | 89.5 × 100 × 9 | 13.11 g |
| [灰色上盖](upper.stl) | 小件适配后打 1 件 | 188 × 244 × 134 | 502.22 g |

- 下条窄边朝壳面。柱根让位 Ø8.2 深 2，超出范围的螺帽、垫片或线束需先排除干涉。每根下条在厂家壳面实际接触投影约 249.16 mm²。首层由三片组成，柱根约 Z2.1 才逐渐连成一体，注意首层和过渡成形。
- 桌面先装 Orange Pi Zero 3，四口和开叉端朝车尾。四槽、螺丝和隔柱见 [中框图](middle_view.png)、[板孔与软环 A4 纸样](board-fit.svg) 和 [板孔依据](../m3_40_opi/HOLE_REFERENCE.md)。板的四孔 Ø3 由手册给出，中心距约 45.1 × 49.9 供试配。四个 M2.5×14 头径 ≤4.5，板下隔柱 Ø5×5，两侧 Ø7 平垫夹住打印框。勿压 HDMI 焊耳、背面卡槽或排针。
- 两下条、中框、软环、上段依次为 8 + 9 + 1 + 22 = 40 mm。软环内 Ø9 外 Ø13，按实缝选含胶厚度，单面背胶居中贴在中框顶面。四脚另用前 10×12、后 18×16 的绝缘软垫。纸条逐一检查有轻压又不顶起铜柱肩，试后取下纸条。若中框松动、弯曲或压到电子件，停装。装斗前从上方对角轻锁，不靠母垫硬拉到位。
- 采购分开统计。四柱顶部与主板共用普通 M2.5 母 8 个，顶垫仅 4 片。自动翻斗及传动保留 M3×16 五颗、M3×30 四颗、M3 普通母 13 个和 M3 平垫 12 片。摄像头仍直接贴梁，雷达为 Ø65 占位。

![局部剖去上盖主梁和翻斗，露出三段和主板插座](assembled.png)

## 验证与复现

- [实切](slicing.json)使用 X2D 主热端 0.4、纹理 PEI、PETG、0.20 层高、6 墙、6 顶底、15% 螺旋体、5 mm 外沿、普通自动支撑仅打印床。六个新 STL 是各自水密的单实体。下条、中框和四孔试板无支撑。上盖支撑约 212.09 g，整套 15 类 19 件含支撑和附着约 789.22 g，另 7 类样件不计入。先试拆单柱内支撑，困难时仅屏蔽孔内局部支撑并重切试样，保留悬空段、梁和斜撑支撑。
- [几何报告](verification.json)核柱径、孔井、工具、各层贴合及车面投影。理想六角柱肩扣去圆孔约 7.25 mm²，实际倒角会减小接触。板螺尖到最高排针预算 2.2..2.6，四线头相邻最小余量 0.67，TF 抽出和散热器通道通过。底盘控件 Ø10 工具探针余 3.21，0°..40° 斗运动下界 Z42.7。未验证实体螺纹、打印收缩、拆撑、承载、稳定性、雷达适配或散热表现。
- [本地资料入口](../../../vendor/VENDOR_INDEX.md) · [四柱与紧固件](../../../vendor/bambu_x2d/FASTENER_REFERENCE.md) · [车体 STL](../../../vendor/waveshare_wave_rover/WAVE%20ROVER_MODEL_STL.stl) · [Orange Pi](../../../vendor/orangepizero3/MECHANICAL_REFERENCE.md) · [打印配置](../../../vendor/bambu_x2d/SLICING_REFERENCE.md)

仓库根执行下列命令。默认重验后刷新整车、ZIP、清单和报告。加 `--build --preview` 重导新件、离线切片并出图。不会发到打印机。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/m25_40_stack/release.py --build --preview
python -B docs/hardware/cad/m25_40_stack/release.py
```

若对边为 4.5，先试备用样柱，再在仓库根运行以下 Python 代码，将三段分别导出到临时目录。此分支已验证三件均可导出，实际切片仅验证样柱。三段需要另做切片与实配，不替换默认成品。

```python
from pathlib import Path
from tempfile import mkdtemp
from subprocess import run
out = Path(mkdtemp(prefix="M25_AF45_"))
print(out)
for part in ("bottom", "middle", "upper"):
    run(["tools/openscad/openscad.com", "-D", "post_af=4.5", "-D", f'stack_view="{part}"',
         "--export-format", "binstl", "-o", str(out/(part+".stl")),
         "docs/hardware/cad/m25_40_stack/stack.scad"], check=True)
```
