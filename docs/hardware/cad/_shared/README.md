# M2.5 低位后卸版共用输入

打印与装配请打开 [m25_low](../m25_low/README.md)。此目录供现行模型重建和验收，零件数量以[正式清单](../m25_low/print_quantities.json)为准。

- [stack.scad](stack.scad) 保留柱套、支撑和板卡共用模块。[upright_dump.scad](upright_dump.scad) 引用传动、五金和接头，供现行上盖、斗体及运动检查使用。
- [parts](parts/) 中有 19 种现行零件及试样。底条与柱顶试件还用于装配校验，七类传动零件用于按打印前偏移量还原扫掠下界。打包时逐件校验 SHA-256。
- [baseline](baseline/) 保留前移板框、降塔及换斗前的装车参考数据，供[稳定性对比](../m25_low/stability/README.md)和几何校验使用。对照数据的摘要锁定在 [reference.py](reference.py)。原厂底盘从 [WAVE ROVER 车模](../../../vendor/waveshare_wave_rover/WAVE%20ROVER_MODEL_STL.stl) 按四孔坐标变换读回。
- [柱位](mount_reference.json)由发布脚本重查两份原厂 DXF。[板卡孔位](HOLE_REFERENCE.md)用于试配。[切片预设](slicing_profiles/provenance.json)与[离线切片依据](../../../vendor/bambu_x2d/SLICING_REFERENCE.md)用于重建打印包和 X2D 工程。

## 参考数据来源

Git 提交 `8bdd2f59cee6702295954b9ff93ed5162af58f2c` 保留提取前的完整模型。提取时核对以下两个源文件。

| 文件 | SHA-256 |
|---|---|
| M25-40-stack-X2D-PETG.zip | `74765a5ac571ba5acbf2d0d5433c82382317fe0e57cf0124935027da2304e991` |
| M25-40-stack-VIEW-ONLY.stl | `cb919fb4bcdd8524a55326e008163db83b8ec898dffe30ae0d85e27ed575e182` |

从原包按清单提取除 upper、middle、bucket 外的分件及柱肩图片。`geometry.npz` 中的 `upper_stl`、`bucket_stl` 是质量与截面校验所需的原始字节，`frozen` 为原整车零起点半开区间 `[546006, 613026)` 的小端 32 位浮点三角形坐标。相机、后铰、传动及雷达使用原面序重装。旧斗、旧板框和旧上盖只参与对照。
