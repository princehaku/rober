// 从bom.json生成，验收时逐字绑定表与模型。
BOM=[["board_clips", "M3x16", 4, 4, 4], ["tray_locks", "M3x16", 2, 2, 2], ["post_clamps", "M3x16", 8, 8, 8], ["brace_top", "M3x16", 4, 4, 4], ["lidar_feet", "M3x16", 2, 2, 2], ["rear_axles", "M3x30", 2, 4, 4], ["drive_shell", "M3x16", 4, 4, 4], ["drive_clamp", "M3x16", 1, 1, 0], ["lower_hinge", "M3x30", 1, 2, 2], ["upper_hinge", "M3x30", 1, 2, 2]];
// 短杆与长尾分开核，默认垫片取最大厚度。
bolt_error=0;
washer_error=1;
hardware_emit=false;
BOLT_SPECS=[["M3x16", 16, 15.65, 16.35], ["M3x30", 30, 29.58, 30.42]];
function bolt_length(group)=let(row=[for(r=BOM) if(r[0]==group) r][0], s=[for(v=BOLT_SPECS) if(v[0]==row[1]) v][0]) bolt_error<0?s[2]:(bolt_error>0?s[3]:s[1]);
washer_h=0.5+washer_error*0.05;
head_d=5.68;
head_h=3;
nut_af=5.5;
nut_h=2.4;
// 实体回声分别统计杆、母和垫，不能以一份表冒充已建模数量。
module m3_shaft(group){if(hardware_emit) {echo(str("BOM|",group,"|bolts"));echo(str("LENGTH|",group,"|",bolt_length(group)));}cylinder(d=3,h=bolt_length(group));}
module m3_nut(group){if(hardware_emit) echo(str("BOM|",group,"|nuts"));cylinder(d=nut_af/cos(30),h=nut_h,$fn=6);}
// 平垫采用外径上限，孔径采用下限，避免低估实体碰撞。
module m3_washer(group){if(hardware_emit) echo(str("BOM|",group,"|washers"));difference(){cylinder(d=7,h=washer_h);cylinder(d=3.2,h=washer_h+.1);}}
// 内六角为工具入口示意，头的外包络包含滚花最大直径。
module m3_head(){difference(){cylinder(d=head_d,h=head_h);translate([0,0,head_h-1.3]) cylinder(d=2.5/cos(30),h=1.4,$fn=6);}}
// 四个M2.5母和垫为用户已有接口，未添加采购规格。
