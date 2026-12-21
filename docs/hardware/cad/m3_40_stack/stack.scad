// 同一根铜柱贯穿三段，Z0 为原车壳顶面，X 正向朝车头。尺寸均为毫米。
// 仅借用原安装框的板卡边梁、槽和电路组件，原有穿带耳的定义在下文替换。
include <../m3_40_opi/opi.scad>
opi_view="none";
stack_view="assembled";
// 四柱中心及柱顶高度沿用已验主框定位，改变柱长会改变传感器、散热与卸料间隙。
base_h=8;
ring_h=9;
gap=1;
top_z=base_h+ring_h+gap;
assert(column_h==40 && base_h==8 && top_z==18);
// 保留 Ø6.2 过柱孔，原铜柱 4.6 对边换算任意转角外径约 5.31。
module bore(z,h,lead=.6){
    translate([0,0,z-.1]) cylinder(d=sleeve_id,h=h+.2,$fn=64);
    // 过渡面按 45° 外扩，避免首层象脚干涉套入。上端留平面供下段和软环贴合。
    translate([0,0,z-.1]) cylinder(d1=sleeve_id+2*(lead+.1),d2=sleeve_id,h=lead+.1,$fn=64);
}
// 下条成对使用，每条同时以两柱为导向，联梁省去独立短套的方向标记。
module bottom(){
    // 左右相同，任意掉头均可装，窄底两侧各 2 mm 避开共面的中央电子部件。
    difference(){
        union(){
            // 两孔间用一根低梁相连，防止下段绕各自的铜柱旋转。
            translate([-39,-2,0]) cube([78,4,3.2]);
            for(x=[-29,29]) translate([x,0,0]) intersection(){
                cylinder(d=sleeve_od,h=base_h,$fn=64);
                // 由 4 mm 平底向上按 45° 扩宽，在 Z5 后恢复 Ø14 整环。
                hull(){
                    translate([-8,-2,0])cube([16,4,.2]);
                    translate([-8,-7,5.2])cube([16,14,base_h-5.2]);
                }
            }
        }
        for(x=[-29,29])translate([x,0,0]){
            bore(0,base_h);
            // 柱根让位 Ø9 × 2，继续用 45° 斜面收至 Ø6.2，拒绝压住过高螺母或垫圈。
            translate([0,0,-.1])cylinder(d=9,h=2.11,$fn=64);
            translate([0,0,2])cylinder(d1=9,d2=sleeve_id,h=1.4,$fn=64);
        }
    }
}
// 覆写旧边梁的耳模块，橙框无穿带孔。四个环与原板槽属于一个打印实体。
module ear(x){
    // 按 Y 正侧先建单侧，原侧轨镜像后形成四个轮廓一致的定位环。
    translate([x,43,0]) difference(){
        union(){
            translate([0,0,base_h]) cylinder(d=sleeve_od,h=ring_h,$fn=64);
            // 宽连接臂与环重叠，保留板面上方的接口、散热器和排针空间。
            translate([-5.5,-14,8])cube([11,9,3]);
            translate([-2.5,-13.5,8])cube([5,8,6]);
        }
        bore(base_h,ring_h);
    }
}
module upper_sleeve(){
    // 柱肩顶到原主框 Z40，不允许硬塑料叠层提前受压。上段起点留给可压缩绝缘环。
    difference(){
        union(){
            translate([0,0,top_z])cylinder(d=sleeve_od,h=column_h-top_z,$fn=64);
            translate([0,0,column_h-7])cylinder(d1=sleeve_od,d2=root_od,h=7,$fn=64);
        }
        bore(top_z,column_h-top_z,.9);
    }
}
// 只在本批源文件中定义短套，不能将历史 STL 直接叠放到新中段上。
module upper(){
    // 原上盖四个软脚、车头雷达轨和后铰链不动，旧的整根脚套全部换成短上段。
    top_frame();reinforcement();
    for(x=[-29,29])for(y=[-43,43])translate([x,y,0])upper_sleeve();
}
module test_upper(){
    // 小样复用上段真实入口、根部、工具井与挡台，按装车坐标落于 Z18。
    upper_sleeve();
    translate([0,0,column_h])difference(){
        cylinder(d=root_od,h=10,$fn=64);
        mount_cut();
    }
}
// 各件按切片床零位平移，上盖顺时针回转后沿用原有平面朝向。
if(stack_view=="bottom")translate([39,7,0])bottom();
if(stack_view=="middle")translate([53.5,50,-8])opi_frame();
if(stack_view=="upper")translate([94,116,-1])rotate([0,0,90])upper();
if(stack_view=="coupon")translate([11,11,-top_z])test_upper();


