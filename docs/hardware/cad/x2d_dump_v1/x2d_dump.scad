use <../n20_printed_drive_v0/drive.scad>
// X2D主喷嘴PETG打印试装版；机械来源见本地vendor与README。
// 底座直接替换原上层黑板，四柱顶部承托同一底面。
// 四安装窝保留1.6毫米底厚，短螺杆只穿薄台，不夹十毫米主梁。
// 一体底座与一体斗取消小打印床导致的榫卯分块。
// 上下执行器耳与母体合并，原驱动内部几何保持只读复用。
// 斗的前高壁贴床打印，避开斗底整体悬空；外耳需局部支撑。
// 固定后坡采用薄壳和筋，内部盲腔不承诺液体密封。
// 后轴左右独立M3短螺栓，打印孔只是试装轴承，不认证耐久。
// PETG实际收缩和摩擦需重新试配，不能套用历史PLA实物能力。
// 原车700克与目标垃圾500克不足以确定加装后的重心。
// 新斗、框、电机和设备质量仍须称重，未证明防翻。
// 相机和雷达外形为预算，通用槽与绑带不猜设备专用孔距。
// 新版只输出模型和切片输入，不生成控制参数或发送打印任务。
// 灰色电子盒包含线束预算，照片中盘线能否收入仍待实配。
// 所有标准件按实际长度建模，旋转接触只允许在对应孔内。
// 首次先打印孔位样片与D轴/螺纹试片，然后空载手动全程。
// 支撑剥离、孔修整和工具通道必须按真实打印件检查。
// 卸料时扫描可能被斗挡住，真实控制互锁尚未实现。
// 四壁完整显示，默认不使用剖切或透明斗壁。

// 一体框原点沿用四孔中心，便于回查DXF尺寸。
// 螺杆行程与上下销轴位置保持配套，改耳高必须一起重验。
// 雷达底脚固定在前梁，卸料时不随斗转动。
// 相机前移三毫米，避开加厚框的前下缘。
// 安装工具窝的十二毫米是设计预算，实际套筒仍需试。
// M2.5垫片采用标准上限厚度，避免只按平均值算短牙。
// 一整牙露出预算不表示自动具备防松能力。
// 下沉薄台压缩和蠕变不能由几何断言证明。
// 前端承托在放平时承压，抬起时自然离开。
// 框内所有横梁均与侧梁交叠，避免独立悬浮筋。
// 主轴外翼与立耳合并，不再用球端杆假装销孔。
// 外耳和运动内耳间隙在横向保留，旋转不改变横向间距。
// 薄螺母替代普通厚螺母时要按BOM准备，不能直接换尼龙锁母。
// 短轴螺栓的螺纹表面只供试装，耐磨结构须后续实测。
// 运动耳附近底角保留材料，后轴头母均避开斗内装料区。
// 框底平面贴床，安装窝底部无需大跨度支撑。
// 前高壁贴床使大斗沿长向逐层生长，减少底面整体托举。
// 支撑只放外部耳座与设备架悬挑，坡腔内禁止自动支撑。
// 坡下检修窗使腔内可检查，承载斜面本身保持连续。
// 检修窗不通到载荷面，但层纹仍不保证液密。
// 坡顶轮廓与旧内坡相同，向下加厚不引入出口台阶。
// 三条短筋连接坡面和底板，实际打印填充另由切片决定。
// 电机导轨和牙形来自已有模块，不能把换材料当配合已通过。
// 打印件清单不含厂家车体、电子盒和相机雷达占位。
// 通用长槽只提供调整范围，不能替代设备防脱验证。
// 相机套脚的开口允许侧向装入，仍需要绑带固定。
// 绑带槽只能约束滑移，绑带宽度及实物柱形仍需复核。
// 三维交集检查用于查穿插，不能代替荷载或碰撞动态仿真。
/* [运动与展示] */
dump_angle=0; // [0:1:40]
max_angle=40;
animate=false;
cutaway=false;
show_cg=false;
show_drop_envelope=false;
show_chassis=true;

