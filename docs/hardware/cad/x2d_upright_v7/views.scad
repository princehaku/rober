// 根部局部图从正式实体裁切，裁切面也用灰色避免误读为额外耗材。
include <upright_dump.scad>
scene="foot";
// 窗口保留全部四脚和相机预算，未展示的塔顶不参与此局部读图。
$vpt=[104,0,55];$vpr=[62,0,35];$vpd=390;
if(scene=="foot" || scene=="foot_plan"){
    color("#929498") intersection(){base_body();translate([70,-65,45]) cube([65,130,26]);}
    color("#929498") intersection(){lidar_bracket();translate([70,-65,59]) cube([65,130,26]);}
    // 四套五金使用同一定位式，普通母上面贴紧捕获窝顶。
    color("silver") for(x=[lidar_foot_rear_x,lidar_foot_front_x]) for(y=[-lidar_foot_half_span,lidar_foot_half_span]){
        translate([x,y,deck_top+4+washer_h-bolt_length("lidar_feet")]) m3_shaft("lidar_feet");
        translate([x,y,deck_top+4+washer_h]) m3_head();
        translate([x,y,deck_top+4]) m3_washer("lidar_feet");
        translate([x,y,frame_bottom+2.9-nut_h]) m3_nut("lidar_feet");
    }
    // 黑色为相机设备预算，桥下的六毫米属于名义几何余量。
    color("#25282b") translate([camera_x-camera_depth/2,-camera_width/2,camera_z-camera_height/2]) cube([camera_depth,camera_width,camera_height]);
    color("#55585a") translate([camera_x+camera_depth/2,0,camera_z]) rotate([0,90,0]) cylinder(d=18,h=4);
}
