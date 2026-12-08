# Orange Pi 紧凑板托实施结果

## 状态

sprint_type: epic。CAD/PETG试装文件与计算验收完成，等待主节点图文验收；实际切片、打印、装机和载荷验证待做。owner：x2d_cad（robot-hardware-engineer）。

## 实际改动

- 新建 [v3目录](../../docs/hardware/cad/x2d_board_mount_v3/README.md)，含独立SCAD、数值验证/导出脚本、18种新STL、9种按字节复用N20 STL、10张/段图片动画、JSON证据与完整27类STL ZIP。
- 取消100×72×40电子线束合并灰盒。真实PCB轮廓50×55；60×65托盘主体/64×68带锁耳外形，四个可移动M2边压片，不使用未证PCB孔中心距。
- 两侧柱内盖与承轨合一，M3横锁母窝向内开口；后抽前断电拔线、完全取下两横锁。托盘/轨道各0.3 mm配合预算，顶/底维护路径分开。
- PCB底Z22、板厚1.6预算，压片/元件共享顶面datum；底面3.5 mm服务预算含排针焊脚及TF。后窗52×47贯通−X，TF路径覆盖全47窗宽。底面服务离托顶仅0.2名义隙，是优先实配处。
- 独立USB/Type-C直插预算、可选HDMI/RJ45服务区、顶部散热/排线至Z40；余线沿侧边真实扎带孔与外缘回绕。现有线长/弯曲半径未证，不假定直角头或USB hub。
- 柱60→50、框顶70→60、斗轴97→87、雷达扫描175→165；斗180×170×55、相机一层、N20 3V60RPM、0.5 kg目标保持。
- 更新stable_v2 README顶部入口及实车布局文档顶部最新说明；旧v1/v2源/导出、N20及三个无关未跟踪目录保持。

## 来源与硬件结论

已读 [vendor入口](../../docs/vendor/VENDOR_INDEX.md)、[Orange Pi机械参考](../../docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md)、其本地用户手册/电路图与 [X2D/PETG参考](../../docs/vendor/bambu_x2d/PRINT_REFERENCE.md)。

已证PCB50×55、四孔Ø3、端口同侧与单板载USB-A、排针2.54、背面TF；孔中心距、板厚、元件/散热/插头尺寸未证，全部参数化预算。M2普通母AF≤4/厚≤1.6来自Fast-Rite A-36表，M2.5短牙与M3薄母按同厂表。厂家车体STL给出的包络用于保守障碍，不当轮胎真实支撑域。

## 验证结果

运行：

```powershell
$env:PYTHONPATH='E:/rober/tools/cad-python'
python -B docs/hardware/cad/x2d_board_mount_v3/verify.py
python -B docs/hardware/cad/x2d_board_mount_v3/export.py --openscad E:/rober/tools/openscad/openscad.com
```

- 默认/变参各82个去回姿态，公共斗/驱动/相机/雷达包络及新增板托/插头/底部/走线预算通过；15实质非法配置被拒绝。
- 18新STL全部水密、正体积、单连通、床面Z0；9旧驱动件逐字节哈希匹配。每件X2D主单喷嘴范围且XY每侧5 mm附着边通过，双喷嘴交集另报告。
- 0/20/40°实际CGAL：斗对底座/后轴/雷达通过。0°前托只允许Z87窄矩形面，后轴薄母只允许|Y|89面；其余实体交集为空。
- 板托固定区、承轨/托盘为空；PCB支点仅Z22、压片仅Z23.6、横锁仅|Y|31.9/41接触；TF全窗仅|Y|23.5支点边接触，体积均0。
- 后抽−20/−80 mm对导轨实际为空。独立顾问另核−25 mm为空；底部TF和新压片窄接触复核一致。未重复旧N20内部牙形CGAL。
- ZIP精确27条，CRC及逐文件SHA256通过，源码/驱动/数学依赖/vendor/脚本和图片均绑定哈希。[数值证据](../../docs/hardware/cad/x2d_board_mount_v3/exports/verification.json) · [网格/ZIP证据](../../docs/hardware/cad/x2d_board_mount_v3/exports/export_check.json)。
- PNG/GIF由同一源生成；后续仅给局部图加独立标题留白，源与STL/ZIP字节未变，无重新网格验收必要。末次审计通过：SCAD149/729=20.44%、verify58/277=20.94%、export52/258=20.16%，AST通过，43个本地链接存在，git diff --check通过（仅vendor索引LF/CRLF提示）。源6c190efbf20f5c6afb503188893ef6db5311c14b45d5db53c131c4b5c45f3cf4；ZIP59a55f82cef9e443d8eb858c75d21bd06f9d3f3e5e728a463d0aa911473ef37b。
- 查询本机常用卸载注册表未见Bambu Studio，未实际切片/生成G-code/发打印。

## 失败定位与修复

1. 初始负Y前压片压到RJ45预算：移到X−19，同步支点/槽/M2，避RJ45 2 mm和13pin 3 mm。
2. 后锁舌与轨壁/唇口重叠：局部让位，轨底桥保留；真实CGAL为空。
3. 横锁六角母封在tab：内侧开口，外端承压面保留；车外先放母。
4. PCB原底20只留1.7 mm，未覆盖TF/焊脚：抬底到22，共用datum，M2×10改×12恢复足牙，后窗贯通并加独立底部/TF预算。
5. 局部标题覆盖柱顶：标题单独加画布留白，原模型不裁切；抽拉图明确取下两颗横锁。

## 量化边界与剩余动作

托主体占地3900对旧合并盒7200 mm²少45.83%，只是功能区占地对比；另留直插服务0..35和顶部至40，线缆改侧边固定。整车平台降10 mm未外推真实重心或抗翻认证。

待实物：PCB版本/厚度/空白夹边/底元件、0.2背面余量、插头互挡、热沉温升与排针线、余线长度和弯曲半径、PETG轨隙/母窝/V衬片/蠕变、M2.5短牙防松、N20带载扭矩与限位、0.5 kg承载/行驶/真实防翻。先试片、车外装板、空托滑行、空斗全角，再逐级加载，不把本轮CAD当HIL或OKR完成度提升。

OKR最低O10约12%；CEO指定机械装机改版的理由继续成立，未覆盖AMCL/Nav2证据。Git此前两本地提交因无认证未push；本轮待root验收后限定提交/一次显式push，不继续调认证。
