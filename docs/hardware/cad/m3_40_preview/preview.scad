// 仅作40/60毫米铜柱的外观预览，不导出制造件，也不证明可打印或承载。
// 采用用户M3x0.5/外牙6/AF4.6图作柱外形，单段高度均为本次展示假设。
include <../x2d_m3_posts_v11/m3_posts.scad>
v11_view="none";
preview_mode="compare";
view_az=35;
// 长线与绑带在两版均隐藏，40版尚需单独设计和验证实际走线。
// 60保留原相机架作现状对照，40相机改为背贴真实前横梁。

module actual_base(h){
    // 原V11归零STL逆回世界坐标，再按柱身高度刚性平移。
    translate([0,0,h-60]) multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,32],[0,0,0,1]])
        import("../x2d_m3_posts_v11/integrated_base.stl");
}
module posts(h){
    for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]){
        // 内牙深度和下端固定不作假建模，只显示柱身和上方外牙包络。
        color("#c5a042") rotate([0,0,30]) cylinder(d=4.6/cos(30),h=h,$fn=6);
        color("#c5a042") translate([0,0,h]) cylinder(d=3,h=6,$fn=32);
    }
}
module glue_pads(h){
    // 绿片为两块22x8x1胶层预算，背贴X87梁面与X88相机背面。
    // 中央十二毫米仅不贴胶，一毫米背隙不能当作插头通道。
    color("#31a45c") for(y=[-28,6]) translate([87,y,h+1]) cube([1,22,8]);
}
module camera_device(h=60,direct=false,separation=0){
    // 本体使用V11原占位预算，不从照片增加未标尺寸。
    z=direct?h-15:20;
    color("#303338") translate([88+separation,-32,z]) cube([30,64,40]);
    color("#66686a") translate([118+separation,0,z+20]) rotate([0,90,0]) cylinder(d=18,h=4,$fn=48);
}
module upper_scene(h,detail=false){
    translate([0,0,h-60]){
        // 原内轨/板托和后向接口随模组一起降低，保持相对位置。
        translate([0,0,10]){
            color("#929498"){v9_carrier_side();mirror([0,1,0]) v9_carrier_side();}
            v9_post_hardware();board_assembly_v10();
            for(i=[0:3]) plug_visible(i);
            if(!detail){rear_hardware();bucket();actuator();color("#252628") translate([100,0,145]) cylinder(d=65,h=40);}
        }
        m3_liners();if(!detail) top_metal();
    }
}
module vehicle(h,direct=false){
    chassis();posts(h);
    color("#929498") actual_base(h);upper_scene(h);
    if(direct) glue_pads(h);else color("#929498") render() camera_m3();
    camera_device(h,direct);
}
module billboard(label,p,size=12,c="#252628"){
    // 字面朝向同一相机，文字由CAD直接生成，图像不作后期拼接或修改。
    color(c) translate(p) rotate([70,0,view_az]) linear_extrude(.4) text(label,size=size,font="Microsoft YaHei",halign="center",valign="center");
}
module ground_line(){
    // 取厂家STL最低点作共同示意基准，两车沿屏幕水平向平移。
    u=[cos(view_az),sin(view_az),0];bar(-330*u+[0,0,-88.523],330*u+[0,0,-88.523],.7);
}
if(preview_mode=="compare"){
    u=[cos(view_az),sin(view_az),0];
    translate(-170*u) vehicle(60);translate(170*u) vehicle(40,true);
    ground_line();
    billboard("60 mm 原相机架对照",-170*u+[0,0,225],15);
    billboard("40 mm 横梁背贴概念",170*u+[0,0,225],15);
    billboard("车斗和雷达降低 20 mm，右图相机直接贴在前横梁上",[0,0,-125],12);
    // 同一视角同一比例，只展示设计方向；下端连接与线束未验证。
}
if(preview_mode=="detail"){
    // 局部沿+X拉开四十五毫米便于看胶层；实际装配没有这个拉开距离。
    color("#929498") render() intersection(){actual_base(40);translate([70.99,-35,39.99]) cube([16.02,70,10.02]);}
    glue_pads(40);camera_device(40,true,45);
    // 两组虚线只表示从胶面到相机背面的对齐，不代表连接件。
    color("#707274") for(y=[-17,17]) for(x=[90:7:125]) bar([x,y,45],[x+3,y,45],.45);
}
// 已有六十毫米柱也可查看同一背贴方向；相机中心比40背贴版高二十毫米。
if(preview_mode=="direct60") vehicle(60,true);
