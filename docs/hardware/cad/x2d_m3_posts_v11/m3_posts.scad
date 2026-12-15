// 实物依据为用户佰瑞特3*60+6规格图，图中螺纹M3x0.5、柱身60。
// 对边4.6与标注对角5.2不完全一致，模型用4.6/cos30包络并要求试夹。
include <../x2d_port_access_v10/port_access.scad>
v10_view="none";
v11_view="assembly";
post_body_h=60;
post_thread_h=6;
post_af=4.6;
// 实际柱身角向由下端固定决定，不要求为迁就衬片去转动四根柱。
post_angle=0;
mount_bore=3.4;
mount_pad=2;
// 六毫米牙减去两毫米台、最大垫和普通母后，名义剩余一点零五毫米。
well_d=9.6;
tool_budget_d=8.6;
liner_choice=5.2;
sample_d=5.2;
lift=post_body_h-50;
// 打印姿态从物体实际最低点归零，装车升高不会被误算成多打印十毫米。
view_cut=false;
test="none";
// 外牙向上为此前用户确认；下端需已稳定固定，本版不虚构底盘转接。
// 整套上模组平移十毫米，保持相对柱顶的间距，相机脚继续落车面。

module mount_cut(h=10){
    // 三段孔形共用于正式件和两种样片，样片不再采用历史十二毫米直井。
    cylinder(d=mount_bore,h=h+2,$fn=64);
    translate([0,0,mount_pad]) cylinder(d=well_d,h=h+1,$fn=64);
    translate([0,0,4]) cylinder(d1=well_d,d2=well_d+2,h=6.1,$fn=64);
}
module old_world_base(){
    // 仅引用冻结V9实际STL，逆回世界坐标后再做局部孔座布尔。
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,22],[0,0,0,1]])
        import("../x2d_integrated_v9/integrated_base.stl");
}
module m3_base_local(){
    // 改动限制在四个原柱顶座内，梁、转轴和驱动耳保持冻结网格。
    difference(){
        union(){
            old_world_base();
            // 先填旧薄台上方零点四毫米，再统一开新井，保证两毫米承压台真实连续。
            for(x=[-29,29]) for(y=[-43,43]) translate([x,y,50]) cylinder(d=12,h=4.1,$fn=64);
        }
        for(x=[-29,29]) for(y=[-43,43]) translate([x,y,50]) mount_cut();
    }
}
module m3_base(){translate([0,0,lift]) m3_base_local();}
module four_coupon(){
    // 外围薄桥只保持孔距，用户应先试插四根裸柱再装大底座。
    difference(){
        union(){
            // 四个同形孔座用两毫米薄桥连接，只验证孔位和紧固栈，不承托整车。
            for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) cylinder(d=18,h=10,$fn=64);
            for(y=[-43,43]) translate([-29,y-1.5,0]) cube([58,3,2]);
            for(x=[-29,29]) translate([x-1.5,-43,0]) cube([3,86,2]);
        }
        for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) mount_cut();
    }
}
module one_coupon(){
    // 单孔适合先确认实际六毫米牙长、螺母和平垫及套筒。
    difference(){cylinder(d=18,h=10,$fn=64);mount_cut();}
}
module clamp_sample_inner(){
    // 试夹沿用两侧座的实际螺母位置，闭合缝仍留零点六毫米。
    difference(){
        clamp_cap();
        // 保留V9已修正的普通母入口，独立试夹不靠斜塞螺母完成。
        for(x=[-9,9]) translate([x-3.5,34.9,24.05]) cube([7,1.6,.65]);
    }
}
module clamp_sample_outer(){
    // 补到正式外框的Y53承压面，避免独立半环让螺钉多伸出。
    difference(){
        union(){clamp_outer(0);translate([-13.2,49,22]) cube([26.4,4,10]);}
        for(x=[-9,9]) translate([x,42,27]) rotate([-90,0,0]) cylinder(d=3.4,h=13);
    }
}
module m3_liners(){
    // 名义图保留未预紧余量，最终摩擦和贴合不能由CAD零干涉推断。
    // 每柱内外各一片，D标号为双V目标包络，不能按对边直接选D4.6。
    for(s=[-1,1]) for(x=[-29,29]) translate([0,0,lift])
        if(s>0){translate([x,0,0]) v_liner(liner_choice);translate([x,86,0]) mirror([0,1,0]) v_liner(liner_choice);}
        else{translate([x,0,0]) mirror([0,1,0]) v_liner(liner_choice);translate([x,-86,0]) v_liner(liner_choice);}
}
module camera_m3(){
    // 新孔只缩掉柱身过大余隙，外脚底面仍在Z0支承于车面。
    // 只改落车面开口脚，原镜头托、相机位置与支承臂保持。
    difference(){
        union(){
            for(y=[-43,43]){
                translate([29,y,0]) cylinder(d=13,h=camera_bracket_z);
                bar([29,y,camera_bracket_z],[camera_x,y<0?-24:24,camera_bracket_z],6);
            }
            translate([camera_x-camera_depth/2,-camera_width/2,camera_z-camera_height/2-3]) cube([camera_depth,camera_width,3]);
        }
        // 五点七孔/开口接纳约五点三一二六角包络，扎带预紧效果须实配。
        for(y=[-43,43]){
            // 让孔和侧口穿过球端臂最高处，避免Z18..20残盖挡住六十毫米长柱。
            translate([29,y,-1]) cylinder(d=5.7,h=camera_bracket_z+7,$fn=64);
            translate([19,y-2.85,-1]) cube([10,5.7,camera_bracket_z+7]);
            translate([29,y,5]) difference(){cylinder(d=14,h=5);cylinder(d=12.2,h=5.1);}
        }
        for(y=[-22,22]) slot([camera_x-9,y,16],[camera_x+9,y,16],3.4,8);
    }
}
module copper_posts(){
    // 未知内牙深度和底盘孔牙型不参与上端足牙计算。
    // 六角柱身只按规格图显示外形，内牙深度未知，不建造假下端配合。
    for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]){
        color("#c5a042") rotate([0,0,30+post_angle]) cylinder(d=post_af/cos(30),h=post_body_h,$fn=6);
        color("#c5a042") translate([0,0,post_body_h]) cylinder(d=3,h=post_thread_h,$fn=48);
    }
}
module top_metal(){
    // 装斗前从上方锁这四颗母，不能承诺装斗后套筒还能直接下入。
    // 四处都改为普通M3母和名义零点五平垫，已无M2.5五金。
    color("#b5b9bd") for(x=[-29,29]) for(y=[-43,43]){
        translate([x,y,post_body_h+mount_pad]) m3_washer("post_top_m3");
        translate([x,y,post_body_h+mount_pad+washer_h]) m3_nut("post_top_m3");
    }
}
module upper_v11(){
    // 线束只继承到侧边收纳段，相机与电源另一端仍按实物重新留余线。
    // 抽盘、线束和翻斗相对上框都保持V10已验位置，仅整体升高。
    translate([0,0,lift]){
        color("#929498"){v9_carrier_side();mirror([0,1,0]) v9_carrier_side();}
        v9_post_hardware();board_assembly_v10();
        for(i=[0:3]) plug_visible(i);
        color("#303235") v10_cables();color("#ed861d") v9_ties();
        rear_hardware();bucket();actuator();
        color("#222426") translate([fused_radar_x,0,145]) cylinder(d=65,h=40);
    }
}
module assembly_v11(){
    // 整车示意不代表增高后的防翻已通过，载荷与车体质心仍需实测。
    // 底盘仅为位置参考，下端可靠固定是试装前提，不显示虚构固定螺钉。
    chassis();copper_posts();top_metal();
    color("#929498") if(view_cut) intersection(){m3_base();translate([-160,-130,0]) cube([320,260,60]);}else m3_base();
    color("#929498") camera_m3();m3_liners();upper_v11();
    color("#3d4856") translate([88,-32,20]) cube([30,64,40]);
}
module sample_assembly(){
    // 单独样夹用于座内试配，不替代正式内轨收紧后的抽盘和承托检查。
    // 两半夹、两端肩、定位键和双M3均保留，试片反映实际座内夹持。
    color("#929498"){clamp_sample_outer();clamp_sample_inner();}
    color("#ef861e"){v_liner(sample_d);translate([0,86,0]) mirror([0,1,0]) v_liner(sample_d);}
    color("#c5a042") translate([0,43,0]) rotate([0,0,30+post_angle]) cylinder(d=post_af/cos(30),h=post_body_h,$fn=6);
    // 样夹仍用与下夹相同的M3x16、普通母和垫，不新增采购种类。
    color("silver") for(x=[-9,9]){
        translate([x,53+washer_h-bolt_length("post_clamps"),27]) rotate([-90,0,0]) m3_shaft("post_clamps");
        translate([x,53,27]) rotate([-90,0,0]) m3_washer("post_clamps");
        translate([x,53+washer_h,27]) rotate([-90,0,0]) m3_head();
        translate([x,40.9-nut_h,27]) rotate([-90,0,0]) m3_nut("post_clamps");
    }
}
// 打印归零相对实际Z32重做；高度变化不扩大原打印包络。
if(v11_view=="base") translate([94,116,-32]) rotate([0,0,90]) m3_base();
if(v11_view=="mount_coupon") translate([38,52,0]) four_coupon();
if(v11_view=="single_coupon") translate([9,9,0]) one_coupon();
if(v11_view=="liner") translate([6,-37,-21.5]) v_liner(sample_d);
if(v11_view=="clamp_outer") translate([13.2,-43.3,-22]) clamp_sample_outer();
if(v11_view=="clamp_inner") translate([13.2,-35,-22]) clamp_sample_inner();
if(v11_view=="camera") translate([-22.5,49.5,0]) camera_m3();
if(v11_view=="assembly") assembly_v11();
if(v11_view=="clamp_demo") sample_assembly();
if(v11_view=="mount_demo"){
    color("#dadcdf") translate([0,0,post_body_h]) four_coupon();copper_posts();top_metal();
}
if(v11_view=="mount_detail"){
    // 铜柱只显示顶端局部；实际整根柱身仍按六十毫米参数构造。
    // 单孔样座与正式孔同形，先算布尔再剖切，避免STL预览破面干扰读图。
    color("#929498") render() intersection(){translate([29,43,post_body_h]) one_coupon();translate([19,43,58]) cube([20,12,15]);}
    intersection(){copper_posts();translate([19,33,50]) cube([20,20,25]);}
    intersection(){top_metal();translate([19,33,50]) cube([20,20,25]);}
}
