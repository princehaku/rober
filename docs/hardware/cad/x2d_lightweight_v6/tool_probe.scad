// include使探针直接消费正式杆位，命令以part="none"关闭总装分支。
include <lightweight_dump.scad>
probe="mount_socket";
// 筒帽先与动眼装配，松装时向内退零点一，最后用螺栓压到基准面。
module rear_loose(){for(side=[-1,1]) translate([pivot_x,0,pivot_z]) mirror([0,side<0?1:0,0]) translate([0,-.1,0]){rear_barrel();rear_nut_cap();}}
module up_sweep(){hull(){children();translate([0,0,30]) children();}}
// 非凸斗分成互不遮掩的真实区域，避免整斗凸包填满下方工作空间。
module drop_sweep(){
    translate([pivot_x,0,pivot_z]){
        up_sweep() intersection(){bucket_body();translate([rear-chute_run,-81,0]) cube([front-rear+chute_run,162,60]);}
        up_sweep() intersection(){bucket_body();translate([120,-22,-20]) cube([55,44,20]);}
        // 每根外底筋分别取实际负Z部分，避免凸包补出不存在的底板。
        for(y=[-48,-24,0,24,48]) up_sweep() intersection(){bucket_body();translate([50,y-1.2,-2]) cube([114,2.4,2]);}
        for(u=[middle_cross_u-rib_pitch,middle_cross_u,middle_cross_u+rib_pitch]) up_sweep() intersection(){bucket_body();translate([u-1.2,-72,-2]) cube([2.4,144,2]);}
        up_sweep() intersection(){bucket_body();translate([middle_cross_u-cross_flange_width/2,-72,-1]) cube([cross_flange_width,144,1]);}
        for(side=[-1,1]) up_sweep() intersection(){bucket_body();translate([-25,side>0?79:-85,-20]) cube([60,6,30]);}
        // 耳桥在板边与动眼之间的条带也纳入，避免分区漏掉四毫米宽连接。
        for(side=[-1,1]) up_sweep() intersection(){bucket_body();translate([14,side>0?75:-79,0]) cube([14,4,4]);}
    }
    for(side=[-1,1]) translate([pivot_x,0,pivot_z]) mirror([0,side<0?1:0,0]) translate([0,-.1,0]){
        up_sweep() rear_barrel();up_sweep() rear_nut_cap();
    }
}
// 全驱动外侧实体包含头、母、最长尾和电极预算，牙形本身未变。
module all_drive(){u=(B-A)/L;multmatrix([[0,-u.z,u.x,A.x],[1,0,0,A.y],[0,u.x,u.z,A.z],[0,0,0,1]]){
    housing();housing_hardware();motor();translate([0,0,L-actuator_closed]) slider_envelope();
    translate([20,0,8]) cylinder(r=11.9,h=6.2,$fn=96);
}}
module shell_positions(){for(v=[[-18,28],[-18,70],[34.5,9],[34.5,45]]) translate([v.x,0,v.y]) children();}
if(probe=="mount_socket") intersection(){mounting_socket();fixed_frame();}
else if(probe=="all_drive_external") intersection(){all_drive();union(){base_body();moving() bucket_body();}}
// 只在首次装车时上方放斗，驱动后装；不把它变成每次卸料手动步骤。
else if(probe=="bucket_vertical_insertion") intersection(){drop_sweep();union(){base_body();braces();camera_bracket();lidar_bracket();board_assembly();}}
else if(probe=="rear_cap_washer_insertion") intersection(){rear_nut_cap();hull(){yc(73.9,.55,7);translate([-15,0,0]) yc(73.9,.55,7);}}
else if(probe=="rear_cap_nut_insertion") intersection(){rear_nut_cap();yc(60,13.9,5.5/cos(30),6);}
// 外母露出，八毫米套筒不需要钻入捕获第一母的侧壁。
else if(probe=="rear_jam_socket") intersection(){union(){rear_nut_cap();rear_barrel();}yc(45,74.45-washer_h-nut_h-.1-45,8);}
else if(probe=="hinge_washer_insertion") intersection(){clevis_mount(joint_gap,joint_axis_height);translate([0,0,joint_axis_height]) hull(){yc(joint_gap/2+4,.55,7);translate([-18,0,0]) yc(joint_gap/2+4,.55,7);}}
else if(probe=="hinge_jam_socket") intersection(){clevis_mount(joint_gap,joint_axis_height);translate([0,0,joint_axis_height]) yc(joint_gap/2+4+washer_h+nut_h+.1,20,8);}
// 套从动眼外穿入，再把组合放进固定叉，不能先穿过M3固定孔。
else if(probe=="hinge_sleeve_insertion") intersection(){moving_drive_eye(joint_eye_width);union(){yc(-1.5*joint_gap,2*joint_gap,6);yc(-1.5*joint_gap,joint_gap+.5,9);}}
else if(probe=="shell_tool") intersection(){housing();shell_positions() translate([0,7.75,0]) rotate([-90,0,0]) cylinder(d=3.4,h=20);}
else if(probe=="shell_nut_insertion") intersection(){housing();shell_positions() translate([0,-16,0]) rotate([-90,0,0]) cylinder(d=5.5/cos(30),h=10.5,$fn=6);}
// 修前桥的凸包回填帽空间，负例必须输出正体积。
else if(probe=="old_bridge_negative") intersection(){rear_nut_cap();difference(){hull(){yc(79,6,18);translate([14,73,0]) cube([14,12,4]);}yc(78,8,8.4);}}
// 修前四毫米底脚没有眼让位，不能靠允许整个接口相交来假通过。
else if(probe=="old_eye_floor_negative") intersection(){translate([0,0,10]) moving_drive_eye(13.6);translate([-2,-22,0]) cube([32,44,4]);}

// 修前横肋跨过驱动上壳螺柱，正体积负例不得被新保护岛隐藏。
else if(probe=="unsafe_floor_rib_intersection") intersection(){
    all_drive();moving() translate([118.8,-68,-2]) cube([2.4,136,3.3]);
}

// 下方半毫米空片用于制造净空，不把它当需要打印的部件。
else if(probe=="cap_clearance") intersection(){
    // 帽底全宽实际在Z负一，半毫米空片随整条连续下缘移动。
    all_drive();moving() translate([middle_cross_u-cross_flange_width/2,-72,-1.5]) cube([cross_flange_width,144,.5]);
}
// 修前九十六毫米帽翼无实穿时仍不足半毫米净空，控制必须检出。
else if(probe=="unsafe_cap_clearance") intersection(){
    all_drive();moving() translate([96-5.6,-72,-2.5]) cube([11.2,144,.5]);
}

// 修前中央帽翼虽避开外壳螺柱，仍撞原限位凸块，控制保存真实遗漏。
else if(probe=="unsafe_central_hat_intersection") intersection(){
    all_drive();moving() translate([middle_cross_u-5.6,-16,-2]) cube([11.2,32,1]);
}
