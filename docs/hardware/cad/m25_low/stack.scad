// 冻结版 M2.5 套筒、铜柱、小五金、前后脚都沿用车面 Z0 的毫米坐标。
// 父文件仅提供模块和参数，禁止触发其旧整车或旧切片姿态。
include <../m25_40_stack/stack.scad>
use <skid/skid.scad>
stack_view="none";
low_view="vehicle";
board_dx=30;
mast_cut=8;
// 只允许在检验过的姿态批量出件。过柱公差仍在父文件按对边定义。
assert(board_dx==30 && mast_cut==8 && column_h==40 && post_af==4);

// 中框四个套环保持原位，板孔与电子件一起向车头移动。
// 两个承压台各自覆盖 Ø7 上下平垫，横档避开背面卡座和 RJ45 定位柱。
module pcb_side(){
    difference(){
        union(){
            for(x=lands)translate([x+board_dx-6,20.5,8])cube([12,10,3]);
            // 后一对无板位的连接臂仍需通过侧轨将载荷传进闭环。
            translate([-34.5,24,8])cube([69,6.5,3]);
            for(x=[-29,29])ear(x);
        }
        // 两端以圆柱外包形成椭圆槽，两侧各留完整承压边。
        for(x=lands)hull()for(dx=[-1,1])
            translate([x+board_dx+dx*slot_run/2,slot_y,7])cylinder(d=slot_width,h=6,$fn=64);
    }
}
module low_middle(){
    pcb_side();mirror([0,1,0])pcb_side();
    // 低横档位于两组板孔之间，板背与横档上表面仍留 5.5 高。
    translate([1,-28,8])cube([6,56,3]);
}

// 前塔通过父文件 fused_base() 调用。此模块的原点在 50 高版本，装车时下移 10。
// 窗下缘保持原位，顶部缩短 8。在前梁与直柱交界处扩宽承力面，保留低位前重。
module portal(){
    // 镜像两条纵向承轨，避免实体梁跨过相机正上方的检修区。
    for(side=[-1,1])let(y=side>0?40:-56){
        difference(){
            union(){
                translate([88,y,55])cube([24,16,85-mast_cut]);
                // 两侧斜面向上收至原柱，一体搭入轨顶。内缘 Y40 距相机 8。
                hull(){
                    translate([72,y,59])cube([56,16,1]);
                    translate([88,y,82])cube([24,16,1]);
                }
            }
            // 只留原宽度的短跨窗，避免整片实心柱的上端增重。
            translate([94,y-.1,76])cube([12,16.2,47-mast_cut]);
        }
        // 肩部和上平面整体下沉，相机粘贴梁仍处在原位置。
        translate([0,0,-mast_cut]){
            hull(){
                translate([88,y,124])cube([24,16,.2]);
                translate([72,y,140])cube([56,16,.2]);
            }
            translate([72,y,140])cube([56,16,5]);
        }
    }
    // 顶部两条预留槽保持原距，只移动基准面。真实雷达仍待选型。
    translate([0,0,-mast_cut])difference(){
        union(){
            for(x=[88,104])translate([x,-41,140])cube([8,82,5]);
            for(y=[-22,22])translate([88,y-4,140])cube([24,8,5]);
        }
        for(y=[-22,22])slot([94,y,139],[106,y,139],3.4,7);
    }
}
// 在上盖装车姿态先接入防倾脚耳，随后转 90° 对齐 X2D 床面。
if(low_view=="upper")translate([94,116,-1])rotate([0,0,90])skid_mount()upper();
// 中框最远边由两套圆座决定。打印时四个闭环均朝上。
if(low_view=="middle")translate([36,50,-8])low_middle();

// 视图读取真正切片件。绿色底条与车柱样件不变，只复用历史工件。
module printed_low_middle(){color("#e48024")translate([-36,-50,8])import("middle.stl");}
module printed_low_upper(){
    color("#959799")multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,1],[0,0,0,1]])
        import("upper.stl");
}
// 底条窄面朝下，不能绕 X 轴翻转后压到车面中央异件。
module printed_low_bottom(){
    color("#20845a")for(y=[-43,43])translate([-39,y-7,0])import("../m25_40_stack/bottom.stl");
}
// 四孔和四口的形状均不旋转，TF 朝车头，网口朝车尾。
module board(plug=true){
    translate([board_dx,0,0]){equipment();if(plug)translate([0,0,.5])plug_set();}
}
if(low_view=="board")board();
if(low_view=="middle_view"){printed_low_bottom();posts(40);printed_low_middle();foam();board();}
if(low_view=="vehicle" || low_view=="tipped"){
    chassis();posts(40);printed_low_bottom();printed_low_middle();foam();pad_demo();board();
    // 防倾脚分别安装在左右两只耳板外侧，保持脚尖离地。
    printed_low_upper();skid_pair();
    color("#aab0b3")for(x=[-29,29])for(y=[-43,43])translate([x,y,42])one_cap();
    // 新斗直接按真实零角网格绕原两侧铰点旋转，执行器随同一个角度变化。
    translate([-107,0,77])rotate([0,-theta,0])translate([107,0,-77])
        color("#e27c18")import("bucket/world.stl");
    translate([0,0,-10]){
        color("#8e9296")rear_hardware();
        color("#42835a")actuator();
    }
    // 镜头前方无遮挡。胶仅适用于背后无需插线的相机。
    glue_pads(40);camera_device(40,true);
    // 黑色圆柱是未来安装空间，不进入当前无雷达整车质量。
    if(low_view=="vehicle")color("#252628")translate([100,0,127])cylinder(d=65,h=40);
    if(low_view=="vehicle")caption("雷达占位  Ø65",[114,0,198],$vpr,"#333535",8);
}

// 双脚与 40 度状态复用同一姿态开关，避免误认为雷达已经装车。
if(low_view=="tipped")assert(theta==40);
// 局部爆炸图围绕四柱原点观察。高度错开仅供展示，铜柱实际仍是 40。
if(low_view=="exploded"){
    printed_low_bottom();posts(40);
    translate([0,0,46]){printed_low_middle();board(false);}
    translate([0,0,69])foam();
    // 仅切取四柱近处的上段，让柱肩挡台和中间软环能同时看清。
    translate([0,0,90])color("#9b9c9d")render()intersection(){
        // 防倾脚分别安装在左右两只耳板外侧，保持脚尖离地。
    printed_low_upper();translate([-41,-50,0])cube([82,100,49.8]);
    }
    translate([-9,0,65])rotate([69,0,-118])translate([0,0,170]){
        caption("上段  ·  上盖局剖",[104,52,0],[0,0,0],"#454b55",5.5);
        caption("绝缘软环 × 4",[104,17,0],[0,0,0],"#34363c",5.2);
        caption("中段  ·  主板前移 30",[104,-6,0],[0,0,0],"#ba531d",5.5);
        caption("下段  ·  同款两条",[104,-54,0],[0,0,0],"#15583e",5.5);
    }
}
