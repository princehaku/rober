// v7 延长底座及直立箱柱制造源；尺寸为模型设计预算，真实雷达尚未选型。
// 后轴以八角肩与可拆键合帽压紧，活动眼不进入双母预紧链。
// 三十毫米长尾位于后壁外的轴线，最短杆配双厚垫与双母仍足牙。
// PCB外侧高塔提供M3长度空间，压舌独立接触板顶。
// 承轨让相机臂和衬片底肩，所有柱孔在最终并集后重钻。
include <fasteners.scad>
use <drive_v7.scad>
use <joints.scad>
// X2D主喷嘴PETG打印试装版；机械来源见本地vendor与README。
// 底座直接替换原上层黑板，四柱顶部承托同一底面。
// 四安装窝保留1.6毫米底厚，短螺杆只穿薄台，不夹十毫米主梁。
// 一体底座与一体斗取消小打印床导致的榫卯分块。
// 上下执行器耳与母体合并，原驱动内部几何保持只读复用。
// 斗的前高壁贴床打印，避开斗底整体悬空；外耳需局部支撑。
// 固定后坡采用薄壳和筋，内部盲腔不承诺液体密封。
// 后轴左右独立M3三十毫米螺栓和打印套，打印孔只是试装轴承，不认证耐久。
// PETG实际收缩和摩擦需重新试配，不能套用历史PLA实物能力。
// 原车700克与目标垃圾500克不足以确定加装后的重心。
// 新斗、框、电机和设备质量仍须称重，未证明防翻。
// 相机和雷达外形为预算，通用槽与绑带不猜设备专用孔距。
// 新版只输出模型和切片输入，不生成控制参数或发送打印任务。
// Orange Pi来源为本地MECHANICAL_REFERENCE；PCB与插头线束独立预算。
// 所有标准件按实际长度建模，旋转接触只允许在对应孔内。
// 首次先打印孔位样片与D轴/螺纹试片，然后空载手动全程。
// 支撑剥离、孔修整和工具通道必须按真实打印件检查。
// 卸料时扫描可能被斗挡住，真实控制互锁尚未实现。
// 四壁完整显示，默认不使用剖切或透明斗壁。

// 一体框原点沿用四孔中心，便于回查DXF尺寸。
// 螺杆行程与上下销轴位置保持配套，改耳高必须一起重验。
// 雷达底脚固定在前梁，卸料时不随斗转动。
// 相机前移三毫米，避开加厚框的前下缘。
// 安装工具窝的八点六毫米是设计预算，实际套筒仍需试。
// M2.5垫片采用标准上限厚度，避免只按平均值算短牙。
// 一整牙露出预算不表示自动具备防松能力。
// 下沉薄台压缩和蠕变不能由几何断言证明。
// 前端承托在放平时承压，抬起时自然离开。
// 框内所有横梁均与侧梁交叠，避免独立悬浮筋。
// 主轴外翼与立耳合并，不再用球端杆假装销孔。
// 外耳和运动内耳间隙在横向保留，旋转不改变横向间距。
// 后轴采用双普通M3母和键合帽，锁紧隔开运动耳，禁止换高锁母。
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
// 打印件清单不含厂家车体、真实PCB和相机雷达占位。
// 通用长槽只提供调整范围，不能替代设备防脱验证。
// 相机套脚的开口允许侧向装入，仍需要绑带固定。
// 绑带槽只能约束滑移，绑带宽度及实物柱形仍需复核。
// 三维交集检查用于查穿插，不能代替荷载或碰撞动态仿真。
// 衬片端肩只作防滑定位，实际夹紧力和蠕变需要空载试夹。
// 标号四至八属于截面外包络设计范围，六角对边需区分。
// 双V接触比定径圆孔更便于未知铜柱试配，未承诺全档都能锁住。
// 下夹螺头在横筋外表面，统一钻孔避免并集把孔重新填死。
// 选定档位每夹两半，全车八片，备选档不同时叠装。
// 压片和器件共享PCB顶面基准，改板厚不会留下固定舌面穿板。
// 背面三点五毫米是待试装预算，绝不宣称厂家SD座高度。
// 后开窗贯通负X板边，抽卡路径不再被后横梁堵住。
// 两条侧梁仍连到前横梁，开后窗不会把托盘分裂为两件。
// 四支点接触预算空白边，正式装板前须检查焊脚与器件。
// 十三针侧前压片后退，避开网口预算与排针预算两端。
// M3十六毫米杆配外侧高塔与普通母，螺尖仍保持在车体上方。
// 压片螺母在板托底面外露，必须在抽出状态安装与调节。
// 横锁螺母由内侧开口装入，外侧留下连续承压面。
// 后锁舌经过导轨时有独立让位，不依靠材料弹性硬塞。
// 导轨的底桥保留实体连接，切让位不会切断锁耳根部。
// 侧向工具口避开前后铜柱，不需要穿过上层斗平台。
// 固定轨无需跟随未知PCB孔距重打，四边压片在槽内调整。
// 芯片散热片预算不代表已知风扇、胶垫或实际温升。
// 单USB口默认接相机，未来雷达的数据扩展仍待选择。
// 相邻宽HDMI转接头可能挡供电口，图中不保证同时插入。
// 线缆路径只给沿边固定位置，现有盘线长度需实物整理。
// 扎带通过打印孔再绕外缘闭环，不能仅靠线条贴到框上。
// 本版柱高保持五十毫米预算，紧凑板托与接口继续独立显示。
// 运输与卸料动作前需检查线束未进入执行器或运动斗包络。
/* [运动与展示] */
dump_angle=0; // [0:1:40]
max_angle=40;
animate=false;
cutaway=false;
show_cg=false;
show_drop_envelope=false;
show_chassis=true;

/* [斗与原四柱] */
bucket_length=160;
bucket_width=150;
bucket_height=50;
bucket_center_x=-20;
wall=3;
// 内载面与旧节点沿用三毫米基准，仅从外侧挖去非节点材料。
shell_skin=2;
// 网格节距控制无筋区跨度，不能用薄皮厚度单独宣称刚度提高。
rib_pitch=28;
rib_width=2.4;
floor_rib_drop=2;
// 仅中部横筋增加下翼，使薄皮板带的最弱截面模量有实测守护。
cross_flange_width=14;
cross_flange_height=2;
// 中横筋后移，给右壳螺柱顶面保留制造净空，节距仍二十八。
middle_cross_u=88;
// 连续顶边带补回主纵向U截面的竖向惯性矩，竖筋仍保持原外伸。
rim_out=5.4;
side_rib_out=1.2;
// 顶面和长槽保持原高度，槽条仍为五毫米承压厚度。
lidar_skin=3;
lidar_slot_band=8;
pillar_height=50; // 下段柱设计占位；不从照片读取长度，上段空长柱取消。
board_thickness=0; // 新底座替换原板，不再叠原板厚。
deck_thickness=10; // 主梁十毫米，四孔只穿下沉薄台。
frame_rear=-115;
frame_front=87;
frame_half_width=78;
frame_rail_width=16;
pivot_x=-107;
pivot_above_deck=27;
ramp_run=45;
ramp_rise=25;
axle_end_clearance=14;

// 延长轨接回旧前梁，旧前梁不移入摄像头包络。
nose_root_x=75;
nose_front=128;
nose_half_span=48;
nose_rail_width=16;
nose_tie_start=122;
nose_tie_bottom=55;
// 四螺丝在两排真实承压轨上，脚底保四毫米以沿用十六毫米杆。
lidar_foot_rear_x=96;
lidar_foot_front_x=120;
lidar_foot_half_span=48;
lidar_foot_floor=4;
// 跨相机桥抬到六十六，留下模型预算六毫米间隙。
lidar_bridge_bottom=66;
lidar_bridge_thickness=6;
lidar_post_wall=3;
lidar_post_x=26;
lidar_post_y=32;

