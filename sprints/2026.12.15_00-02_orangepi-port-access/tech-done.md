# Orange Pi端口可达演示 · 完成记录

`sprint_type: micro`。单Hardware owner，目标为四口后向插拔与单块PCB托替换。根已核实际几何报告、最终切片、静图和演示，授权限定Git交付；实际提交与远端回读状态由最终回复提供，不在本文嵌自身提交SHA。

## 实际改动

仅新`docs/hardware/cad/x2d_port_access_v10/**`、`dump_as_built_plan.md`顶部一条入口及本记录。引用冻结V9/V8/V7；主框、四铜柱M2.5、两内轨、相机、斗/驱动原位置保持。按照本地Orange Pi手册PDF13正反面图纠正原板模型左右镜像：接口−X、26Pin+Y、13Pin−Y，Y负到正依次RJ45/USB-A/Type-C/Micro-HDMI。新托盘四压片改至(-47,30)、(-3,30)、(-31,-30)、(-3,-30)，锁耳和轨接触边保持，不增加五金种类或数量。

交付一块64×75×9mm新托STL、参数SCAD、21项实体报告、实切、全车/近景/薄工具/抽盘图、9个真实CAD关键帧、自包含往返HTML和实际控件逻辑校核。V10完整ZIP仅替换V9中的board_tray；29类STL/19装机类型/32实体，28个继承STL逐字节不变。M3×16=19、M3×30=4、母27、垫26和原M2.5母垫各4保持；D7仍仅演示档，先试片选实际档后装8片。

已重读AGENTS、OKR、vendor索引、Orange Pi机械参考与手册接口图、X2D打印/切片资料、V9及原车实际STL。50×55 PCB轮廓和相对接口方向有本地来源；端口中心、壳高、插头、工具、卡座及元件均为可调预算。

## 验证结果与修复

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --export
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --check
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --slice
python -B docs/hardware/cad/x2d_port_access_v10/verify.py --images --deliver
node docs/hardware/cad/x2d_port_access_v10/check_demo.js
git diff --check
```

OpenSCAD2021.01、实际布尔、网格、X2D固定配置离线切片、图片、打包和控件退出0。实际输出`PASS 21 continuous/interface checks`、`PASS actual HTML script: ping-pong, captions, pause/resume, slider, 5 tabs, 13 embedded PNGs`、`PASS offline demo and 33-entry print package; only board_tray STL replaced`。

- 四插头130mm连续进出、相邻其它口在位、四个6mm宽窄夹具抓取区、薄工具按扣、两日常线束及相邻线对插头扫掠、完整板卡/背面元件、横锁工具、TF服务区与带板/压片/五金125mm连续抽盘通过。抽盘使用窄凸核Minkowski和，保留真实轨槽；未用整托凸包填平。未卸两横锁的反例正体积相撞；工具实际接触突出卡扣为真阳性。PCB承托Z26/27.6与TF窗口Y±23.5仅允许已声明的零厚面，任意正体积仍拒绝。
- 窄头护套宽16/15/10/9mm，Type-C/HDMI间0.5mm。三倍宽反例实体相撞；另对单个HDMI变12mm、供电仍10mm作精确盒体反例：中心距10、Y重叠1、预算重叠132mm³，拒绝。网口主体可见顶Z41、卡扣顶43，扁工具Z42.8..48.8只压突出卡扣；未承诺徒手可按。
- 真实厂家车壳/轮胎最高Z11.416947；两日常线束最低13.2，保守竖向净1.783053。连续驱动半径/轴向界最低52.699997，斗下界61.523845；端口工具最高48.8，保守分离3.899997。该界针对低位端口区，不替代历史完整机构/扫描限制。USB与供电分别从后下弯至两侧收纳，未保留原挡四口的X−65横线；未把未测量的另一端接头凭空连接。
- 最终STL SHA256 `93d789acd0637cd2805c1b9a801fa48f6c7a7d137c8a4df93a53e175584d285d`，水密、正体积、单连通、真实归零64×75×9。冻结后重新实际离线切片7.600640g，模型5.327148/支撑2.273492，估时2078.159秒；几何报告、实切、清单、ZIP均同一字节。实际板材/品牌与支撑拆除仍待试打，未下发打印。
- HTML真实脚本用Node VM与最小DOM跑往返、倒序字幕、滑动暂停、恢复和五图签；所有13张PNG自包含，另目视静图。DOM逻辑验证未冒充真实浏览器鼠标验收。

定位并修复：本地无fitz，改用已有pypdf提取手册图、PIL仅转文档格式；OpenSCAD空交集日志可能在stdout，合并两流判断；trimesh无可选图引擎，复用冻结并查集。整车临时入口相对import丢车壳，改绝对厂家STL并检查导入警告。托盘重复导出面顺序改变哈希，改显式`--export`、验收只读，最后按冻结件重切。补中文技术注释仅增加独立说明行，非注释源码逐字一致、所有其它依赖字节一致；`comment_equivalence.json`明确记录旧/新源码与缓存key及21项真实CGAL输出原字节复用，无静默哈希重绑。

## 剩余风险

真实插头护套/PCB版本/元件高度、卡扣形式、窄工具手感、压片空白边、线材弯曲半径/长度与另一端接续都需实配。四口可达基于预算；宽HDMI头明确不放行。日常仅USB与供电定义运行收纳；网线/HDMI短尾仅静止维护，开车和卸料前拔下收妥。TF/排针维护需断电拔线、卸两横锁，手托抽盘125mm；抽出后不能自承，不带线硬抽。

PETG配合/层间/蠕变、真实铜柱/衬片、雷达防脱、N20带载/失电保持、卸料扫描互锁和整车防翻保持未验。本轮没有真实设备、HIL、打印任务或OKR数字上调。旧V7–V9及原无关路径（含tools）只读，限定发布状态与远端回读由最终回复说明。
