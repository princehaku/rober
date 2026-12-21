// 固定调用原斗的铰耳、止挡、托面保护岛和运动销耳，防止重新描孔带来同轴误差。
// 后轴是局部 XZ 零点，局部 +X 向相机，车面坐标的组合变换见 check.py。
include <../../x2d_upright_v7/upright_dump.scad>
part="none";

// 让后壁与舌板共线，袋子从坡脚滑过出口时没有第二个凸台或反坡。
// 以保持旧 50 mm 方块的竖直落料余量为条件，舌尖只向后延出 0.25 mm。
ramp_run=64;
ramp_rise=27.5;
chute_run=20.25;
// 侧筋两边各多搭入外皮 0.1 mm，避免筋与减重槽在同一切线留下零面积面片。
rib_width=2.6;
assert(rear==7 && front==167 && wall==3 && max_angle==40 && moving_pin_u==142);
assert(ramp_start==71 && ramp_angle<24);

module low_bucket(){
    // 坡下原有两处检修口。沿原窗延长，并从车尾开放，让切片支撑可从两侧取出。
    // 保留中央 12 mm 纵带、两侧 6 mm 边带和铰耳后方的完整侧壁。
    // 后壁上缘保留一根横梁，把中间腹板与左右侧板接为一体。
    difference(){
        bucket_body();
        // 原后横梁顶面是水平的，比坡高出 3×斜率。只裁掉这条三角余料，
        // 让满宽的袋底从坡脚一直贴到舌尖，保留横梁下半部与侧板。
        translate([0,72,0]) rotate([90,0,0]) linear_extrude(height=144)
            polygon([[rear,wall+ramp_rise],[rear+wall,wall+ramp_rise],
                     [rear+wall,wall+ramp_rise-wall*ramp_rise/ramp_run]]);
        // N20 夹头上方的两段筋缩浅 1.2 mm。放平时留出打印误差和拆撑毛刺空间，
        // 其余段保留腹筋，中央纵梁与两侧承力线不动。
        for(y=[-26,22]) translate([ramp_start-3,y,-3]) cube([14,4,2.2]);
        // 从外侧让开限位耳与前端壳耳，不碰前托和一体上销座。
        // 上限位耳原间隙 0.175 mm。本次保留 2.25 mm 内底和中央纵筋。
        translate([109,3.5,-1]) cube([9,12,1.75]);
        translate([118,-25.5,-1]) cube([15.5,41,1.75]);
        // 合拢时滑块颈部逼近叉座后缘。只切 1.2 mm 的外侧导角，
        // 不动中部活动眼让位圆、两侧耳根和 M3 通孔。
        translate([0,9,0]) rotate([90,0,0]) linear_extrude(height=18)
            polygon([[134,-4],[137.2,-4],[134,-.8]]);
        for(y=[-69,6]){
            translate([rear+6,y,-1]) cube([43,63,5]);
            translate([rear-1,y,5]) cube([wall+2,63,20]);
        }
        // 拉长内坡后，旧坡背浅槽尾部会留密闭薄空腔。把槽底通到检修口，
        // 全长按坡法向至少约 2.20 mm 保留连续面皮，避开两侧与中间腹板。
        for(y=[-69,5]) translate([0,y+64,0]) rotate([90,0,0]) linear_extrude(height=64)
            polygon([[rear+4,wall],[ramp_start-6,wall],
                     [ramp_start-6,wall+6*ramp_rise/ramp_run-2.4],
                     [rear+4,wall+ramp_rise-4*ramp_rise/ramp_run-2.4]]);
    }
}

// 前立壁朝热床。打印件与装车件共用同一 STL 三角网格，仅做正交变换。
translate([15,85,front]) rotate([0,90,0]) low_bucket();