/* [执行器设计占位] */
fixed_pin_u=57;
fixed_pin_above_deck=12;
moving_pin_u=142;
moving_pin_z=-10;
actuator_closed=85.146931829632;
actuator_stroke=29.364886617532;
// 驱动外形来自独立打印模块，原外筒长度参数已删除。

/* [固定传感器占位] */
lidar_mount_x=81;
lidar_center_x=115;
lidar_diameter=65;
lidar_height=40;
lidar_scan_z=165; // 运输无遮挡；驻车卸料时允许斗遮扫描，控制互锁尚未实现。
camera_x=103;
camera_z=40;
camera_width=64;
camera_depth=30;
camera_height=40;
camera_hfov=70; // 视锥仅为设计假设，镜头真实视场角待实测。
camera_vfov=50;
camera_bracket_z=17; // 一层支架活动臂高于厂家全包络，底脚只在安装点接触。
allowed_load_height=50; // 物品顶面不得越过斗壁；散料可填深度仍由25毫米后沿限制。

/* [电子与线束预留] */
electronics_center_x=-25;
electronics_length=50;
electronics_width=55; // 这里仅为已证PCB宽度，线束预算在独立模块显示。
electronics_bottom_z=26;
electronics_height=1.6;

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
mount_tool_d=8.6;
chute_run=20;
yz_web_thickness=4;
xz_leg_width=18;
bearing_d=8;
stud_length=5;
post_bore=8.2;
hinge_bore=8.4;
material_name="PETG";
clamp_seat_d=10;
insert_size=7;
insert_clearance=.08;
clamp_gap=.6;
brace_bottom=22;
brace_top=50;
wing_outer=94;
// 装配七毫米圆柱仅为历史显示预算，不代表实物铜柱截面。
// 衬片标号表示截面外包络，六角对边不能直接当作标号。
// 两半分型面留可收紧间隙，可换浅V衬片须试夹验证。
// 侧框不增加柱顶叠层，上端用独立M3穿主侧梁锁紧。
// 下端夹点高于相机套脚，小板托通过内夹盖承轨固定。
// M3螺母从内盖预装，螺丝头从外侧可达。
// 新雷达双侧筋分别位于横向十四毫米，避开二十二毫米脚孔。
// 收窄只减少运动斗宽和后轴悬臂，主侧梁宽保持。
// 新夹撑和筋板增加的材料体积必须与减斗收益一起记录。
// 所有刚度改善只作结构推断，尚无载荷或振动实测。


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
assert(shell_skin>=2 && shell_skin<=wall,"连续皮厚不得低于两毫米");
assert(rib_width>=2.4 && rib_pitch>=24 && rib_pitch<=30,"外筋尺度无效");
assert(floor_rib_drop>=0 && floor_rib_drop<=2 && side_rib_out<=2,"外筋越过预留界限");
assert(rim_out>=5.4 && rim_out<=8 && middle_cross_u>=84 && middle_cross_u<=88,"顶沿或横筋位置超出守护区");
assert(cross_flange_width>=14 && cross_flange_width<=16 && cross_flange_height==2,"中横筋翼缘尺度无效");
assert(lidar_skin>=3 && lidar_slot_band>=8,"雷达骨架或槽条过薄");
assert(theta>=0 && theta<=max_angle && max_angle<=45);
assert(ramp_run>wall && ramp_run<bucket_length-wall && ramp_rise>wall,"后斜壁截面无效");
assert(wall+ramp_rise<bucket_height && ramp_angle<max_angle,"卸料后斜壁必须向外下坡");
assert(lidar_scan_z>pivot_z+max(bucket_height,allowed_load_height)+5,"运输时雷达平面过低");
assert(electronics_bottom_z+electronics_height<pillar_height,"电子与线束预留撞中层板");
assert(electronics_width<2*43-7,"电子预留宽度侵入四柱");
assert(L>=actuator_closed-.00001 && L<=actuator_closed+actuator_stroke+.00001,"执行器铰距超出占位范围");
echo(angle_deg=theta,actuator_length_mm=L,outward_slope_deg=theta-ramp_angle,base_mass_kg=base_mass_kg,base_cg_known=base_cg_known);
// 整车固定镜头包括较轻的前传感器塔，重斗保持低位。
$vpt=part=="board_detail"?[-23,0,26]:(part=="board_drawer"?[-50,0,25]:[-15,0,95]);
$vpr=part=="board_detail"?[40,0,215]:[67,0,40];
$vpd=part=="board_detail"?360:(part=="board_drawer"?510:1000);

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
    color("#626467") multmatrix([[0,1,0,body_offset_x],[-1,0,0,0],[0,0,1,-vendor_top_z],[0,0,0,1]])
        import("../../../vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl");
}
module base_body_v5(){
    // 框底和四根柱顶共面，全部承力路径连成一件平底打印。
    difference(){
        union(){
            for(y=[-frame_half_width,frame_half_width-frame_rail_width])
                translate([frame_rear,y,frame_bottom]) cube([frame_front-frame_rear,frame_rail_width,deck_thickness]);
            for(x=[frame_rear,frame_front-frame_rail_width,-37,21])
                translate([x,-frame_half_width,frame_bottom]) cube([16,2*frame_half_width,deck_thickness]);
            translate([A.x-22,-frame_half_width,frame_bottom]) cube([44,2*frame_half_width,deck_thickness]);
            for(x=[-29,29]) for(y=[-43,43]) translate([x,y,frame_bottom]) cylinder(d=26,h=deck_thickness);
            // 合入下驱动耳，取消四颗下座安装螺丝，保留原M3横销槽。
            translate([A.x,0,deck_top]) clevis_mount(13,12);
            for(y=[-65,65]) translate([30,y-6,deck_top]) cube([12,12,pivot_z-deck_top]);
            // 后叉根以宽斜肋连回两侧主梁，固定肩座与运动眼分层。
            for(side=[-1,1]) mirror([0,side<0?1:0,0]){
                translate([-115,62,frame_bottom]) cube([38,32,deck_thickness]);
                hull(){translate([pivot_x,88,pivot_z]) rotate([-90,0,0]) cylinder(d=18,h=6);translate([pivot_x+8,88,deck_top-1]) cube([22,6,2]);}
                // 开顶八角键座允许整个斗从上放入，闭合外耳仍由螺栓保持。
                translate([pivot_x,0,pivot_z]) difference(){
                    yc(85.25,2.75,18);yc(85.15,2.95,12.5,8);
                    translate([-6.25,85,0]) cube([12.5,4,15]);
                }
                // 最大角下方实体止挡，前缘载荷回落时不能依靠它保持。
                stop_x=pivot_x-14*cos(max_angle)+10*sin(max_angle);
                stop_z=pivot_z-14*sin(max_angle)-10*cos(max_angle);
                translate([stop_x-3.5,79,deck_top]) cube([7,15,stop_z-deck_top]);
            }
        }
        // 下夹轴转子低于旧齿轮平面，仅让前侧底脚角，耳根与主梁保留。
        translate([A.x+5,7.5,deck_top]) cube([16,30,3.1]);
        for(x=[-29,29]) for(y=[-43,43]){
            // 八点六毫米底井让套筒接近薄台；螺母和垫片不埋在梁内。
            translate([x,y,frame_bottom-1]) cylinder(d=2.9,h=deck_thickness+2);
            translate([x,y,frame_bottom+mount_floor]) cylinder(d=mount_tool_d,h=deck_thickness+1);
            translate([x,y,frame_bottom+4]) cylinder(d1=mount_tool_d,d2=10.6,h=deck_thickness-4+.1);
        }
        for(side=[-1,1]) translate([pivot_x,0,pivot_z]) mirror([0,side<0?1:0,0]){
            yc(84,12,3.4);
        }
        // 四个侧框上连接孔离开柱顶下沉窝，使用独立M3夹紧。
        for(x=[-29,29]) for(y=[-69,69]){
            translate([x,y,frame_bottom-1]) cylinder(d=3.4,h=12);
            translate([x,y,frame_bottom+6.6]) cylinder(d=5.8/cos(30),h=4,$fn=6);
        }
        // 雷达立座的前后两孔落在前端梁上，螺母从框底预装。
        for(y=[-22,22]){
            translate([lidar_mount_x,y,frame_bottom-1]) cylinder(d=3.4,h=deck_thickness+2);
            translate([lidar_mount_x,y,frame_bottom-.1]) cylinder(d=5.8/cos(30),h=3,$fn=6);
        }
    }
}

