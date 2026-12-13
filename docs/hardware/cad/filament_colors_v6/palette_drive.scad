// 自动生成的配色展示副本；原v6制造源与打印包冻结。
// 雷达本体防脱与高支架根部仍待修改；配色不代表结构加固。
// 两种标准长度分别服务短夹合和横向铰轴，不需要裁螺钉。
// 合壳选择十六毫米，通过两面开放工具井缩短有效夹距。
// 扩大螺柱后向外移，保留导轨内侧净空和母窝周围实体。
// 下夹套位于齿轮下方，避开从二十一毫米开始的C轨。
// 输入下轴颈向下延长，分型壳可侧向装入而无需压装。
// 夹盖上下留装配余量，不能依赖PETG硬挤穿过封闭槽。
// 夹轴螺钉不加七毫米平垫，以免垫片轴向碰齿轮。
// 普通捕获母从外侧放入，承压面明确留在壳或夹体内部。
// 电机机身前移只改变包装，齿轮中心距和导程不改变。
// 圆轴根另开圆孔让位，夹紧段位于已知九毫米D段内部。
// 检修孔统一三点四，停机卸载后借同款三十毫米螺栓使用。
// 限位开关尚未选定，预留孔不构成本轮必购特殊件。
include <../x2d_lightweight_v6/fasteners.scad>
use <../x2d_lightweight_v6/joints.scad>
// N20打印推举试装件；商品图来源见本地n20_reference，用户已确认3V/60RPM，持续工作扭矩未知。
// 本文件坐标：Z为执行器轴向s，X为横向，Y为壳体上下方向。
// 固定端销中心s=0，输出销中心随螺母平移；丝杆只旋转不轴向移动。
// 电机、金属销和紧固件不属于打印件，装配中用不同颜色显示。
// 外部传动比可改，改齿数后必须重新核对机身与导轨净空。
// 止推通过独立轴肩、垫圈、壳体回到下铰，不让电机轴承受推杆轴向力。
// 两半壳沿Y=0分开打印，便于装入轴肩并检查螺纹与齿轮。
// 螺纹用共轭螺旋多面体，母牙增加径向和轴向间隙，不用装饰螺旋代替。
// 滑块两侧受C形导轨约束，长推杆中空，容纳闭合时伸入的丝杆。
// 断电保持、PETG强度和摩擦均未验证；机械端挡不代替断电限位。
// 两处检修孔只供停机插销，驱动前必须拆下，不能带销转动。
// 导出为试配样件，先打印短牙和D孔试片，尺寸确认后再打印全套。

// 三伏六十转由用户确认；商家多档列表无法提供该台电机的连续工作扭矩。
// 单线导程每转两毫米，几何无载时间不包含负载掉速和启停过程。
// 模数一的二十齿齿顶径已接近竖向空间上限，改减速比须重查整车。
// 轴肩两侧各放一片止推垫圈，正反力都经过下壳和下转接座传递。
// 垫圈默认打印仅供拟合；磨损和发热可能要求独立耐磨垫片替换。
// 输入齿轮轴颈由分体壳径向承托，D轴分体夹盖通过普通M3夹紧传扭。
// 机身夹持套预留间隙，不使用图纸未提供的端面螺孔深度。
// 电机尾电极另留五毫米空间预算，真实焊线不能碰齿轮或滑块。
// 合壳左螺柱向外移，避免圆柱内缘伸进防转螺母的滑道。
// 上座底脚前偏以避轨前端，螺栓孔跟随该底脚一起移动。
// 两座底脚横向加宽，安装孔放到双耳腿外，使工具可以直线接近。
// 下座采用沉头齐平，凸起螺母会与邻近轴承壳底发生干涉。
// 外置开关只提供安装孔，开关尺寸和控制接线都不在本稿中猜测。
// 需要先断电并手动卸载后插检修销，不能以电机堵转代替到位停止。
// 原四柱仍须试配；完整平台和斗由同目录整车源输出。

