# 低位翻斗的拓竹工程

sprint_type: micro

## 实际交付

本轮沿用 45b95af 的低位翻斗，未修改 STL、旧 ZIP 或原脚本。新增[拓竹工程、选盘指引、重建脚本与验证记录](../../docs/hardware/cad/m25_low/x2d/README.md)，在低位版首页增加入口。正式件 16 型 21 件分 6 盘，白色试样 7 件分 4 盘，对边 4.5 mm 备用单柱独立。每盘一种颜色，用 X2D 主喷嘴打印。

## 验证结果

依据本地 [X2D 打印参考](../../docs/vendor/bambu_x2d/PRINT_REFERENCE.md) 和[切片参考](../../docs/vendor/bambu_x2d/SLICING_REFERENCE.md)，核对原包、数量表和预设的字节摘要。Bambu Studio 2.9.2.65 首次未切片导出缺少第二物理喷嘴槽，重开切片返回 -100。按同版本实切配置补齐两个 0.4 mm 槽后，两个项目均能只靠工程重开切片。临时验证包未交付。

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/m25_low/x2d/build.py
git diff --check
```

重建退出 0。十盘全部成功，无越界、跳件或切片警告。多件同盘的模型外包框最小间隔 19.75 mm，逐三角坐标差小于 0.000005 mm。正式件 803.942 g，试样全打含备选约 35.01 g。上盖首层 Y 范围约 2.12 至 253.88 mm。两份可编辑工程均未携带实际分层 G-code 或制作主机路径。

## 剩余风险

已完成离线验证，未向设备发送任务。实际 PETG、板面附着、孔内支撑拆除、柱径、装配和载荷仍需实测。先试单柱和四孔，正式工程仅针对对边 4 mm 的选型。未更改原有机械风险结论或 OKR 进度。
