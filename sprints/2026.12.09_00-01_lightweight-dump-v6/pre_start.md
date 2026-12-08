# v6减料与局部加固启动

sprint_type: epic

状态：启动完成，进入需求与技术方案。用户指令：“更新模型 缩减用料 加固结构”。

- 基底：最新master `571f7804`，v5实际35装机打印实体总体积548501.897 mm³；原始源、驱动、STL及ZIP冻结。
- 前轮结果：v5数字模型/77装配记录/结构报告完成；模型已安全发布master，原软件历史保留。当前需求是新的减料与结构优化，不以实物未知重复blocked收口。
- Hardware owner：x2d_cad负责CAD、网格、结构比较、集成和tech-done；Software owner：slice_material负责独立切片工具与比较脚本；x2d_review仅只读复核。
- 工作树：`C:/Users/haku/.codex/worktrees/lightweight-dump-v6/rober`，分支`codex/lightweight-dump-v6`；原E:/rober与三个无关目录保持。
- 保留：PETG/X2D、斗装载空间160×150×50、四柱/短牙、相机/雷达与小板托、N20/杆位/四SKU、全自动日常流程，无手动支脚或活动门。
- 本轮必须同时检查几何材料分布与同设置切片估计。增加墙线/支撑可能抵消STL体积下降，不能混称实际节省。
- 风险：减少低位或前部材料可能改变倾覆恢复矩；减料不能被写成整车必稳。PETG实际强度、动力和实机承载仍需后续验证。
- 软件/硬件联动控制不在本轮范围；无电气、ROS、云端或OKR百分比改动。
