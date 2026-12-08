# Orange Pi 紧凑安装实施计划

**Goal:** 把电子大占位变为有实际承托/锁止/服务空间的紧凑Orange Pi板托，并降低整车平台。

**Architecture:** 新目录独立改版，读取本地Orange Pi机械参考和旧N20驱动。PCB轮廓、接口预算、散热预算及走线/绑带结构分别建模；可拆托架通过结构承轨固定，不靠PCB承受整车负载。

**Tech Stack:** OpenSCAD、现有Python CAD依赖、STL/PNG/GIF/ZIP。保留PETG和X2D打印边界，不伪造G-code或实际切片证据。

**Spec:** [prd.md](prd.md)。需求/owner/范围/命令已清楚，默认进入实现。

## 分工与文件范围

- x2d_cad独占 `docs/hardware/cad/x2d_board_mount_v3/` 全部源、验证、导出与README；可更新stable_v2 README顶部入口及 `docs/hardware/dump_as_built_plan.md` 顶部最新安装说明，维护本sprint tech-done.md。
- x2d_review独占 `docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md` 与VENDOR_INDEX Orange Pi机械入口；只读复核新CAD，可TEMP独立计算，不覆盖产品输出。
- 主节点维护其余阶段文档。旧v1/v2源/STL、旧N20、历史sprint和三个既有未跟踪目录保留。无GPIO/电气/ROS/控制修改。

## 设计输入与边界

- 已证：Zero3/H618、PCB50×55、4孔Ø3、端口同侧、SD在背面，来源和PDF页码见本地机械参考。
- 未证：孔中心距、板厚、每个接口高度/突出量、实际热沉和插头尺寸。采用参数化设计预算并标注，不把照片像素或常见板卡尺寸当事实。PCB孔不画成虚构精确布局。
- 目标板托约58×63；PCB X方向50、Y方向55，中心X约-25。USB/RJ45/TypeC/HDMI各有单独前向服务区，GPIO/散热在顶面有独立预算。
- 设计起点：托底Z约15、PCB约20、散热/线最高预算35–40，柱高50/框顶60/斗轴87/雷达scan165。高度只作为预算，最终由实际装配几何验证；原板仍由新框替换。
- 四孔X±29/Y±43、M2.5短牙安装台1.6维持；额外板托/轨道不用叠在该短牙中。旧N20内部牙形与名义几何不变，全球Z平移不改变内配合。

## 实施与验收

- [x] 实现小托架、双承轨、横锁及四边压片/调节槽，修复压片碰网口预算；孔距未证不造精确孔坐标，厚度/边缘仍需实配。
- [x] 取消大灰盒，PCB、热沉/排针、直插头及侧边扎带路径独立。后SD开窗贯通，侧横锁需完全取下后抽托。
- [x] 柱50/框顶60/斗轴87/雷达scan165同步，承轨并入内夹盖，预算全角检查通过；原短牙叠层不增加。
- [x] 默认/变参各82姿态及15非法输入通过；17项真实交集/抽拉检查完成，局部接触限定面，无实体穿透。
- [x] 18新+9复用STL水密/正体积/单连通/Z0/打印床通过，27项ZIP逐字节与CRC一致，旧驱动内部未变。
- [x] 分开比较旧预算、新50×55 PCB、60×65托主体及64×68锁耳、前向插头与顶面服务空间；平台降低10 mm不外推真实整车CG。
- [x] 板托特写、抽出示意、服务区、整车图/动画、完整打印包及说明完成，主节点已实际图文验收。限定提交/一次显式push结果由交付回执记录。

CAD owner运行：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_board_mount_v3/verify.py
python -B docs/hardware/cad/x2d_board_mount_v3/export.py --openscad E:/rober/tools/openscad/openscad.com
git diff --check
```

绑定新源、N20及复用数学/vendor参考的哈希；ZIP逐项/CRC、图像不裁切、AST、中文注释>20%和链接有效。实际Bambu Studio不可用时不宣称已切片。未改驱动不重复耗时牙形配合。

## Review focus

1. 用户能看清50×55板如何固定，托架是否实际可装，而非改成更小的占位盒。
2. 孔距未知是否被假数据掩盖，压片和支点会不会压元件或遮SD/GPIO。
3. 直插头/散热/服务预算真实显示，平台降低是否依靠删除线材区域。
4. 原四柱短牙、侧撑、承轨、PCB拆出路径及螺母工具都可达，未靠大范围豁免蒙混。
5. 单USB-A和未来扩展、未知实际热沉/连接线与PETG强度均留下正确实配边界，不扩大电控范围。

## OKR最低优先级核对

OKR.md 4.1最低为O10约12%。本轮CEO指定真实板卡装机改版，提供可试装结构，不替代AMCL/Nav2/HIL及真实送达，不提升产品OKR比例。最终复盘回顾。