part="assembly";
phase_error=0;
motor_voltage=3; // 用户确认当前电机3V，未据此配置驱动电气。
motor_rpm=60; // 用户确认60RPM，真实带载转速和持续扭矩未知。
extension=0;
exploded=false;
thread_d=10;
lead=2;
thread_depth=1;
thread_clearance=.25;
axial_clearance=.12;
thread_start=22;
thread_end=74;
nut_start=23;
nut_length=14;
closed_length=85.146931829632;
void_end_margin=9.5;
working_stroke=29.364886617532;
guide_end=71;
gear_module=1;
screw_teeth=20;
motor_teeth=20;
backlash=.2;
motor_width=12;
motor_height=10;
motor_length=24.1;
motor_shaft_d=3;
motor_shaft_flat=1; // 商品D截面总高2.50减半径1.50，得平面距中心1.00。
motor_shaft_length=10;
fit=.3;
pin_d=3.3;
housing_nut_af=5.8; // M3普通母最大对边5.50，窝按对边加0.30设计余量。
shell_boss_r=5.8;
housing_bolt_length=16; // 圆柱头通过真实工具井接近，螺杆长度按头下长度。
$fn=40;
// 横向中心距由两齿轮节圆求得，不能单独拖动电机破坏啮合。
gear_center=gear_module*(screw_teeth+motor_teeth)/2;
motor_face=19;
shaft_angle=-360*extension/lead;
motor_angle=-shaft_angle*screw_teeth/motor_teeth+180/motor_teeth;
assert(thread_d>8 && lead>=1.5 && thread_clearance>.1 && thread_clearance<.5);
assert(lead>1.6+2*axial_clearance,"母牙轴向间隙吃掉牙顶");
assert(extension>=0 && extension<=working_stroke);
assert(nut_start>=thread_start && nut_start+nut_length+working_stroke<=thread_end);
assert(closed_length-void_end_margin>thread_end+1,"闭合上销与丝杆末端过近");
assert(gear_center-motor_width/2-fit>13.4,"并排电机侵入导轨");
assert(gear_module>=.9 && screw_teeth>=18 && motor_teeth>=18);

