// 直接引用冻结v7模块；实际机械来源为本地X2D/M3参考和原车DXF/STL。
include <../x2d_upright_v7/upright_dump.scad>
// 禁止被引用文件的顶层装配再次输出，避免叠加旧底座或脚五金。
part="none";
show_wires=false;
v8_view="assembly";
fused_radar_x=100;
// 左右直柱留开窗，全部从唯一主底座两轨长出，不另装脚板。
module portal(){
    // 柱身从轨内开始重叠，避免只在框顶相切形成薄弱连接。
    for(side=[-1,1]) let(y=side>0?40:-56){
        difference(){
            translate([88,y,55]) cube([24,16,85]);
            // 十二毫米短跨窗贯通前后，根部保持完整实心过渡。
            translate([94,y-.1,76]) cube([12,16.2,47]);
        }
        // 仅顶端局部扩肩为一比一斜面，避开原整片大三角支架。
        hull(){
            translate([88,y,124]) cube([24,16,.2]);
            translate([72,y,140]) cube([56,16,.2]);
        }
        translate([72,y,140]) cube([56,16,5]);
    }
    // 跨梁均在原前梁之后的通透区上方，床面支撑有连续上升路线。
    difference(){
        union(){
            // 大跨位于无遮挡区，支撑可以从床面直接到横梁下方。
            for(x=[88,104]) translate([x,-41,140]) cube([8,82,5]);
            for(y=[-22,22]) translate([88,y-4,140]) cube([24,8,5]);
        }
        // 槽端离条带端至少四点三毫米，留连续边肉而非简单裁旧台。
        for(y=[-22,22]) slot([94,y,139],[106,y,139],3.4,7);
    }
}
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
module fused_fixed(){
    // 不调用旧fixed_frame，防止旧base与新一体件重复叠装。
    color("#929498") fused_base();
    // 原四根铜柱和M2.5薄台叠层保持，未增加装车紧固件类型。
    for(x=[-29,29]) for(y=[-43,43]){
        color("#c5a042") translate([x,y,0]) cylinder(d=7,h=pillar_height);
        color("silver"){
            translate([x,y,50]) cylinder(d=2.5,h=stud_length);
            translate([x,y,51.6]) difference(){cylinder(d=6,h=.55);cylinder(d=2.84,h=.6);}
            translate([x,y,52.15]) difference(){cylinder(d=5/cos(30),h=2,$fn=6);cylinder(d=2.5,h=2.1);}
        }
    }
    rear_hardware();
}
module fused_devices(){
    // 台肩外包络大于实际设备底部承托条带，黑圆柱不能当作已固定。
    color("#929498") camera_bracket();
    if(show_devices){
        // 黑色雷达是未选型的预算，不进入打印STL，也没有虚构设备专用螺钉。
        color("#222426") translate([fused_radar_x,0,145]) cylinder(d=65,h=40);
        color("#3d4856") translate([88,-32,20]) cube([30,64,40]);
        color("#58595b") translate([118,0,40]) rotate([0,90,0]) cylinder(d=18,h=4);
    }
}
// 默认可打开整车；打印入口显式先床内转九十度，与v7主底座相同。
if(v8_view=="print") translate([94,116,-50]) rotate([0,0,90]) fused_base();
if(v8_view=="single") color("#929498") fused_base();
if(v8_view=="assembly"){
    // 相机与小板托保持原位，关闭线束仅为更清晰的装配展示。
    if(show_chassis) chassis();
    fused_fixed();bucket();actuator();fused_devices();braces();board_assembly();
}