// 圆角窗口避免直接留下尖锐内角；半径仍属于打印设计值。
module rounded_xy(p,sz,r=2){
    translate(p) linear_extrude(height=sz.z) hull()
        for(x=[r,sz.x-r]) for(y=[r,sz.y-r]) translate([x,y]) circle(r=r);
}

// 新轨与旧前梁交叠十二毫米，不将主前梁整体前移。
module nose_rails(){
    for(s=[-1,1]) translate([nose_root_x,s>0?nose_half_span-nose_rail_width/2:-nose_half_span-nose_rail_width/2,frame_bottom])
        cube([nose_front-nose_root_x,nose_rail_width,deck_thickness]);
    // 横连抬高至五十五，避开包含镜头口径的保守近场上缘。
    translate([nose_tie_start,-nose_half_span-nose_rail_width/2,nose_tie_bottom])
        cube([nose_front-nose_tie_start,2*nose_half_span+nose_rail_width,deck_top-nose_tie_bottom]);
}
module base_body(){
    difference(){
        union(){
            base_body_v5();nose_rails();
            // 旧两脚孔封实，新孔在最终并集后钻，不能落在空区。
            for(y=[-22,22]) translate([lidar_mount_x,y,frame_bottom]) cylinder(d=7.2,h=deck_thickness);
        }
        for(x=[lidar_foot_rear_x,lidar_foot_front_x]) for(y=[-lidar_foot_half_span,lidar_foot_half_span]){
            translate([x,y,frame_bottom-1]) cylinder(d=3.4,h=deck_thickness+2);
            translate([x,y,frame_bottom-.1]) cylinder(d=5.8/cos(30),h=3,$fn=6);
        }
    }
}
module floor_protected(){
    // 上铰脚和两前托保持原底面，底肋不能把放平斗顶离托面。
    translate([moving_pin_u-30,-26,-5]) cube([front-moving_pin_u+32,52,12]);
    for(y=[-65,65]) translate([137,y-8,-5]) cube([15,16,12]);

}
// 外口袋只从非装载面减料，原内底Z三和侧内面保持连续。
// 顶沿加料只在原外侧，不占用袋子或散料的可用空间。
// 帽型梁的腹与底翼在原皮上形成正搭接，不能仅依赖投影相交。
// 保护岛覆盖驱动扫掠，筋条端部另伸入原厚边带传递剪力。
// 横向完整U截面的退化须在报告单列，局部竖向改善不能替代它。
module bucket_skin_cuts(){
    // 底部只挖到Z一，内表面仍为原Z三；坡下检修口原样保留。
    difference(){
        rounded_xy([rear+4,-70,-.1],[front-rear-10,140,wall-shell_skin+.1]);
        floor_protected();
    }
    // 两侧从外向内形成浅口袋，孔底止于两毫米连续皮层。
    for(side=[-1,1]) mirror([0,side<0?1:0,0])
        for(i=[0:4]) let(u=27+i*rib_pitch)
            translate([0,bucket_width/2+.1,0]) rotate([90,0,0])
                rounded_xy([u,6,0],[25.6,41,wall-shell_skin+.1]);
    // 后坡只减背面的零点六毫米，中央与边缘三条旧承托筋不切。
    for(y=[-69,5]) translate([0,y+64,0]) rotate([90,0,0]) linear_extrude(height=64)
        polygon([[rear+4,wall+ramp_rise-3-4*ramp_rise/ramp_run],
                 [ramp_start-6,wall+6*ramp_rise/ramp_run-3],
                 [ramp_start-6,wall+6*ramp_rise/ramp_run-2.4],
                 [rear+4,wall+ramp_rise-2.4-4*ramp_rise/ramp_run]]);
    // 导流端及与主后坡连接处各留四毫米旧厚度，不把出口削成薄刃。
    lip_z=wall+ramp_rise+chute_run*ramp_rise/ramp_run;
    translate([0,69,0]) rotate([90,0,0]) linear_extrude(height=138)
        polygon([[rear-chute_run+4,lip_z-4*ramp_rise/ramp_run-3],
                 [rear-4,wall+ramp_rise+4*ramp_rise/ramp_run-3],
                 [rear-4,wall+ramp_rise+4*ramp_rise/ramp_run-2.4],
                 [rear-chute_run+4,lip_z-4*ramp_rise/ramp_run-2.4]]);
}
module bucket_outer_ribs(){
    // 底筋只在旧后坡之前布格，坡下已有三条承托，避免重复堆料。
    difference(){
        union(){
            for(y=[-48,-24,0,24,48])
                translate([ramp_start-2,y-rib_width/2,-floor_rib_drop])
                    cube([front-ramp_start-1,rib_width,floor_rib_drop+wall-shell_skin+.3]);
            // 中横筋整条抬一毫米让过驱动限位块，不能只削断中央帽翼。
            for(u=[middle_cross_u-rib_pitch,middle_cross_u,middle_cross_u+rib_pitch]) let(d=u==middle_cross_u?1:floor_rib_drop)
                translate([u-rib_width/2,-72,-d]) cube([rib_width,144,d+wall-shell_skin+.3]);
            // 中横筋底翼与腹有正体积并集，两端随腹接入旧完整边带。
            translate([middle_cross_u-cross_flange_width/2,-72,-1]) cube([cross_flange_width,144,cross_flange_height]);
        }
        // 镂空区和保护台不能混为一体接触豁免，运动时仍查真实实体。
        floor_protected();
    }
    // 侧筋位于容器外，内部仍平滑；前高壁保留原平床面不长突出筋。
    for(side=[-1,1]) mirror([0,side<0?1:0,0]){
        for(u=[25.8,25.8+rib_pitch,25.8+2*rib_pitch,25.8+3*rib_pitch,25.8+4*rib_pitch,front-3.2])
            translate([u-rib_width/2,bucket_width/2-.3,4]) cube([rib_width,side_rib_out+.3,45]);
        // 外翻边不高于原五十毫米口沿，也不进入装载净空。
        translate([27,bucket_width/2-.3,47]) cube([front-29,rim_out+.3,3]);
    }
}
module bucket_body(){
    // 外皮减料与外筋分别布尔，旧耳、套孔、止挡和内部承托面保持。
    union(){difference(){bucket_body_v5();bucket_skin_cuts();}bucket_outer_ribs();}
}
module lidar_platform(){
    plate_z=lidar_scan_z-lidar_height/2-5;
    difference(){
        union(){
            translate([lidar_center_x-35,-35,plate_z+5-lidar_skin]) difference(){
                cube([70,70,lidar_skin]);translate([6,6,-.1]) cube([58,58,lidar_skin+.2]);
            }
            for(y=[-22,22]) translate([lidar_center_x-35,y-lidar_slot_band/2,plate_z]) cube([70,lidar_slot_band,5]);
            translate([lidar_center_x-5,-35,plate_z+5-lidar_skin]) cube([10,70,lidar_skin]);
            translate([lidar_center_x-35,-3,plate_z+5-lidar_skin]) cube([70,6,lidar_skin]);
        }
        for(y=[-22,22]) slot([lidar_center_x-23,y,plate_z-1],[lidar_center_x+23,y,plate_z-1],3.4,7);
    }
}
// 空心矩形柱传到跨桥，柱腔与桥下通口相通，不保留旧大三角板。
module lidar_bracket(){
    bridge_top=lidar_bridge_bottom+lidar_bridge_thickness;
    plate_under=lidar_scan_z-lidar_height/2-lidar_skin;
    difference(){
        union(){
            for(s=[-1,1]){
                translate([lidar_foot_rear_x-6,s>0?40:-56,deck_top]) cube([nose_front-(lidar_foot_rear_x-6),16,lidar_foot_floor]);
                // 矩形立边与足垫交叠零点二，桥有完整三毫米侧接面。
                translate([lidar_center_x-lidar_post_x/2,s>0?40:-43,deck_top+lidar_foot_floor-.2])
                    cube([lidar_post_x,3,bridge_top-(deck_top+lidar_foot_floor)+.4]);
            }
            difference(){
                translate([lidar_center_x-lidar_post_x/2,-43,lidar_bridge_bottom]) cube([lidar_post_x,86,lidar_bridge_thickness]);
                translate([lidar_center_x-lidar_post_x/2+lidar_post_wall,-lidar_post_y/2+lidar_post_wall,lidar_bridge_bottom-.1])
                    cube([lidar_post_x-2*lidar_post_wall,lidar_post_y-2*lidar_post_wall,lidar_bridge_thickness+.2]);
            }
            // 柱壁贯通桥口，顶端只与原平台十字脊实接，不覆盖雷达槽下母窝。
            difference(){
                translate([lidar_center_x-lidar_post_x/2,-lidar_post_y/2,bridge_top-.2]) cube([lidar_post_x,lidar_post_y,plate_under-bridge_top+.4]);
                translate([lidar_center_x-lidar_post_x/2+lidar_post_wall,-lidar_post_y/2+lidar_post_wall,bridge_top-.3])
                    cube([lidar_post_x-2*lidar_post_wall,lidar_post_y-2*lidar_post_wall,plate_under-bridge_top+.6]);
            }
            // 矩形环领加宽前后接板范围，横向保持不越十六毫米。
            difference(){
                translate([lidar_center_x-18,-16,plate_under-4]) cube([36,32,4.2]);
                translate([lidar_center_x-lidar_post_x/2+lidar_post_wall,-lidar_post_y/2+lidar_post_wall,plate_under-4.1])
                    cube([lidar_post_x-2*lidar_post_wall,lidar_post_y-2*lidar_post_wall,4.4]);
            }
            lidar_platform();
        }
        for(x=[lidar_foot_rear_x,lidar_foot_front_x]) for(y=[-lidar_foot_half_span,lidar_foot_half_span])
            translate([x,y,deck_top-1]) cylinder(d=3.4,h=lidar_foot_floor+2);
    }
}

