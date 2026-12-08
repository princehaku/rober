# X2D / PETG 离线切片比较

核对日期：2026-12-09。适用于 v5→v6 用料对照。证据范围为官方切片器离线估计；实际材料品牌、打印板、流量、试打、负载和实车稳定仍待验证。

## 工具来源

- [Bambu Studio 2.9.2.65 官方发布](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.02.65)，发布日期 2026-12-08。
- [官方 Windows 便携 ZIP](https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/Bambu_Studio_v02.09.02.65-20261207204539.zip)，460406830 字节。
- ZIP SHA256 `bd011efb3be7dcd3038e78b24469db97e57c21fe08599ad658668261b3f0cd9b`，下载后与 GitHub Release API 资产 `digest` 一致。
- `bambu-studio.exe` Authenticode 状态 `Valid`，签名主体 `Shanghai Lunkuo Technology Co., Ltd`。
- 本机工具路径 `E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe`；程序与大压缩包仅在本地 `.git/info/exclude` 排除，未修改已跟踪 `.gitignore`。
- `--help` 实跑退出 0，输出 `BambuStudio-02.09.02.65`。未安装、未更改注册表/文件关联、未登录或连接打印机，未发送打印任务。

机器、工艺、耗材完整 JSON 及 17 个官方源预设的 SHA256 见 [固定预设来源](../../hardware/cad/x2d_lightweight_v6/slicing_profiles/provenance.json)。脚本同时校验 EXE、BambuStudio.dll 和三个 JSON 的哈希。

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
| 数量 | 每类单件单板结果乘装机数量；22 类、35 实体；d7 衬片 ×8、board_clip ×4、打印 washer ×2 |

支撑间距、温度、速度等其余设置继承固定 JSON。每次切片导出 `resolved.json`，脚本逐项检查重点参数，再要求整套所有实际配置 SHA256 相同。Generic PETG 和 Textured PEI 选择仅用于对照，无法证明与用户实物匹配。

机器预设的主喷嘴高度写为 261 mm；项目按照 [本地打印参考](PRINT_REFERENCE.md) 的官方手册口径继续采用 260 mm，XY 两侧各预留 5 mm。脚本检查模型包络，支撑实际可打印范围仍由切片器检查。

## 已定位的 Windows CLI 行为

