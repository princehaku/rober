# M2.5 低位后卸试装技术计划

## OKR 最低优先级核对

[OKR 第 4.1 节](../../OKR.md)最低为 O5 云端约 85%。用户明确指定本轮优先解决后卸翻车和上装高度，直接支撑整车交付，不涉及云端。继续既有目标，本轮不调整 KR、不增加完成度、不归档新 KR。

## 分工与接口

以 `docs/hardware/cad/` 下 `m25_40_stack/` 与 `m25_40_stability/` 为只读基线。按 [vendor 入口](../../docs/vendor/VENDOR_INDEX.md) 核对 WAVE ROVER 模型和 DXF、Orange Pi Zero 3 机械参考、N20 及 X2D 切片资料。沿用基线坐标、铰轴和驱动接口，单位 mm。以下相对路径以 `docs/hardware/cad/m25_low/` 为根，四项可并行。

| 责任人 | 唯一写入范围 | 工作与验收 |
|---|---|---|
| cover_cad | 根目录顶层文件，另可更新 `docs/hardware/dump_as_built_plan.md` 顶部及本轮 `tech-done.md` | 主责上盖、Pi 向车头 30、雷达架降低 8。复查端口及装配间隙，约定防倾脚接口，集成整车彩图与预览 STL、分件与试件 ZIP、X2D PETG 离线实切和 README |
| bucket_ic | `bucket/` | 保持外接口和连续底壁，调整内坡防挂、减后重，核对几何及新旧差异 |
| skid_ic | `skid/` | 与主责确认连接点，设计免手动固定防倾脚，检查安装、行驶离地、轮胎及翻转干涉 |
| cover_fit | `stability/` | 独立核对新上装，回读最终质量与几何，比较 250 g、500 g 在平地、后低 5°、坡上叠加扰动时的 0–40° 卸料和挂袋工况 |

## 验收命令

在仓库根目录执行。子件先自检，主责生成整车后用新数据复跑稳定性并回读交付包。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/m25_low/bucket/check.py
python -B docs/hardware/cad/m25_low/skid/check.py
python -B docs/hardware/cad/m25_low/release.py --build --preview
python -B docs/hardware/cad/m25_low/stability/check.py
python -B docs/hardware/cad/m25_low/release.py
```

## 边界与交接

未接地的防倾脚不计入初始支撑，接地后的载荷及冲击需单列验证边界。标注雷达占位、重心、摩擦、N20 扭矩和切片质量假设。只做离线验证，不启动打印或操作实物。计划可执行，主责汇总验证后再做对照与结论留档。
