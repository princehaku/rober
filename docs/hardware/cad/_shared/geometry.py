"""M2.5 上盖、板框与套孔的公共几何核验。"""
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
# 厂家底盘四孔坐标由 mount_reference.json 和 DXF 交叉验证。
POSTS = [(x, y) for x in (-29, 29) for y in (-43, 43)]
# 原车四孔中心是原点，PCB 在车尾一侧。三组坐标均非手册给出的实测孔距。
# 两份交叉参考见 HOLE_REFERENCE，保留非对称坐标，不靠假定中心距验收。
CASES = {'demo': ([-47.5, -2.5], [-25, 25]), 'derived': ([-47.489287, -2.426639], [-24.988647, 24.951563]),
         'hand': ([-47.55, -2.45], [-24.95, 24.95])}
# 插头位置与插座不同。线头宽是自定服务预算，不能据此保证所有插头都能插入。
XPORT = [-13.67, -1.5, 7.72, 18.43]
WIDTH = [16, 7, 8, 9]
# 四个垫片以柱孔中心系定义，依次为中心 X、中心 Y、前后长度、左右宽度。
# 前方向的原车水平面较短，不能用后脚镜像替代前脚。
FEET = [(x, s*y, w, h) for s in (-1, 1) for x, y, w, h in [(37, 58, 10, 12), (-78, 56, 18, 16)]]


def vertical_intervals(mesh,x,y,zlo=0,zhi=200):
    # 只读射线返回真实实体区间，孔中心为空而孔周必须有承压材料。
    triangles=mesh.triangles
    # 使用独立三角面射线算法，检查不依赖缺失的可选空间索引库。
    point=np.array([x,y,zlo]);direction=np.array([0.,0.,1.])
    edge1=triangles[:,1]-triangles[:,0];edge2=triangles[:,2]-triangles[:,0]
    h=np.cross(np.broadcast_to(direction,edge2.shape),edge2);a=np.einsum('ij,ij->i',edge1,h)
    good=abs(a)>1e-9;f=np.zeros_like(a);f[good]=1/a[good]
    s=point-triangles[:,0];u=f*np.einsum('ij,ij->i',s,h)
    q=np.cross(s,edge1);v=f*q[:,2];t=f*np.einsum('ij,ij->i',edge2,q)
    hits=sorted(set(np.round(t[good&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>=0)]+zlo,5)))
    # 几何端面可能有重合三角片，合并后再配对内外表面。
    assert len(hits)%2==0,(x,y,hits)
    return [[max(a,zlo),min(b,zhi)] for a,b in zip(hits[::2],hits[1::2]) if b>zlo and a<zhi]


def empty(mesh, a, b):
    # 逐三角包围盒，只对通过的空域给结论。空域不跨板件内部，另用射线检查每处孔壁。
    tri = mesh.triangles
    # 逐轴同时重叠才认为可疑，边界刚好接触时另以承压平面射线核验。
    indices = ((tri.min(1) < b) & (tri.max(1) > a)).all(1)
    assert not indices.any(), (a, b, tri[indices][0] if indices.any() else '')


def closest(p, lines):
    # 以实际 STL 截线到杆中心的最短距离验槽，含端部弧形离散误差。
    a, b = lines[:, 0, :2], lines[:, 1, :2]
    d = b-a
    # 投影落在端点外时只能取端点。共点边也要处理，避免除零得到虚假通过。
    t = ((p-a)*d).sum(1)/np.maximum(1e-16, (d*d).sum(1))
    return np.linalg.norm(a+d*np.clip(t, 0, 1)[:, None]-p, axis=1).min()


