// 只读实际导出网格；正式件坐标恢复由Python记录并传入。
include <m3_posts.scad>
v11_view="none";
actual_base="";
actual_camera="";
actual_liner="";
test="top";
rail_delta=0;
pole_d=post_af/cos(30);

module base_mesh(){import(actual_base);}
// 相机使用最终缩径孔STL，不能只检查源参数而漏掉残留球端盖。
module camera_mesh(){import(actual_camera);}
module rails(){
    // 外半夹固定，只移动内轨，按最坏方向检查托盘配合。
    for(s=[-1,1]) translate([0,s*rail_delta,lift]) if(s>0) v9_carrier_side();else mirror([0,1,0]) v9_carrier_side();
}
module liners_mesh(){
    // 实际D5.2半衬恢复到原Y43/Z22，再按四柱内外位置刚体复制。
    for(s=[-1,1]) for(x=[-29,29]) translate([0,0,lift])
        if(s>0){translate([x,0,0]) import(actual_liner);translate([x,86,0]) mirror([0,1,0]) import(actual_liner);}
        else{translate([x,0,0]) mirror([0,1,0]) import(actual_liner);translate([x,-86,0]) import(actual_liner);}
}
module pole_sweep(stud_d=3){
    // 模组从抬高四十毫米处竖直落入，柱障碍在相对坐标扫过负四十到零。
    for(x=[-29,29]) for(y=[-43,43]){
        translate([x,y,-40]) cylinder(d=pole_d,h=100,$fn=96);
        translate([x,y,20]) cylinder(d=stud_d,h=46,$fn=64);
    }
}
module top_tools(){
    // 套筒只在装斗前使用；外径八点六、内六角对边五点八是设计预算。
    for(x=[-29,29]) for(y=[-43,43]) translate([x,y,62+washer_h]) difference(){
        cylinder(d=tool_budget_d,h=25,$fn=64);
        translate([0,0,-.1]) cylinder(d=5.8/cos(30),h=3,$fn=6);
        translate([0,0,-.1]) cylinder(d=3.4,h=26,$fn=64);
    }
}
module ray_cone(){
    // 采用X118起始完整十八毫米方口包络，比圆口更保守。
    a=9+10*tan(35);b=9+10*tan(25);
    polyhedron(points=[[118,-9,31],[118,9,31],[118,9,49],[118,-9,49],[128,-a,40-b],[128,a,40-b],[128,a,40+b],[128,-a,40+b]],faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]);
}
// 承压只允许柱端Z60面接触，螺杆周围须为真实空孔。
if(test=="top") intersection(){base_mesh();copper_posts();}
// 平垫底面允许Z62接触，螺母不得卡在扩口或薄台上方。
if(test=="metal") intersection(){base_mesh();top_metal();}
// 套筒可接触平垫顶面，不能穿过工具井侧壁。
if(test=="tools") intersection(){top_tools();union(){base_mesh();top_metal();}}
// 竖直连续障碍扫掠比只看落座一帧更严格。
if(test=="drop") intersection(){pole_sweep();union(){base_mesh();rails();liners_mesh();translate([0,0,lift]) v9_post_hardware(.3);}}
// 四毫米假螺杆应撞两毫米薄台，确保大孔反例能被拒绝。
if(test=="unsafe_stud") intersection(){pole_sweep(4);base_mesh();}
// 衬片肩只在上下座面接触，不允许体积穿入夹座。
if(test=="liners") intersection(){liners_mesh();union(){base_mesh();rails();}}
// 圆包络包含所有正六角角向，空交集可覆盖未知柱身转角。
if(test=="pole_fit") intersection(){liners_mesh();pole_sweep();}
// 过粗柱包络必须真相撞，不能把所有尺寸都标成适配。
if(test=="unsafe_pole") intersection(){liners_mesh();for(x=[-29,29]) for(y=[-43,43]) translate([x,y,0]) cylinder(d=6.2,h=60,$fn=96);}
// 内轨单边移动与板托滑动、外夹间隙分开检查，避免双半夹等量移动假设。
if(test=="rail_tray") intersection(){rails();translate([0,0,lift]) v10_tray();}
if(test=="rail_outer") intersection(){rails();base_mesh();}
// 相机脚保持落车面，柱身须能通过支臂球端的全高度。
if(test=="camera_pole") intersection(){camera_mesh();pole_sweep();}
if(test=="camera_upper") intersection(){camera_mesh();union(){base_mesh();rails();liners_mesh();}}
// 增高后的前框仍不得进入原镜头完整近场口径预算。
if(test=="camera_fov") intersection(){ray_cone();base_mesh();}
if(test=="change_outside") difference(){
    // 四座外的实际对称差必须为空，不能误改转轴、梁和雷达门架。
    union(){difference(){base_mesh();translate([0,0,lift]) old_world_base();}difference(){translate([0,0,lift]) old_world_base();base_mesh();}}
    for(x=[-29,29]) for(y=[-43,43]) translate([x,y,59]) cylinder(d=12.4,h=12,$fn=64);
}
