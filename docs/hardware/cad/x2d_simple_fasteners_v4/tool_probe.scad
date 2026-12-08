// 只读调用交付几何，工具路径不会修改打印零件。
// 工具杆直径三点四比二点五内六角的外接径更保守。
// 母件插入使用完整六角棱柱扫掠，入口不能被封住。
include <fasteners.scad>
use <simple_dump.scad>
use <drive_v4.scad>
probe="shell_tool_clearance";
module post_positions(){for(x=[-16.8,34.5]) for(z=x<0?[28,70]:[9,45]) translate([x,0,z]) children();}
// 合壳正面工具井必须从外侧直达圆柱头内六角。
if(probe=="shell_tool_clearance") intersection(){housing();post_positions() translate([0,7.75,0]) rotate([-90,0,0]) cylinder(d=3.4,h=20);}
// 普通螺母从负面开放窝插入，终点仅允许承压端面接触。
else if(probe=="shell_nut_insertion") intersection(){housing();post_positions() translate([0,-16,0]) rotate([-90,0,0]) cylinder(d=nut_af/cos(30),h=10.5,$fn=6);}
// 夹轴母先在台面装，负面入口一直连到承压面。
else if(probe=="shaft_nut_insertion") intersection(){input_gear();translate([4.5,-13,10.9]) rotate([-90,0,0]) cylinder(d=nut_af/cos(30),h=9.9,$fn=6);}
// 板托的母窝从底部装，不能把二维槽误当完整插母路径。
else if(probe=="clip_nut_insertion") intersection(){board_tray();union(){for(x=[-47,-3]) for(side=[-1,1]) translate([clip_x(x,side),side*30,15]) cylinder(d=nut_af/cos(30),h=6.1,$fn=6);}}
// 压片需抽出后调节，检查目标明确不包含上方车框。
else if(probe=="clip_tool_clearance") intersection(){union(){board_tray();pcb_and_components();for(x=[-47,-3]) for(side=[-1,1]) if(side>0) translate([clip_x(x,side),0,0]) board_clip();else mirror([0,1,0]) translate([clip_x(x,side),0,0]) board_clip();}union(){for(x=[-47,-3]) for(side=[-1,1]) translate([clip_x(x,side),side*30,35.25]) cylinder(d=3.4,h=20);}}
// 后侧横锁的内六角从车外接近，绕开原四根支柱。
else if(probe=="tray_tool_clearance") intersection(){union(){carrier_side();mirror([0,1,0]) carrier_side();board_tray();pcb_and_components();}union(){for(side=[-1,1]) translate([-55,side*46.75,24]) rotate([side>0?-90:90,0,0]) cylinder(d=3.4,h=25);}}