/* [斗与原四柱] */
bucket_length=180;
bucket_width=200;
bucket_height=70;
bucket_center_x=-15;
wall=3;
pillar_height=60; // 下段柱设计占位；不从照片读取长度，上段空长柱取消。
board_thickness=0; // 新底座替换原板，不再叠原板厚。
deck_thickness=10; // 主梁十毫米，四孔只穿下沉薄台。
frame_rear=-115;
frame_front=87;
frame_half_width=78;
frame_rail_width=16;
pivot_x=-105;
pivot_above_deck=27;
ramp_run=45;
ramp_rise=25;
axle_end_clearance=14;

/* [执行器设计占位] */
fixed_pin_u=65;
fixed_pin_above_deck=13;
moving_pin_u=145;
moving_pin_z=-12;
actuator_closed=80.02499609497;
actuator_stroke=31.77679431348;
// 驱动外形来自独立打印模块，原外筒长度参数已删除。

/* [固定传感器占位] */
lidar_mount_x=81;
lidar_center_x=115;
lidar_diameter=65;
lidar_height=40;
lidar_scan_z=190; // 运输无遮挡；驻车卸料时允许斗遮扫描，控制互锁尚未实现。
camera_x=103;
camera_z=40;
camera_width=64;
camera_depth=30;
camera_height=40;
camera_hfov=70; // 视锥仅为设计假设，镜头真实视场角待实测。
camera_vfov=50;
camera_bracket_z=17; // 一层支架活动臂高于厂家全包络，底脚只在安装点接触。
allowed_load_height=70; // 物品顶面不得越过斗壁；散料可填深度仍由25毫米后沿限制。

/* [电子与线束预留] */
electronics_center_x=-20;
electronics_length=100;
electronics_width=72; // 避开四柱名义净空，不证明照片盘线已能收进来。
electronics_bottom_z=13;
electronics_height=40;

/* [负载证据边界] */
base_mass_kg=0.7; // 用户实测整车约700g，不含本稿新斗/塔/执行器。
base_cg_known=false;
base_cg_x=0; // 仅在另行实测并将known改true后使用，默认不参与判稳。
payload_kg=0.5;
bag_width=50;
bag_height=50;

/* [Hidden] */
$fn=24;
body_offset_x=-22.641541;
vendor_top_z=52.7359;
ground_z=-88.52225;
deck_top=pillar_height+board_thickness+deck_thickness;
frame_bottom=pillar_height+board_thickness;
pivot_z=deck_top+pivot_above_deck;
part="assembly";
show_devices=true;
mount_floor=1.6;
stud_length=5;
post_bore=8.2;
hinge_bore=3.4;
material_name="PETG";

theta=animate ? max_angle*(1-abs(2*$t-1)) : dump_angle;
xlo=bucket_center_x-bucket_length/2;
xhi=bucket_center_x+bucket_length/2;
// u沿X，内底到后缘的固定坡高以底板上表面为基准。
rear=xlo-pivot_x;
front=xhi-pivot_x;
ramp_start=rear+ramp_run;
ramp_angle=atan(ramp_rise/ramp_run);
function r2(v,a)=[v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)];
function world(v,a)=[pivot_x+r2([v.x,v.z],a).x,v.y,pivot_z+r2([v.x,v.z],a).y];
A=[pivot_x+fixed_pin_u,0,deck_top+fixed_pin_above_deck];
B=world([moving_pin_u,0,moving_pin_z],theta);
L=norm(B-A);
// 这些是概念几何护栏，真实推拉力和断电保持仍须选型验证。
assert(theta>=0 && theta<=max_angle && max_angle<=45);
assert(ramp_run>wall && ramp_run<bucket_length-wall && ramp_rise>wall,"后斜壁截面无效");
assert(wall+ramp_rise<bucket_height && ramp_angle<max_angle,"卸料后斜壁必须向外下坡");
assert(lidar_scan_z>pivot_z+max(bucket_height,allowed_load_height)+5,"运输时雷达平面过低");
assert(electronics_bottom_z+electronics_height<pillar_height,"电子与线束预留撞中层板");
assert(electronics_width<2*43-7,"电子预留宽度侵入四柱");
assert(L>=actuator_closed-.00001 && L<=actuator_closed+actuator_stroke+.00001,"执行器铰距超出占位范围");
echo(angle_deg=theta,actuator_length_mm=L,outward_slope_deg=theta-ramp_angle,base_mass_kg=base_mass_kg,base_cg_known=base_cg_known);
// 整车固定镜头包括较轻的前传感器塔，重斗保持低位。
$vpt=[-15,0,105];
$vpr=[67,0,40];
$vpd=1350;