1. 官方 Windows 启动器会 `AttachConsole` 并重开 stdout/stderr；普通进程重定向可能得到空日志。脚本通过无可见控制台的 Python worker 执行真实 EXE，捕获 CLI 输出，并将 Studio 数据目录限制到 TEMP。
2. 同时使用 `--outputdir` 时，`--export-3mf` 传相对文件名 `sliced.3mf`。首轮传绝对文件名导致目录重复拼接、返回 -13；修正后同模型退出 0。
3. 官方排床默认 `allow_rotations=true`。首轮后筒被自动旋转，3MF 方向守护拒绝该结果。查阅本版本 [Config.cpp](https://github.com/bambulab/BambuStudio/blob/v02.09.02.65/src/libslic3r/Config.cpp) 的 `read_cli`，确认 `--key=value` 可显式赋布尔值，随后采用 `--allow-rotations=0` 重切，失效旧缓存。未使用不受支持的 `--no-allow-rotations`。

## 计量与复现

入口为 [slice_compare.py](../../hardware/cad/x2d_lightweight_v6/slice_compare.py)：

```powershell
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_lightweight_v6/slice_compare.py --self-test
python -B docs/hardware/cad/x2d_lightweight_v6/slice_compare.py --slicer E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe --baseline docs/hardware/cad/x2d_structural_v5 --candidate docs/hardware/cad/x2d_lightweight_v6 --quantity-map docs/hardware/cad/x2d_lightweight_v6/printed_bom.json --output docs/hardware/cad/x2d_lightweight_v6/exports/slicing_comparison.json
```

总量取官方 `result.json` 的 `total_used_g`。模型/支撑/附着分项取 3MF 内真实 G-code 的 `FEATURE` 角色和相对 E 路径挤出量，按固定料径/密度换算；支撑含 interface/transition，附着含 brim/skirt。只累计层内 XY 路径的正 E，排除单独退料恢复。分项之和必须与官方总量相符，否则拒绝输出比较结论。G-code 的体积字段标注未参与克数计算。

首个 v5 雷达支架探针切片退出 0；官方总量约 110.407257 g，角色复合约 110.407259 g，含大量支撑。该数值用于工具可行性核对；最终完整套件及变化件以 [切片比较报告](../../hardware/cad/x2d_lightweight_v6/exports/slicing_comparison.json) 为准。

缓存键包含 STL 字节哈希、三个配置哈希、EXE/DLL 哈希、朝向合同与脚本计量合同版本。未变几何复用真实切片工件；变化件重切。缓存命中仍由当前脚本重新验证配置、朝向和顶点包络，并从真实 G-code 重算各角色用料；派生 record 中的旧克数不被直接信任。批次入口固定完整脚本 SHA256，所有派生记录与正式报告使用这个入口指纹，发布前再次确认磁盘源码未变；途中编辑会拒绝发布，保留真实工件供下轮重算。数量表 SHA256 与逐项乘数量的汇总规则也归档。真实缓存派生总量改为 99999 g 的反例、临时源码中途编辑的反例均已通过拒绝或重算验证。

报告保留每件数量、两版输入哈希、单位旋转/缩放矩阵、解析配置指纹、分项与总量。小型日志包保留命令、stdout/stderr、官方结果及一份共同的实际解析配置；大 3MF 和 G-code 留在 TEMP，不作为获准实机打印文件发布。

发布前还重新核对每份 STL、配置和数量表字节，导出归零或换表发生在批次中途时拒绝发布。真实缓存批次中途修改临时数量表的反例已被拒绝，上一份报告保持原样，未重切未变件。

## 本轮冻结输入的比较结果

当前正式报告对应主斗 SHA256 `35c2e2cbd3901dddd0a076c7a4e3ee2e9bb6cbf0468f25e693e495bc3ffcab15`、雷达支架 `5fb59fb30373f1b5fc642e6b70a4b8de7105698691ccd13d2b4523afe34c9cfa`，主制造源 `lightweight_dump.scad` 为 `5d0cb6bb31ac03d94d0c0f5a3e1450d0b78b2aff6d3ca5b495a0e364e29a8c7a`。主斗已补顶边带、u88 连续横筋及节点搭接以恢复结构守护；最终横筋底翼为 14×2 mm、Z−1..1，与 2 mm 连续皮连接，旧 2 mm 帽腔已消失。正式导出归零/重排使两件 STL 字节变化后，已按上述最终字节重新真实切片，未直接回填哈希。底座恢复 v5 原 STL 字节，其余装机件相同。两件变化几何均有独立真实切片工件，复用件也由当前解析器重新核对。

| 估计 PETG 用料 | v5 / g | v6 / g |
|---|---:|---:|
| 模型 | 520.005 | 495.659 |
| 支撑（含 interface/transition） | 112.947 | 111.110 |
| 附着 | 3.331 | 3.129 |
| 完整装机套件总量 | **636.283** | **609.898** |

同设置、同导出朝向、35 实体下，整套估计降低 **26.385 g / 4.147%**。主斗总量 217.540→204.594 g；雷达支架 110.407→96.969 g；底座 153.278 g 保持。主斗支撑从 7.324 增至 12.558 g，净节省已扣除该增加。结构补强后的正式用料高于中间薄壳版本，采用当前加固几何的真实切片数字。曾试底座通窗在 6 墙下使实际估计用料增加约 0.275 g，已依据切片结果撤掉该几何改动。支撑和附着只计打印耗材，不能作为装机重心的配重；装机质量评估须单独采用模型部分及实际五金、设备数据。

上述数值代表固定预设下的离线估计，实际打印前仍需复核实料、板型及支撑拆除路径。

[支撑快速检查](../../hardware/cad/x2d_lightweight_v6/exports/slicing_support_review.json) 已按最终连续底翼重做。旧帽腔几何及其支撑结论失效；对原近似坐标窗再次扫描，正 E 支撑端点为 0。该结果仅覆盖这些旧坐标窗，整桶仍有约 12.558 g 自动支撑，其他接触面、拆除通道和表面质量仍需逐层预览及 PETG 试打。未用端点计数认证实际可拆性。

## 剩余边界

- 自动床面支撑用于同口径比较，拆除通道、盲腔困支撑及内壁质量仍需逐板预览。v5/v6 原朝向保持一致；若优化姿态，应新增两版同姿态对照。
- 一类一板后按数量累计，合板可能减少附着和启动开销；当前未把合板收益并入几何减料。
- 实际打印机额外清料、流量校准、失败和实物密度差异可能改变克数。估计用料无法替代称重。
- 该流程无打印机网络操作，也未证明 PETG 强度、疲劳、蠕变、防松、N20 带载或实车防翻。
