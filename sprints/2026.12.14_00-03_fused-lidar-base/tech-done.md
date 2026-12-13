# 一体雷达门架底座 · 完成记录

`sprint_type: micro`。单Hardware owner，单一主底座替换；用户希望取消雷达脚M3并消除叠层视觉。直接在E树独立v8目录实现，根已看纯件、整车与实际层图并授权限定交付。未发送打印/设备动作，无OKR数字上调。

## 实际改动

新`docs/hardware/cad/x2d_fused_v8/`：直接引用v7的`fused_base.scad`、纯净单体`fused_base.stl`、微型探针/验证入口、冻结引用清单、三个真实预览、实际切片预览/支撑层图、验证/实切/支撑JSON、注释等价证明和README。只在`dump_as_built_plan.md`顶部追加一条可选入口；本记录属于当前micro。v7及历史版保留，原E无关文件不动。

底轨一体长出两侧开窗直柱，根部实交叠5 mm；取消独立脚垫、下桥和鼻端中央细横连，旧四雷达脚孔/六角窝填实。柱X88..112/Y±40..56，根55..76、窗12×47；顶台包络56×112、顶145/设备预算轴X100。实际圆底支承仅在中央横梁/槽条，外侧台肩不作已接触声明。原相机/板托/侧夹撑/斗/驱动和四柱1.6 mm短牙台保持。跳过v7 base和lidar_bracket、lidar_feet四套五金；34实体/21装机类型，M3×16/30=23/4、普通母31、平垫30，原M2.5各4。

已重新查阅AGENTS、OKR、本地vendor索引、X2D打印/切片/M3、Orange Pi机械及WAVE ROVER原车PDF/DXF/STL入口。打印范围与标准件来自本地参考；新增尺寸为设计预算，雷达外壳及安装孔未猜定。

## 验证结果与修复

```powershell
E:/rober/tools/openscad/openscad.com -o docs/hardware/cad/x2d_fused_v8/fused_base.stl -D 'v8_view="print"' docs/hardware/cad/x2d_fused_v8/fused_base.scad
# 三视图按same-source的v8_view=single/assembly、dump_angle=0/40及固定相机真实渲染。
$env:PYTHONPATH='E:/rober/tools/cad-python'
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_fused_v8/verify.py --openscad E:/rober/tools/openscad/openscad.com --slicer E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe
git diff --check
```

OpenSCAD导出/渲染退出0。`PASS single connected volume /188x244x95 /roots /4 M2.5 floors /filled holes /no feet+bridge /slots /8 CGAL /BOM /continuous motion`；工具/EXE/DLL/全部固定配置SHA守护通过，实际排床和单件实切退出0。支撑路径另由当前入口`support_review()`实际执行通过，主入口已纳入同一方法供复现。

- 单件水密、正体积、单连通，打印最小点0、包络188×244×95，加双5 mm边198×254。四M2.5孔和1.6薄台、原脚孔填到框顶、前排无脚垫、无下桥、柱腿连续、槽空/边实均取最终STL实证。
- 8实体检查包含相机体、相机支架、完整口径视锥、**强制开启线束**、顶槽Ø8工具，以及0/20/40斗对固定件接触。原休止承托面允许零体积接触，其余不得穿透。实际回声确认lidar_feet=0、其它组数量保持。
- 继承已冻结运动数学，并按161角度样本/半步导数界，斗对Ø65预算左缘余7.09276 mm、驱动对门架余3.46192；限制世界Z≥145后的驱动X连续上界61.56151<设备左缘67.5。扫描Z165：0°无斗交线；40°后向遮挡半角33.33074°，如实保留卸料控制互锁缺口。
- 同固定PETG配置，一体248.895508 g，其中模型216.966015/支撑31.016143/附着0.913346；替代两件279.598816，整套34实体608.546986，比v7少30.703308，主要支撑收益。CAD体积305266.556高于两件旧合计288664.492，不把耗材变化说成实体减料。
- 实际G-code正挤出支撑11023段，中央开放区9278段；侧窗内0段、窗顶实际桥接。最高支撑世界139.8，实际层图139.8/123.2。开口给出前后接近路线，物理拆除和12 mm桥质量仍待试打。

失败修复：首次打印平移误用旧预平移参数，改为[94,116,-50]再导出实测归零；切片接口按真实三元返回解包；扫描后处理构造Path触发未装SciPy，改为直接三角面截线。线束探针显式开启，删去失效旧横连正控制。全部当前几何检查最终通过。零厚接触质量积分出现运行警告，接触体积与指定平面规则仍通过，未当作承载证明。

最终补中文技术注释时仅改注释，前后评估打印CSG和STL字节完全一致，Python AST完全一致，`comment_only_proof.json`明确记录旧/新字节及复用边界，没有重新导出/重排已实切STL。最终静态核中文注释>20%、AST、文件链接/图片边缘、限定空白和冻结引用；Git交付只限v8目录/顶部入口/本记录，精确提交和回读证据由最终回复给出，避免提交自引用SHA。

## 剩余风险

单件损坏要整件重打；实际雷达未选、防脱和真实底壳接触/安装孔未设计。PETG层间、桥接、支撑剥离、预紧蠕变、铜柱截面和短牙、相机/工具/线束真实尺寸需试配。N20持续负载、失电保持及真实整车500 g卸料防翻未知，扫描互锁未实现。没有把CAD/离线切片提升为HIL或安全承载认证。按用户明确机械优先级，保持其它OKR及原软件blocker状态。
