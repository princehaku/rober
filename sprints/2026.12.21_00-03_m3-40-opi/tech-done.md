# Orange Pi Zero 3 上盖安装框

sprint_type: micro

## 实际改动

在 155fbf4d 的四柱加固盖增加一件独立 [四槽小框](../../docs/hardware/cad/m3_40_opi/README.md)，不改已验上盖、不增加整层板。四颗 M2.5×14 穿 Ø3 主板角孔，隔柱和两片框垫分压。四条扎带各穿一耳、绕原 Ø14 套筒双环。先台外锁板再预穿直带，倒置盖推入，扣头朝同侧两柱之间。替换查看件中的无孔示意板和四插头。新目录提供 SCAD、STL、三图、A4 板孔纸样、ZIP、切片记录、导出脚本、说明及核验。在 dump_as_built_plan.md 开头新增入口，在厂家机械参考末尾追加本次复查范围。

资料复查包括 AGENTS、OKR、vendor 索引、原车 STL、Orange Pi Zero 3 手册 v1.6 第 11–14、16、19 页与七页电路图、X2D 与切片参考。手册明确板形与孔径，未标孔距。结合只读顾问独立核的两套第三方模型，复查孔距、SD 方向、竖装两口和 HDMI 接地耳。见 [原始证据和坐标转换](../../docs/hardware/cad/m3_40_opi/HOLE_REFERENCE.md)。官网英文机械包下载配额耗尽，中文分享受限，未直接取得原包。两套模型仅作设计旁证。

## 验证

在 E:/rober 将 PYTHONPATH 指向 tools/cad-python，实际运行以下命令，无下发打印。

```powershell
python -B docs/hardware/cad/m3_40_opi/release.py --build --preview
python -B docs/hardware/cad/m3_40_opi/release.py
git diff --check -- docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md docs/hardware/cad/m3_40_opi docs/hardware/dump_as_built_plan.md sprints/2026.12.21_00-03_m3-40-opi
```

- X2D 原固定配置 PETG、0.4 喷嘴、0.2 层高，实切 1807 秒，模型 7.662 g、外沿 0.594 g、支撑 0。小框 1660 面、封闭正体积单体、88 × 73.435 × 9。首轮槽宽 3.7 收至 3.4，框顶增加同款分压垫，定稿已重新实切。
- 三套孔位截线测试，示意、衍生、手量模型杆到槽壁最少 0.350、0.361、0.400。四耳与 Ø16 挡环径向余 0.3455，四穿带孔与扣头通过。已修正不区分斜面控件与天线的测试和前斜撑粗包围盒误报，按实际带高截断后检查截面距柱轴。
- 原车电子件最高 Z2。螺尖间隙 2.2..2.6。服务通道最窄相邻线头 0.67，TF、散热、工具通道和运动下界 Z42.7 校核通过。整车查看件 621048 面读回一致。26 个 ZIP 条目校 CRC、字节、摘要、14 类装机 17 件及 6 试件，整套约 788.253 g。三图及纸样比例通过，Git 差异检查无错误。

## 剩余风险

无实车、实印或真实插拔证据。HDMI 整体包围盒至 Ø4.5 头余量约 0.17，先核焊耳和板角。扎带轴向间隙叠加可达约 1，仍要查螺尖、原车板针及线束。上盖需四根等高且下端可靠固定的 40 mm 柱，60 mm 不直接套用。稳定、耐振、热测、承压、防翻及自主翻斗未在本轮验证。
