// 复用已发布V8/V7，厂家与X2D/M3来源见本地vendor索引。
include <../x2d_fused_v8/fused_base.scad>
// 禁用历史顶层输出，仅下面的V9场景决定实际装配。
v8_view="none";
v9_view="assembly";
print_orientation="flat";
v9_show_wires=false;
// 四个宽根延入框内两毫米，消除原Z50仅相切的接头。
module v9_added(){
    union(){
        side_frame();mirror([0,1,0]) side_frame();
        for(x=[-29,29]) for(s=[-1,1]){
            // 保留既有YZ双肋，新增实心宽根接回主侧梁。
            translate([x-10,s>0?62:-76,46]) cube([20,14,6]);
            // 一次填实顶脚通孔及框顶六角窝，不留封闭空腔。
            translate([x,s*69,46]) cylinder(d=7.4,h=14);
        }
    }
}
module integrated_base(){union(){fused_base();v9_added();}}
// 上端螺钉不再显示，避免整车图重复安装旧侧架或顶脚五金。
// 仅保留八套下夹五金，删除brace_top四套上端连接。
module v9_post_hardware(loose=0){
    color("silver") for(s=[-1,1]) for(x=[-29,29]) for(dx=[-9,9]){
        translate([x+dx,s*(53+washer_h+loose),27]) rotate([s>0?90:-90,0,0]) m3_shaft("post_clamps");
        translate([x+dx,s*(53+washer_h+loose),27]) rotate([s>0?-90:90,0,0]) m3_head();
        translate([x+dx,s*53,27]) rotate([s>0?-90:90,0,0]) m3_washer("post_clamps");
        // 薄普通母也贴住窝底40.9，避免厚度公差形成夹紧空隙。
        translate([x+dx,s*(40.9-nut_h),27]) rotate([s>0?-90:90,0,0]) m3_nut("post_clamps");
    }
}
module v9_carrier_side(){
    // 仅打开原入口下方零点三五毫米小唇，螺母座底与轨外形保持。
    difference(){
        carrier_side();
        for(x=[-29,29]) for(dx=[-9,9])
            translate([x+dx-3.5,34.9,24.05]) cube([7,1.6,.65]);
    }
}
module v9_inner(){
    // 两根内轨和八片衬片继续独立，柱子尚未进入前先松装。
    // 内承轨仍可从中央向外装，衬片规格继续先试配再选择。
    color("#929498"){v9_carrier_side();mirror([0,1,0]) v9_carrier_side();}
    color("#929498") all_liners();
    v9_post_hardware();
}
module v9_fixed(){
    // 整车和打印入口共用同一个融合实体，外观没有第二套叠件。
    color("#929498") integrated_base();
    // 原四柱和M2.5薄台保持，未把十毫米主梁夹进短牙叠层。
    for(x=[-29,29]) for(y=[-43,43]){
        color("#c5a042") translate([x,y,0]) cylinder(d=7,h=50);
        color("silver"){
            translate([x,y,50]) cylinder(d=2.5,h=5);
            translate([x,y,51.6]) difference(){cylinder(d=6,h=.55);cylinder(d=2.84,h=.6);}
            translate([x,y,52.15]) difference(){cylinder(d=5/cos(30),h=2,$fn=6);cylinder(d=2.5,h=2.1);}
        }
    }
    rear_hardware();
}
module v9_cables(){
    // 线束可后装，不能让预览隐藏状态影响接口检查。
    // 只重画原真实线束预算，不调用已知错位的旧扎带线。
    bar([31,-2,28],[53,-2,30],3.6);bar([53,-2,30],[60,-81,33],3.6);
    bar([23,12,28],[48,12,30],3.6);bar([48,12,30],[60,81,33],3.6);
    for(s=[-1,1]) bar([60,s*81,33],[-65,s*81,33],3.6);
    bar([-65,-81,33],[-65,81,33],3.6);
}
module v9_ties(){
    // 穿实际Y77..82孔内的Y78，再绕Y84外缘，避开Y81线束。
    for(s=[-1,1]){
        bar([0,s*78,24.5],[0,s*78,36],.8);
        bar([0,s*78,36],[0,s*85.5,36],.8);
        bar([0,s*85.5,36],[0,s*85.5,24.5],.8);
        bar([0,s*85.5,24.5],[0,s*78,24.5],.8);
    }
}
// 平放时主框离床28毫米，侧放则让原世界Y负侧面朝床。
if(v9_view=="print"){
    if(print_orientation=="flat") translate([94,116,-22]) rotate([0,0,90]) integrated_base();
    // 侧向再绕床转九十度，窄边沿X，避开已知排床宽度问题。
    if(print_orientation=="side") translate([-22,116,94]) rotate([0,0,90]) rotate([90,0,0]) integrated_base();
}
if(v9_view=="single") color("#929498") integrated_base();
// 新内轨保持旧摆姿，但按真实最小点直接归零，避免导入后落床歧义。
if(v9_view=="carrier_right") translate([59,-35,-18]) v9_carrier_side();
if(v9_view=="carrier_left") translate([59,44.5,-18]) mirror([0,1,0]) v9_carrier_side();
if(v9_view=="assembly"){
    if(show_chassis) chassis();
    v9_fixed();bucket();actuator();fused_devices();v9_inner();board_assembly();
    // 显示开关只用于读图，碰撞探针始终显式调用真线束。
    if(v9_show_wires){color("#303235") v9_cables();color("#ef841c") v9_ties();}
}
