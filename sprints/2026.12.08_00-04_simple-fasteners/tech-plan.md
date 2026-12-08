# 翻斗紧固件统一实施计划

**Goal:** 新增采购收敛为两种长度M3螺钉、一种普通母和一种平垫，并交付真实可核对的试装模型。

**Spec:** [prd.md](prd.md)。CEO已授权改图，计划完整后自动执行。

**Architecture:** 新v4独立目录fork必要驱动几何；丝杆/齿轮数学可读复用并绑定哈希。后轴用16，固定耳局部头窝及母面让位容纳普通母，保持耳根与原翼宽；合壳扩大螺柱并用深工具井缩短有效夹厚，同用16。D轴用16的分体夹套置于齿轮下方，电机端面由s22调整到s19，独立下轴颈向s2.2延长恢复径向承托；检查整圈头母扫掠与轴根圆段。PCB压片M3轴留在板边外。上下铰接用30，所有更改以真实包络和两端公差验证收口。

## Owner与文件边界

- x2d_cad独占 `docs/hardware/cad/x2d_simple_fasteners_v4/` 全部源、验证、导出与README，`docs/vendor/bambu_x2d/FASTENER_REFERENCE.md`及PRINT_REFERENCE新增链接；可更新v3 README和实车方案顶部新版入口。只写本sprint tech-done。
- x2d_review只读专业咨询及最终源码/BOM/报告核对，不写生产文件或重跑整包。
- 根节点只维护本sprint前置三文档、side2side_check和final，核对证据与图片。旧CAD/驱动和三个无关未跟踪目录不动。

## 执行与验收

- [x] 以单一标准件表统计真实SKU、装机数量和备用；每处足牙/头母垫圈/尾端/装配工具路径可核对。
- [x] 实现PCB/锁、后轴、合壳、D轴夹持和同长度上下铰；检查PCB服务、抽拉路径、原1.6短牙安装台。
- [x] 新驱动整圈扫掠和全程；外壳boss/夹套/捕获母真实CGAL交集检查。保留原导程/行程/力臂，动力需求复算见tech-done。
- [x] 全运动及变参/非法输入；网格水密/正体积/单连通/Z0/打印床与附着边；ZIP清单CRC/字节/哈希一致，图片完整、AST/中文注释>20%/链接通过。
- [x] 整车、五金分布/特写、夹套/合壳细节与采购表交付，reviewer规格/质量均通过；限定提交与一次显式push结果由最终交付回执记录。

由实现owner运行，根节点不代跑：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_simple_fasteners_v4/verify.py
python -B docs/hardware/cad/x2d_simple_fasteners_v4/export.py --openscad E:/rober/tools/openscad/openscad.com
git diff --check
```

## 来源与风险

先读VENDOR_INDEX、N20商家图/参考、Orange Pi本地机械参考、X2D/Fast-Rite标准件基准。D轴3mm/夹持和PCB服务中未获厂家精确尺寸的部分列为设计预算。实际PETG收缩、旋转防松、扭矩/耐久/承载及防翻待实物，不在CAD验证中豁免。

板托本轮代价单列：v3主体60×65、锁耳64×68、PCB底Z22；v4主体60×72、锁耳64×75、PCB底Z26，为普通M3母/平垫/长螺杆留空间，PCB本体仍50×55。比较不得只用更早100×72电子线束合并盒代表v3。

## OKR 最低优先级核对

当前OKR.md第4.1表最低为O10约12%；本轮未针对导航主线。CEO明确指定简化机械采购，交付后续试装输入，理由具体且无需新增KR或改变完成度。收口时回顾该理由与证据边界。
