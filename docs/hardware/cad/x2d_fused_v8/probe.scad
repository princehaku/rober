// 候选与探针同用正式源，避免检查简化替身。
include <fused_base.scad>
use <../x2d_upright_v7/tool_probe.scad>
v8_view="none";
probe="camera";
// 下部桥面不再存在；相机实体与完整口径视锥分别检查。
if(probe=="camera") intersection(){fused_base();camera_budget();}
if(probe=="view") intersection(){fused_base();camera_view();}
if(probe=="cables") intersection(){fused_base();union(){camera_cable();connector_budgets();}}
if(probe=="camera_mount") intersection(){fused_base();camera_bracket();}
// 顶槽下预留八毫米直工具，未选择实际雷达螺钉或孔距。
if(probe=="top_tools") intersection(){fused_base();for(x=[94,106]) for(y=[-22,22]) translate([x,y,123]) cylinder(d=8,h=16.9);}
if(probe=="bucket") intersection(){fused_base();moving() bucket_body();}
