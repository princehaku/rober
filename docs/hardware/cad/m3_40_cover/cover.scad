// WAVE ROVER 单上盖试装。车面为 Z0，+X 向相机，四个接口朝 -X 车尾。
// 原厂车体和板卡资料见 docs/vendor/waveshare_wave_rover 及 orangepizero3。
include <../m3_40_preview/preview.scad>
preview_mode="none";
cover_view="vehicle";
// 铜柱对边按用户规格图 4.6，40 mm 柱身是待试装选型，不改变原车底孔。
column_h=40;
// 此交付只验算 40 mm 柱，其他高度会改变相机、传感器及板卡间隙。
assert(column_h==40,"本版只验证 40 mm 柱身");
foot_gap=1;
sleeve_id=6.2;
// 外径比内径大 7.8 mm，避免误把外观粗细当成螺杆直径。
sleeve_od=14;
// 扩根轴向高度只在上端 7 mm 内变化，收窄对板边的遮挡。
root_od=22;
// 入口倒角给四柱同时套入留余量。肩口保留原有 2 mm 挡台及直径 3.4 通孔。
assert(foot_gap>=0 && foot_gap<2 && sleeve_id>post_af/cos(30) && sleeve_id<8);

module drop_foot(){
    // 套脚的承压面与铜柱顶端齐平。下端离车面留装配缝，不按第二支承点计。
    difference(){
        union(){
            translate([0,0,foot_gap]) cylinder(d=sleeve_od,h=column_h-foot_gap,$fn=64);
            // 下段两道挡环留出 5 mm 低位扎线带，走线可绕脚，不再伸出水平扎线耳。
            for(z=[8,15]) translate([0,0,z]){
                // 环下侧采用斜面，以减小拆撑后挂线的锐边。
                cylinder(d1=sleeve_od,d2=sleeve_od+2,h=1,$fn=64);
                translate([0,0,1]) cylinder(d=sleeve_od+2,h=1,$fn=64);
            }
            // 扩根只在柱外加料，四周车尾插拔窗口保持通透。
            translate([0,0,column_h-7]) cylinder(d1=sleeve_od,d2=root_od,h=7,$fn=64);
        }
        translate([0,0,-1]) cylinder(d=sleeve_id,h=column_h+2,$fn=64);
        // 让倒角刀体伸出底面，防止套口留下共面膜。
        translate([0,0,foot_gap-.2]) cylinder(d1=sleeve_id+3.2,d2=sleeve_id,h=1.8,$fn=64);
    }
}
module top_frame(){
    // 直接复用 V8 原生主框，跳过 V9 外侧夹轨和扎线耳，避免裁切共面薄片。
    // 复用 V11 的 M3 孔井，并填平原侧架四个旧孔及窝座。
    translate([0,0,column_h-50]) difference(){
        union(){
            fused_base();
            // 先填旧孔后开新孔，避免旧的大螺母井改变承压台厚度。
            for(x=[-29,29]) for(s=[-1,1]){
                translate([x,s*69,50]) cylinder(d=7.4,h=10);
                translate([x,s*43,50]) cylinder(d=12,h=4.1,$fn=64);
            }
        }
        for(x=[-29,29]) for(y=[-43,43]) translate([x,y,50]) mount_cut();
    }
}
module cover_solid(){
    // 上方雷达台、翻斗支承和直贴相机梁按原高度保留。
    union(){
        // 同一并集送入 CGAL，避免交付视觉相接的独立空壳。
        top_frame();
        for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) drop_foot();
    }
}
module post_sample(){
    // 与主件用完全相同的长导套及 V11 孔井，试件可以在四个柱位逐个试插。
    drop_foot();
    translate([0,0,column_h]) difference(){
        cylinder(d=root_od,h=10,$fn=64);
        mount_cut();
    }
}
// 先出主件，再渲染对比图。预览回读成品网格以免只在源码上看似对齐。
module exported_cover(){
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,foot_gap],[0,0,0,1]]) import("cover.stl");
}
module reserved_board(with_plugs=true){
    // 仅显示落位及端口预算，板须在套盖前独立固定在车体，省去旧托板和压片。
    translate([0,0,-10]){
        board_ports();
        // 剖视关闭线头，装车图则显示插头占用的真实方向。
        if(with_plugs) for(i=[0:3]) plug_visible(i);
    }
}
module capped_vehicle(){
    chassis();posts(column_h);
    color("#93969a") exported_cover();
    // V11 柱顶原在 60 mm，降低后母垫位置与肩台保持一致。
    translate([0,0,-20]) top_metal();
    reserved_board();
    // 上层各组相对位置与横梁背贴版一致，丝杆两端和后轴未重定位。
    translate([0,0,-10]){
        rear_hardware();bucket();actuator();
        color("#252628") translate([100,0,145]) cylinder(d=65,h=40);
    }
    glue_pads(column_h);camera_device(column_h,true);
}
// 单独的板卡只用于查看件分组，打印件永远不含电子件占位。
// 图注完全由 CAD 生成，不进入打印网格。
module tag(t,p,angle,size=12){
    color("#303236") translate(p) rotate(angle) linear_extrude(.4)
        text(t,size=size,font="Microsoft YaHei",halign="center",valign="center");
}
if(cover_view=="print") translate([94,116,-foot_gap]) rotate([0,0,90]) cover_solid();
if(cover_view=="sample") translate([root_od/2,root_od/2,-foot_gap]) post_sample();
if(cover_view=="board") reserved_board(false);
// 实际四口的连续扫掠包括插头、窄指尖和按卡扣工具，统一输出给净空检查。
if(cover_view=="service") translate([0,0,-10]){
    pcb_budget();
    for(i=[0:3]){plug_sweep(i);grip_sweep(i);}
    latch_sweep();
}
if(cover_view=="vehicle") capped_vehicle();
if(cover_view=="underside") color("#9b9fa5") exported_cover();
if(cover_view=="compare"){
    // 两车共用正交相机、轮胎高度和比例，直接比较后视轮廓。
    translate([0,125,0]) vehicle(40,true);
    translate([0,-125,0]) capped_vehicle();
    tag("原版   ·   夹轨与板托",[0,125,204],[88,0,-90]);
    tag("单上盖   ·   四个一体套脚",[0,-125,204],[88,0,-90]);
}
if(cover_view=="detail"){
    // 剖除主框以上几何，展示四根套脚及板位。端口方向可由绿板和金属接口识别。
    chassis();posts(column_h);
    color("#a7aaad") render() intersection(){
        exported_cover();translate([-60,-60,0]) cube([120,120,column_h-.01]);
    }
    reserved_board(false);
}
