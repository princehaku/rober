// 复用四柱加固盖原生坐标，车尾为 -X，正对四口。自定义输出只在本目录生成。
include <../m3_40_braced/cover.scad>
braced_view="none";
opi_view="fit";
// 四个中心仅用于展示试装，手册第 14 页只标直径。每角可独立替换实测值。
studs=[[-47.5,-25],[-47.5,25],[-2.5,-25],[-2.5,25]];
// 杆在每个短槽内沿 X 调整，Y 向留余量。额外扩大时务必复核两端承压面积。
lands=[-47.5,-2.5];
slot_y=24.9;
slot_width=3.4;
slot_run=2;
// 四个耳由侧轨托住，同时作为穿带窄孔的顶盖，不在车壳添新孔。
module ear(x){
    // 内扣面按最大挡环加 0.35 径向余量，保证可由柱底直推到位。
    translate([x,0,0]) difference(){
        translate([-5.5,29,8]) cube([11,8,9]);
        translate([0,43,7]) cylinder(r=8.35,h=12,$fn=96);
        // 入口及出口沿车长贯通，避开板件。通道宽 2.1、高 4.2。
        translate([-6,31,10.4]) cube([12,2.1,4.2]);
    }
}
module side_rail(){
    // 侧轨仅覆盖安装孔两侧。两个分立的孔口之间减重，中央元件下留空。
    difference(){
        union(){
            for(x=lands) translate([x-6,20.5,8])cube([12,10,3]);
            translate([-52,24,8])cube([86.5,6.5,3]);
            for(x=[-29,29]) ear(x);
        }
        // 外宽足以给 Ø7 平垫留边，垫片在框上下各一片，均不直接接触 PCB。
        // 贯穿短槽按两端圆心定义，避免圆角侵占可调长度。
        for(x=lands) hull() for(dx=[-1,1])
            translate([x+dx*slot_run/2,slot_y,7])cylinder(d=slot_width,h=6,$fn=64);
    }
}
module opi_frame(){
    // 前横档放在板外且低于卡座。安装时一片小框同时对四柱，无整层托板。
    side_rail();mirror([0,1,0])side_rail();
    translate([12,-28,8])cube([6,56,3]);
}
if(opi_view=="print") translate([53.5,37,-8]) opi_frame();
module frame_mesh(){
    // 所有视图读回同一实物件，保留薄墙、通槽和接缝的真实边界。
    translate([-53.5,-37,8]) import("opi_frame.stl");
}
if(opi_view=="slots") color("#ed9129") frame_mesh();
// 插座宽度和位置取自两套第三方图纸的试配预算，详见 HOLE_REFERENCE.md。
// RJ45、USB-A、Type-C、Micro-HDMI 的插头与板端金属壳分开核对。
socket_y=[-13.67,-1.5,7.72,18.43];
socket_w=[16.5,5.8,4.6,7.7];
socket_h=[14,14,10,3.3];
socket_l=[21.25,14,14.5,7.65];
boot_w=[16,7,8,9];
boot_h=[15,15,11,6];
boot_l=[30,29,24,22];
// 下列器件的局部板底是 Z16。装机时以框上平垫抬升 0.5 再换算整板坐标。
// USB 和电源竖装，控制板上仍保留排针、无线模块以及 TF 服务方向。
module electronics(){
    // 手册标明板外形 50×55 和安装孔 Ø3，板厚以较大的 1.6 作让位预算。
    color("#279666") difference(){
        translate([-50,-27.5,16]) cube([50,55,1.6]);
        for(p=studs)translate([p.x,p.y,15.5])cylinder(d=3,h=3,$fn=40);
    }
    // 插头均从车尾水平插入。两个竖装口与旧版横装占位不同。
    for(i=[0:3])color("#acb1b2")translate([-51,socket_y[i]-socket_w[i]/2,17.6]) difference(){
        cube([socket_l[i],socket_w[i],socket_h[i]]);
        translate([-.1,.65,.6])cube([3.5,socket_w[i]-1.3,socket_h[i]-1.2]);
    }
    // HDMI 角部接地耳另计，焊耳很薄但可能与螺钉头相碰。
    color("#afb2b3") translate([-45.7,21.5,17.6])cube([1.1,1.1,.4]);
    // 柱脚和背面焊点分开示意，背面空窗仍须按实际板型检查。
    color("#282b2d"){
        for(y=[-19.4,-7.96])translate([-40.13,y,12.5])cylinder(d=3.4,h=3.5);
        for(y=[-27.4,22])translate([-39.6,y,14.5])cube([33.2,5.4,12]);
        translate([-2.7,12.6,14.5])cube([2.6,7.7,12]);
        translate([-25,-7,17.6])cube([14,14,2]);
    }
    // 仅用外包络检查，不将示意散热片和无线模块用作采购尺寸。
    color("#81888a"){
        translate([-14,-22.1,17.6])cube([13,11.6,3]);
        for(y=[-10:3:8])translate([-28,y,19.6])cube([20,1.5,12]);
        // 背面翻转后 TF 在车头侧、负 Y。留足卡片向前直出的空间。
        translate([-12.3,-21.55,14.3])cube([12.3,11.6,1.7]);
    }
}
module plug_set(){
    // 仅出现在整车查看件，指示插入方向。散装时先拔下全部线缆。
    for(i=[0:3])color(["#ed982e","#232627","#ecefe8","#c74338"][i])
        translate([-51-boot_l[i],socket_y[i]-boot_w[i]/2,18])cube([boot_l[i],boot_w[i],boot_h[i]]);
}
// 保持不同高度垫圈孔贯通，避免展示网格出现夹在轴中的实心垫片。
module hoop(d,h,z){
    translate([0,0,z])difference(){
        cylinder(d=d,h=h,$fn=40);
        translate([0,0,-.2])cylinder(d=2.7,h=h+.4,$fn=40);
    }
}
module screw_pack(){
    // 5 mm 绝缘隔柱托孔环，板面和框下用不同直径的垫片，底垫须跨槽。
    color("#fafafa"){hoop(5,5,11.5);hoop(4.5,.5,18.1);}
    // 普通螺母从下方拧紧，板位升高 0.5 后螺尖离原车板针也提升相同距离。
    color("#969a9d"){
        hoop(7,.5,7.5);hoop(7,.5,11);
        translate([0,0,5.5])difference(){
            cylinder(d=5/cos(30),h=2,$fn=6);
            translate([0,0,-.1])cylinder(d=2.7,h=2.2,$fn=40);
        }
    }
    // 头下长 14，装车时螺尖朝下。头径限 4.5，批头沿 +Z 侧直达。
    color("#ae3935")translate([0,0,4.6]){
        cylinder(d=2.5,h=14.1,$fn=40);
        translate([0,0,14]) difference(){
            cylinder(d=4.5,h=2.5,$fn=40);
            translate([0,0,1])cylinder(d=2.25,h=2,$fn=6);
        }
    }
}
// 以每个套筒局部坐标表示，Y 正向朝车外，X 正向指向前后两柱之间的空处。
module strap(){
    // 孔中段留少量穿带余量。先过直槽，再绕套筒回扣，锁头避开高出的挡环。
    path=concat([[-5.9,-10.95],[6.4,-10.95],[8.3,-9.8],[9,-8.2],[9,-1],[7.65,.2]],
        [for(a=[5:5:180]) [7.65*cos(a),7.65*sin(a)]],[[-7.65,-8.7],[-7.1,-10],[-5.9,-10.95]]);
    // 拐角取圆角连接，带宽沿 Z，薄边沿穿带孔的 Y 向，尾端在锁头处剪齐。
    color("#26272a"){
        translate([0,0,10.7])linear_extrude(3.6)union()
            for(j=[1:len(path)-1]) hull() for(pt=[path[j-1],path[j]]) translate(pt) circle(d=1,$fn=16);
        translate([8.35,-7,9.4])cube([5,6,6.2]);
    }
}
// 每侧前后两颗扣头相对，均留在柱与柱之间，不直接夹进五毫米环槽。
module straps(){
    for(x=[-29,29])for(y=[-43,43])translate([x,y,0])scale([-sign(x),sign(y),1])strap();
}
module mounted(){
    // 小框仅一个实体。装配示意与整车查看件另加入预装五金、板卡和四带。
    color("#ed9129")frame_mesh();translate([0,0,.5])electronics();straps();
    for(p=studs)translate([p.x,p.y,0])screw_pack();
}
// 独立导出电子件、线头和紧固件。整车合装时另按原网格追加打印框。
if(opi_view=="hardware"){translate([0,0,.5])electronics();translate([0,0,.5])plug_set();straps();for(p=studs)translate([p.x,p.y,0])screw_pack();}
// 仅分离束带用来检查上、下环和环槽的实网格截距。
if(opi_view=="ties")straps();
module frozen(){
    // 不改变已验实切的大上盖及任何翻斗、相机或雷达件。
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,1],[0,0,0,1]])import("../m3_40_braced/cover.stl");
}
if(opi_view=="fit"){
    color("#acadaf")render()intersection(){frozen();translate([-57,-55,0])cube([114,110,32]);}
    // 仅层切上盖，铜柱保留完整高度让定位方向可辨。
    posts(40);mounted();
}
if(opi_view=="detail"){
    // 去掉上框与翻斗，只显示最接近主板的部分，真实车体和斜撑不删改。
    chassis();posts(40);pad_demo();
    color("#acadaf")render()intersection(){frozen();translate([-150,-110,0])cube([300,220,36]);}
    mounted();
}
// 用与相机相同的旋转投影标注，批量生成的图与网格共用一套定位值。
module halo(p,a,c,size){
    color(c)translate(p)rotate(a)translate([0,0,60])linear_extrude(.15)difference(){
        circle(d=size,$fn=60);circle(d=size-.68,$fn=60);
    }
}
// 标注在成像平面上展开，避免因前后位置差异使字高与圈线变形。
module caption(str,p,a,c,sz=2.95){
    color(c)translate(p)rotate(a)linear_extrude(.15)
        text(str,size=sz,font="Microsoft YaHei",halign="center",valign="center");
}
if(opi_view=="slots"){
    a=[45,0,-68];
    for(x=lands) for(s=[1,-1])halo([x,s*slot_y,11],a,"#b6312d",7.7);
    for(x=[29,-29])for(s=[1,-1])halo([x-5.5,s*32.05,12.5],a,"#177249",6.8);
    // 分别以红圈和绿圈标四处竖向安装槽、四处横向穿带孔，颜色不进入打印件。
    translate([-9,0,12])rotate(a)translate([0,0,96]){
        caption("扎带孔 × 4",[-45,27,0],[0,0,0],"#137144",3.55);
        caption("沿车长穿入",[-45,21,0],[0,0,0],"#1e4937",2.65);
        caption("主板槽 × 4",[45,-21,0],[0,0,0],"#ba3b32",3.55);
        caption("从上穿 M2.5",[45,-27,0],[0,0,0],"#64423c",2.65);
    }
}