def fasteners(frame):
    # 先装在框上再靠近上盖。顶部批杆及底部薄套筒都只能在预装阶段使用。
    # 正面盒按板角最靠近的器件分开，避免误将 HDMI 接地耳扩展至整个插座。
    boxes = [(-51, -21.94, -29.74, -5.4), (-51, 13.97, -43.34, 22.28), (-45.7, 21.5, -44.6, 22.6),
             (-39.6, 22, -6.4, 27.4), (-39.6, -27.4, -6.4, -22), (-2.7, 12.6, 0, 20.3),
             (-14, -22.1, -.99, -10.5), (-28, -10, -8, 10)]
    # 把 TF 插拔行程包含在背面矩形里，隔柱不得卡住抽卡路径。
    back = [(-12.3, -21.55, 37, -9.95), (-39.6, 22, -6.4, 27.4), (-39.6, -27.4, -6.4, -22),
            (-2.7, 12.6, 0, 20.3), (-42, -21.1, -38, -6)]
    # 圆柱到矩形最短距离，前面按头、垫片和工具三者最大直径，背面按隔柱外径。
    def gap(x, y, zones, radius):
        return min(np.hypot(max(a-x, x-c, 0), max(b-y, y-d, 0)) for a, b, c, d in zones) - radius

    lines = trimesh.intersections.mesh_plane(frame, [0, 0, 1], [0, 0, 9.3])
    result = {}
    for name, (xs, ys) in CASES.items():
        # 逐孔计算三项最窄余量，数值只对应各组给定孔心，不能移用到槽内任意位置。
        checks = []
        for x in xs:
            for y in ys:
                # 通过整片厚度，槽两侧均有不间断受压边，底面平垫跨槽。
                assert not vertical_intervals(frame, x, y)
                for side in (-1, 1):
                    for delta in (2.18, 3.22):
                        assert np.allclose(vertical_intervals(frame, x, y+side*delta), [[8, 11]])
                checks.append([closest([x, y], lines)-1.25, gap(x, y, boxes, 2.25), gap(x, y, back, 2.5)])
                # 螺母外接圆 <6 mm，外径 8 mm 的薄壁套筒从框下装拆，至 z8 截止。
                empty(frame, [x-4, y-4, -20], [x+4, y+4, 7.999])
        result[name] = np.round(np.min(checks, axis=0), 3).tolist()
        assert min(result[name]) > .25, result
    # 所有四角都检矩形的连续范围。圆弧槽内直段的四角到上下边计入多边形后仍有 0.248。
    for xc in [-47.5, -2.5]:
        for s in [-1, 1]:
            for dx in [-1, 1]:
                for y in [24.7, 25.1]:
                    assert closest([xc+dx, s*y], lines) > 1.498
            # 杆中心区域以外仍有余量，但不向头部、器件和实物公差推广。
            empty(frame, [xc-.99, s*24.9-1.44, 7], [xc+.99, s*24.9+1.44, 12])
    print('PASS M2.5 wall / head / spacer', result)
    return result


def area_in_box(triangles, lower, upper):
    # 整个矩形与平面三角形精确裁切，避免仅采四角漏掉孔、斜面和断口。
    area = 0.
    for polygon in triangles[:, :, :2]:
        # 先筛除完全分离的外壳三角片，精确裁切留给可能压住软垫的区域。
        if (polygon.max(0) < lower).any() or (polygon.min(0) > upper).any():
            continue
        for axis, delta, sign in [(0, lower[0], 1), (0, upper[0], -1), (1, lower[1], 1), (1, upper[1], -1)]:
            if not len(polygon):
                break
            # 每条边只在跨越裁剪边界时求交，保留正向半平面。
            clipped = []
            for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
                u, v = sign*(a[axis]-delta), sign*(b[axis]-delta)
                if u >= 0:
                    clipped.append(a)
                if (u >= 0) != (v >= 0):
                    # 用带符号距离插值，零距离顶点恰好落在矩形边上。
                    clipped.append(a + (b-a)*u/(u-v))
            polygon = clipped
        if len(polygon) >= 3:
            # 统一取非负面积，同一平面含有孔的区域不计入。
            x, y = np.array(polygon).T
            area += abs(x @ np.roll(y, 1) - y @ np.roll(x, 1))/2
    return area


