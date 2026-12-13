# v6耗材配色展示

## 范围与方案

sprint_type: micro。

用户确认已有红/橙/绿/白/黑/灰耗材，沿用灰承重件、橙斗、黑传动壳、白试片，红绿可留小标记。仅生成真实CAD配色展示与32类耗材表，旧v6全部86文件冻结；雷达本体防脱与高支架根部仍待修改。

Hardware owner x2d_cad单线实施/验证/交付。隔离树`C:/Users/haku/.codex/worktrees/filament-colors-v6/rober`、分支`codex/filament-colors-v6`。新鲜远端fc301de55d2c907f7f55c1c70782b31dfbded962为d34祖先后的快进，本树已先ff到fc301；新发布25件减件版全部保留，当前配色明确针对v6的22装机类/35实体。

## 实际改动

- `docs/hardware/cad/filament_colors_v6/`：只读制造目录的render_palette.py、可直接打开的palette_preview.scad及palette_drive.scad、32行CSV/JSON、旧86文件SHA清单、真实收斗/40°原图与带图注预览、验证JSON、README和局部.gitattributes。
- 展示副本仅替换color字面量，并将fasteners/joints引用指回原v6、drive指向展示副本；厂家车模仍解析到同一路径。禁止硬链接回原源。黑壳采用不透明黑，铜柱/金属/真实PCB保参照色。
- `docs/hardware/dump_as_built_plan.md`仅顶部追加配色入口和雷达待改说明。旧v6源码、验证JSON/图片/STL/ZIP/README均未写入，没有重新打包或改制造尺寸。

## 验证结果

`PYTHONPATH=E:/rober/tools/cad-python`，执行：

```powershell
python -B docs/hardware/cad/filament_colors_v6/render_palette.py --openscad E:/rober/tools/openscad/openscad.com
```

实际退出0：`PASS 86 frozen files / color-only code equality / same dependency bytes / 2 OpenSCAD poses / 32 types / 35 installed / image bounds`。

- 剥离颜色、逆还引用后的两份代码逐字相同，几何文本未变；原依赖SHA和解析路径相同。
- 原v6清单与86个SHA前后相同，主源仍5d0cb6bb…8c7a，工程ZIP9b3e5e0a…fe22、打印ZIP4fa39b4d…0554。
- 真实OpenSCAD收斗/40°同相机渲染均退出0；两图原模型边界≥8px，不裁切。仅新增画布图注/色标，没有对CAD像素重染或AI重画。
- Python AST通过；31/150行有意义中文技术注释（20.667%）；32类CSV对应22类装机、6类试片、4备用衬片，装机总35。41个本地README链接通过。
- 根节点已实际查看两张图，灰结构/橙斗/不透明黑传动、图例、雷达待改提示及画面完整性验收通过。
- `git diff --check`通过；限定暂存时另核字节与局部属性，避免core.autocrlf改变新展示文件。

## 失败定位与风险

首个展示脚本注释比例不足20%，已就近补充编码、依赖、数量及图像验证逻辑说明后重新运行，当前比例通过。没有模型或渲染失败。未重复旧322姿态、CGAL、实切/强度或HIL测试，未发送打印。

STL不携带耗材分配，需在Bambu Studio按表逐件选择PETG或按颜色分盘，不假设AMS/自动换料。显示颜色不验证材料牌号、承载、防翻或雷达固定；雷达两个结构问题仍未整改，圆柱尺寸属于占位预算。

## Git交付

已授权仅提交本轮目录、安装方案顶部和本记录，以新鲜master为基点保留fc301的25件版；非强推发布后再安全快进E。E原七个未追踪文件已只读逐字节快照，禁止覆盖或暂存。实际发布SHA与同步结果由最终交付回执提供，记录不写自引用commit哈希。


唯一HTTPS非交互显式push退出128，原文：`fatal: Cannot prompt because user interactivity has been disabled.`、`fatal: could not read Username for 'https://github.com': terminal prompts disabled`。没有重试CLI、修改remote或凭据；按授权采用已连接GitHub的精确blob/tree/commit与新鲜expected_sha、force=false发布路线。远端发布及E快进读回的实际SHA由交付回执提供，保留本地审阅提交。