function polar(r,a)=[r*cos(a),r*sin(a)];
function invdeg(r,b)=sqrt(max(0,r*r/(b*b)-1))*180/PI-acos(min(1,b/r));
module gear(z,h=4){
    // 标准20度渐开线；两侧各减半齿隙，齿根圆连接所有齿。
    rp=gear_module*z/2;rb=rp*cos(20);ra=rp+gear_module;rf=rp-1.25*gear_module;
    half=90/z-backlash/rp*180/PI/2;
    radii=[for(i=[0:10]) rb+(ra-rb)*i/10];
    flank=[for(r=radii) polar(r,half+invdeg(rp,rb)-invdeg(r,rb))];
    linear_extrude(height=h) union(){
        circle(r=rf);
        for(i=[0:z-1]) rotate(i*360/z) polygon(concat([polar(rf,half+invdeg(rp,rb))],flank,
            [for(j=[len(flank)-1:-1:0]) [flank[j].x,-flank[j].y]],[polar(rf,-half-invdeg(rp,rb))]));
    }
}
module helical_thread(length,clearance=0,axial=0){
    // 梯形轴向截面沿右旋螺线扫掠，起末多出一圈后裁齐。
    rr=thread_d/2-thread_depth+clearance;rt=thread_d/2+clearance;
    turns=ceil(length/lead)+2;steps=turns*32;
    profile=[[rr,-.8-axial],[rt,-.275-axial],[rt,.275+axial],[rr,.8+axial]];
    pts=[for(i=[0:steps]) for(v=profile) let(a=i*360/32) [v.x*cos(a),v.x*sin(a),-lead+i*lead/32+v.y]];
    faces=concat([[3,2,1,0]],[for(i=[0:steps-1]) for(j=[0:3]) each [[4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4],[4*i+j,4*(i+1)+(j+1)%4,4*(i+1)+j]]],[[4*steps,4*steps+1,4*steps+2,4*steps+3]]);
    intersection(){
        // 母牙根部再放0.05，覆盖根圆柱与螺旋分面的微小离散裂隙。
        union(){cylinder(r=rr+(clearance>0?.05:0),h=length);polyhedron(points=pts,faces=faces,convexity=30);}
        translate([-rt-1,-rt-1,0]) cube([2*rt+2,2*rt+2,length]);
    }
}
module screw(){
    // 轴肩一体打印；两面垫圈夹在壳内台阶间，留微小轴向游隙。
    cylinder(d=6,h=22);
    translate([0,0,8]) cylinder(d=12,h=3);
    translate([0,0,14]) gear(screw_teeth);
    translate([0,0,thread_start]) helical_thread(thread_end-thread_start);
}
module d_bore(h,extra=0){
    // D平面和圆弧共用商品图尺寸，试片用于补偿实际打印收缩。
    intersection(){cylinder(d=motor_shaft_d+2*extra,h=h);translate([-5,-5,0]) cube([5+motor_shaft_flat+extra,10,h]);}
}
// 夹套放在齿轮下方，不进入上方C轨和滑块；D轴靠两半夹紧传扭。
clamp_axis_x=4.5;
clamp_axis_z=10.9;
clamp_gap=.6;
clamp_radius_budget=11.9;
module clamp_profile(){union(){circle(d=10);translate([-.5,-5.7]) square([10,12]);}}
module clamp_bore(){translate([0,0,8.6]) d_bore(11.2,.1);translate([0,0,16.5]) cylinder(d=3.4,h=3.3);}
module clamp_fastener_hole(){translate([clamp_axis_x,-12,clamp_axis_z]) rotate([-90,0,0]) cylinder(d=3.4,h=25);}
module input_gear(){
    difference(){
        union(){
            // 下轴颈延长到s2.2，恢复约五点七毫米径向承托，不削成短颈。
            translate([0,0,2.2]) cylinder(d=6,h=15.8);
            translate([0,0,14]) gear(motor_teeth);
            intersection(){translate([0,0,8.1]) linear_extrude(height=5.6) clamp_profile();translate([-20,-20,7]) cube([40,19.7,8]);}
        }
        clamp_bore();
        translate([-15,-.3,7.8]) cube([35,25,6.15]);
        clamp_fastener_hole();
        // 捕获母从负Y外面装入，承压面在Y负三点一，禁止封腔。
        translate([clamp_axis_x,-5.8,clamp_axis_z]) rotate([-90,0,0]) cylinder(d=5.8/cos(30),h=2.7,$fn=6);
    }
}
module shaft_cap(){
    difference(){
        intersection(){translate([0,0,8.1]) linear_extrude(height=5.6) clamp_profile();translate([-20,.3,7]) cube([40,20,8]);}
        clamp_bore();clamp_fastener_hole();
    }
}
module clamp_hardware(){
    // 本处不用平垫，避免七毫米垫圈轴向扫到齿轮；头径按五点六八上限。
    color("#bdc2c7"){
        translate([clamp_axis_x,6.3,clamp_axis_z]) rotate([90,0,0]) m3_shaft("drive_clamp");
        translate([clamp_axis_x,6.3,clamp_axis_z]) rotate([-90,0,0]) m3_head();
        translate([clamp_axis_x,-5.5,clamp_axis_z]) rotate([-90,0,0]) m3_nut("drive_clamp");
    }
}
module slider(){
    difference(){
        union(){
            translate([-10,-8,nut_start]) cube([20,16,nut_length]);
            hull(){translate([-8,-8,nut_start+nut_length-.3]) cube([16,16,closed_length-8-nut_start-nut_length+.3]);translate([-6.8,-6.8,closed_length-8]) cube([13.6,13.6,2]);}
            translate([0,0,closed_length]) rotate([0,0,-90]) moving_drive_eye(13.6);
        }
        // 女牙与轴牙同一绝对相位；装配轴转负角时滑块向正s移动。
        intersection(){translate([0,0,thread_start]) helical_thread(60,thread_clearance,axial_clearance);translate([-8,-8,nut_start-.1]) cube([16,16,nut_length+.2]);}
        translate([0,0,nut_start+nut_length-.01]) cylinder(d=thread_d+1.4,h=closed_length-void_end_margin-nut_start-nut_length+.01);
        translate([-12,0,closed_length]) rotate([0,90,0]) cylinder(d=6.4,h=24);
        // 检修销偏离中央螺杆，避免横销直接穿过螺纹轴。
        translate([7.2,-12,nut_start+5]) rotate([-90,0,0]) cylinder(d=3.4,h=24);
    }
}
module housing_solid(){
    translate([gear_center,0,2]) cylinder(d=11,h=6);
    // 两侧C轨固定防转；输出杆比螺母窄，前端挡块只拦螺母。
    for(s=[-1,1]){
        translate([s<0?-13.4:10.4,-10.3,21]) cube([3,20.6,guide_end-21]);
        for(y=[-10.3,8.3]) translate([s<0?-13.4:8.8,y,21]) cube([4.6,2,guide_end-21]);
    }
    translate([-13.4,-10.3,20.8]) cube([26.8,20.6,.8]);
    translate([-13.4,-10.3,guide_end]) cube([26.8,20.6,3]);
    // 后止推座与外侧旁通梁连接导轨，避开齿轮转动圆。
    translate([-9,-9,5.5]) cube([gear_center+18,18,7.5]);
    translate([-13.4,-9,6]) cube([1.8,18,18]);
    translate([-13.4,-9,6]) cube([5,18,7]);
    translate([gear_center+11.6,-8,6]) cube([2.8,16,motor_face+motor_length+5-6]);
    // 后铰耳通过实体桥连止推座，横销位于丝杆尾端之后。
    rotate([0,0,-90]) moving_drive_eye(11.6);
    translate([-6,-5,0]) cube([12,10,6]);
    // 夹持电机机身，不使用未知深度的M1.6端面螺孔。
    translate([gear_center-8.5,-7.8,motor_face]) cube([17,15.6,motor_length+2]);
    translate([gear_center+8,-7.8,motor_face]) cube([6.4,15.6,motor_length+5]);
    for(z=[28,nut_start+5+working_stroke]) translate([5,8.3,z-3]) cube([8.4,3,6]);
    // 限位安装耳只留长槽，开关型号待选；其位置在滑块端面邻近。
    for(z=[24,68]) translate([-18,-4,z-4]) cube([5,8,8]);
    for(v=[[-18,28],[-18,70],[gear_center+14.5,9],[gear_center+14.5,45]])
        translate([v.x,-10.3,v.y]) rotate([-90,0,0]) cylinder(r=shell_boss_r,h=20.6);
}
module housing(){
    difference(){
        housing_solid();
        // 丝杆尾端从s6起；下销中心s0与轴尾之间保留材料与间隙。
        translate([0,0,5]) cylinder(d=6.5,h=9);
        translate([0,0,7.2]) cylinder(d=12.6,h=4.6);
        translate([gear_center,0,1.9]) cylinder(d=6.5,h=12.2);
        translate([gear_center,0,7.9]) cylinder(d=24.6,h=6.3);
        translate([-9.2,-8.2,20]) cube([18.4,16.4,2]);
        translate([-8.4,-8.2,guide_end-.1]) cube([16.8,16.4,4]);
        translate([gear_center-motor_width/2-fit,-motor_height/2-fit,motor_face-.1]) cube([motor_width+2*fit,motor_height+2*fit,motor_length+2.2]);
        translate([gear_center,0,13.9]) cylinder(d=6.8,h=5.2);
        translate([-15,0,0]) rotate([0,90,0]) cylinder(d=6.4,h=30);
        for(z=[28,nut_start+5+working_stroke]) translate([7.2,-12,z]) rotate([-90,0,0]) cylinder(d=3.4,h=26);
        for(v=[[-18,28],[-18,70],[gear_center+14.5,9],[gear_center+14.5,45]]){
            translate([v.x,-12,v.y]) rotate([-90,0,0]) cylinder(d=3.4,h=26);
            // 圆柱头工具井和普通螺母窝进入壳耳，紧固件不突破已验证的外包络。
            translate([v.x,5.5,v.y]) rotate([-90,0,0]) cylinder(d=7.4,h=6);
            translate([v.x,-10.4,v.y]) rotate([-90,0,0]) cylinder(d=housing_nut_af/cos(30),h=4.9,$fn=6);
        }
        for(z=[24,68]) translate([-15.5,-8,z]) rotate([-90,0,0]) cylinder(d=3.4,h=16);
    }
}
module shell(side){
    // 分型面Y=0，装配螺钉夹紧上下半壳，丝杆轴肩可从侧面装入。
    intersection(){housing();translate([-30,side<0?-30:0,-8]) cube([80,30,100]);}
}
module washer(){difference(){cylinder(d=12,h=.5);translate([0,0,-.1]) cylinder(d=6.4,h=.7);}}
module motor(angle=motor_angle){
    // 商品图：机身12×10×24.1，轴外露10；尾部电极另预留5毫米。
    color("#9a9fa5") translate([gear_center-motor_width/2,-motor_height/2,motor_face]) cube([motor_width,motor_height,motor_length]);
    color("#d4ba68"){translate([gear_center,0,motor_face-motor_shaft_length]) rotate([0,0,angle]) d_bore(motor_shaft_length-1);translate([gear_center,0,motor_face-1]) cylinder(d=3,h=1);}
}
module drive_assembly(delta=extension,explode=exploded){
    // 装配使用真实输出行程，不通过拉伸零件制造假动作。
    assert(delta>=-.000001 && delta<=working_stroke+.000001);
    color("#202124") translate([0,explode?-22:0,0]) shell(-1);
    color("#202124") translate([0,explode?22:0,0]) shell(1);
    color("#929498") rotate([0,0,-360*delta/lead]) difference(){screw();translate([0,0,-1]) cylinder(d=6,h=7);}
    color("#202124") translate([0,0,delta+(explode?22:0)]) slider();
    color("#202124") translate([gear_center,0,0]) rotate([0,0,360*delta/lead*screw_teeth/motor_teeth+180/motor_teeth]){input_gear();translate([0,explode?12:0,0]) shaft_cap();clamp_hardware();}
    color("#929498") for(z=[7.4,11.1]) translate([0,0,z]) washer();
    motor(360*delta/lead*screw_teeth/motor_teeth+180/motor_teeth);
    housing_hardware();
}
module housing_hardware(){
    // 统一十六毫米合壳，头母工具井真实开口，避免三十毫米尾端撞斗。
    color("#b8bdc3") for(v=[[-18,28],[-18,70],[gear_center+14.5,9],[gear_center+14.5,45]]){
        translate([v.x,5.5+washer_h,v.y]) rotate([90,0,0]) m3_shaft("drive_shell");
        translate([v.x,5.5+washer_h,v.y]) rotate([-90,0,0]) m3_head();
        translate([v.x,5.5,v.y]) rotate([-90,0,0]) m3_washer("drive_shell");
        translate([v.x,-7.9,v.y]) rotate([-90,0,0]) m3_nut("drive_shell");
    }
}
module slider_envelope(){
    // 外形填实比真实母牙更保守，壳体净空不依赖螺纹空洞。
    translate([-10,-8,nut_start]) cube([20,16,nut_length]);
    hull(){translate([-8,-8,nut_start+nut_length-.3]) cube([16,16,closed_length-8-nut_start-nut_length+.3]);translate([-6.8,-6.8,closed_length-8]) cube([13.6,13.6,2]);}
    translate([0,0,closed_length]) rotate([0,0,-90]) moving_drive_eye(13.6);
}
module thread_coupon(){
    // 试片用同一螺旋和相位，仅缩短长度，禁止调整缩放来配牙。
    difference(){translate([-8,-8,0]) cube([16,16,10]);helical_thread(10,thread_clearance,axial_clearance);}
}
module shaft_coupon(){difference(){cylinder(d=10,h=6);translate([0,0,-.1]) d_bore(6.2,.1);}}
// 固定耳保持四毫米，根部十二毫米宽，固定耳圆径保持十毫米避开壳体。
module clevis_mount(gap=13,axis_height=12,stem_x=-8,base_x=0){difference(){union(){
    translate([base_x-16,-22,0]) cube([32,44,3]);
    for(y=[-gap/2-4,gap/2]) hull(){translate([stem_x-6,y,3]) cube([12,4,2]);translate([0,y,axis_height]) rotate([-90,0,0]) cylinder(d=10,h=4);}
    // 第一母捕获防转，第二母外露，不需要薄扳手夹内母。
    translate([0,0,axis_height]) nut_collar_solid(gap/2+4);
}
    translate([0,-25,axis_height]) rotate([-90,0,0]) cylinder(d=3.4,h=50);
    // 大活动眼需要中央圆让位，切在叉间，不削两侧耳根或斗内底。
    translate([0,-gap/2,axis_height]) rotate([-90,0,0]) cylinder(r=9,h=gap);
    translate([0,0,axis_height]) nut_collar_cut(gap/2+4);
}}