def footprint(body, main):
    # 厂家车壳平面与中心电路板分组独立。只承认可确认的外壳上、下两面。
    t = body.triangles
    # 两个区间只对仓库内冻结厂家网格有效，后面的整车回读会再次逐面核对。
    shell = [t[278:684], t[35210:35616]]
    assert all(np.allclose(g[:, :, 2], z, atol=.001) for g, z in zip(shell, [0, -2]))
    contact = main.triangles[np.all(abs(main.triangles[:, :, 2]-1) < .001, axis=1)]
    # Z1 是名义软垫顶部。这里只证明有完整足印，机壳承压能力仍须实测。
    # 同时检查纸样投影，纸坐标向右、向下分别对应车体 -Y、-X。
    paper = ET.parse(ROOT / 'footprint.svg').getroot()
    assert paper.get('viewBox') == '0 0 210 297' and paper.get('width') == '210mm' and paper.get('height') == '297mm'
    boxes = {(float(r.get('x')), float(r.get('y')), float(r.get('width')), float(r.get('height')))
             for r in paper.iterfind('.//{*}rect') if r.get('class') == 'pad'}
    # 六毫米纸孔让开柱身，中心距保持不变，柱顶实际孔仍以网格检测为准。
    assert {(105-int(c.get('cx')), 130-int(c.get('cy'))) for c in paper.iterfind('.//{*}circle')} == {
        (y, x) for x, y in POSTS}
    for x, y, w, h in FEET:
        # 用两个对角点统一表达前后不同尺寸，避免对称复制使某片越过车头折边。
        a, b = np.array([x, y])-np.array([w, h])/2, np.array([x, y])+np.array([w, h])/2
        assert (105-b[1], 130-b[0], h, w) in boxes
        # 软垫区必须与上下壳面、脚底三面完整重合。外壳两面另加两毫米边界试探。
        assert abs(area_in_box(contact, a, b) - w*h) < .001
        for g in shell:
            assert abs(area_in_box(g, a-2, b+2) - (w+4)*(h+4)) < .001
    print('PASS full footprints, shell top and bottom, template', FEET)


def section(mesh, expect):
    # 只截 X60 单边纵梁。按实际 STL 的每段直线解析积分，不把斜撑计入梁截面。
    cuts, indices = trimesh.intersections.mesh_plane(mesh, [1, 0, 0], [60, 0, 0], return_faces=True)
    # 截线端点次序取决于三角剖分，正负号必须取自外法向，不能直接使用线段朝向。
    select = cuts[:, :, 1].min(axis=1) > 61.99
    # 保留单侧纵梁。前斜撑穿过截面时在更靠内的位置，单独排除。
    cuts = cuts[select]
    # 沿车宽从内到外累计上下边缘贡献，竖边在 dy 积分中贡献为零。
    sums = np.zeros(3)
    for (p, q), normal in zip(cuts, mesh.face_normals[indices[select]]):
        dy = abs(q[1]-p[1])*np.sign(normal[2])
        if abs(dy) < 1e-6:
            continue
        # 该断面是阶梯形，出现斜边时不能继续使用水平段积分公式。
        assert abs(q[2]-p[2]) < 1e-5
        z = p[2]
        sums += dy*np.array([z, z**2/2, z**3/3])
    area, first, second = sums*np.sign(sums[0])
    centroid = first/area
    inertia = second - first**2/area
    # 截面模量以形心到最远轮廓的距离为分母，不沿用原十毫米梁的半高。
    # 取上下两缘较小的几何模量。壁厚、打印方向和局部孔隙不在该模型内。
    modulus = inertia/abs(cuts[:, :, 2]-centroid).max()
    assert np.allclose([area, inertia, modulus], expect, atol=.005), (area, inertia, modulus)
    return dict(area_mm2=round(area, 3), Iy_mm4=round(inertia, 3), min_W_mm3=round(modulus, 3))


def rim(mesh, x, y, z, radius):
    # 截面最近边给任意角向柱身最小内径，不只取正交四点的名义半径。
    lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    # 取整圈内切距离，圆柱离散为六十四边形后不直接使用外接半径。
    d = closest([x, y], lines)
    assert radius-.01 < d < radius+.002, (x, y, z, d, radius)
    return d
