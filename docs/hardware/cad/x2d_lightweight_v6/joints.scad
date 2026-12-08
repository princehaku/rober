// 所有尺寸是PETG试配预算，标准件上限来自FASTENER_REFERENCE。
// 该文件只定义打印套与可拆母帽，不增加五金SKU。
// 轴向为Y，正侧后轴参考坐标沿用总装。
module yc(y,h,d,n=48){translate([0,y,0]) rotate([-90,0,0]) cylinder(d=d,h=h,$fn=n);}
// 后筒先从外侧穿动眼，再装内帽，避免一体双法兰卡在闭孔外。
module rear_barrel(){difference(){
    union(){yc(78.75,6.5,8);yc(85.25,2.75,12,8);yc(75.75,3,6,6);}
    yc(74,16,3.4);
}}
// 帽的端面环压在八毫米筒上，小六角只承担防转路径。
// 六角六点三是外接径，与普通母对边五点八的窝分开。
module rear_nut_cap(){difference(){
    union(){yc(74.45,4.3,11.4);yc(72.65,1.8,11.4);}
    yc(72,8,3.4);yc(75.45,3.4,6.3,6);
    yc(72.5,1.4,5.8/cos(30),6);yc(73.8,.65,7.3);
    // 平垫比母窝大，必须留真实侧装槽，不能把垫封在窝后。
    translate([-15,73.8,-3.65]) cube([15,.65,7.3]);
}}
// 上下套肩占在叉内间隙中，不额外叠到二十一或二十三总跨之外。
// 运动眼只压套外圆，固定耳夹住套两端，保留轴向跑隙。
module hinge_sleeve(length=13){difference(){
    union(){yc(-length/2,length,6);yc(-length/2,.5,9);}
    yc(-length/2-.1,length+.2,3.4);
}}
// 活动眼单独定义供总成和真实配合检查共用，避免验证沿用旧半径。
module moving_drive_eye(width=13.6){difference(){
    yc(-width/2,width,17);yc(-width/2-.1,width+.2,6.4);
}}
// 第一母部分捕获，第二母外露；工具无需夹住薄的第一母。
// 垫片从负X侧滑入，然后才装第一母和螺杆。
module nut_collar_solid(face){yc(face,1.8,10);}
module nut_collar_cut(face){
    yc(face,.65,7.3);yc(face+.45,1.5,5.8/cos(30),6);
    translate([-15,face,-3.65]) cube([15,.65,7.3]);
}
