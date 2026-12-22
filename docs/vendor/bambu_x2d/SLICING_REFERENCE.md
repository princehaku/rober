# X2D / PETG 离线切片比较

核对日期：2026-12-09。低位后卸版沿用这套预设。证据范围为官方切片器离线估计；实际材料品牌、打印板、流量、试打、负载和实车稳定仍待验证。

## 工具来源

- [Bambu Studio 2.9.2.65 官方发布](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.02.65)，发布日期 2026-12-08。
- [官方 Windows 便携 ZIP](https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/Bambu_Studio_v02.09.02.65-20261207204539.zip)，460406830 字节。
- ZIP SHA256 `bd011efb3be7dcd3038e78b24469db97e57c21fe08599ad658668261b3f0cd9b`，下载后与 GitHub Release API 资产 `digest` 一致。
- `bambu-studio.exe` Authenticode 状态 `Valid`，签名主体 `Shanghai Lunkuo Technology Co., Ltd`。
- 本机工具路径 `E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe`；程序与大压缩包仅在本地 `.git/info/exclude` 排除，未修改已跟踪 `.gitignore`。
- `--help` 实跑退出 0，输出 `BambuStudio-02.09.02.65`。未安装、未更改注册表/文件关联、未登录或连接打印机，未发送打印任务。

机器、工艺、耗材完整 JSON 及 17 个官方源预设的 SHA256 见 [固定预设来源](../../hardware/cad/_shared/slicing_profiles/provenance.json)。脚本同时校验 EXE、BambuStudio.dll 和三个 JSON 的哈希。

## 官方 CLI 与预设解析

[官方 CLI 文档](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage) 要求 `--load-settings` / `--load-filaments` 使用完整配置。本文从 ZIP 内 `resources/profiles/BBL/` 按 `inherits → 顺序 include → 子配置覆盖` 展开，不依赖用户账户预设；原始链文件名及哈希留在 provenance。

| 项目 | 固定比较输入 |
|---|---|
| 机器 | `Bambu Lab X2D 0.4 nozzle`，主喷嘴 / `filament_map=1`，3MF `first_extruder=0` |
| 工艺来源 | `0.20mm Standard @BBL X2D` |
| 层高 / 墙 / 顶底 | 0.2 mm / 6 墙 / 顶底各 6 层 |
| 填充 | 15% gyroid |
| 支撑 | normal(auto)，仅打印床，阈值 30°，单材料 PETG |
| 附着 | outer_only，5 mm，模型间隙 0.1 mm |
| 耗材来源 | `Generic PETG @BBL X2D 0.4 nozzle`；密度 1.27 g/cm³、料径 1.75 mm |
| 板型 | Textured PEI Plate，仅作双方一致的比较输入；实际已安装板型未知 |
| 方向 | STL 导出朝向；排床仅平移；`--allow-rotations=0`；不传 `--orient` |
| 数量 | 每类单件单板结果乘装机数量；16 类、21 实体，试件另计 |

支撑间距、温度、速度等其余设置继承固定 JSON。每次切片导出 `resolved.json`，脚本逐项检查重点参数，并在单件对照中比对设置摘要。Generic PETG 和 Textured PEI 选择仅用于对照，无法证明与用户实物匹配。

机器预设的主喷嘴高度写为 261 mm；项目按照 [本地打印参考](PRINT_REFERENCE.md) 的官方手册口径继续采用 260 mm，XY 两侧各预留 5 mm。脚本检查模型包络，支撑实际可打印范围仍由切片器检查。

## 已定位的 Windows CLI 行为

1. 官方 Windows 启动器会 `AttachConsole` 并重开 stdout/stderr；普通进程重定向可能得到空日志。脚本通过无可见控制台的 Python worker 执行真实 EXE，捕获 CLI 输出，并将 Studio 数据目录限制到 TEMP。
2. 同时使用 `--outputdir` 时，`--export-3mf` 传相对文件名 `sliced.3mf`。首轮传绝对文件名导致目录重复拼接、返回 -13；修正后同模型退出 0。
3. 官方排床默认 `allow_rotations=true`。首轮后筒被自动旋转，3MF 方向守护拒绝该结果。查阅本版本 [Config.cpp](https://github.com/bambulab/BambuStudio/blob/v02.09.02.65/src/libslic3r/Config.cpp) 的 `read_cli`，确认 `--key=value` 可显式赋布尔值，随后采用 `--allow-rotations=0` 重切，失效旧缓存。未使用不受支持的 `--no-allow-rotations`。

## 计量与复现

[共用切片工具](../../hardware/cad/_shared/slice_compare.py)提供计量自测和单件离线切片。[低位版发布脚本](../../hardware/cad/m25_low/release.py)按装机数量汇总，试样另计。重建 X2D 工程会写回两份同名文件，请先另存个人修改。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/_shared/slice_compare.py --self-test
python -B docs/hardware/cad/m25_low/x2d/build.py
```

总量取官方 `result.json` 的 `total_used_g`。脚本从 3MF 中读取 G-code，按相对 E 模式下各层 XY 路径的正挤出量计算模型、支撑和附着质量，排除单独退料恢复，并核对总量。命中缓存时仍校验工件摘要、配置和朝向，重新统计耗材。

按[正式清单](../../hardware/cad/m25_low/print_quantities.json)逐件计入支撑与外沿约 804.03 g。[X2D 原始工程验证](../../hardware/cad/m25_low/x2d/verification.json)另列试样 4 盘和正式件 6 盘的合盘结果。个人修改支撑材料或其他切片参数后，请以重新切片结果为准。

## 验证边界

离线切片未连接设备。支撑拆除、材料用量、PETG 强度、N20 带载和实车防翻仍需实测。
