// 图形只调用正式模块，分解展示不改变制造源尺寸。
include <lightweight_dump.scad>
// 局部裁图只改变展示，交付STL仍由正式打印入口生成。
scene="structure";
// 相机仅帮助读图，工具可达由实体探针单独验证。
$vpr=[65,0,38];
$vpt=scene=="rear"?[-103,80,83]:(scene=="joint"?[5,2,8]:[-15,0,54]);
$vpd=scene=="rear"?220:(scene=="joint"?300:900);
if(scene=="structure"){
    color("#448aa5") base_body();color("#5b9d92"){side_frame();mirror([0,1,0]) side_frame();}
    // 铜柱与套筒以透明颜色显示，便于看承力环和真实YZ肋。
    for(x=[-29,29]) for(y=[-43,43]) color("#c6a344") translate([x,y,0]) cylinder(d=7,h=50);
    color([.9,.55,.2,.3]) mounting_socket();
}
else if(scene=="rear"){
    // 仅裁去远处整车，保留局部真实耳根、开顶座与双母。
    intersection(){color("#448aa5") base_body();translate([-126,65,45]) cube([55,36,60]);}
    intersection(){bucket();translate([-130,70,65]) cube([60,20,45]);}
    intersection(){rear_hardware();translate([-126,65,45]) cube([55,36,60]);}
}
// 爆炸距离是读图间距，肩厚继续由制造模块控制。
else if(scene=="joint"){
    color("#448aa5") clevis_mount(15,10,8,9);
    color("#e29b42") translate([0,0,10]) moving_drive_eye(13.6);
    color("#d0bd82") translate([0,-23,10]) hinge_sleeve(15);
    // 套在图中沿轴拉开，实际装机时两端压在固定耳内面。
    color("silver") translate([0,-48,10]) rotate([-90,0,0]) m3_shaft("upper_hinge");
    color("silver") translate([0,-51,10]) rotate([-90,0,0]) m3_head();
    for(y=[-40,24]) color("silver") translate([0,y,10]) rotate([-90,0,0]) m3_washer("upper_hinge");
    for(y=[31,35]) color("silver") translate([0,y,10]) rotate([-90,0,0]) m3_nut("upper_hinge");
}

// 翻转仅供查看斗外筋，制造朝向仍由正式print_part控制。
else if(scene=="bucket_under"){
    color("#e99b40") rotate([180,0,0]) bucket_body();
}
