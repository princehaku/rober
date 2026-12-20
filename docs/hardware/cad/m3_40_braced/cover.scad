// WAVE ROVER 四柱单盖加固。坐标沿用旧版，X 正向车头，Z0 为原车壳面。
// 厂家 STL 投影上表面前后不等长，前脚不能镜像后脚，四柱孔位不动。
include <../m3_40_cover/cover.scad>
braced_view="vehicle";
// 原板位和端口预算只按需单独导出，避免把电子件混到主件里。
cover_view="none";
// 宽度沿车宽 Y 方向。纸样及离线检查按同一组足印核对。
front_x=37;
rear_x=-78;
front_y=58;
rear_y=56;
chord_y=64;
// 复用原柱套脚底平面，软垫厚度按实际间隙试配，垫片不能干涉铜柱肩定位。
pad_gap=foot_gap;

module strut(a,b,w=5,h=5){
    // 用两端有厚度的节点取凸包，防止斜肋只靠一条棱接触。
    hull() for(p=[a,b]) translate(p) cube([w,w,h],center=true);
}
module web(){
    // 纵向梁沿原侧框下沿贯通，两个末端节点都延入原主框一毫米。
    // 六毫米宽可同时改善 X60 处的几何惯性矩和最小截面模量。
    translate([-106,62,35]) cube([188,6,6]);
    // 后脚对准后轮内侧车壳，外侧斜肋直接顶入后轴支座下方。
    translate([rear_x-9,rear_y-8,pad_gap]) cube([18,16,4]);
    strut([rear_x-3,60,5],[-106,81,37.5],7,7);
    strut([rear_x,60,5],[rear_x,66,38],6,6);
    // 前脚落在水平面末端。斜撑越过斜板、天线外侧，接上雷达架底轨。
    translate([front_x-5,front_y-6,pad_gap]) cube([10,12,4]);
    strut([front_x+1,56,5],[87,51,37.5],7,7);
    strut([front_x,61,5],[front_x,64,38],6,6);
    // 左右各一排开窗桁架，保留侧方走线空间，斜撑不跨过板卡上方。
    strut([rear_x+3,61,5],[-54,chord_y,38]);
    strut([rear_x+2,62,6],[-29,chord_y,21],4,5);
    for(x=[-29,29]){
        // 搭接长导套外壁，避开下方两个绑线环及顶端工具井。
        translate([x-3,48,19]) cube([6,18,6]);
        // 在铜柱所在截面补直腹杆，把纵梁首层跨窗截成两段，并把横向节点接回主框。
        translate([x-2.5,62,21]) cube([5,6,16]);
        strut([x,50,22],[x,64,38],5,5);
        // 人字肋上端贴合完整六毫米梁宽，防止最外道从两个窗口上方连续跨过。
        hull(){
            translate([x,chord_y,22]) cube([5,5,6],center=true);
            translate([0,65,37]) cube([7,6,7],center=true);
        }
    }
    strut([-29,chord_y,22],[-54,chord_y,38],5,6);
    strut([29,chord_y,22],[front_x,61,5],5,6);
    // 斜拉两端与中间两个节点连接，开窗下方不另加覆盖整车的板。
    strut([-29,chord_y,21],[29,chord_y,21],4,5);
}
module reinforcement(){
    web();mirror([0,1,0]) web();
}
module pad_demo(){
    // 仅示意可压缩绝缘垫，四个垫片都不进入硬质 PETG 打印件。
    color("#242525") for(s=[-1,1]){
        translate([front_x-5,s*front_y-6,0]) cube([10,12,pad_gap]);
        translate([rear_x-9,s*rear_y-8,0]) cube([18,16,pad_gap]);
    }
}
module printed(){
    // 逆回装车坐标，验收图以导出的实际打印网格为准。
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,foot_gap],[0,0,0,1]]) import("cover.stl");
}
if(braced_view=="print"){
    // 以冻结的原生主框和孔形进行并集，四个孔和轴座不经过二次网格裁切。
    translate([94,116,-foot_gap]) rotate([0,0,90]) union(){cover_solid();reinforcement();}
}
if(braced_view=="sample") translate([11,11,-foot_gap]) post_sample();
if(braced_view=="underside") color("#a8acb0") printed();
// 共享旧版器件几何，直接从历史目录读取单盖 STL，消除同名导入歧义。
module base_scene(){
    chassis();posts(column_h);
    translate([0,0,-20]) top_metal();
    reserved_board();
    translate([0,0,-10]){
        rear_hardware();bucket();actuator();
        color("#252628") translate([100,0,145]) cylinder(d=65,h=40);
    }
    glue_pads(column_h);camera_device(column_h,true);
}
module previous(){
    base_scene();
    color("#a8acb0")
        multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,foot_gap],[0,0,0,1]]) import("../m3_40_cover/cover.stl");
}
if(braced_view=="compare"){
    // 绿仅用来标示新增结构，两车给定完全相同的正交投影和轮胎基准。
    translate([158,0,0]) previous();
    translate([-158,0,0]){previous();color("#269861") reinforcement();pad_demo();}
    tag("原版   ·   四根套柱",[158,0,202],[90,0,180],13);
    tag("加固版   ·   前后斜撑",[-158,0,202],[90,0,180],13);
}
if(braced_view=="vehicle"){
    // 上层与摄像头沿用旧版安装位置。查看图保持灰色单一打印件。
    base_scene();pad_demo();color("#a8acb0") printed();
}
