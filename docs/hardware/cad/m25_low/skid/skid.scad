// 所有装配坐标均以车壳面为 Z0，负 X 为卸料侧。耳板在上盖打印变换之前并入。
// 尺寸依据 docs/vendor/bambu_x2d/FASTENER_REFERENCE.md，PETG 孔隙须以实打复核。
function skid_centres() = [[-109,24],[-103,9]];

// 把 XZ 轮廓向 Y 展开，左右镜像共享一张可平躺的打印件。
module skid_layer(a,b) {
    // 绕 X 旋转后挤出方向朝车内，基准面取离车心较远的一侧。
    translate([0,b,0]) rotate([90,0,0]) linear_extrude(height=b-a) children();
}
module skid_sides() {
    children();
    mirror([0,1,0]) children();
}
// 两个孔共用一套中心。上盖侧孔横向打印，试装前需检验实际圆度。
module skid_holes() {
    for(p=skid_centres()) translate(p) circle(d=3.5,$fn=48);
}
module skid_mount() {
    union() {
        children();
        // 竖板在 Z40 处与现有后叉梁相交，向前展开根部以抵抗侧脚产生的力矩。
        // 侧板内面在 |Y|88.5，螺母朝内，从尾部装夹，避免向内侵入斜撑。
        skid_sides() skid_layer(88.5,94) difference() {
            polygon([[-115,42],[-115,21],[-109,3],[-97,3],[-97,29],[-94,34],[-94,42]]);
            skid_holes();
        }
    }
}

// 以左、右边杆分担竖向支反力，腰梁缩短无侧向支撑的细长段。
// 下脚用双向圆弧过渡，可减轻刮碰但不能作为越障轮。
module skid_beam(p,q,d) {
    hull() for(v=[p,q]) translate(v) circle(d=d,$fn=32);
}
module skid_profile() {
    difference() {
        union() {
            // 两片压紧区连成整块，保留七毫米外径平垫的完整座面。
            hull() for(p=skid_centres()) translate(p) circle(d=11,$fn=48);
            // 两条纵梁避开轮毂外侧，脚底在空车名义地面上方约四毫米。
            skid_beam([-109,24],[-127,-81.52],4.8);
            skid_beam([-103,9],[-123,-81.52],4.8);
            skid_beam([-118,-28],[-111.2,-28],4);
            skid_beam([-127,-81.52],[-123,-81.52],6);
        }
        skid_holes();
    }
}

// 用满径光杆估计螺纹段体积。内六角深度仅为配图，实重须复称。
// 顺序沿 +Y 依次为普通螺母、平垫、耳板、脚、平垫、螺钉头。
module skid_fasteners() {
    skid_sides() for(p=skid_centres()) translate([p.x,0,p.y]) {
        // 头下至尖端名义长十六毫米，额外五丝与螺头相交，消除重合面。
        skid_layer(83.55,99.6) circle(d=3,$fn=48);
        difference() {
            skid_layer(99.55,102.55) circle(d=5.68,$fn=48);
            skid_layer(101.05,103) circle(d=2.5/cos(30),$fn=6);
        }
        // 示意模型用标准螺母和平垫最大厚度，压紧后的预紧力未知。
        skid_layer(85.55,87.95) circle(d=5.5/cos(30),$fn=6);
        for(y=[87.95,99]) skid_layer(y,y+.55) difference() {
            circle(d=7,$fn=48);
            circle(d=3.2,$fn=48);
        }
    }
}
// 双脚为一套独立装配体，和上盖共用接触面，禁止把整车合并后直接切片。
module skid_world() {
    skid_sides() skid_layer(94,99) skid_profile();
}
module skid_pair() {
    // 仅绿色部分需要打印，灰色紧固件由已有 M3 类别补足。
    color("#208452") skid_world();
    color("#a6aaad") skid_fasteners();
}
// 独立导出视图。打印单件数量为二，沿厚度镜像仍能套入同样的孔组。
skid_view="pair";
if(skid_view=="pair") skid_pair();
if(skid_view=="world") skid_world();
if(skid_view=="hardware") skid_fasteners();
if(skid_view=="skid") linear_extrude(height=5) translate([130,84.52]) skid_profile();
if(skid_view=="ears") skid_mount();