module print_part(name){
    // 壳体平面朝下，轴/滑块竖直打印；每个导出件独立放到Z=0。
    if(name=="lower_shell") rotate([-90,0,0]) shell(-1);
    if(name=="upper_shell") rotate([90,0,0]) shell(1);
    if(name=="screw") translate([0,0,-6]) difference(){screw();translate([0,0,-1]) cylinder(d=6,h=7);}
    if(name=="slider") translate([0,0,-nut_start]) slider();
    if(name=="input_gear") translate([0,0,-2.2]) input_gear();
    if(name=="shaft_cap") translate([6,0,-8.1]) shaft_cap();
    if(name=="washer") washer();
    if(name=="thread_coupon") thread_coupon();
    if(name=="male_coupon") helical_thread(12);
    if(name=="shaft_coupon") shaft_coupon();
    if(name=="lower_mount") clevis_mount(13,13);
    if(name=="upper_mount") clevis_mount(17,12,8,14);
}
// 独立入口可切换装配、爆炸及打印件；整车通过use调用模块。
if(part=="assembly") drive_assembly();
else if(part=="clamp_detail"){color("#202124") input_gear();color("#202124") translate([0,12,0]) shaft_cap();translate([0,-3,0]) clamp_hardware();}

else if(part=="gear_pair_intersection") intersection(){rotate([0,0,phase_error]) translate([0,0,14]) gear(screw_teeth);translate([gear_center,0,0]) rotate([0,0,-phase_error+180/motor_teeth]) union(){input_gear();shaft_cap();clamp_hardware();}}
else if(part=="gear_envelope_difference") difference(){intersection(){union(){input_gear();shaft_cap();clamp_hardware();}translate([-15,-15,14]) cube([30,30,4]);}translate([0,0,14]) gear(motor_teeth);}
else if(part=="gear_extra_negative_control") difference(){translate([0,0,14]) cylinder(r=10,h=.2);translate([0,0,14]) gear(motor_teeth);}
else if(part=="slider_housing_intersection") intersection(){housing();translate([0,0,extension]) slider_envelope();}
else if(part=="shell_fastener_intersection") intersection(){housing();housing_hardware();}
else if(part=="clamp_fastener_intersection") intersection(){union(){input_gear();shaft_cap();}clamp_hardware();}
else if(part=="motor_clamp_intersection") intersection(){union(){input_gear();shaft_cap();clamp_hardware();}translate([-gear_center,0,0]) motor(0);}
else if(part=="clamp_housing_intersection") intersection(){housing();translate([gear_center,0,0]) rotate([0,0,phase_error]) union(){input_gear();shaft_cap();clamp_hardware();}}
else if(part=="clamp_pair_intersection") intersection(){input_gear();shaft_cap();}
else if(part=="shaft_clamp_intersection") intersection(){union(){input_gear();shaft_cap();}translate([0,0,motor_face-motor_shaft_length]) d_bore(motor_shaft_length);}
else if(part=="clamp_swept_intersection") intersection(){housing();translate([gear_center,0,8]) cylinder(r=clamp_radius_budget,h=6.2,$fn=96);}
else if(part=="internal_intersection") intersection(){
    housing();
    union(){
        rotate([0,0,shaft_angle]) difference(){screw();translate([0,0,-1]) cylinder(d=6,h=7);}
        translate([0,0,extension]) slider();
        translate([gear_center,0,0]) rotate([0,0,motor_angle]) input_gear();
        motor();
    }
}
else if(part=="thread_intersection") intersection(){rotate([0,0,shaft_angle+phase_error]) screw();translate([0,0,extension]) slider();}
else print_part(part);
$vpt=[7,0,40];
$vpr=[65,0,35];
$vpd=260;