module bar(a,b,d){
    // 圆端杆用真实半径显示，不能只按中心线判断空间。
    hull(){translate(a) sphere(d=d);translate(b) sphere(d=d);}
}
module pin(p,length=18,d=6){
    // 全部后倾铰轴沿Y；短销为接口示意，未设计轴承公差。
    translate(p) rotate([90,0,0]) cylinder(d=d,h=length,center=true);
}
module moving(){
    // 绕Y负转使+X车头升高；垃圾向-X车尾卸出。
    translate([pivot_x,0,pivot_z]) rotate([0,-theta,0]) children();
}
module chassis(){
    // 已以四孔匹配厂家1:1模型，不从照片估计底盘大小。
    color("#63727f") multmatrix([[0,1,0,body_offset_x],[-1,0,0,0],[0,0,1,-vendor_top_z],[0,0,0,1]])
        import("../../../vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl");
}
module base_body(){
    // 框底和四根柱顶共面，全部承力路径连成一件平底打印。
    difference(){
        union(){
            for(y=[-frame_half_width,frame_half_width-frame_rail_width])
                translate([frame_rear,y,frame_bottom]) cube([frame_front-frame_rear,frame_rail_width,deck_thickness]);
            for(x=[frame_rear,frame_front-frame_rail_width,-37,21])
                translate([x,-frame_half_width,frame_bottom]) cube([16,2*frame_half_width,deck_thickness]);
            translate([A.x-22,-frame_half_width,frame_bottom]) cube([44,2*frame_half_width,deck_thickness]);
            for(x=[-29,29]) for(y=[-43,43]) translate([x,y,frame_bottom]) cylinder(d=22,h=deck_thickness);
            // 合入下驱动耳，取消四颗下座安装螺丝，保留原M3横销槽。
            translate([A.x,0,deck_top]) clevis_mount(13,13);
            for(y=[-65,65]) translate([30,y-6,deck_top]) cube([12,12,pivot_z-deck_top]);
            // 外翼板先把载荷传到侧梁，立耳只占外侧六毫米，不侵入运动内耳。
            for(s=[-1,1]){
                translate([-113,s>0?65:-117,frame_bottom]) cube([28,52,deck_thickness]);
                translate([0,s>0?111:-117,0]) rotate([-90,0,0]) linear_extrude(height=6)
                    hull(){translate([pivot_x,-pivot_z]) circle(d=12);translate([-95,-deck_top]) square([16,1]);}
            }
        }
        for(x=[-29,29]) for(y=[-43,43]){
            // 十二毫米圆窝让套筒接近薄台；螺母和垫片不埋在梁内。
            translate([x,y,frame_bottom-1]) cylinder(d=2.9,h=deck_thickness+2);
            translate([x,y,frame_bottom+mount_floor]) cylinder(d=12,h=deck_thickness+1);
        }
        for(s=[-1,1]) translate([pivot_x,s>0?99:-125,pivot_z]) rotate([-90,0,0]) cylinder(d=hinge_bore,h=26);
        // 雷达立座的前后两孔落在前端梁上，螺母从框底预装。
        for(y=[-22,22]){
            translate([lidar_mount_x,y,frame_bottom-1]) cylinder(d=3.4,h=deck_thickness+2);
            translate([lidar_mount_x,y,frame_bottom-.1]) cylinder(d=5.8/cos(30),h=3,$fn=6);
        }
    }
}
module fixed_frame(){
    color("#468eb0") base_body();
    // 四柱尺寸来自旧可调占位，不据照片猜六角对边。
    for(x=[-29,29]) for(y=[-43,43]){
        color("#c5a042") translate([x,y,0]) cylinder(d=7,h=pillar_height);
        color("#b3b6ba"){
            translate([x,y,pillar_height]) cylinder(d=2.5,h=stud_length);
            translate([x,y,pillar_height+mount_floor]) difference(){cylinder(d=6,h=.55);cylinder(d=2.84,h=.6);}
            translate([x,y,pillar_height+mount_floor+.55]) difference(){cylinder(d=5/cos(30),h=2,$fn=6);cylinder(d=2.5,h=2.1);}
        }
    }
    color("#727a85") translate([electronics_center_x-electronics_length/2,-electronics_width/2,electronics_bottom_z])
        cube([electronics_length,electronics_width,electronics_height]);
    rear_hardware();
}
module rear_hardware(){
    // 两侧均从车外装M3十六毫米短螺栓，头、垫圈与螺母均在斗宽之外。
    color("#c3c6ca") for(s=[-1,1]){
        translate([pivot_x,s*117.5,pivot_z]) rotate([s>0?90:-90,0,0]) cylinder(d=3,h=16);
        translate([pivot_x,s*117.5,pivot_z]) rotate([s>0?-90:90,0,0]) cylinder(d=6,h=3);
        translate([pivot_x,s*102.2,pivot_z]) rotate([s>0?-90:90,0,0]) cylinder(d=5.5/cos(30),h=1.8,$fn=6);
        translate([pivot_x,s*117,pivot_z]) rotate([s>0?-90:90,0,0]) difference(){cylinder(d=7,h=.5);cylinder(d=3.4,h=.6);}
    }
}
module bucket_body(){
    // 四块主体壁与后斜壁连续，完整容器仍敞顶，无活动门。
    difference(){
        union(){
            translate([rear,-bucket_width/2,0]) cube([front-rear,bucket_width,wall]);
            translate([front-wall,-bucket_width/2,wall]) cube([wall,bucket_width,bucket_height-wall]);
            for(y=[-bucket_width/2,bucket_width/2-wall]) translate([rear,y,wall]) cube([front-rear,wall,bucket_height-wall]);
            // 后坡减成厚三毫米壳，三条横向筋连接底面，减少实心楔质量。
            translate([0,bucket_width/2,0]) rotate([90,0,0]) linear_extrude(height=bucket_width)
                polygon([[rear,wall+ramp_rise-3],[rear+ramp_run-3*ramp_run/ramp_rise,wall],[rear+ramp_run,wall],[rear,wall+ramp_rise]]);
            translate([rear,-bucket_width/2,wall]) cube([wall,bucket_width,ramp_rise]);
            for(y=[-bucket_width/2,-2,bucket_width/2-4]) translate([0,y+4,0]) rotate([90,0,0]) linear_extrude(height=4)
                polygon([[rear,wall],[rear+ramp_run,wall],[rear,wall+ramp_rise]]);
            // 上驱动耳与斗底连为一件，外侧可检修，内壁不再露四颗螺栓头。
            translate([moving_pin_u,0,0]) rotate([180,0,0]) clevis_mount(17,12,8,14);
            for(s=[-1,1]){
                // 斗内耳厚八毫米，固定外耳与内耳之间一毫米侧隙。
                translate([0,s>0?104:-110,0]) rotate([-90,0,0]) linear_extrude(height=6,center=false) hull(){circle(d=12);translate([12,-3]) circle(d=8);}
                translate([8,s>0?98:-110,0]) cube([12,12,4]);
            }
        }
        for(s=[-1,1]) translate([0,s>0?103:-111,0]) rotate([-90,0,0]) cylinder(d=hinge_bore,h=12);
        // 后坡腔下开检修窗，开口在连续斜面下方，不贯通垃圾承托面。
        for(y=[-94,6]) translate([rear+6,y,-1]) cube([24,88,wall+2]);
        // 合入的上座原安装孔被母体填平，内表面保持连续。
    }
}
module bucket(){moving() color("#e99b40") bucket_body();}
module mount_pin(p,ear_width,length){
    // 横销按标准螺栓从一侧装入，含头、垫片、螺母与超出尾端的真实预算。
    color("#b5bbc1"){
        translate([p.x,-ear_width/2-.5,p.z]) rotate([-90,0,0]) cylinder(d=3,h=length);
        translate([p.x,-ear_width/2-3.5,p.z]) rotate([-90,0,0]) cylinder(d=6,h=3);
        translate([p.x,ear_width/2+.5,p.z]) rotate([-90,0,0]) cylinder(d=5.5/cos(30),h=2.4,$fn=6);
    }
}
module actuator(){
    // 使用分件打印驱动的真实壳、齿轮、螺杆和滑块；不再画绿色伸缩筒。
    u=(B-A)/L;
    closed=norm(world([moving_pin_u,0,moving_pin_z],0)-A);
    // 模块Z沿铰线，X沿车横向，Y为铰线法向，右手坐标保持螺纹旋向。
    multmatrix([[0,-u.z,u.x,A.x],[1,0,0,A.y],[0,u.x,u.z,A.z],[0,0,0,1]])
        drive_assembly(L-closed,false);
    mount_pin(A,21,30);
    mount_pin(B,25,35);
}
module slot(a,b,d=3.4,h=8){
    // 长槽以两个圆柱凸包形成，允许设备固定点在一定范围内移动。
    hull(){translate(a) cylinder(d=d,h=h);translate(b) cylinder(d=d,h=h);}
}
module lidar_bracket(){
    plate_z=lidar_scan_z-lidar_height/2-5;
    difference(){
        union(){
            translate([lidar_mount_x-7,-30,deck_top]) cube([14,60,4]);
            translate([lidar_mount_x,0,deck_top+3]) cylinder(d=8,h=plate_z-deck_top-3);
            bar([lidar_mount_x,0,plate_z],[lidar_center_x,0,plate_z],8);
            translate([lidar_center_x-35,-35,plate_z]) cube([70,70,5]);
        }
        for(y=[-22,22]) translate([lidar_mount_x,y,deck_top-1]) cylinder(d=3.4,h=7);
        for(y=[-22,22]) slot([lidar_center_x-23,y,plate_z-1],[lidar_center_x+23,y,plate_z-1],3.4,7);
    }
}
module camera_bracket(){
    difference(){
        union(){
            for(y=[-43,43]){
                translate([29,y,0]) cylinder(d=13,h=camera_bracket_z);
                bar([29,y,camera_bracket_z],[camera_x,y<0?-24:24,camera_bracket_z],6);
            }
            translate([camera_x-camera_depth/2,-camera_width/2,camera_z-camera_height/2-3]) cube([camera_depth,camera_width,3]);
        }
        // 开口套脚可侧向装入原柱，用绑带预紧，不靠未知六角柱外形强塞。
        for(y=[-43,43]){
            translate([29,y,-1]) cylinder(d=post_bore,h=camera_bracket_z+2);
            translate([19,y-3.7,-1]) cube([10,7.4,camera_bracket_z+2]);
            translate([29,y,5]) difference(){cylinder(d=14,h=5);cylinder(d=12.2,h=5.1);}
        }
        for(y=[-22,22]) slot([camera_x-9,y,16],[camera_x+9,y,16],3.4,8);
    }
}
module sensors(){
    plate_z=lidar_scan_z-lidar_height/2-5;
    color("#438eae"){lidar_bracket();camera_bracket();}
    color("#b7babd") for(y=[-22,22]){
        translate([lidar_mount_x,y,deck_top-12]) cylinder(d=3,h=16);
        translate([lidar_mount_x,y,deck_top+4]) cylinder(d=6,h=3);
        translate([lidar_mount_x,y,frame_bottom+.5]) cylinder(d=5.5/cos(30),h=2.4,$fn=6);
    }
    if(show_devices){
        color("#c85455") translate([lidar_center_x,0,plate_z+5]) cylinder(d=lidar_diameter,h=lidar_height);
        color("#3d4856") translate([camera_x-camera_depth/2,-camera_width/2,camera_z-camera_height/2]) cube([camera_depth,camera_width,camera_height]);
        color("#80cde3") translate([camera_x+camera_depth/2,0,camera_z]) rotate([0,90,0]) cylinder(d=18,h=4);
    }
}
module mount_coupon(){
    // 四孔样片保留正式孔距和薄台/工具窝，可先确认螺杆和套筒。
    difference(){
        union(){for(y=[-43,43]) translate([-39,y-10,0]) cube([78,20,10]);translate([-5,-43,0]) cube([10,86,10]);}
        for(x=[-29,29]) for(y=[-43,43]){
            translate([x,y,-1]) cylinder(d=2.9,h=12);
            translate([x,y,mount_floor]) cylinder(d=12,h=10);
        }
    }
}
module print_part(name){
    // 底座平底朝下；斗以前高壁贴床，避免整片底板大面积支撑。
    if(name=="base") translate([-frame_rear,frame_half_width,-frame_bottom]) base_body();
    if(name=="bucket") translate([70,bucket_width/2,front]) rotate([0,90,0]) bucket_body();
    if(name=="lidar_bracket") translate([-lidar_mount_x+7,30,-deck_top]) lidar_bracket();
    if(name=="camera_bracket") translate([-22,50,0]) camera_bracket();
    if(name=="mount_coupon") translate([39,53,0]) mount_coupon();
    if(name=="hinge_coupon") difference(){cube([18,18,6]);translate([9,9,-1]) cylinder(d=hinge_bore,h=8);}
}
module load_markers(){
    // 三点为中部浅载假设、后缘表面、后缘高半斗偏载，车CG仍未知。
    for(v=[[bucket_center_x,wall+ramp_rise/2],[xlo,wall+ramp_rise],[xlo,wall+ramp_rise+bucket_height/2]]) let(p=world([v.x-pivot_x,0,v.y],theta)){
        color(v.x==bucket_center_x?"#e7404c":(v.y==wall+ramp_rise?"#9b54b4":"#ad1858")) translate(p) sphere(d=9);
        color([.8,.1,.2,.3]) bar(p,[p.x,p.y,ground_z],1);
        // 全角轨迹为固定局部点姿态包络，真实垃圾滑动不受这条线约束。
        color([.7,.15,.3,.5]) for(a=[0:5:max_angle-5])
            bar(world([v.x-pivot_x,0,v.y],a),world([v.x-pivot_x,0,v.y],min(a+5,max_angle)),1);
    }
}
module drop_envelope(){
    // 真实出口为后斜壁上缘；仅辅助图显式显示有限宽落料通道。
    p=world([rear,0,wall+ramp_rise],max_angle);
    color([.2,.75,.6,.16]) translate([p.x-bag_width/2,p.y-bag_width/2,ground_z])
        cube([bag_width,bag_width,p.z+bag_height-ground_z]);
}
if(part=="assembly"){
if(show_chassis) chassis();
fixed_frame();bucket();actuator();sensors();
}else if(part=="parts_layout"){
    color("#438eae") print_part("base");
    color("#e99b40") translate([260,0,0]) print_part("bucket");
    color("#438eae") translate([0,280,0]) print_part("camera_bracket");
    color("#438eae") translate([240,280,0]) print_part("lidar_bracket");
}else if(part=="motion_intersection") intersection(){base_body();moving() bucket_body();}
else if(part=="rear_hardware_intersection") intersection(){rear_hardware();moving() bucket_body();}
else print_part(part);
if(show_cg) load_markers();
if(show_drop_envelope) drop_envelope();

// 安装叠层使用最大螺母/垫圈厚与一牙外露预算，短于条件即拒绝。
assert(stud_length>=mount_floor+.55+2+.45,"柱顶有效露牙不足");
assert(mount_floor>=1.5 && mount_floor<=2,"下沉台厚超出试装范围");
assert(hinge_bore>=3.3 && hinge_bore<=3.8,"后轴孔未留试配间隙");
