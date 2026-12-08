# 发布当前翻斗模型到master

## 范围与实际改动

sprint_type: micro。owner：x2d_cad。用户明确要求“git push到master一版”，根节点授权以现有master为基底仅发布当前模型及机械依赖。模型、打印包、规格和结构边界均保持；未改电气、ROS、软件或OKR。

原特性分支HEAD为8b92783a510de024595a8eaae7087730c4170290。原master为f5e999ccb6a5ae48fe13c29365968d2b9211e3b0；共同祖先a3392068bf6b4bc84a7c67bfa3430af5d7f9c31b，两侧独有144/1963提交，祖先检查退出1。因此没有强推或整条分支合并，采用隔离发布树。

工作树：C:/Users/haku/.codex/worktrees/publish-dump-v5-master/rober；分支codex/publish-dump-v5-master。原E:/rober工作区、特性分支和三个无关未跟踪目录保持。

模型提交精确376路径：

| 范围 | 文件数 |
|---|---:|
| 当前及必要历史CAD/数学/参考链 | 333 |
| 实车机械方案 | 1 |
| 历史机械PNG/SVG参考 | 2 |
| Bambu/Tina2C/N20/OrangePi机械来源 | 8 |
| 保留master全文后追加机械节的vendor索引 | 1 |
| 六轮模型与结构审查sprint证据 | 31 |

375新增，唯一既有修改为vendor索引纯追加，无删除。69个v5 Git blob与原8b逐一相同；运行依赖包含compact_dump_v2、dump_kinematics_v1、n20_printed_drive_v0及前四轮X2D模型。两个旧底座参考目录、单独mount_reference.json和两幅历史图仅用于闭合实际引用；其余旧ground斗未带入。

## 验证与失败定位

- HTTPS非交互fetch/ls-remote成功。已存在车模、EP DXF、OrangePi两PDF先核原字节SHA一致，保留master文件，未用旧vendor整树覆盖。
- 隔离树真实运行verify：322姿态、20非法、BOM实体25/4/33/32通过；drive_verify默认/变参/4非法通过；structural_check实际截面、205反力及801角两侧条件通过，均退出0。没有重复昂贵CGAL/网格导出。
- OpenSCAD经Windows junction启动退出3，Boost read_symlink不支持该路径；同一隔离源用原E:/rober/tools/openscad/openscad.com启动退出0。一次性测试进程仅替换exe路径，REPO、模型/依赖仍读隔离树，未mock输出或改产品源。junction只作被忽略的本地工具入口。
- 两数值JSON重跑字节不变；结构JSON仅依赖绝对工作路径键不同，数值及依赖哈希相同，核对后恢复原归档字节。因此当前69个发布文件仍完整保持原证据。
- 独立顾问复核376路径、69blob和链接闭包通过。git diff --cached --check退出0；候选tree为6ebf67524cae3a7e4218e4947305db3975bca977，仅机械路径。Git规范化blob字节与Windows工作文件SHA区分核对。

## 实际远端发布

标准SSH只读ls-remote退出1，原文Permission denied (publickey)；未以SSH尝试覆盖master。GCM github list退出0但无账号、gh不在PATH；没有读取token、私钥或浏览器凭据，没有交互登录、改remote或全局配置。

使用已连接GitHub工具create_blob/create_tree/create_commit/update_ref完成发布：338个不同blob中99个已知远端对象复用、239个缺失对象上传，返回SHA逐一核对。create_tree返回精确6ebf67524cae3a7e4218e4947305db3975bca977；创建中文conventional提交后重新读取master仍为旧f5，再用force=false及expected_sha=f5安全更新ref。

模型提交：2623b05ed4b2a69a849787ee923597dcb0bcc9ec。
标题：feat: 发布PETG翻斗模型及机械依赖。
唯一parent：f5e999ccb6a5ae48fe13c29365968d2b9211e3b0。

HTTPS ls-remote/fetch/show读回均退出0，master提交、父提交及tree一致；根节点连接器独立读回亦一致。读取全部69个v5 Git blob、其中32STL及ZIP，与原已验提交逐个一致。ZIP原始字节SHA256仍为5306e6b658f84accf84462fa64eeee7ec3baa236c7f376ce9be22c26e64bf575。

本文件作为模型提交后的单路径文档留档追加，保持模型tree内容和软件不变；文档提交的最终远端SHA由发布回执记录，避免自引用hash。

## 剩余风险与边界

此次验证证明精确模型树已发布且保留远端独立历史；没有新增物理履约证据。PETG强度/蠕变、预紧/磨损、真实铜柱与插头、实车质量/CG/接地、N20持续/堵转扭矩、失电保持及500g目标仍未知。全程自动的日常使用目标保持；首次装机/验证步骤不作为每次卸料人工步骤。
