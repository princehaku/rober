// 以正式STL逆回世界坐标后取交，避免重复重算一体件大并集。
include <integrated_base.scad>
v9_view="none";
probe="cables";
actual_mesh_path="";
delta=0;
// 验证入口提供从推荐制造姿态还原的临时世界网格。
module fixed_mesh(){import(actual_mesh_path);}
module inner_pair(){v9_carrier_side();mirror([0,1,0]) v9_carrier_side();}
module outer_liners(){for(s=[-1,1]) for(x=[-29,29]) if(s>0) translate([x,delta,0]) v_liner();else mirror([0,1,0]) translate([x,delta,0]) v_liner();}
module loose_assembly(){fixed_mesh();inner_pair();all_liners();v9_post_hardware(.3);}
// 落柱采用固定裸柱的精确竖向扫掠，不以几个终态截图代替路径。
module poles_sweep(){for(x=[-29,29]) for(y=[-43,43]){
    // 初始整体抬38，最低内承轨Z18因此高过55毫米裸柱尖。
    translate([x,y,-38]) cylinder(d=7,h=87.999,$fn=72);
    translate([x,y,12]) cylinder(d=2.5,h=43,$fn=48);
}}
module nut_sweep(){for(x=[-29,29]) for(dx=[-9,9]) hull(){
    // 螺母先从内侧压入内轨捕获窝，不能先被铜柱或PCB挡住。
    translate([x+dx,40.9-nut_h,27]) rotate([-90,0,0]) m3_nut("post_clamps");
    translate([x+dx,32.9-nut_h,27]) rotate([-90,0,0]) m3_nut("post_clamps");
}}
module bolt_sweep(){for(s=[-1,1]) for(x=[-29,29]) for(dx=[-9,9]){
    // 杆与头分别取轴向凸扫掠，防止整体凸包虚构锥形粗杆。
    hull(){for(d=[0,20]) translate([x+dx,s*(53+washer_h+d),27]) rotate([s>0?90:-90,0,0]) m3_shaft("post_clamps");}
    hull(){for(d=[0,20]) translate([x+dx,s*(53+washer_h+d),27]) rotate([s>0?-90:90,0,0]) m3_head();}
}}
module tools(){for(s=[-1,1]) for(x=[-29,29]) for(dx=[-9,9])
    // 二十毫米轴预算不代表螺丝刀整个手柄已被实物验证。
    translate([x+dx,s*(56+washer_h),27]) rotate([s>0?-90:90,0,0]) cylinder(d=8,h=20,$fn=48);
}
if(probe=="cables") intersection(){fixed_mesh();v9_cables();}
if(probe=="ties") intersection(){fixed_mesh();v9_ties();}
if(probe=="ties_to_cables") intersection(){v9_cables();v9_ties();}
// 相机与插头保持原预算，包含原机壳、臂和完整近口径光锥。
if(probe=="camera") intersection(){fixed_mesh();union(){camera_bracket();translate([88,-32,20]) cube([30,64,40]);}}
if(probe=="plugs") intersection(){fixed_mesh();connector_budgets();}
if(probe=="tools") intersection(){union(){fixed_mesh();inner_pair();v9_cables();}tools();}
if(probe=="bolts") intersection(){union(){fixed_mesh();inner_pair();}bolt_sweep();}
if(probe=="nuts") intersection(){v9_carrier_side();nut_sweep();}
if(probe=="outer_liners") intersection(){fixed_mesh();outer_liners();}
if(probe=="carrier") intersection(){fixed_mesh();translate([0,delta,0]) v9_carrier_side();}
// 正式7毫米柱路径须通过，10毫米超规格柱用于必须失败的负对照。
if(probe=="drop") intersection(){loose_assembly();poles_sweep();}
if(probe=="final_hardware") intersection(){union(){fixed_mesh();inner_pair();}v9_post_hardware();}
// 柱圈7毫米以上仅模型预算，实际截面与四柱中心距还须先试装。
if(probe=="unsafe_drop") intersection(){loose_assembly();for(x=[-29,29]) for(y=[-43,43]) translate([x,y,20]) cylinder(d=10,h=13);}
