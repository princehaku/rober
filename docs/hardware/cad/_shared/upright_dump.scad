// WAVE ROVER 的 X 轴指向相机，框架与驱动共用厂家四孔中心基准。
include <fasteners.scad>
use <drive_v7.scad>
use <joints.scad>
// 验证脚本按角度逐项回放，装车预览另从打印网格读取斗体。
dump_angle=0; // [0:1:40]
max_angle=40;
animate=false;
/* [斗与原四柱] */
// 斗底尺寸与后铰、执行器运动共用同一局部原点。
bucket_length=160;
bucket_width=150;
bucket_height=50;
// 装载位置只参与运动几何，轮载需从实际网格和质量独立计算。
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
// 母体平面沿用早期坐标。上盖用 column_h 换算到实际柱肩高度。
pillar_height=50;
board_thickness=0; // 新底座替换原板，不再叠原板厚。
deck_thickness=10; // 主梁十毫米，四孔只穿下沉薄台。
frame_rear=-115;
frame_front=87;
frame_half_width=78;
frame_rail_width=16;
// 后轴随框架定位，主板前移量不参与后铰计算。
pivot_x=-107;
pivot_above_deck=27;
// 母体坡面参数由低位斗入口覆盖，坡脚与料口随参数同步换算。
ramp_run=45;
ramp_rise=25;

// 延长轨接回旧前梁，旧前梁不移入摄像头包络。
nose_root_x=75;
nose_front=128;
nose_half_span=48;
nose_rail_width=16;
nose_tie_start=122;
nose_tie_bottom=55;
// 两排安装孔仅为母体布尔运算的中间步骤，融合框最终在此填回。
lidar_foot_rear_x=96;
lidar_foot_front_x=120;
lidar_foot_half_span=48;

/* [执行器设计占位] */
// 上销在斗坐标随转角变化，下销固定于基架。
fixed_pin_u=57;
fixed_pin_above_deck=12;
moving_pin_u=142;
moving_pin_z=-10;
// 与伸长行程一起限定铰距，超行程只能由控制端另行保护。
actuator_closed=85.146931829632;
actuator_stroke=29.364886617532;
// 驱动外形来自独立打印模块，原外筒长度参数已删除。

/* [固定传感器占位] */
lidar_mount_x=81;
lidar_scan_z=165; // 运输无遮挡；驻车卸料时允许斗遮扫描，控制互锁尚未实现。
allowed_load_height=50; // 物品顶面不得越过斗壁；散料可填深度仍由25毫米后沿限制。

/* [电子与线束预留] */
electronics_width=55; // 这里仅为已证PCB宽度，线束预算在独立模块显示。
electronics_bottom_z=26;
electronics_height=1.6;

/* [负载证据边界] */
base_mass_kg=0.7; // 用户实测整车约700g，不含本稿新斗/塔/执行器。
base_cg_known=false;

/* [Hidden] */
// 与冻结面组保持相同圆柱分段，避免更换拓扑后沿用原始检验值。
$fn=24;
// 平移量取自原厂车模，X、Y 换向后以四孔中心为原点。
body_offset_x=-22.641541;
vendor_top_z=52.7359;
deck_top=pillar_height+board_thickness+deck_thickness;
frame_bottom=pillar_height+board_thickness;
pivot_z=deck_top+pivot_above_deck;
// 初级井孔随上盖补料封回，最终顶孔另由 mount_cut 切除。
mount_floor=1.6;
mount_tool_d=8.6;
chute_run=20;
hinge_bore=8.4;
wing_outer=94;

// 往返动画和逐姿态静态核验使用同一个转角。
theta=animate ? max_angle*(1-abs(2*$t-1)) : dump_angle;
xlo=bucket_center_x-bucket_length/2;
xhi=bucket_center_x+bucket_length/2;
// u沿X，内底到后缘的固定坡高以底板上表面为基准。
rear=xlo-pivot_x;
front=xhi-pivot_x;
ramp_start=rear+ramp_run;
ramp_angle=atan(ramp_rise/ramp_run);
// 所有旋转先在 XZ 平面求解，左右对称零件共享转动中心。
function r2(v,a)=[v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)];
function world(v,a)=[pivot_x+r2([v.x,v.z],a).x,v.y,pivot_z+r2([v.x,v.z],a).y];
// 端点距离决定伸长量，不能用斗底竖直位移替代。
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
        // 侧框孔仅保留母体拓扑，低位上盖通过 top_frame 整体封回。
        for(x=[-29,29]) for(y=[-69,69]){
            translate([x,y,frame_bottom-1]) cylinder(d=3.4,h=12);
            translate([x,y,frame_bottom+6.6]) cylinder(d=5.8/cos(30),h=4,$fn=6);
        }
        // 这对孔会由下一层布尔并集封回，成品雷达预留在顶部槽内。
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
// 两条延长轨仅承托低位塔，前梁相机粘贴面保持原位。
module nose_rails(){
    for(s=[-1,1]) translate([nose_root_x,s>0?nose_half_span-nose_rail_width/2:-nose_half_span-nose_rail_width/2,frame_bottom])
        cube([nose_front-nose_root_x,nose_rail_width,deck_thickness]);
    // 横连抬高至五十五，避开包含镜头口径的保守近场上缘。
    translate([nose_tie_start,-nose_half_span-nose_rail_width/2,nose_tie_bottom])
        cube([nose_front-nose_tie_start,2*nose_half_span+nose_rail_width,deck_top-nose_tie_bottom]);
}
// 固定后铰、销耳和前伸轨都先在母体坐标生成。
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
// 后帽与筒先分装，双母不进入运动眼的夹紧链。
// 左右各有独立短轴，紧固方向随两端镜像。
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

// 推杆示意跟随两销连线，装车制造件取冻结输入。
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
assert(hinge_bore>=8.3 && hinge_bore<=8.8,"后轴孔未留试配间隙");
assert(wing_outer==bucket_width/2+19,"后轴翼与斗宽必须同步");
