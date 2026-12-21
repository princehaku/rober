// 三段共用相同柱径。导套依柱身对边定径，顶孔独立依据已确认的 M2.5 牙径。
// 引用上一版板框臂、斜撑、电子件和视图。只改本文件内柱座和导套参数。
include <../m3_40_stack/stack.scad>
// 查看件按正式件径向尺寸绘制。命令行通过 stack_view 选择打印件或单独硬件。
stack_view="assembled";
post_af=4.0;
post_thread_h=6;
// 下列对边与牙长为选型。来源和实测边界见厂家目录 FASTENER_REFERENCE.md。
// 第二档 4.5 改套孔，不将螺纹代号当作柱身规格。
sleeve_id=post_af==4 ? 5.4 : post_af==4.5 ? 6.0 : ceil((post_af/cos(30)+.78)*10)/10;
// 柱根孔按原车安装面以上 2 mm 局部放大，不延长导向直孔的间隙。
root_relief=8.2;
mount_pad=2;
mount_bore=2.9;
// 薄壁工具外包络仅供采购试配，井上部沿原样板渐扩。
well_d=8.6;
tool_budget_d=7.5;
assert(post_af>=4 && post_af<=5 && well_d>tool_budget_d);
// 以最大厚度平垫和普通螺母，再多留一个螺距检查完整外牙。
assert(post_thread_h>=mount_pad+.55+2+.45);
// 下条总宽与车面落点不变，底口让位实际取决于车面的螺帽与垫圈。
module bottom(){
    difference(){
        union(){
            // 两端由窄底联梁锁转，底面距中央电子件的界线仍有余量。
            translate([-39,-2,0])cube([78,4,3.2]);
            for(x=[-29,29])translate([x,0,0])intersection(){
                cylinder(d=sleeve_od,h=base_h,$fn=64);
                hull(){
                    translate([-8,-2,0])cube([16,4,.2]);
                    translate([-8,-7,5.2])cube([16,14,base_h-5.2]);
                }
            }
        }
        // 收口锥高等于半径差，保留四十五度过渡，六角柱能以任意朝向通过。
        for(x=[-29,29])translate([x,0,0]){
            bore(0,base_h);
            translate([0,0,-.1])cylinder(d=root_relief,h=2.1,$fn=64);
            translate([0,0,2])cylinder(d1=root_relief,d2=sleeve_id,h=(root_relief-sleeve_id)/2,$fn=64);
        }
    }
}
module top_frame(){
    // 必须将旧孔井全高回填。只补底台会在中上段留下更大的旧孔。
    translate([0,0,column_h-50])difference(){
        union(){
            fused_base();
            for(x=[-29,29])for(s=[-1,1]){
                translate([x,s*69,50])cylinder(d=7.4,h=10);
                translate([x,s*43,50])cylinder(d=12,h=10,$fn=64);
            }
        }
        // 与单孔样柱、四孔样板均使用同一切孔函数。
        for(x=[-29,29])for(y=[-43,43])translate([x,y,50])mount_cut();
    }
}
module one_post(h){
    // 柱下端连接沿用实车，不虚设车壳内螺纹。牙形以外包圆柱表示。
    rotate([0,0,30]) cylinder(d=post_af/cos(30),h=h,$fn=6);
    translate([0,0,h])cylinder(d=2.5,h=post_thread_h,$fn=64);
}
// 四柱安装坐标与原厂两张图形的孔组中心一致，旋转角度以能过外接圆为准。
module posts(h){
    color("#c59c39")for(x=[-29,29])for(y=[-43,43])translate([x,y,0])one_post(h);
}
module one_cap(mode="both"){
    // 按垫片最大厚度检算，螺母中心用通孔显示配合，不模拟螺旋牙。
    // 核对真实视图时母垫分组输出，装配剖视图同时显示两件。
    if(mode!="nut")difference(){
        cylinder(d=6,h=.55,$fn=64);
        translate([0,0,-.1])cylinder(d=2.7,h=1,$fn=64);
    }
    if(mode!="washer")translate([0,0,.55])difference(){
        rotate([0,0,30])cylinder(d=5/cos(30),h=2,$fn=6);
        translate([0,0,-.1])cylinder(d=2.55,h=2.2,$fn=64);
    }
}
// 引入旧版视图后明确只读取本目录输出，避免混入历史大孔版。
module true_upper(){
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,1],[0,0,0,1]])import("upper.stl");
}
module true_middle(){color("#e48024")translate([-53.5,-50,8])import("middle.stl");}
module true_bottom(){color("#22805c")for(y=[-43,43])translate([-39,y-7,0])import("bottom.stl");}
// 查看件的两组金属件独立导出。旧车模的铜柱及柱顶五金全部剔除。
if(stack_view=="posts")posts(column_h);
// 独立导出螺母和垫圈，防止接触面共面时布尔合并导致五金数量歧义。
if(stack_view=="nut" || stack_view=="washer")
    for(x=[-29,29])for(y=[-43,43])translate([x,y,column_h+mount_pad])one_cap(stack_view);