module fixed_frame(){
    color("#929498") base_body();
    // 四柱尺寸来自旧可调占位，不据照片猜六角对边。
    for(x=[-29,29]) for(y=[-43,43]){
        color("#c5a042") translate([x,y,0]) cylinder(d=7,h=pillar_height);
        color("#b3b6ba"){
            translate([x,y,pillar_height]) cylinder(d=2.5,h=stud_length);
            translate([x,y,pillar_height+mount_floor]) difference(){cylinder(d=6,h=.55);cylinder(d=2.84,h=.6);}
            translate([x,y,pillar_height+mount_floor+.55]) difference(){cylinder(d=5/cos(30),h=2,$fn=6);cylinder(d=2.5,h=2.1);}
        }
    }
    rear_hardware();
}
// 后帽与筒先分装，双母不进入运动眼的夹紧链。
module rear_hardware(){for(side=[-1,1]){
    translate([pivot_x,0,pivot_z]) if(side>0){color("#929498") rear_barrel();color("#929498") rear_nut_cap();}else mirror([0,1,0]){color("#929498") rear_barrel();color("#929498") rear_nut_cap();}
    color("#b9bec4"){
        translate([pivot_x,side*(wing_outer+washer_h),pivot_z]) rotate([side>0?90:-90,0,0]) m3_shaft("rear_axles");
        translate([pivot_x,side*(wing_outer+washer_h),pivot_z]) rotate([side>0?-90:90,0,0]) m3_head();
        translate([pivot_x,side*wing_outer,pivot_z]) rotate([side>0?-90:90,0,0]) m3_washer("rear_axles");
        translate([pivot_x,side*(74.45-washer_h),pivot_z]) rotate([side>0?-90:90,0,0]) m3_washer("rear_axles");
        for(i=[1,2]) translate([pivot_x,side*(74.45-washer_h-i*nut_h),pivot_z]) rotate([side>0?-90:90,0,0]) m3_nut("rear_axles");
    }
}}

module bucket_body_v5(){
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
            translate([moving_pin_u,0,0]) mirror([0,0,1]) clevis_mount(15,10,8,9);
            for(side=[-1,1]) mirror([0,side<0?1:0,0]){
                hull(){yc(79,6,18);translate([rear+7,79,0]) cube([14,6,4]);}
                translate([rear+7,73,0]) cube([14,12,4]);
                // 旋转止挡底面在最大角水平，接触面积六乘六。
                q=[-14,-10];q0=r2(q,max_angle);
                stop_poly=[for(v=[[-3,0],[3,0],[3,4],[-3,4]]) r2([q0.x+v.x,q0.y+v.y],-max_angle)];
                translate([0,79,0]) rotate([-90,0,0]) linear_extrude(height=6)
                    polygon([for(v=stop_poly) [v.x,-v.y]]);
                hull(){yc(79,6,18);translate([0,79,0]) rotate([-90,0,0]) linear_extrude(height=6) polygon([for(v=stop_poly) [v.x,-v.y]]);}
            }
            // 继续同一后坡，完整托面向后延二十毫米，不把开放口当活动门。
            lip_z=wall+ramp_rise+chute_run*ramp_rise/ramp_run;
            translate([0,bucket_width/2,0]) rotate([90,0,0]) linear_extrude(height=bucket_width)
                polygon([[rear-chute_run,lip_z-3],[rear,wall+ramp_rise-3],[rear,wall+ramp_rise],[rear-chute_run,lip_z]]);
            for(y=[-bucket_width/2,bucket_width/2-wall]) translate([0,y,0]) rotate([-90,0,0]) linear_extrude(height=wall)
                polygon([[rear,-wall-ramp_rise],[rear-chute_run,-lip_z],[rear-chute_run,-lip_z-10],[rear,-bucket_height]]);
        }
        for(side=[-1,1]) mirror([0,side<0?1:0,0]) yc(78,8,hinge_bore);
        // 后坡腔下开检修窗，开口在连续斜面下方，不贯通垃圾承托面。
        for(y=[-bucket_width/2+6,6]) translate([rear+6,y,-1]) cube([24,bucket_width/2-12,wall+2]);
        // 合入的上座原安装孔被母体填平，内表面保持连续。
    }
}
module bucket(){moving() color("#f28c28") bucket_body();}
// 叉的总宽已包含套肩，拧紧时只压固定叉和套两端。
module mount_pin(p,ear_width,group){
    // 上铰螺栓与双母随固定叉同转，六角时钟角不能留在世界零角。
    translate(p) rotate([0,group=="upper_hinge"?-theta:0,0]) translate(-p) union(){
    color("#929498") translate(p) hinge_sleeve(ear_width-8);
    color("#b5bbc1"){
        start=-ear_width/2-washer_h;
        translate([p.x,start,p.z]) rotate([-90,0,0]) m3_shaft(group);
        translate([p.x,start-head_h,p.z]) rotate([-90,0,0]) m3_head();
        for(y=[-ear_width/2-washer_h,ear_width/2]) translate([p.x,y,p.z]) rotate([-90,0,0]) m3_washer(group);
        for(i=[0,1]) translate([p.x,ear_width/2+washer_h+i*nut_h,p.z]) rotate([-90,0,0]) m3_nut(group);
    }

    }
}

