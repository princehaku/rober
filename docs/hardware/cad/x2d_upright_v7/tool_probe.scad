// 探针复用正式模块，顶层由命令行part=none禁用整车。
include <upright_dump.scad>
probe="camera";
// 相机口径从X118起算，向外扩张比只用一个理想针孔保守。
module camera_budget(){
    translate([88,-32,20]) cube([30,64,40]);
    translate([118,0,40]) rotate([0,90,0]) cylinder(d=18,h=4);
}
module camera_view(){
    // 近口径和远矩形做凸包，包含孔径边缘发出的保守四向射线。
    hull(){
        translate([118,-9,31]) cube([.001,18,18]);
        translate([160,-9-42*tan(35),31-42*tan(25)])
            cube([.001,18+84*tan(35),18+84*tan(25)]);
    }
}
// 线缆区为候选走线预算，真实插头方向和弯曲半径仍待实配。
module camera_cable(){translate([68,-12,24]) cube([20,24,20]);}
module fixed_parts(){base_body();lidar_bracket();}
// 四套标准件使用真实头径、杆长和垫厚，结构求交包含最长杆尾。
module feet_hardware(){
    // 薄母和厚母共用同一顶面，公差变化不能留下夹紧空隙。
    for(x=[96,120]) for(y=[-48,48]){
        translate([x,y,64+washer_h-bolt_length("lidar_feet")]) m3_shaft("lidar_feet");
        translate([x,y,64+washer_h]) m3_head();
        translate([x,y,64]) m3_washer("lidar_feet");
        translate([x,y,52.9-nut_h]) m3_nut("lidar_feet");
    }
}
// 工具起点在厚薄垫上面，只检查结构，工具可覆盖它操作的螺头。
module four_tools(){for(x=[96,120]) for(y=[-48,48]) translate([x,y,64+washer_h]) cylinder(d=8,h=110);}
module positive_delta(){
    // 旧孔填实是新增材料，同样必须纳入运动和走线检查。
    nose_rails();
    for(y=[-22,22]) translate([81,y,50]) cylinder(d=7.2,h=10);
    lidar_bracket();
}
if(probe=="camera") intersection(){fixed_parts();camera_budget();}
if(probe=="camera_view") intersection(){fixed_parts();camera_view();}
// 走线预算与设备壳体分开，后续实配可只替换线缆探针。
if(probe=="camera_cable") intersection(){fixed_parts();camera_cable();}
if(probe=="board_cables") intersection(){positive_delta();connector_budgets();}
if(probe=="tools") intersection(){fixed_parts();four_tools();}
if(probe=="feet") intersection(){fixed_parts();feet_hardware();}
// 新增材料对运动件作实体检查；连续角度另以严格包络补足。
if(probe=="bucket") intersection(){positive_delta();moving() bucket_body();}
if(probe=="drive_extras"){motor();housing_hardware();}
// 正控制把视锥抬到梁里，防止探针写空仍误报通过。
if(probe=="unsafe_view") intersection(){fixed_parts();translate([0,0,3]) camera_view();}
