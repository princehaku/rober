# v5结构重设计实现

## 范围与状态

sprint_type: epic。唯一实施owner：x2d_cad；顾问x2d_review只读核对，根节点负责其余阶段。CAD、数字验证、可编辑源、完整打印包与实现文档已完成，等待根节点最终图文验收；实际切片、PETG打印、装机、载荷与动力测试未做。

用户本轮最终明确“保持全程自动，不增加手动步骤”，与当前默认结构一致。装配说明中的台面试装、卸载和断电检查属于首次装机/维护与验证，日常卸料不要求人工布置支脚或插拔销。本轮数字模型未替代后续电气自动限位与失电保持验证。

旧v4及旧驱动源/STL保持。原三个无关未跟踪目录未修改。没有电气/ROS或OKR比例改动；Git交付状态在本轮最终记录中同步。

## 实际改动与交付

- 新目录 [x2d_structural_v5](../../docs/hardware/cad/x2d_structural_v5/README.md) 共69个最终交付文件：SCAD、BOM/CSV、验证脚本、结构报告、32STL、12PNG+GIF、JSON证据和ZIP。
- 主斗160×150×50，完整承托面/固定后坡/无活动门，另20 mm沿坡导流；P(-107,0,87)、A(-50,0,72)、B局部(142,0,-10)。板托保持50×55真实PCB、60×72主体/64×75含耳，柱高50为设计预算。
- 1.6 mm短牙台厚保持，工具井底Ø8.6/上锥10.6，周环加强；真实Ø8×20工具探针可达。M2.5最差栈4.60 mm，约5 mm实物牙仍须试。
- 18宽XZ立杆与4厚连续YZ肋实连，侧框/四柱衬片/PCB/相机/线束服务空间核对。
- 后轴OD8运行筒/8.4动孔、可拆键合帽、开顶U键座、M3×30双普通母；筒端/座/帽承压，动耳不在预紧链。上下13/15定距套肩包含在21/23总叉宽内，活动眼轴向跑隙0.9 mm。
- 下叉根加宽，合壳螺柱r5.8，工具井与承压芯分开加强；上眼盲孔实留6.3 mm，螺杆端名义余1.6469。下眼中央韧带仍1.8、两侧绕行各2.55，未隐藏该风险。
- 0°前托与40°实体止挡；不把止挡当N20失电保护，不新增每次卸料必需的人工支脚。
- 新增紧固件仍4SKU：装机M3×16=25、M3×30=4、普通M3母33、平垫32；备用3/3/6/10，最低备齐28/7/39/42。原M2.5母/垫各4沿用单列。
- 更新 [v4入口](../../docs/hardware/cad/x2d_simple_fasteners_v4/README.md) 和 [实车方案入口](../../docs/hardware/dump_as_built_plan.md)，打印顺序先小件/传动空载，再大斗。

## 验收命令与实际结果