module actuator(){
    // 使用分件打印驱动的真实壳、齿轮、螺杆和滑块；不再画绿色伸缩筒。
    u=(B-A)/L;
    closed=norm(world([moving_pin_u,0,moving_pin_z],0)-A);
    // 模块Z沿铰线，X沿车横向，Y为铰线法向，右手坐标保持螺纹旋向。
    multmatrix([[0,-u.z,u.x,A.x],[1,0,0,A.y],[0,u.x,u.z,A.z],[0,0,0,1]])
        drive_assembly(L-closed,false);
    mount_pin(A,21,"lower_hinge");
    mount_pin(B,23,"upper_hinge");
}
module slot(a,b,d=3.4,h=8){
    // 长槽以两个圆柱凸包形成，允许设备固定点在一定范围内移动。
    hull(){translate(a) cylinder(d=d,h=h);translate(b) cylinder(d=d,h=h);}
}
module lidar_bracket_v5(){
    plate_z=lidar_scan_z-lidar_height/2-5;
    difference(){
        union(){
            translate([lidar_mount_x-7,-30,deck_top]) cube([14,60,4]);
            // 两块三角筋包围电子预算之外的前部空间，横向形成小箱架。
            for(y=[-16,12]) translate([0,y,0]) rotate([-90,0,0]) linear_extrude(height=4)
                polygon([[79,-deck_top-3],[86,-deck_top-3],[123,-plate_z],[79,-plate_z]]);
            translate([lidar_mount_x-2,-16,plate_z-8]) cube([8,32,8]);
            translate([lidar_center_x-35,-35,plate_z]) cube([70,70,5]);
        }
        for(y=[-22,22]) translate([lidar_mount_x,y,deck_top-1]) cylinder(d=3.4,h=7);
        for(y=[-22,22]) slot([lidar_center_x-23,y,plate_z-1],[lidar_center_x+23,y,plate_z-1],3.4,7);
    }
}
// 固定大圆座容纳可更换V衬片，不依赖用户先量出唯一柱径。
module clamp_hole(h){
    union(){
        cylinder(d=clamp_seat_d,h=h,$fn=48);
        // 两侧定位键只在对应半壳起作用，阻止衬片在圆座内转向。
        for(y=[4.6,-5.6]) translate([-1,y,0]) cube([2,1,h]);
    }
}
module v_liner(size=insert_size){
    depth=size/(2*sin(75))+insert_clearance;
    difference(){
        union(){
            // 外圆与两端薄肩分别承担径向定位和轴向防滑。
            intersection(){
                translate([0,43,brace_bottom]) cylinder(d=9.8,h=10,$fn=48);
                translate([-6,43+clamp_gap/2,brace_bottom]) cube([12,6,10]);
            }
            for(z=[brace_bottom-.5,brace_bottom+10]) intersection(){
                translate([0,43,z]) cylinder(d=10.6,h=.5,$fn=48);
                translate([-6,43+clamp_gap/2,z]) cube([12,6,.5]);
            }
            translate([-.7,47.8,brace_bottom+2]) cube([1.4,.6,6]);
        }
        // 一百五十度浅V接触允许圆柱和六角柱，标号表示外包络直径目标。
        translate([0,43,brace_bottom-1]) linear_extrude(height=12)
            polygon([[-16,-12],[16,-12],[16,depth-16/tan(75)],[0,depth],[-16,depth-16/tan(75)]]);
    }
}
module clamp_outer(x){
    difference(){
        union(){
            // 外半环通过两侧螺柱与三角框相连，不是搭在柱上的斜杆。
            intersection(){translate([x,43,brace_bottom]) cylinder(d=13,h=10);translate([x-15,43+clamp_gap/2,brace_bottom]) cube([30,15,10]);}
            for(dx=[-9,9]) translate([x+dx,43+clamp_gap/2,brace_bottom+5]) rotate([-90,0,0]) cylinder(r=4.2,h=10-clamp_gap/2);
        }
        translate([x,43,brace_bottom-1]) clamp_hole(12);
        for(dx=[-9,9]) translate([x+dx,36,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=3.4,h=22);
    }
}
// 前后方向保留XZ三角，横向由真实YZ三角面连续接到上框。
module side_frame(){difference(){union(){
    for(x=[-29,29]) clamp_outer(x);
    translate([0,49,0]) rotate([-90,0,0]) linear_extrude(height=4) union(){
        for(x=[-29-xz_leg_width/2,29-xz_leg_width/2]) translate([x,-brace_top+3]) square([xz_leg_width,brace_top-brace_bottom-8]);
        for(z=[brace_bottom+5,brace_top-3]) translate([-35,-z-2.5]) square([70,5]);
        hull(){translate([-29,-brace_bottom-5]) circle(d=6);translate([29,-brace_top+3]) circle(d=6);}
    }
    for(x=[-29,29]){
        difference(){translate([x-10,49,brace_top-4]) cube([20,27,4]);translate([x,69,brace_top-5]) cylinder(d=3.4,h=6);}
        // 双肋绕开螺头和直线工具口，不能在并集后把孔填回。
        for(dx=[-5-yz_web_thickness,5]) multmatrix([[0,0,1,x+dx],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) linear_extrude(height=yz_web_thickness)
            polygon([[49,brace_bottom+9],[49,brace_top],[73,brace_top]]);
    }
    // 线束移至Y81，给实心YZ斜面和现有插头分别保留空间。
    difference(){translate([-6,51,26]) cube([12,33,4]);translate([-2,77,25]) cube([4,5,6]);}
}
    for(x=[-29,29]) for(dx=[-9,9]) translate([x+dx,36,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=3.4,h=22);
}}

module clamp_cap(){
    difference(){
        union(){
            intersection(){translate([0,43,brace_bottom]) cylinder(d=13,h=10);translate([-15,28,brace_bottom]) cube([30,15-clamp_gap/2,10]);}
            for(x=[-9,9]) translate([x,36.5,brace_bottom+5]) rotate([-90,0,0]) cylinder(r=4.2,h=6.5-clamp_gap/2);
        }
        translate([0,43,brace_bottom-1]) clamp_hole(12);
        for(x=[-9,9]){
            translate([x,35,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=3.4,h=10);
            // 对边五点八的M3窝从内侧预装，螺母不需在电子旁用扳手夹住。
            translate([x,36.4,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=5.8/cos(30),h=4.5,$fn=6);
        }
    }
}
module brace_hardware(){
    color("#aeb7bd") for(s=[-1,1]){
        // 下夹螺丝向内，尖端Y37，留在电子盒外缘Y36之外。
        for(x=[-29,29]) for(dx=[-9,9]){
            translate([x+dx,s*(53+washer_h),brace_bottom+5]) rotate([s>0?90:-90,0,0]) m3_shaft("post_clamps");
            translate([x+dx,s*(53+washer_h),brace_bottom+5]) rotate([s>0?-90:90,0,0]) m3_head();
            translate([x+dx,s*53,brace_bottom+5]) rotate([s>0?-90:90,0,0]) m3_washer("post_clamps");
            translate([x+dx,s*38.5,brace_bottom+5]) rotate([s>0?-90:90,0,0]) m3_nut("post_clamps");
        }
        // 上端螺栓从下方装入，框顶螺母座止推，螺尖不碰斗底。
        for(x=[-29,29]){
            translate([x,s*69,brace_top-4-washer_h]) m3_shaft("brace_top");
            translate([x,s*69,brace_top-7-washer_h]) m3_head();
            translate([x,s*69,brace_top-4-washer_h]) m3_washer("brace_top");
            translate([x,s*69,frame_bottom+6.6]) m3_nut("brace_top");
        }
    }
}
module braces(){
    color("#929498"){
        side_frame();mirror([0,1,0]) side_frame();
        carrier_side(); mirror([0,1,0]) carrier_side();
    }
    // 装配默认七毫米只是显示预算，打印时通过试夹选择四至八档。
    color("#929498") for(s=[-1,1]) for(x=[-29,29]){
        if(s>0){translate([x,0,0]) v_liner();translate([x,86,0]) mirror([0,1,0]) v_liner();}
        else {translate([x,0,0]) mirror([0,1,0]) v_liner();translate([x,-86,0]) v_liner();}
    }
    brace_hardware();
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
    color("#929498"){lidar_bracket();camera_bracket();}
    color("#b7babd") for(x=[lidar_foot_rear_x,lidar_foot_front_x]) for(y=[-lidar_foot_half_span,lidar_foot_half_span]){
        if(hardware_emit) echo(str("LIDAR_POS|",x,"|",y,"|",deck_top+4));
        translate([x,y,deck_top+4+washer_h-bolt_length("lidar_feet")]) m3_shaft("lidar_feet");
        translate([x,y,deck_top+4+washer_h]) m3_head();
        translate([x,y,deck_top+4]) m3_washer("lidar_feet");
        translate([x,y,frame_bottom+2.9-nut_h]) m3_nut("lidar_feet");
    }
    if(show_devices){
        color("#414144") translate([lidar_center_x,0,plate_z+5]) cylinder(d=lidar_diameter,h=lidar_height);
        color("#3d4856") translate([camera_x-camera_depth/2,-camera_width/2,camera_z-camera_height/2]) cube([camera_depth,camera_width,camera_height]);
        color("#58595b") translate([camera_x+camera_depth/2,0,camera_z]) rotate([0,90,0]) cylinder(d=18,h=4);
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

// 板卡安装不依赖未证孔距；实际安全边由四个可移动压片试配。
// 下列板厚、插头、热沉和元件位置均是可调预算，不冒充厂家机械图。
pcb_thickness=1.6;
pcb_bottom=26;
pcb_top=pcb_bottom+pcb_thickness;
clip_top=33;
bottom_service=3.5;
thermal_top=44;
plug_front=35;
tray_clearance=.3;
tray_locked=true;
tray_supported=true;
show_services=false;
show_wires=true;
tray_slide=0;

module carrier_side_raw(){
    // 两个原内盖连成一根承轨，承力由独立夹螺丝进入四根柱。
    difference(){
        union(){
            for(x=[-29,29]) translate([x,-3.5,-4]) clamp_cap();
            translate([-56,31.5,14]) cube([91,4,2]);
            translate([-56,32.8,14]) cube([91,2.7,6.6]);
            for(r=[[-56,12],[-6,41]]) translate([r.x,31.5,18.6]) cube([r.y,4,2]);
            // 前挡块与滑入托盘留零点三间隙，固定后不靠线缆拉住。
            translate([5.3,31.5,16]) cube([2,4,4.6]);
            for(x=[-29,29]) translate([x-2,35,19.5]) cube([4,2.4,7]);
            // 后锁耳用底桥连接，避免固定耳和活动托盘相互穿透。
            translate([-59,31.5,14]) cube([8,9.5,2]);
            translate([-59,34.3,14]) cube([8,6.7,10]);
        }
        // 后锁舌经过后段唇口，局部让位保持零点三间隙而不削底轨。
        translate([-59.3,25.7,16]) cube([8.6,8.6,7.6]);
        translate([-55,25,20]) rotate([-90,0,0]) cylinder(d=3.4,h=18);
        // 外侧预留六毫米头面，不在封闭平台下寻找竖向工具路径。
    }
}
// 负Y前压片退到RJ45与十三针排针预算之间，避免压住网口。
function clip_x(x,s)=(s<0 && x==-3)?-19:x;
module board_tray_raw(){
    difference(){
        union(){
            translate([-55,-36,16.3]) cube([60,72,2]);
            for(x=[-47,-3]) for(y=[-25.5,25.5])
                translate([clip_x(x,y)-2,y-2,18.3]) cube([4,4,pcb_bottom-22.3]);
            for(s=[-1,1]) translate([-59,s>0?28:-37.5,16.3]) cube([8,9.5,7]);
            for(y=[-30,30]) for(x=[-47,-3]) translate([clip_x(x,y),y,14.3]) cylinder(d=9,h=2);
        }
        // 背面大窗与敞开板边用于检查底面元件；SD需要时拔线抽出。
        translate([-56,-23.5,15]) cube([52,47,6]);
        for(y=[-30,30]) for(x=[-47,-3]){slot([clip_x(x,y)-4,y,13],[clip_x(x,y)+5,y,13],3.4,8);translate([clip_x(x,y),y,14.2]) cylinder(d=5.8/cos(30),h=2.9,$fn=6);}
        for(s=[-1,1]){
            translate([-55,s>0?25:-42,20]) rotate([-90,0,0]) cylinder(d=3.4,h=18);
            // 螺母窝朝板托内侧敞开，先在车外放母，外端保留承压面。
            translate([-55,s>0?27.9:-33.9,20]) rotate([-90,0,0]) cylinder(d=5.8/cos(30),h=6,$fn=6);
        }
    }
}
module carrier_side(){difference(){translate([0,3.5,4]) carrier_side_raw();translate([8.5,34,17]) cube([30,7,4]);for(x=[-29,29]){translate([x,43,brace_bottom-1]) clamp_hole(12);translate([x,43,brace_bottom-.6]) cylinder(d=10.8,h=.6);}for(x=[-29,29]) for(dx=[-9,9]){translate([x+dx,35,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=3.4,h=23);translate([x+dx,36.4,brace_bottom+5]) rotate([-90,0,0]) cylinder(d=5.8/cos(30),h=4.5,$fn=6);}}}
module board_tray(){translate([0,0,4]) board_tray_raw();}
module board_clip(){
    // 外侧脚立在托边，短舌只压已检查的空白边，不能压元件或排针。
    difference(){
        union(){translate([-4,27.9,22.3]) cube([8,6.1,clip_top-22.3]);translate([-3,25.5,pcb_top]) cube([6,8.5,1.5]);}
        translate([0,30,21]) cylinder(d=3.4,h=14);
    }
}
module board_fasteners(){
    color("#b7bec4") for(x=[-47,-3]) for(side=[-1,1]){
        translate([clip_x(x,side),side*30,clip_top+washer_h-bolt_length("board_clips")]) m3_shaft("board_clips");
        translate([clip_x(x,side),side*30,clip_top+washer_h]) m3_head();
        translate([clip_x(x,side),side*30,clip_top]) m3_washer("board_clips");
        translate([clip_x(x,side),side*30,18.7]) m3_nut("board_clips");
    }
}
module tray_locks(){
    // 横锁采用同款十六毫米，较长尾端仍在PCB后方、TF通道之外。
    color("#b7bec4") for(side=[-1,1]){
        translate([-55,side*(44.5+washer_h),24]) rotate([side>0?90:-90,0,0]) m3_shaft("tray_locks");
        translate([-55,side*(44.5+washer_h),24]) rotate([side>0?-90:90,0,0]) m3_head();
        translate([-55,side*44.5,24]) rotate([side>0?-90:90,0,0]) m3_washer("tray_locks");
        translate([-55,side>0?31.5:-33.9,24]) rotate([-90,0,0]) m3_nut("tray_locks");
    }
}
module pcb_and_components(){
    color("#31834b") translate([-50,-27.5,pcb_bottom]) cube([50,55,pcb_thickness]);
    // 一条边上的四接口顺序来自手册，外形中心和高度只作预算。
    color("#b5bbc1"){
        translate([-14,-27,pcb_top]) cube([15,16,15]);
        translate([-13,-9,pcb_top]) cube([15,14,8]);
        translate([-8,8,pcb_top]) cube([9,8,4]);
        translate([-7,19,pcb_top]) cube([8,6,3.5]);
    }
    color("#242c32"){
        translate([-43,22,pcb_top]) cube([30,4,8]);
        translate([-43,-26,pcb_top]) cube([18,4,8]);
        translate([-33,-7,pcb_top]) cube([14,14,2]);
    }
    color("#81909a") for(y=[-9:3:9]) translate([-36,y,pcb_top+2]) cube([20,1.5,12]);
}
module bottom_budgets(){
    // 三个底面元件区与后向TF路径分别核验，精确卡座位置仍待实配。
    translate([-44,-21,pcb_bottom-bottom_service]) cube([32,42,bottom_service]);
    translate([-43,22,pcb_bottom-bottom_service]) cube([30,4,bottom_service]);
    translate([-43,-26,pcb_bottom-bottom_service]) cube([18,4,bottom_service]);
    translate([-65,-23.5,pcb_bottom-bottom_service]) cube([19,47,bottom_service]);
}
module wirebox(a,size){
    // 独立服务区只画边线，使绿PCB和压片不被预算实体遮挡。
    for(x=[0,size.x]) for(y=[0,size.y]) bar(a+[x,y,0],a+[x,y,size.z],.5);
    for(z=[0,size.z]) for(x=[0,size.x]) bar(a+[x,0,z],a+[x,size.y,z],.5);
    for(z=[0,size.z]) for(y=[0,size.y]) bar(a+[0,y,z],a+[size.x,y,z],.5);
}
module connector_budgets(){
    // 默认两根现有直插线，HDMI与RJ45只留独立可开关服务区。
    color("#353c45"){
        translate([2,-9,pcb_top+.4]) cube([29,14,8]);
        translate([1,8,pcb_top+.4]) cube([22,8,7]);
    }
    if(show_services){
        // 底部元件和排针焊脚单列预算，后窗贯通板边供TF退出。
        color("#a979ce") wirebox([-44,-21,pcb_bottom-bottom_service],[32,42,bottom_service]);
        color("#a979ce") wirebox([-43,22,pcb_bottom-bottom_service],[30,4,bottom_service]);
        color("#a979ce") wirebox([-43,-26,pcb_bottom-bottom_service],[18,4,bottom_service]);
        color("#a979ce") wirebox([-65,-23.5,pcb_bottom-bottom_service],[19,47,bottom_service]);
        color("#e39d49") wirebox([1,-27,pcb_top],[plug_front-1,16,16]);
        color("#d1769c") wirebox([1,19,pcb_top],[plug_front-1,6,10]);
        color("#a58ecb") wirebox([-43,-30,pcb_top+8],[30,60,thermal_top-(pcb_top+8)]);
    }
    if(show_wires) color("#d99c44") for(s=[-1,1]){
        // 扎带穿四乘五毫米孔并绕外边返回，线中心比夹头外移且抬高。
        bar([0,s*58.5,25.5],[0,s*64.8,25.5],.8);
        bar([0,s*64.8,25.5],[0,s*64.8,35.2],.8);
        bar([0,s*64.8,35.2],[0,s*58.5,35.2],.8);
        bar([0,s*58.5,35.2],[0,s*58.5,25.5],.8);
    }
    if(show_wires) color("#3e444b"){
        bar([31,-2,28],[53,-2,30],3.6);bar([53,-2,30],[60,-81,33],3.6);
        bar([23,12,28],[48,12,30],3.6);bar([48,12,30],[60,81,33],3.6);
        // 环路线仅显示绑带走向；实际线长、弯曲半径和余线圈待实配。
        bar([60,-81,33],[-65,-81,33],3.6);bar([-65,-81,33],[-65,81,33],3.6);
        bar([-65,81,33],[60,81,33],3.6);
    }
}
module board_assembly(){
    translate([tray_slide,0,0]){
        color("#929498") board_tray();
        color("#929498") for(x=[-47,-3]) for(s=[-1,1])
            if(s>0) translate([clip_x(x,s),0,0]) board_clip();else mirror([0,1,0]) translate([clip_x(x,s),0,0]) board_clip();
        board_fasteners();pcb_and_components();
        if(tray_slide==0) connector_budgets();
    }
    if(tray_locked && tray_slide==0) tray_locks();
}
// 低平台仍保留真实插头服务和顶部预算，不能只靠删线降低。
assert(pcb_bottom-bottom_service>=22.5 && bottom_service>=3.5,"背面元件预算不足");
assert(thermal_top+5<=pillar_height,"热沉或排线预算顶与平台余量不足");
assert(plug_front<frame_front-10 && plug_front>=31,"前向插头预算无效");
assert(tray_clearance>=.2 && tray_clearance<=.5 && tray_supported,"滑托缺少支承或配合余量");
assert(tray_locked || tray_slide<0,"运输状态必须锁住板托");

module print_part(name){
    // 底座平底朝下；斗以前高壁贴床，避免整片底板大面积支撑。
    if(name=="base") rotate([0,0,90]) translate([-frame_rear,frame_half_width,-frame_bottom]) base_body();
    if(name=="bucket") translate([70,bucket_width/2,front]) rotate([0,90,0]) bucket_body();
    if(name=="lidar_bracket") translate([-lidar_mount_x+7,30,-deck_top]) lidar_bracket();
    if(name=="camera_bracket") translate([-22,50,0]) camera_bracket();
    if(name=="mount_coupon") translate([39,53,0]) mount_coupon();
    if(name=="side_frame_right") translate([43,-43,-brace_bottom]) side_frame();
    if(name=="side_frame_left") translate([43,76,-brace_bottom]) mirror([0,1,0]) side_frame();
    if(name=="board_tray") translate([60,34,-16.3]) board_tray();
    if(name=="board_clip") translate([3,-25.5,-18.3]) board_clip();
    if(name=="carrier_right") translate([60,-31.5,-14]) carrier_side();
    if(name=="carrier_left") translate([60,43,-14]) mirror([0,1,0]) carrier_side();
    if(name=="clamp_cap") translate([14,30,43-clamp_gap/2]) rotate([-90,0,0]) clamp_cap();
    if(name=="brace_coupon") translate([14,-43,-brace_bottom]) clamp_outer(0);
    for(size=[4:8]) if(name==str("liner_d",size)) translate([6,-37,0]) translate([0,0,-brace_bottom+.5]) v_liner(size);
    if(name=="hinge_coupon") difference(){cube([42,18,6]);for(v=[[9,hinge_bore],[24,6.4],[36,3.4]]) translate([v.x,9,-1]) cylinder(d=v.y,h=8);}
    if(name=="rear_barrel") rotate([-90,0,0]) translate([0,-88,0]) rear_barrel();
    if(name=="rear_nut_cap") rotate([90,0,0]) translate([0,-72.65,0]) rear_nut_cap();
    if(name=="lower_sleeve") rotate([90,0,0]) translate([0,6.5,0]) hinge_sleeve(13);
    if(name=="upper_sleeve") rotate([90,0,0]) translate([0,7.5,0]) hinge_sleeve(15);
}
module load_markers(){
    // 三点为中部浅载假设、后缘表面、后缘高半斗偏载，车CG仍未知。
    for(v=[[bucket_center_x,wall+ramp_rise/2],[xlo,wall+ramp_rise],[xlo,allowed_load_height]]) let(p=world([v.x-pivot_x,0,v.y],theta)){
        color(v.x==bucket_center_x?"#e7404c":(v.y==wall+ramp_rise?"#9b54b4":"#ad1858")) translate(p) sphere(d=9);
        color([.8,.1,.2,.3]) bar(p,[p.x,p.y,ground_z],1);
        // 全角轨迹为固定局部点姿态包络，真实垃圾滑动不受这条线约束。
        color([.7,.15,.3,.5]) for(a=[0:5:max_angle-5])
            bar(world([v.x-pivot_x,0,v.y],a),world([v.x-pivot_x,0,v.y],min(a+5,max_angle)),1);
    }
}
module drop_envelope(){
    // 真实出口为后斜壁上缘；仅辅助图显式显示有限宽落料通道。
    p=world([rear-chute_run,0,wall+ramp_rise+chute_run*ramp_rise/ramp_run],max_angle);
    color([.2,.75,.6,.16]) translate([p.x-bag_width/2,p.y-bag_width/2,ground_z])
        cube([bag_width,bag_width,p.z+bag_height-ground_z]);
}
module all_liners(){for(side=[-1,1]) for(x=[-29,29]) if(side>0){translate([x,0,0]) v_liner();translate([x,86,0]) mirror([0,1,0]) v_liner();}else{translate([x,0,0]) mirror([0,1,0]) v_liner();translate([x,-86,0]) v_liner();}}
module changed_drive_sweep(){
    // 输入夹套所有转角由保守实心扫掠圆检查，螺纹仍使用原数学依赖。
    u=(B-A)/L;
    multmatrix([[0,-u.z,u.x,A.x],[1,0,0,A.y],[0,u.x,u.z,A.z],[0,0,0,1]]){
        housing();translate([0,0,L-actuator_closed]) slider_envelope();translate([20,0,8]) cylinder(r=11.9,h=6.2,$fn=96);
    }

}

// 局部实体探针与正式部件共用模块，不用示意盒代替真实眼孔。
joint_gap=13;
joint_axis_height=12;
joint_eye_width=11.6;
module mounting_socket(){for(x=[-29,29]) for(y=[-43,43]) translate([x,y,frame_bottom+mount_floor+.55]) difference(){
    cylinder(d=8,h=20);translate([0,0,-.1]) cylinder(d=5.2/cos(30),h=2.6,$fn=6);translate([0,0,-.1]) cylinder(d=3.2,h=20.2);
}}
if(part=="assembly"){
if(show_chassis) chassis();
fixed_frame();bucket();actuator();sensors();braces();board_assembly();
}else if(part=="board_detail"){
    $vpt=[-18,0,26];$vpr=[60,0,40];$vpd=440;
    color("#929498"){carrier_side();mirror([0,1,0]) carrier_side();}board_assembly();
    for(x=[-29,29]) for(y=[-43,43]) color("#c5a042") translate([x,y,0]) cylinder(d=7,h=pillar_height);
}else if(part=="board_drawer"){
    $vpt=[-50,0,26];$vpr=[62,0,45];$vpd=600;
    braces();board_assembly();
}else if(part=="parts_layout"){
    color("#929498") print_part("base");
    color("#f28c28") translate([260,0,0]) print_part("bucket");
    color("#929498") translate([0,280,0]) print_part("camera_bracket");
    color("#929498") translate([240,280,0]) print_part("lidar_bracket");
    color("#929498") translate([430,0,0]) print_part("side_frame_right");
    color("#929498") translate([430,100,0]) print_part("side_frame_left");
    color("#929498") translate([430,220,0]) print_part("carrier_right");
    color("#929498") translate([530,140,0]) print_part("board_tray");
    color("#929498") translate([550,230,0]) print_part("board_clip");
    color("#929498") translate([470,220,0]) print_part("liner_d7");
}else if(part=="rear_pair_intersection") intersection(){rear_barrel();rear_nut_cap();}
else if(part=="rear_fixed_intersection") intersection(){base_body();rear_hardware();}
else if(part=="hinge_eye_fork_intersection") intersection(){clevis_mount(joint_gap,joint_axis_height);translate([0,0,joint_axis_height]) moving_drive_eye(joint_eye_width);}
else if(part=="hinge_sleeve_fork_intersection") intersection(){clevis_mount(joint_gap,joint_axis_height);translate([0,0,joint_axis_height]) hinge_sleeve(joint_gap);}
else if(part=="hinge_sleeve_eye_intersection") intersection(){moving_drive_eye(joint_eye_width);hinge_sleeve(joint_gap);}
else if(part=="lower_fixed_hardware_intersection") intersection(){base_body();mount_pin(A,21,"lower_hinge");}
else if(part=="upper_fixed_hardware_intersection") intersection(){moving() bucket_body();mount_pin(B,23,"upper_hinge");}
else if(part=="mount_tool_intersection") intersection(){mounting_socket();fixed_frame();}
else if(part=="stop_overrun_intersection") intersection(){base_body();translate([pivot_x,0,pivot_z]) rotate([0,-max_angle-.5,0]) bucket_body();}
else if(part=="stop_detail"){base_body();bucket();rear_hardware();}
else if(part=="rear_detail") {translate([pivot_x,0,pivot_z]){color("#929498")rear_barrel();color("#929498")rear_nut_cap();}rear_hardware();}
else if(part=="motion_intersection") intersection(){base_body();moving() bucket_body();}
else if(part=="brace_intersection") intersection(){braces();
    union(){translate([electronics_center_x-electronics_length/2,-electronics_width/2,electronics_bottom_z]) cube([electronics_length,electronics_width,electronics_height]);camera_bracket();}}
else if(part=="lidar_intersection") intersection(){lidar_bracket();moving() bucket_body();}
else if(part=="drive_external_intersection") intersection(){changed_drive_sweep();union(){base_body();moving() bucket_body();}}
else if(part=="carrier_liner_intersection") intersection(){union(){carrier_side();mirror([0,1,0]) carrier_side();}union(){all_liners();for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) cylinder(d=7,h=pillar_height);}}
else if(part=="board_fastener_intersection") intersection(){board_fasteners();union(){board_tray();for(x=[-47,-3]) for(side=[-1,1]) if(side>0) translate([clip_x(x,side),0,0]) board_clip();else mirror([0,1,0]) translate([clip_x(x,side),0,0]) board_clip();}}
else if(part=="board_fixed_intersection") intersection(){union(){board_tray();pcb_and_components();board_fasteners();tray_locks();} union(){camera_bracket();side_frame();mirror([0,1,0]) side_frame();}}
else if(part=="tray_rail_intersection") intersection(){translate([tray_slide,0,0]) board_tray();union(){carrier_side();mirror([0,1,0]) carrier_side();}}
else if(part=="board_bottom_intersection") intersection(){bottom_budgets();union(){board_tray();carrier_side();mirror([0,1,0]) carrier_side();side_frame();mirror([0,1,0]) side_frame();}}
else if(part=="board_support_intersection") intersection(){board_tray();translate([-50,-27.5,pcb_bottom]) cube([50,55,pcb_thickness]);}
else if(part=="lock_interface_intersection") intersection(){tray_locks();union(){board_tray();carrier_side();mirror([0,1,0]) carrier_side();}}
else if(part=="clip_pcb_intersection") intersection(){pcb_and_components();union(){for(x=[-47,-3]) for(s=[-1,1]) if(s>0) translate([clip_x(x,s),0,0]) board_clip();else mirror([0,1,0]) translate([clip_x(x,s),0,0]) board_clip();}}
else if(part=="rear_hardware_intersection") intersection(){rear_hardware();moving() bucket_body();}
else print_part(part);
if(show_cg) load_markers();
if(show_drop_envelope) drop_envelope();

// 安装叠层使用最大螺母/垫圈厚与一牙外露预算，短于条件即拒绝。
assert(stud_length>=mount_floor+.55+2+.45,"柱顶有效露牙不足");
assert(mount_floor>=1.5 && mount_floor<=2,"下沉台厚超出试装范围");
assert(hinge_bore>=8.3 && hinge_bore<=8.8,"后轴孔未留试配间隙");

// 新侧夹只在可测轮廓范围内生成，孔过大不能借紧固假装锁住。
assert(clamp_seat_d==10 && insert_size>=4 && insert_size<=8 && insert_clearance>=0 && insert_clearance<=.15);
assert(clamp_gap>=.4 && clamp_gap<=1.2 && brace_bottom>=20 && brace_top==pillar_height);
assert(brace_bottom+10<camera_z+15 && brace_bottom+10<brace_top-15);
assert(wing_outer==bucket_width/2+19,"后轴翼与斗宽必须同步");
