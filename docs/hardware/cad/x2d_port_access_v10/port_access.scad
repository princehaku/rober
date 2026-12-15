// 本地来源：Orange Pi Zero 3手册PDF13接口图、PDF16相邻插头警告。
// 端口中心、壳高和插头外形均为可调试配预算，未冒充厂家机械尺寸。
include <../x2d_integrated_v9/integrated_base.scad>
v9_view="none";
v10_view="demo";
demo_step=4;
drawer_out=0;
show_upper=true;
show_vehicle=true;
show_cables=true;
// 手册正面图左侧朝车尾-X；26Pin保留+Y，13Pin保留-Y。
// 四口从-Y到+Y为网口、USB-A、Type-C、Micro-HDMI。
port_y=[-19,-2,12,22];
port_w=[16,14,8,6];
port_h=[15,8,7,6];
// 插头护套宽度独立于板上插座，默认窄头仍留相邻间隙。
plug_w=[16,15,10,9];
plug_l=[30,29,24,22];
port_face=-52;
// 统一插接基准面让外壳扫掠止于座前，伸入金属舌由插座容纳。
pcb_z=26;
pcb_t=1.6;
pull_travel=130;
// 每个插头从车外直线进入，各行程连续扫掠而非只看最终位置。
plug_scale=1;
active_plug=0;
probe="none";
fixed_cache="";
// 四个压片只调位置，仍使用原可移动压片和M3x16，不新增紧固件。
clip_xy=[[-47,30],[-3,30],[-31,-30],[-3,-30]];
// 负侧后压片避开网口外壳，另三个位置保留原可维护边缘压持。

