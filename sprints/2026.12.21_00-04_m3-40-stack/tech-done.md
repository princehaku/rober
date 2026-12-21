# 三段导套与一体中框

sprint_type: micro

## 实际改动

以 19ebc866 为基线，新建 [三段导套试装包](../../docs/hardware/cad/m3_40_stack/README.md)。四根完整铜柱上放两根同款下条、带四闭环的板框、四片按实缝裁的绝缘软环和新版上盖，取消全部扎带和耳。板框四角 M2.5、顶端 M3、翻斗、相机梁、雷达台和前后斜撑不变。新增 SCAD、四个 STL、三张图、两张 A4 纸样、安装说明、完整 ZIP、整车查看件、导出和核验脚本及摘要。原目录冻结，仅在实车计划首页加索引。

## 验证结果

已读仓库纪律、OKR、厂家索引、WAVE ROVER 原厂模型、Orange Pi Zero 3 手册及机械参考、M3 规格和 X2D PETG 离线切片参考。上轮四孔资料和接口预算沿用。[实测网格摘要](../../docs/hardware/cad/m3_40_stack/verification.json)与[切片记录](../../docs/hardware/cad/m3_40_stack/slicing.json)随版本交付。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/m3_40_stack/release.py --build --preview
python -B docs/hardware/cad/m3_40_stack/release.py
git diff --check -- docs/hardware/cad/m3_40_stack docs/hardware/dump_as_built_plan.md sprints/2026.12.21_00-04_m3-40-stack
```

- 两次均通过。下条、中框、新上盖、试样为单实体正体积，1972、4396、10798、1792 面。X2D 0.4 PETG 单件分别约 2.731、12.974、502.281、7.784 g。下条和中框支撑为零，G-code 抽核上段内支撑至 Z38.8、试件至 Z21.8，拆撑待试。
- 原模型共面异件靠近左后柱，采用 4 mm 窄底联成双孔条防转。每条接触投影 242.507 mm²，厂家壳面上下均覆盖，独立只读复核一致。过柱居中径向余 0.4405。初次探针落在工具井扩口，改在半径 6.2 复核全高。前斜撑投影用距柱心二维截距剔除纯侧向误报。四环每处 36 向截线验证实际贴合。
- M2.5 三组模型杆到槽壁最小 0.35、0.361、0.40。后四口、TF、散热和顶部工具核对通过。螺尖预算余 2.2..2.6，前端探针余 3.21，原斗运动下界 42.7。整车 623840 面回读。ZIP 28 条目，15 类 19 装机件与 6 类试件，逐项比对 CRC 和 SHA256，通过差异检查。

## 剩余风险

4 根 40 高柱和底部可靠固定为试装条件，60 mm 原柱不能直接沿用。Ø9 深 2 柱根、壳面和排针、板四角、泡棉预紧、消隙与肩位均需实测。软环内外各约 0.49 边缘，单面背胶居中轻贴。未下发打印、未测实车插拔、热、耐久或承重，不能推定防翻通过。
