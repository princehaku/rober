"""加固盖复现。默认重验网格，更新查看件、数量、打印包和摘要，旧版只读。"""
from pathlib import Path
import argparse
import importlib.util
import shutil
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import trimesh

# 复用上一版白名单、端口扫掠、真实孔截面和合装逻辑，所有可写路径指向加固目录。
# 此处只改导入后模块的运行时变量，旧脚本及安装包不被覆盖。
ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'm3_40_cover'
spec = importlib.util.spec_from_file_location('single_cover', OLD / 'release.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.ROOT = ROOT
base.VIEW = ROOT / 'M3-40-braced-VIEW-ONLY.stl'
base.ZIP = ROOT / 'M3-40-braced-X2D-PETG.zip'
# 板卡和工具预算由冻结的上一版源文件独立导出，其余几何均使用本次源文件。
cad = base.cad


def export(path, mode, extra=()):
    # 同一套源文件只开启一个顶层输出。端口探针和板卡调用继承的原始入口。
    source = 'none' if mode in ('board', 'service') else mode
    cad(path, mode if source == 'none' else 'none', [*extra, '-D', f'braced_view="{source}"'])


base.cad = export
# 四个垫片以柱孔中心系定义，依次为中心 X、中心 Y、前后长度、左右宽度。
# 前方向的原车水平面较短，不能用后脚镜像替代前脚。
FEET = [(x, s*y, w, h) for s in (-1, 1) for x, y, w, h in [(37, 58, 10, 12), (-78, 56, 18, 16)]]


def render():
    # 车头向左，两个侧视图使用同一正交投影。灰色单件和装车两图直接读回导出 STL。
    for name, angles, target, distance, size in [
        # 第一张显示上版与新肋的位置差异，绿仅用于增强层次，不要求用户换色。
        ('compare', [90, 0, 180], [-4, 0, 58], 840, '1900,1040'),
        ('underside', [137, 0, 30], [0, 0, 70], 758, '1440,1060'),
        ('vehicle', [80, 0, 219], [0, 0, 43], 816, '1430,1050')]:
        export(ROOT / (name+'.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
               '--imgsize='+size, '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={distance}'])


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
        (y, x) for x, y in base.POSTS}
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