module v10_tray(){
    difference(){
        union(){
            // 外轮廓、下轨承托边和横锁耳保持，可沿原内轨向车尾抽出。
            translate([-55,-36,20.3]) cube([60,72,2]);
            for(p=clip_xy) translate([p.x-2,p.y>0?23.5:-27.5,22.3]) cube([4,4,3.7]);
            for(s=[-1,1]) translate([-59,s>0?28:-37.5,20.3]) cube([8,9.5,7]);
            for(p=clip_xy) translate([p.x,p.y,18.3]) cylinder(d=9,h=2);
        }
        // 背面空窗继续开放，避免因端口改向封住元件或卡座。
        translate([-56,-23.5,19]) cube([52,47,6]);
        for(p=clip_xy){
            slot([p.x-4,p.y,17],[p.x+5,p.y,17],3.4,8);
            translate([p.x,p.y,18.2]) cylinder(d=5.8/cos(30),h=2.9,$fn=6);
        }
        for(s=[-1,1]){
            translate([-55,s>0?25:-42,24]) rotate([-90,0,0]) cylinder(d=3.4,h=18);
            translate([-55,s>0?27.9:-33.9,24]) rotate([-90,0,0]) cylinder(d=5.8/cos(30),h=6,$fn=6);
        }
    }
}
module v10_clips(){
    // 只镜像负侧压片本体，保持上方螺丝始终可以从上拧紧。
    for(p=clip_xy) if(p.y>0) translate([p.x,0,0]) board_clip();
        else mirror([0,1,0]) translate([p.x,0,0]) board_clip();
}
module v10_clip_metal(){
    // 五金位置跟随支点，固定母仍从车外先装，避免安装后盲塞。
    for(p=clip_xy){
        translate([p.x,p.y,clip_top+washer_h-bolt_length("board_clips")]) m3_shaft("board_clips");
        translate([p.x,p.y,clip_top+washer_h]) m3_head();
        translate([p.x,p.y,clip_top]) m3_washer("board_clips");
        translate([p.x,p.y,18.7]) m3_nut("board_clips");
    }
}
module board_ports(){
    color("#278c43") translate([-50,-27.5,pcb_z]) cube([50,55,pcb_t]);
    // 槽口用真实的开口表示方向；外壳预算允许调整，未补出未标中心距。
    for(i=[0:3]) color("#babec1") difference(){
        translate([port_face,port_y[i]-port_w[i]/2,27.6]) cube([i==0?16:12,port_w[i],port_h[i]]);
        translate([port_face-.1,port_y[i]-port_w[i]/2+1,28.6]) cube([3,port_w[i]-2,port_h[i]-2]);
    }
    // 排针位置与手册相对方位一致；针数形状只帮助识别，不作接线图。
    color("#202326"){
        translate([-37,22,27.6]) cube([30,4,8]);
        translate([-25,-26,27.6]) cube([18,4,8]);
        translate([-36,-7,27.6]) cube([14,14,2]);
    }
    color("#9d9e9f") for(y=[-9:3:9]) translate([-34,y,29.6]) cube([20,1.5,12]);
    // SD在四接口相对侧，移到+X；此盒是服务预算，卡座尺寸待实配。
    color("#7f8184") translate([-9,10,23.5]) cube([9,12,2.5]);
}
module pcb_budget(){
    // 显示开口不参与放宽校核，元件正反面分别保留实心预算。
    // 碰撞用实心外包络，不能让显示开口漏过插头或压片干涉。
    translate([-50,-27.5,pcb_z]) cube([50,55,pcb_t]);
    for(i=[0:3]) translate([port_face,port_y[i]-port_w[i]/2,27.6]) cube([i==0?16:12,port_w[i],port_h[i]]);
    translate([-37,22,27.6]) cube([30,4,8]);
    translate([-25,-26,27.6]) cube([18,4,8]);
    translate([-34,-10,29.6]) cube([20,20,12]);
    // 背面元件及焊脚预算同步换向，不把底面当成整块可承压平面。
    translate([-38,-21,22.5]) cube([32,42,3.5]);
    translate([-37,22,22.5]) cube([30,4,3.5]);
    translate([-25,-26,22.5]) cube([18,4,3.5]);
    translate([-9,10,23.5]) cube([9,12,2.5]);
}
module plug_budget(i,extra=0){
    // 预算包括插头本体和紧邻护套，插入舌由端口接收，不与端口求交。
    translate([port_face-plug_l[i]-extra,port_y[i]-plug_w[i]*plug_scale/2,28])
        cube([plug_l[i]+extra,plug_w[i]*plug_scale,port_h[i]]);
}
module plug_visible(i,withdraw=0){
    // 可见短线尾与插头一起移动，不在拔出画面悬留原位端点。
    c=["#e77c12","#202326","#eeeeee","#c63a34"];
    translate([-withdraw,0,0]){
        // 网口主体低于卡扣，读图可辨薄工具只压突出舌片；通行仍用较大的保守盒。
        if(i==0) color(c[i]) translate([port_face-plug_l[i],port_y[i]-plug_w[i]/2,28]) cube([plug_l[i],plug_w[i],13]);
        else color(c[i]) plug_budget(i);
        // 银色短舌和网线卡扣便于读图；尺寸仍受预算包围。
        color("#b7bbbe") translate([port_face-2,port_y[i]-port_w[i]/2+1,29]) cube([4,port_w[i]-2,port_h[i]-2]);
        if(i==0) color("#eab15c") translate([port_face-23,port_y[i]-3,41]) cube([18,6,2]);
        color(c[i]) bar([port_face-plug_l[i],port_y[i],31],[port_face-plug_l[i]-12,port_y[i],31],3.6);
    }
}
module plug_sweep(i){
    // 相邻口在位也要校核，不能只凭单个插头能靠近接口判断。
    // 直进直出全行程为一段连续盒，包括车外起点到插口前沿。
    plug_budget(i,pull_travel);
}
module latch_sweep(){
    // 上方六毫米扁工具/指尖预算由车外进入网口卡扣，禁止声称整只手能伸入。
    translate([port_face-145,port_y[0]-5,42.8]) cube([140,10,6]);
}
module grip_sweep(i){
    // 六毫米宽指尖从上下夹住尾半段，窄相邻接口不假设可从两侧包握。
    translate([port_face-plug_l[i]-pull_travel,port_y[i]-3,25])
        cube([pull_travel+12,6,port_h[i]+6]);
}
module one_cable(i){
    // 接口转向后余线下沉到后端低位，再沿两侧收纳，避开直拔通道。
    // 线径3.6、分层高度与弯曲空间均为可调预算，待用现有线实配。
    let(x=port_face-plug_l[i]-12,z=12+3*i,s=i<2?-1:1){
        bar([x,port_y[i],31],[x-10,port_y[i],z],3.6);
        bar([x-10,port_y[i],z],[x-10,s*81,z],3.6);
        bar([x-10,s*81,z],[-65,s*81,33],3.6);
    }
    // 仅交付到侧边收纳段，未测量的电源/相机另一端由实配继续接续。
    let(s=i<2?-1:1) bar([-65,s*81,33],[20,s*81,33],3.6);
}
// 日常走线只定义USB与供电；网线/HDMI短尾在静止维护时使用并另行收纳。
module v10_cables(){for(i=[1,2]) one_cable(i);}
module stationary_raw(){
    // 探针永远保留全部固定障碍物，显示开关不能放宽通路。
    // 引用已验STL的真实逆变换，避免每个探针重复重建历史丝杆和主框。
    multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,22],[0,0,0,1]]) import("../x2d_integrated_v9/integrated_base.stl");
    translate([-59,35,18]) import("../x2d_integrated_v9/carrier_right.stl");
    translate([-59,-44.5,18]) import("../x2d_integrated_v9/carrier_left.stl");
    all_liners();v9_post_hardware();camera_bracket();
    for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) cylinder(d=7,h=55);
    rear_hardware();v9_ties();
    // 翻斗与驱动的实际网格运动包络在Python独立复核高度隔离，避免昂贵重复布尔。
    translate([88,-32,20]) cube([34,64,40]);
}
module stationary(){
    // 缓存只在Python核验源码及旧STL字节后采用，不用旧文件名冒充证据。
    if(fixed_cache=="") stationary_raw();else import(fixed_cache);
}
module others(){
    // 明确合并其它端口，避免循环在交集语义下只保留共同区域。
    union(){for(j=[0:3]) if(j!=active_plug) plug_budget(j);}
}
module drawer_sweep(){
    // 抽盘要求先断电拔线并卸横锁，固定线束不随托盘强拉。
    // 窄核的闵可夫斯基和保留真实滑轨凹槽，同时带板卡、压片和五金。
    minkowski(){union(){v10_tray();v10_clips();v10_clip_metal();pcb_budget();}translate([-125,0,0]) cube([125,.001,.001]);}
}
module board_assembly_v10(){
    // PCB、压片和母随托盘一同移动，横锁在抽出状态不显示。
    translate([-drawer_out,0,0]){
        color("#dadcde") v10_tray();color("#929498") v10_clips();
        color("#aeb2b5") v10_clip_metal();board_ports();
    }
    if(drawer_out==0) tray_locks();
}
module demo_scene(){
    // 展示裁切与实际检查完全分开，柱孔和夹持本体仍保留位置关系。
    if(show_vehicle) chassis();
    if(show_upper) v9_fixed();else{
        // 读图剖切只切去Z48以上主框；孔、轨与外夹仍保持原位置。
        color("#929498") intersection(){integrated_base();translate([-160,-120,0]) cube([320,240,48]);}
        for(x=[-29,29]) for(y=[-43,43]) color("#c5a042") translate([x,y,0]) cylinder(d=7,h=55);
    }
    color("#929498"){v9_carrier_side();mirror([0,1,0]) v9_carrier_side();all_liners();}
    v9_post_hardware();board_assembly_v10();
    if(drawer_out==0) for(i=[0:3]) plug_visible(i,pull_travel*(1-max(0,min(1,demo_step-i))));
    // 插拔帧只显示跟随线头的短尾；全部在位才显示固定收纳路径。
    if(show_cables && drawer_out==0 && demo_step==4) color("#303235") v10_cables();
    color("#ee8b20") v9_ties();
}
// 纯净单件输出只含新板托；其它V9零件不复制、不重导出。
if(v10_view=="print") translate([59,37.5,-18.3]) v10_tray();
if(v10_view=="demo") demo_scene();
if(v10_view=="latch_demo"){
    demo_scene();
    // 展示六毫米宽、两毫米厚的扁工具，末端与卡扣上表面有零点二毫米接触。
    color("#43a65d") translate([-127,-22,42.8]) cube([70,6,2]);
}
if(v10_view=="probe"){
    // 正常案例要求无穿透；宽插头、未卸锁和卡扣触达另作真阳性。
    if(probe=="fixed") stationary_raw();
    if(probe=="plug") intersection(){plug_sweep(active_plug);union(){stationary();v10_tray();v10_clips();v10_clip_metal();tray_locks();others();}}
    if(probe=="grip") intersection(){grip_sweep(active_plug);union(){stationary();v10_tray();v10_clips();v10_clip_metal();tray_locks();others();}}
    if(probe=="latch") intersection(){latch_sweep();union(){stationary();v10_tray();v10_clips();tray_locks();}}
    if(probe=="pcb") intersection(){pcb_budget();union(){stationary();v10_tray();v10_clips();v10_clip_metal();tray_locks();}}
    if(probe=="adjacent") intersection(){plug_budget(active_plug);union(){for(j=[0:3]) if(j!=active_plug) plug_budget(j);}}
    if(probe=="cables") intersection(){v10_cables();union(){stationary();v10_tray();v10_clips();pcb_budget();tray_locks();}}
    if(probe=="cable_sweep") intersection(){plug_sweep(active_plug);union(){for(i=[1,2]) if(i!=active_plug) one_cable(i);}}
    if(probe=="tool_target") intersection(){latch_sweep();translate([port_face-23,port_y[0]-3,41]) cube([18,6,2]);}
    if(probe=="lock_tools") intersection(){
        union(){for(s=[-1,1]) translate([-55,s*49,24]) rotate([s>0?-90:90,0,0]) cylinder(d=8,h=90);}
        union(){stationary();v10_tray();v10_clips();pcb_budget();v10_cables();}
    }
    if(probe=="sd") intersection(){
        // 全宽服务窗覆盖卡座未知侧向位置，落在前方承托边界仍须实配。
        translate([-129,-23.5,22.5]) cube([24,47,3.5]);
        union(){stationary();translate([-125,0,0]){v10_tray();v10_clips();v10_clip_metal();}}
    }
    if(probe=="unsafe_locked_drawer") intersection(){drawer_sweep();tray_locks();}
    if(probe=="drawer") intersection(){
        drawer_sweep();stationary();
    }
}