// 下列视图全部回读实切网格。透明、裁切与位移只作装配说明。
// 逆变换后每个矩形脚底距车面仍为一毫米，圆柱上段起点则为十八毫米。
module true_upper(){
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,1],[0,0,0,1]])import("upper.stl");
}
// 橙色框的安装槽和主板均需保留原车坐标，前后端不能镜像。
module true_middle(){
    color("#e48024") translate([-53.5,-50,8])import("middle.stl");
}
// 两侧共用一个模型，落面均在车体零平面，每条通孔间距五十八。
module true_bottom(){
    color("#22805c")for(y=[-43,43])translate([-39,y-7,0])import("bottom.stl");
}
module equipment(){
    // 只导入主板、四套板上小螺钉、隔柱和垫片，不带旧绑带及耳座。
    translate([0,0,.5])electronics();
    for(p=studs)translate([p.x,p.y,0])screw_pack();
}
module foam(){
    // 阴影环按装车压后尺寸示意，单独从绝缘泡棉裁出，不能随 PETG 硬打印。
    color("#2b2c31") for(x=[-29,29])for(y=[-43,43])translate([x,y,17])difference(){
        cylinder(d=13,h=gap,$fn=64);
        translate([0,0,-.1])cylinder(d=9,h=gap+.2,$fn=64);
    }
}
// 查看件保留接头线束方向，不给用户单独印制电子器件的入口。
if(stack_view=="devices"){
    equipment();translate([0,0,.5])plug_set();
}
if(stack_view=="soft")foam();
// 局部图切去上盖外围和翻斗，仅保留柱心周围 3D 原生结构，位置仍按整车坐标。
module crop(limit){
    color("#a1a6ad")render()intersection(){
        true_upper();
        translate([-41,-50,0]) cube([82,100,limit]);
    }
}
if(stack_view=="exploded"){
    // 高度分层专用于指明安装顺序，不延长铜柱。下段已落于壳面基准。
    true_bottom();posts(column_h);
    translate([0,0,46]){true_middle();equipment();}
    // 软环抬起到上下段之间，以免看成孔边阴影或金属垫圈。
    translate([0,0,69])foam();
    translate([0,0,90])crop(49.8);
    translate([-9,0,65])rotate([69,0,-118])translate([0,0,170]){
        caption("上段   ·   上盖局剖",[104,52,0],[0,0,0],"#454b55",5.5);
        caption("绝缘软环 × 4",[104,17,0],[0,0,0],"#34363c",5.2);
        caption("中段   ·   闭环板框",[104,-6,0],[0,0,0],"#ba531d",5.5);
        caption("下段   ·   同款两条",[104,-54,0],[0,0,0],"#15583e",5.5);
    }
}
if(stack_view=="assembled"){
    // 装车示意斜向看去还能看到下条与柱外的软环，不显示挡住视线的上梁。
    chassis();posts(column_h);pad_demo();
    color("#acadaf") render()intersection(){
        true_upper();translate([-150,-110,0])cube([300,220,32]);}
    true_bottom();true_middle();foam();equipment();
}
// 中段单件视图用于辨识板槽与套筒，不混入上层和试装件。
if(stack_view=="middle_view")true_middle();
