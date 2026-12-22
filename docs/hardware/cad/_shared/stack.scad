// 上盖、底条及 M2.5 试件共用毫米坐标。正式装配从 m25_low/stack.scad 进入。
include <upright_dump.scad>
stack_view="none";
// 上盖入口提供低位 portal，冻结的梁、脚和连接孔单独保留。
module fused_base(){
    // 仅替换主底座和旧雷达支架，四柱及其它装配模块继续沿用。
    union(){
        difference(){
            union(){
                base_body();
                // 填除旧四孔及其六角窝，不保留无用的捕获螺母腔。
                for(x=[96,120]) for(y=[-48,48]) translate([x,y,50]) cylinder(d=7.4,h=10);
            }
            // 去掉鼻端中央细横连，主底座轨自身仍连续并接回原前梁。
            translate([121.99,-40,54.9]) cube([6.11,80,5.2]);
        }
        portal();
    }
}
module mount_cut(h=10){
    // 三段孔形共用于正式件和两种样片，样片不再采用历史十二毫米直井。
    cylinder(d=mount_bore,h=h+2,$fn=64);
    translate([0,0,mount_pad]) cylinder(d=well_d,h=h+1,$fn=64);
    translate([0,0,4]) cylinder(d1=well_d,d2=well_d+2,h=6.1,$fn=64);
}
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
column_h=40;
// 此交付只验算 40 mm 柱，其他高度会改变相机、传感器及板卡间隙。
assert(column_h==40,"本版只验证 40 mm 柱身");
foot_gap=1;
sleeve_od=14;
// 扩根轴向高度只在上端 7 mm 内变化，收窄对板边的遮挡。
root_od=22;
// 宽度沿车宽 Y 方向。纸样及离线检查按同一组足印核对。
front_x=37;
rear_x=-78;
front_y=58;
rear_y=56;
chord_y=64;
// 复用原柱套脚底平面，软垫厚度按实际间隙试配，垫片不能干涉铜柱肩定位。
pad_gap=foot_gap;

module strut(a,b,w=5,h=5){
    // 用两端有厚度的节点取凸包，防止斜肋只靠一条棱接触。
    hull() for(p=[a,b]) translate(p) cube([w,w,h],center=true);
}
module web(){
    // 纵向梁沿原侧框下沿贯通，两个末端节点都延入原主框一毫米。
    // 六毫米宽可同时改善 X60 处的几何惯性矩和最小截面模量。
    translate([-106,62,35]) cube([188,6,6]);
    // 后脚对准后轮内侧车壳，外侧斜肋直接顶入后轴支座下方。
    translate([rear_x-9,rear_y-8,pad_gap]) cube([18,16,4]);
    strut([rear_x-3,60,5],[-106,81,37.5],7,7);
    strut([rear_x,60,5],[rear_x,66,38],6,6);
    // 前脚落在水平面末端。斜撑越过斜板、天线外侧，接上雷达架底轨。
    translate([front_x-5,front_y-6,pad_gap]) cube([10,12,4]);
    strut([front_x+1,56,5],[87,51,37.5],7,7);
    strut([front_x,61,5],[front_x,64,38],6,6);
    // 左右各一排开窗桁架，保留侧方走线空间，斜撑不跨过板卡上方。
    strut([rear_x+3,61,5],[-54,chord_y,38]);
    strut([rear_x+2,62,6],[-29,chord_y,21],4,5);
    for(x=[-29,29]){
        // 搭接长导套外壁，避开下方两个绑线环及顶端工具井。
        translate([x-3,48,19]) cube([6,18,6]);
        // 在铜柱所在截面补直腹杆，把纵梁首层跨窗截成两段，并把横向节点接回主框。
        translate([x-2.5,62,21]) cube([5,6,16]);
        strut([x,50,22],[x,64,38],5,5);
        // 人字肋上端贴合完整六毫米梁宽，防止最外道从两个窗口上方连续跨过。
        hull(){
            translate([x,chord_y,22]) cube([5,5,6],center=true);
            translate([0,65,37]) cube([7,6,7],center=true);
        }
    }
    strut([-29,chord_y,22],[-54,chord_y,38],5,6);
    strut([29,chord_y,22],[front_x,61,5],5,6);
    // 斜拉两端与中间两个节点连接，开窗下方不另加覆盖整车的板。
    strut([-29,chord_y,21],[29,chord_y,21],4,5);
}
module reinforcement(){
    web();mirror([0,1,0]) web();
}
module pad_demo(){
    // 仅示意可压缩绝缘垫，四个垫片都不进入硬质 PETG 打印件。
    color("#242525") for(s=[-1,1]){
        translate([front_x-5,s*front_y-6,0]) cube([10,12,pad_gap]);
        translate([rear_x-9,s*rear_y-8,0]) cube([18,16,pad_gap]);
    }
}
// 四个中心仅用于展示试装，手册第 14 页只标直径。每角可独立替换实测值。
studs=[[-47.5,-25],[-47.5,25],[-2.5,-25],[-2.5,25]];
// 杆在每个短槽内沿 X 调整，Y 向留余量。额外扩大时务必复核两端承压面积。
lands=[-47.5,-2.5];
slot_y=24.9;
slot_width=3.4;
slot_run=2;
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
module caption(str,p,a,c,sz=2.95){
    color(c)translate(p)rotate(a)linear_extrude(.15)
        text(str,size=sz,font="Microsoft YaHei",halign="center",valign="center");
}
// 四柱中心及柱顶高度沿用已验主框定位，改变柱长会改变传感器、散热与卸料间隙。
base_h=8;
ring_h=9;
gap=1;
top_z=base_h+ring_h+gap;
assert(column_h==40 && base_h==8 && top_z==18);
module bore(z,h,lead=.6){
    translate([0,0,z-.1]) cylinder(d=sleeve_id,h=h+.2,$fn=64);
    // 过渡面按 45° 外扩，避免首层象脚干涉套入。上端留平面供下段和软环贴合。
    translate([0,0,z-.1]) cylinder(d1=sleeve_id+2*(lead+.1),d2=sleeve_id,h=lead+.1,$fn=64);
}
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
if(stack_view=="coupon")translate([11,11,-top_z])test_upper();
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
if(stack_view=="soft")foam();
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
if(stack_view=="pads")pad_demo();