PowerShell工作目录E:/rober，运行前设置：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
$env:PYTHONIOENCODING='utf-8'
python -B docs/hardware/cad/x2d_structural_v5/verify.py
python -B docs/hardware/cad/x2d_structural_v5/drive_verify.py
python -B docs/hardware/cad/x2d_structural_v5/export.py --openscad E:/rober/tools/openscad/openscad.com
python -B docs/hardware/cad/x2d_structural_v5/structural_check.py
git diff --check
```

以上命令最终均退出0。关键输出：

```text
PASS 322 poses / BOM 25x16+4x30+33nuts+32washers / 20 invalid / unchanged thread-tooth math
PASS default / variation / 4 invalid configurations
PASS v5 28 new +4 exact reused STL / actual interfaces / image and ZIP hashes
PASS actual sections/35 entities/statics conservation/801-angle both-side CG bounds; actual capacity and stability unknown
```

- [数值报告](../../docs/hardware/cad/x2d_structural_v5/exports/verification.json)：默认及柱55变参共322姿态，20实质非法输入被拒绝；模型CSG每组实体和短/名义/长杆回声与单一BOM一致。非接口保守包络与真实接口布尔范围明确分开。
- [驱动报告](../../docs/hardware/cad/x2d_structural_v5/exports/drive_verification.json)：实际需行程29.3648866，母牙和导向实际重叠均14；牙前余7.6351；上盲孔/螺杆余1.6469。变参与4非法配置通过；未变齿形/螺纹逐模块字节绑定。
- [接触报告](../../docs/hardware/cad/x2d_structural_v5/exports/contact_check.json)：77条complete。50条在最终装配姿态修复后实际CGAL、27条经依赖排除证明复用，保留prior_evidence_key及proof哈希；不声称77条均重新求交。上/下铰各0/20/40×两组长短杆/薄厚垫极限实交集Empty，新增筒/帽/套/叉、工具与侧插垫、整斗开顶竖装、PCB/抽拉路径均覆盖。三条错误/过行程正体积控制有效，40.5°止挡穿插2.65275 mm³。
- [网格报告](../../docs/hardware/cad/x2d_structural_v5/exports/mesh_check.json)：32类均水密、单连通、正体积、Z0；主喷嘴及5 mm附着边通过。底座203×188×46，斗打印朝向65×170×183.298，板托64×75×9。32STL制造字节在装配修复前后保持。
- [装配修订证明](../../docs/hardware/cad/x2d_structural_v5/exports/assembly_revision.json)：仅mount_pin上铰六角时钟角跟随上叉，原始CRLF源可逐字节反构；制造闭包main25/drive22不含mount_pin/actuator。RAW源哈希631151…b541与LF文本9cb6…5d4d5分开。verify额外断言修前/修后全文、闭包、32字节均成立；没有为此重复导出未变牙形。
- [结构报告](../../docs/hardware/cad/x2d_structural_v5/STRUCTURAL_REPORT.md)：205 cargo-only有符号反力/守恒、倍载响应、错误平分滚转负例、落座零预载、实际网格截面及35打印实体质心。801角×两侧桶内及导流承托条件通过；实物未知字段保留unknown。
- [图与导出](../../docs/hardware/cad/x2d_structural_v5/exports/export_check.json)：12PNG+GIF，原图边界像素至少8 px；根节点已验早期整车镜头，最终修后overview/上下铰爆炸图也已目视，轮胎/轴尾/倾斗完整。ZIP为35条（32STL+BOM+CSV+README），CRC、逐文件SHA256、包内外字节一致。
- 全11个新Python/SCAD静态审计：Python AST通过；有意义中文技术注释占物理行数20.39%～34.29%，最低为主源166/814。新脚本及短joints/views/tool_probe均纳入。4份入口/README/报告共50本地链接存在。最终元数据、依赖、32网格、13媒体及ZIP哈希一致；git diff --check通过。first.png中间图已精确移除，无缓存/调试STL进入新目录。

## 定量改善与代价

- 同一v4参考轴力56.504 N、实际切面与单耳轴承点：下叉根N/A+My/S由4.367降至1.914 MPa，后耳根由2.562降至1.280 MPa。仅轴向和单平面弯曲正应力分量，未合扭转/孔边/层间，未给材料许用值或安全系数。
- 柱顶缩井的单位环载近似法向需求0.22910→0.17220 MPa/N；平均根剪切0.01658→0.02313 MPa/N同时上升，不能概括整体拉拔容量提高。后单搭接偏置7→9 mm，附加耦矩增加28.6%；筒/螺杆/键座分担未知。
- 0.5 kg前缘刚离座cargo-only轴力56.504→44.694 N（-20.9%），高后位40°仍需约-2.315 N拉力。自重/摩擦/冲击/堵转未计，N20 3V60RPM持续扭矩未知。
- 0.7 kg固定部分/0.5 kg货/固定Ycg0/附件矩0情景：桶内条件固定Xcg区间从v4[-27.8735,-15.5827]放宽为[-32.5810,-4.8582]。若全部货物滞留20导流末端，变为[-26.6370,-4.8582]，后向门槛比v4更严1.2365 mm。
- 160×150×50主斗包络1.2 L对比1.683 L下降28.7%；散料建议限主坡顶Z28（底板上25），理想几何容积0.48384 L对比0.63304 L，实际袋容量未知。坡末唇39.11不是散料装深；40°外下坡仅10.95°，摩擦和挂袋未证。
- 全35打印实体均匀体积548501.897 mm³，比v4 538595.216增加1.84%；0°几何CGz78.0323→75.8295、40°102.3222→95.1425。CGx也后移，不能以降高宣称全过程后向更稳。没有用20%填充×STL体积猜实重。

## 失败定位、修复与计划偏差

1. 后帽与原耳桥整段hull在0/20/40约303.64 mm³相交：桥与眼分区，保耳根并留帽空间，修后为空；保留旧桥错误正体积控制。
2. 新OD17运动眼与固定叉底脚相交：在叉间开R9真实眼让位，固定侧耳不切；其后增大固定圆耳/脚引发259.18 mm³壳/颈穿插，撤回该圆耳/脚变化，仅扩大根宽并恢复v4D10/脚3包络。
3. 为上眼保6.3材料，上铰点由局部137前移5至142、闭距85.146932、盲孔末closed-9.5；根节点批准，原齿形/导程保持。
4. 后轴闭合八角座无法实际竖装，改开顶U键座并把固定耳外移2至Y88..94；根节点批准。偏心因此9 mm，报告保留代价；整斗竖装包括两桥板Y75..79条带真实扫掠。
5. 捕获母口挡住较大平垫，新增侧向垫槽；上叉母帽原朝头侧，修正朝向；垫窝底回承压face消除0.1悬空。
6. 40°上铰六角相位0.70148 mm³干涉：仅装配硬件绕Y随上叉旋转，实际0/20/40含极限复验；制造闭包/32字节证明不变。
7. 镜头拉近曾裁底轮，CLI相机覆写后完整；不动几何、不重导STL。穿线共面采样改到肋内部，后轴接触分类补负Y镜像；未用整块铰点豁免吞掉实体穿透。

## 最终文件哈希

- structural_dump.scad：63115118c92649ee1b44012c0d74fc3602ec36fff3f2f1d9788771219d46b541
- drive_v5.scad：a136554397ec2a1404b829014f197065912e9e4b365c4927fcc307aec1377d8b
- joints.scad：7f0ab0f1f607e2b4afb7af0d21d7774de7245bc05f836ddef0116b9d9e342b5d
- structural_check.py：554994a4cff6639402d3d7240158a185cf7b32946a082f9dd33a7f064acf125e
- structural_check.json：c24e5000c052cc0eedc92d11d3286a58ddc23d52d5e955ad99de09473fb38682
- assembly_revision.json：3f22076622b84ebe5b4cc202b6fa740141b9098ed5ba3feeec38f2126c8a95d7
- ZIP：5306e6b658f84accf84462fa64eeee7ec3baa236c7f376ce9be22c26e64bf575

## 证据来源与剩余风险

数值一致性、最终图文和规格已由独立顾问复核通过，数字交付无阻断；真实承载、实车防翻与N20动力仍未知。

读取 [vendor索引](../../docs/vendor/VENDOR_INDEX.md)、[紧固件](../../docs/vendor/bambu_x2d/FASTENER_REFERENCE.md)、[PETG/X2D](../../docs/vendor/bambu_x2d/PRINT_REFERENCE.md)、[Orange Pi机械](../../docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md) 及v4实际源/网格/审查。本地资料确认头母垫/长度公差、PCB轮廓、机器范围；铜柱肩、实际插头/板厚/热沉和工具外形仍为试配预算。

实物下一步：小套/帽/短牙台/螺纹/D轴试片→空载装配及回驱/保持→分组称重与轮载/CG→离座轴力测量→受控分级静载。实际PETG层向/蠕变、预紧/防松/磨损、铜柱刚度、真实CG/轮胎接地、有限袋摩擦/重心、N20持续/堵转扭矩与自动限位均未验证；不认证500 g、坡度、速度或失电保持。不默认新增金属条、配重或每次人工支脚。


## Git交付实际结果

白名单最终提交77文件：v5目录69个交付文件、2个旧版文档入口、6份本轮阶段文档。先前70计数包含一个被Git忽略的export.cpython-313.pyc；已核绝对路径并精确移除该文件，未暂存缓存或原三个无关目录。

六阶段文档20本地链接/尾空格、git diff --check、git diff --cached --check与白名单数量均通过（退出0）；v4两制造源及28STL仍匹配其归档原始字节哈希，v5源/drive/ZIP已验哈希保持。标题为“feat: 按结构审查重做PETG翻斗模型”。

仅执行一次显式推送：

```text
git push origin HEAD:refs/heads/codex/control-status-performance
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
PUSH_EXIT=128
```

git rev-list --left-right --count HEAD...@{upstream} 输出6 0，即本地ahead6/behind0。未改认证、凭据或remote，未进行第二次push。保留本地提交，Git结果仅在同一提交内amend记录；机械数字交付完成与Git远端同步失败分开说明。

push后git status --short仅余原3个无关未跟踪目录：docs/hardware/cad/bucket_size_v1/、sprints/2026.06.12_00-01_o10-amcl-nav2-bringup-epic/、sprints/2026.11.02_00-01_bucket-size-study/。真实PETG/载荷/动力/防翻风险仍按上文保留。