def clearance(main, body):
    # 保留全部厂家件。新肋的整体投影需绕开天线，且罩入时不压车体或轮胎。
    t = main.triangles
    low = t[t[:, :, 2].min(axis=1) < 39.999]
    # 各三角形须在通道同一侧，否则两侧顶点都合格的横跨薄片仍会挡住插头。
    assert abs(low[:, :, 1]).min() >= 31.999
    assert np.all((low[:, :, 1] > 0).all(axis=1) | (low[:, :, 1] < 0).all(axis=1))
    # 对低位几何做保守分区，车头天线在 X46 以外靠中，四个套管在更后方。
    lo, hi = body.triangles.min(axis=1), body.triangles.max(axis=1)
    for a in (-1, 1):
        # 统一左右两侧的外向坐标，包含轮胎、中心电路件、按钮及天线。
        z = hi[:, 2]
        far = hi[:, 1] if a > 0 else -lo[:, 1]
        # 检查落盖路径的最下位置。向上抬起时固定障碍与脚底的距离只会更大。
        assert z[(far >= 32-.001) & (lo[:, 0] < 44)].max() < .001
        assert z[far >= 47].max() < .001
        # 对前斜面越界部分固定横向最小距离，实际接近按控件法向另算。
        forward = low[low[:, :, 0].max(axis=1) >= 44]
        assert abs(forward[:, :, 1]).min() >= 47
        # 驱动支架和前后节点沿高度必须连续接入框内，排除仅靠可见接触的误判。
        for x, y in [(-106, 81), (87, 51), (37, 62.1), (-78, 62.1)]:
            start, end = base.COMMON.vertical_intervals(main, x, a*y)[0]
            # 原前后立杆下方应一直连到 Z1，而斜撑投影只需确认进入上梁。
            assert start < (1.001 if y == 62.1 else 32) and end >= 50
    # 工具沿斜面法向前上 18+18 mm 后水平抽出。半径 5 mm 是通道预算。
    controls = [(57.92, -28.20, -10.50), (57.92, -15.24, -10.50), (57.96, 0, -10.45), (59.38, 15.24, -9.04)]
    ends = [540252, 540798, 541344, 541982, 542898]
    # 先沿斜面法向进入车头前方空间，接着水平退出。工具只覆盖探杆，不含手柄。
    tool_gap = 100.
    for straight in [False, True]:
        mat = np.eye(3) if straight else np.array([[1, 0, 1], [0, 2**.5, 0], [1, 0, -1]])/2**.5
        for mesh in (body, main):
            # 转入工具轴坐标，逐面包围盒到直线的最小距离是保守下界。
            tri = mesh.triangles @ mat
            lower, upper = tri.min(axis=1), tri.max(axis=1)
            for i, c in enumerate(controls):
                p = (np.array(c) + ([18, 0, 18] if straight else [0, 0, 0])) @ mat
                zone = (upper[:, 0] >= p[0]-.01) & (lower[:, 0] <= p[0]+(95 if straight else 18*2**.5))
                if mesh is body:
                    # 只排除正在按压的目标，另三个控件及天线仍是实体障碍。
                    zone[ends[i]:ends[i+1]] = False
                if zone.any():
                    d = np.maximum(0, np.maximum(lower[zone]-p, p-upper[zone]))
                    tool_gap = min(tool_gap, np.linalg.norm(d[:, 1:], axis=1).min()-5)
    # 水平出口最高 Z14，相机占位从 Z25 开始。使用背部出线的相机还需另核。
    assert tool_gap > 3.19 and max(c[2] for c in controls)+18+5 < 14 < 25
    # 新低位三角形都在中心通道外。用旧版同一实网格的原始试片核对螺柱与工具井。
    for x, y in base.POSTS:
        # 孔的开口、挡台和工具井在新件实测，不能由旧件的通道通过反推。
        base.check_post(main, x, y)
        assert np.linalg.norm(low[:, :, :2] - [x, y], axis=2).min() > 3.099
    print('PASS sleeve, antenna, front controls, vertical install', tool_gap)
    return round(tool_gap, 3)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.build:
        # 单柱试件与上一版相同，保留原始字节，避免重复改型。
        export(ROOT/'cover.stl', 'print')
        shutil.copyfile(OLD/'post_sample.stl', ROOT/'post_sample.stl')
        # 针对输出的实际字节重新调用官方离线协议，缓存命中仍核角度和切片状态。
        base.v11.ROOT, base.v11.PARTS = ROOT, base.PARTS
        base.v11.slice_parts(['cover', 'post_sample'])
    # 复用单体、尺寸、切片散列和整车网格验证，输出始终限定在当前批次。
    main, sample = base.sliced_meshes()
    if args.preview:
        render()
    car = trimesh.load_mesh(ROOT.parents[2] / 'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    footprint(car, main)
    # 新网格逐面验证全部新肋都在通道以外，插头实测仍取决于线材与真实板位。
    tool = clearance(main, car)
    # 旧盖重做原柱套、插拔通道和机构验证。新增结构在上面单独核实与中央通道分离。
    old = trimesh.load_mesh(OLD/'cover.stl')
    old.apply_transform([[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]])
    checks = base.verify(old, sample, car)
    # 旧版核查只覆盖继承的孔台、电子件服务窗口和机构下界，不评价新肋强度。
    checks.update(old=section(old, [160, 1333.333, 266.667]), new=section(main, [190, 2816.886, 319.527]),
                  control_tool_min_gap_mm=tool, pads_center_and_size_mm=FEET)
    print('PASS sections', checks['old'], checks['new'])
    base.assembly(main, car)
    # 软垫是剪裁件，仅在图纸上表示，不生成需用硬质塑料打印的假垫片。
    base.pack()
    # 纸样额外放入根目录，不能被归入打印零件。重新核对压缩包 CRC 和纸样字节。
    with zipfile.ZipFile(base.ZIP, 'a') as archive:
        item = zipfile.ZipInfo('footprint.svg')
        item.create_system = 0
        archive.writestr(item, (ROOT/'footprint.svg').read_bytes(), zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(base.ZIP) as archive:
        assert len(archive.namelist()) == 22 and archive.testzip() is None
        assert archive.read('footprint.svg') == (ROOT/'footprint.svg').read_bytes()
    base.COMMON.save(ROOT/'verification.json', dict(checks=checks, view_sha256=base.v11.sha(base.VIEW),
                     zip_sha256=base.v11.sha(base.ZIP)))


if __name__ == '__main__':
    run()
