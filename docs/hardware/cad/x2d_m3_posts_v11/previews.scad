// 视图只引用本版实际STL或正式参数模块，不修改打印件。
include <m3_posts.scad>
v11_view="none";
scene="samples";
// 样片布局为读图摆放，打印时仍按每件归零STL导入切片。
if(scene=="samples"){
    color("#dadcde") import("mount_coupon.stl");
    color("#dadcde") translate([90,8,0]) import("single_coupon.stl");
    color("#929498") translate([86,40,0]) import("clamp_outer.stl");
    color("#929498") translate([86,57,0]) import("clamp_inner.stl");
    // 每档展示两片，样座选档需两半同时入座试夹。
    for(i=[0:2]) for(j=[0:1]) color("#ef861e") translate([86+j*14,76+i*9,0])
        if(i==0) import("liner_m3_d5p1.stl");else if(i==1) import("liner_m3_d5p2.stl");else import("liner_m3_d5p3.stl");
}
// 整车仅按单段六十毫米假设展示，不证明实车是否叠柱或已固定下端。
if(scene=="assembly"){
    // 整车显示冻结STL的实际实体，避免原网格再布尔预览产生透明破面。
    chassis();copper_posts();top_metal();
    color("#929498") multmatrix([[0,1,0,-116],[-1,0,0,94],[0,0,1,32],[0,0,0,1]]) import("integrated_base.stl");
    color("#929498") render() camera_m3();
    m3_liners();upper_v11();
    color("#3d4856") translate([88,-32,20]) cube([30,64,40]);
}