// 只有四个顶口和定位桥，试板应在四根裸柱上试插，不能垫到上盖下面。
if(stack_view=="mount_coupon")translate([38,52,0])four_coupon();
// 粗柱备用试件由发布器指定对边参数，与本批主件分开使用。
// 该选项配合命令行对边 4.5，避免误导出与默认样件同宽的试柱。
if(stack_view=="coupon_af45")assert(post_af==4.5);
if(stack_view=="coupon_af45")translate([11,11,-top_z])test_upper();

// 剖面图以实导样件作单柱演示。左侧剖去半个外套，右侧列实物核对尺寸。
if(stack_view=="shoulder"){
    color("#a7acb1")render()intersection(){
        translate([-11,-11,18])import("coupon.stl");
        translate([-12,0,18])cube([24,12,32]);
    }
    // 铜柱仅截去底段显示，肩基准仍为 Z40。垫片与螺母外径按最大值。
    color("#b98932")render()intersection(){one_post(40);translate([-5,-5,18])cube([10,10,32]);}
    color("#3b434d")translate([0,0,42])one_cap();
    translate([0,0,34])rotate([81,0,0])translate([23,0,20]){
        caption("M2.5  顶部安装",[0,12,0],[0,0,0],"#353f45",1.75);
        caption("螺母对边 5   ·   平垫 Ø6",[0,7.5,0],[0,0,0],"#39424b",1.18);
        caption("井 Ø8.6   ·   通孔 Ø2.9",[0,4.2,0],[0,0,0],"#39424b",1.18);
        caption("2 mm 挡台坐实于柱肩",[0,.9,0],[0,0,0],"#39424b",1.18);
        caption("柱身对边 4   ·   套孔 Ø5.4",[0,-4,0],[0,0,0],"#905212",1.14);
        caption("先试单柱，再试四孔样板",[0,-8,0],[0,0,0],"#166043",1.18);
    }
}

// 四角矩形垫与四枚软环用途不同，只有装车视图和整车查看件包含它们。
if(stack_view=="pads")pad_demo();
if(stack_view=="vehicle"){
    // 保留实际切片坐标，主框不剖切。下层完整组包含板背、四口插头、两条与中框。
    chassis();posts(column_h);true_bottom();true_middle();foam();pad_demo();
    equipment();translate([0,0,.5])plug_set();
    color("#96999b")true_upper();
    color("#aab0b3")for(x=[-29,29])for(y=[-43,43])translate([x,y,42])one_cap();
    // 传动使用压低十毫米的同一原始安装姿态。黑色圆柱仅用于后续选型。
    translate([0,0,-10]){
        color("#8e9296")rear_hardware();color("#e17a21")bucket();color("#467655")actuator();
        color("#252628")translate([100,0,145])cylinder(d=65,h=40);
    }
    glue_pads(column_h);camera_device(column_h,true);
    // 图注仅出现在完整彩图右上，不进入查看网格。
    caption("雷达占位  Ø65",[102,0,209],[66,0,44],"#323637",8);
}
