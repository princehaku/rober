// 只生成干涉检查网格，不能把这些实心运动包络用于打印。
// 取 V7 同一驱动源，保持丝杆轴为局部 Z，横轴为局部 X。
use <../../x2d_upright_v7/drive_v7.scad>
probe = "housing";
if(probe=="housing"){
    // 填满内部空腔，包含下铰、N20 机身、电机尾部和全部壳耳。
    // 柱面外接旋转附件，忽略内部齿廓，确保任意相位的外径均被覆盖。
    housing_solid();
    motor(0);
    translate([20,0,8]) cylinder(r=11.9/cos(180/96),h=6.2,$fn=96);
    for(x=[0,20]) translate([x,0,14]) cylinder(r=11/cos(180/96),h=4,$fn=96);
    // 中间轴和螺纹保守按外径填实，省去装配中不可见的牙型细分。
    translate([0,0,6]) cylinder(r=6/cos(180/64),h=68,$fn=64);
}
// 导杆随上销平移，夹耳处保留真实眼孔与轴向间隙。
if(probe=="slider") slider_envelope();
