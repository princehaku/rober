"""Zero 3 固定框。默认验收并重写纸样、整车、说明、安装包与报告，旧目录保持只读。"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import trimesh
from PIL import Image

# 固定原上盖和整车面序，防止新小框套到错误的夹轨版或 60 mm 原型上。
ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'm3_40_braced'
spec = importlib.util.spec_from_file_location('braced', OLD / 'release.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
base = old.base
v11 = base.v11
VIEW = ROOT/'M3-40-opi-VIEW-ONLY.stl'
ZIP = ROOT/'M3-40-opi-X2D-PETG.zip'
# 原车四孔中心是原点，PCB 在车尾一侧。三组坐标均非手册给出的实测孔距。
# 两份交叉参考见 HOLE_REFERENCE，保留非对称坐标，不靠假定中心距验收。
CASES = {'demo': ([-47.5, -2.5], [-25, 25]), 'derived': ([-47.489287, -2.426639], [-24.988647, 24.951563]),
         'hand': ([-47.55, -2.45], [-24.95, 24.95])}
# 插头位置与插座不同。线头宽是自定服务预算，不能据此保证所有插头都能插入。
XPORT = [-13.67, -1.5, 7.72, 18.43]
WIDTH = [16, 7, 8, 9]


def cad(file, mode, flags=()):
    # 只向本目录和临时目录输出，新模型与上盖、机身和电路件使用独立开关。
    # 二进制 STL 保留圆弧离散坐标，文字模式的低精度可能影响余隙结果。
    args = ['--export-format', 'binstl'] if file.suffix == '.stl' else []
    log = subprocess.run([v11.EXE, '-o', str(file), *args, *flags, '-D', f'opi_view="{mode}"',
                          str(ROOT/'opi.scad')], check=True, capture_output=True, timeout=240)
    # 不少布尔问题仍能写出网格并返回零退出码，因此同步读取几何内核的警告。
    assert all(x not in log.stderr for x in [b'ERROR:', b'EXPORT-WARNING', b'not a valid 2-manifold']), log.stderr[-500:]


def preview():
    # 单件图红绿圈随槽口定位。两张合装图截去上框，让真实的四个沿 X 穿带孔可见。
    for name, angles, target, dist in [('slots', [45, 0, -68], [-9, 0, 12], 245),
                                       ('fit', [31, 0, -106], [-8, 0, 17], 295),
                                       ('detail', [43, 0, -105], [-16, 0, 9], 340)]:
        cad(ROOT/(name+'.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
            '--imgsize=1450,1000', '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={dist}'])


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
                assert not base.COMMON.vertical_intervals(frame, x, y)
                for side in (-1, 1):
                    for delta in (2.18, 3.22):
                        assert np.allclose(base.COMMON.vertical_intervals(frame, x, y+side*delta), [[8, 11]])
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


def retention(frame, cover, ties):
    # 真实网格检查四处穿带孔的开口和直推路径。盖倒置、板先紧固，扎带不预先闭合。
    # 斜撑与带头分区，最接近套筒的突出挡环只在 z8..10 或 z15..17。
    # 原车正左、正右同一套扎带方向定义，分别在四根套脚验证。
    radial = []
    for x, y in base.POSTS:
        base.check_post(cover, x, y)
        # Ø16 挡环是装配路径上最大外径，直推至目标高度尚未到 z33 处扩根。
        for z in [8.2, 10.6, 12.5, 15.5, 16.8]:
            radial.append(closest([x, y], trimesh.intersections.mesh_plane(frame, [0, 0, 1], [0, 0, z]))-8)
        s = np.sign(y)
        # 在孔两端和中段沿 Z 扫描，孔道上下必须仍有实物顶底，防止导出缺面。
        for dx in [-5.45, 0, 5.45]:
            # 扎带厚 1，孔宽 2.1，在带宽、高度各留 0.55 和 0.30 的单边余量。
            for yy in [31.1, 32.05, 33.0]:
                assert np.allclose(base.COMMON.vertical_intervals(frame, x+dx, s*yy), [[8, 10.4], [14.6, 17]])
        empty(frame, [x-9, s*32.05-1, 10.41], [x+9, s*32.05+1, 14.59])
        # 靠 X 中央的锁扣避开挡环。用逐面下界检查套筒附近全部带身而非只查路径顶点。
        # 挡环上方和下方仅锁头有实体，因此另以 8 mm 半径筛查。
        # 采样高度刻意避开挡环和锁头的共面边界，避免数值噪声。
        for z, r in [(9.65, 8), (11.4, 7), (13.1, 7), (15.5, 8)]:
            cut = trimesh.intersections.mesh_plane(ties, [0, 0, 1], [0, 0, z])
            assert closest([x, y], cut) > r+.1
        # 实际挡环截面在上下边界内外和槽中均采样，不能只按名义套筒外径计算。
        for z, d in [(9.6, 16), (12.5, 14), (16.5, 16)]:
            cut = trimesh.intersections.mesh_plane(cover, [0, 0, 1], [0, 0, z])
            edge = np.linalg.norm(cut[:, 0, :2]-[x, y], axis=1)
            assert abs(edge[edge < 9].max()*2-d) < .02
    assert min(radial) > .34
    print('PASS four channels and ring gap', round(min(radial), 4))
    return round(min(radial), 4)


def service(frame, cover, hardware, chassis):
    # 四口服务通道按沿 X 直拔 130 mm 的完整外包络。握持只包含窄工具。
    # 这里的厚度、隔柱、双平垫与螺钉长度属于采购设计输入，须实量。
    floor = 16.5
    tip = floor + np.array([1.2, 1.6]) + .5 - 14
    assert np.allclose(tip, [4.2, 4.6])
    # 只在新增几何区域统计最高原车表面。全车最高点是更前方的天线。
    lo, hi = chassis.triangles.min(1), chassis.triangles.max(1)
    cell = (lo[:, 0] <= 43) & (hi[:, 0] >= -55) & (lo[:, 1] <= 51) & (hi[:, 1] >= -51)
    top = hi[cell, 2].max()
    assert top < 2.001
    # 左右两条穿带均高于原壳和 PCB。扣头朝两柱中间，绝不从挡环上方强推。
    # 天线在 X46 以外，控件底座向车内伸出但在 Z−5 以下，真车线束高度不在厂家网格内。
    assert hardware.bounds[1, 0] < 43 and frame.bounds[1, 0] < 43
    assert chassis.triangles[542898:544874, :, 0].min() > 46
    assert chassis.triangles[540252:542898, :, 2].max() < -5
    # 螺尖和插头上沿同时作为实导尺寸锚点，防止合装时漏掉垫片高度。
    assert np.allclose(hardware.bounds[:, 2], [4.6, 33.5], atol=.001)
    # 原盖斜肋从 |Y|47.5 起，框上耳不超 |Y|37，带身靠外半圈局部另验净空。
    for x, y in base.POSTS:
        # 交叉近柱间的带扣投影不与其它构件相交。上盖低处最外侧另有车头斜撑。
        a = x - np.sign(x)*10.85
        b = y - np.sign(y)*4
        for m in [frame, cover]:
            empty(m, [a-2.5, b-3, 9.4], [a+2.5, b+3, 15.6])
        # 带身上最外缘约 |Y|51.15。扣和环在四个既有束线槽内。
        outside = 1 if y > 0 else -1
        t = cover.triangles
        local = t[(t[:, :, 2].min(1) < 15) & (t[:, :, 2].max(1) > 10) &
                  (t[:, :, 0].min(1) < x+8.3) & (t[:, :, 0].max(1) > x-8.3)]
        # 排除柱套自身后，按投影到外侧的最内壁约束剩余斜筋。
        remote = local[(local[:, :, 1]*outside).max(1) > 51.01]
        # 斜撑三角形跨过多个高度，须在带宽两端截断再验证。未裁剪的 AABB 会把高处
        # 斜撑向内侧的顶点错误地计入低位环槽，凸多边形的极值必在原顶点或截点。
        for tri in remote:
            points = [p for p in tri if 10 <= p[2] <= 15]
            for a, b in zip(tri, np.roll(tri, 1, axis=0)):
                for z in (10, 15):
                    if (a[2]-z)*(b[2]-z) < 0:
                        points.append(a+(b-a)*(z-a[2])/(b[2]-a[2]))
            # 在截出的多边形边界上取相对套筒轴心的最短距离。最近处常在 Z15 的斜边。
            # 所有点都在柱外侧同一半平面，故原点不在投影内部。
            assert min(p[1]*outside for p in points) > 43
            edges = np.array([(u, v) for u in points for v in points])
            assert closest([x, y], edges) > 8.2
    # 框和扎带以上的板件均在 |Y|27.5 以内。上盖、轮胎和原车电子部件均实读。
    empty(cover, [-55, -28, 0], [40, 28, 39.99])
    # 横梁从 Z8 到 Z11，卡片抽出预算从 Z13 起，两者不能同时占据一个空间。
    empty(frame, [-12.3, -21.55, 13], [37, -9.95, 16.4])
    for mesh in [frame, cover, chassis]:
        empty(mesh, [-212, -23, 15], [-51, 23, 38.5])
        empty(mesh, [-28, -10, 32.2], [-8, 10, 39.99])
    # 相邻线头均按半宽相加，间隔最小的一组仍须以实际护套核对。
    gaps = np.diff(XPORT)-np.convolve(WIDTH, [.5, .5], 'valid')
    assert min(gaps) > .65
    # 预留 5 mm 卡扣工具通道，板底焊脚及定位柱保守最低 Z13。
    # 装车后束带仍可能上下滑移，分别按两处配合最不利叠加检查。
    play = (5-3.6 + 4.2-3.6)/2
    assert 40-38.5-play > .49 and min(tip)-top-play > 1.19
    # 原翻斗、主框和执行器未变化，沿用解析运动下界并核查最高操作位。
    motion = base.V10.motion_and_chassis()['moving_continuous_lower_z_mm']-10
    assert motion > 42.69 > 38.5+play
    print('PASS rear plugs, TF, heat, chassis, movement', gaps, 'tip clearance', tip-top)
    return dict(plug_gaps_mm=gaps.round(3).tolist(), chassis_top_mm=round(top, 3),
                tip_nominal_gap_mm=(tip-top).round(3).tolist(), axial_play_estimate_mm=round(play, 3),
                movement_min_z_mm=round(motion, 3), latch_tool_ceiling_mm=38.5)


def assembly(cover, frame, hardware, chassis):
    # 冻结整车查看件的二进制三角面序，剔除四个旧插头和最后的板卡占位。
    # 执行器、斗、摄像头、原厂天线、加固盖与四柱紧固组保持不动。
    path = OLD/'M3-40-braced-VIEW-ONLY.stl'
    assert v11.sha(path) == '0472e5368d4fd0592860d42ef8c362286169d3853965590e911944b543260812'
    old_mesh = trimesh.load_mesh(path, process=False)
    z = -chassis.bounds[0, 2]
    # 将车轮落地零位转回盖的车壳零位，比较底盘及原版上盖的真实位置。
    triangles = old_mesh.triangles-[0, 0, z]
    assert len(triangles) == 612820 and np.allclose(triangles[:546006], chassis.triangles, atol=.001)
    assert np.allclose(triangles[612476-len(cover.faces):612476], cover.triangles, atol=.001)
    for start, end, low, high in [(546826, 548402, [-95.8, -27, 18], [-50, 26.5, 33]),
                                   (612476, 612820, [-52, -27.5, 13.5], [0, 27.5, 32.6])]:
        # 先核实待删组的外界限，防止误把后铰或铜柱混进替换区。
        cut = triangles[start:end]
        assert np.allclose(cut.min((0, 1)), low, atol=.03) and np.allclose(cut.max((0, 1)), high, atol=.03)
    # 切分处紧邻车载相机和翻斗后铰，两个分界都必须按原始面序恢复。
    keep = np.concatenate([old_mesh.faces[:546826], old_mesh.faces[548402:612476]])
    rest = trimesh.Trimesh(vertices=old_mesh.vertices, faces=keep, process=False)
    # 装配件包含多壳电子件、扎带、五金和塑件，零位取轮胎最低点。
    overlay = trimesh.util.concatenate([frame, hardware]).apply_translation([0, 0, z])
    out = trimesh.util.concatenate([rest, overlay])
    VIEW.write_bytes(b'WAVE ROVER Orange Pi Zero 3 | VIEW ONLY | NOT FOR PRINTING'.ljust(80)+out.export(file_type='stl')[80:])
    # 查看件只要求分组、标高、三角面读回一致，不将整车多壳误称单个印件。
    actual = trimesh.load_mesh(VIEW, process=False)
    assert abs(actual.bounds[0, 2]) < .001 and np.allclose(actual.triangles, out.triangles, atol=.001)
    print('PASS vehicle', len(actual.faces))


def verify():
    # 不作网格修补，检查实切字节、单体、孔槽及完整印件数量。
    # 若记录与现有印件不同，必须重新切片，不能只修改预计克数。
    record = base.read(ROOT/'slicing.json')['parts']['opi_frame']['record']
    src = ROOT/'opi_frame.stl'
    assert record['stl_sha256'] == v11.sha(src) and not record['warning_message']
    frame = trimesh.load_mesh(src)
    assert frame.is_volume and frame.is_watertight and base.MESH.components(frame) == 1
    assert np.allclose(frame.extents, [88, 73.43518, 9], atol=.001) and frame.bounds[0, 2] == 0
    print('PASS one solid', frame.extents.round(3), len(frame.faces), record['mass']['total_g'])
    # 平移计入耳座凸起，Y0 与包围盒边界存在约 0.282 mm 圆弧偏差。
    frame.apply_translation([-53.5, -37, 8])
    # 盖按已交付的实切姿态还原，厂家底盘保持三角顺序用于检查天线及控制区。
    cover = trimesh.load_mesh(OLD/'cover.stl')
    cover.apply_transform([[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]])
    chassis = trimesh.load_mesh(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    chassis.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    with tempfile.TemporaryDirectory() as directory:
        # 电子件和束带仅作验装参照，不输出独立可打印附件。
        def part(name):
            path = Path(directory)/(name+'.stl')
            cad(path, name)
            return trimesh.load_mesh(path)
        details = dict(wall_head_spacer_min_mm=fasteners(frame), ring_radial_gap_mm=retention(frame, cover, part('ties')))
        hardware = part('hardware')
    details.update(service(frame, cover, hardware, chassis))
    assembly(cover, frame, hardware, chassis)
    return record, details


def pack(record):
    # 历史包已实切，按摘要固定安装清单与整车版次，旧上盖等 19 类均保留。
    frozen = OLD/'M3-40-braced-X2D-PETG.zip'
    assert v11.sha(frozen) == '6118f2a10682d36db58399a55b9916e27f2849aa2d18c6b3493feb06b640936e'
    with zipfile.ZipFile(frozen) as src:
        files = {k: src.read(k) for k in src.namelist()}
    q = json.loads(files['print_quantities.json'])
    path = '01_parts/opi_frame.stl'
    files[path] = (ROOT/'opi_frame.stl').read_bytes()
    # 增加唯一装机件，试装成功后继续使用，不再复制相同试件。
    q['parts'].append(dict(id='opi_frame', path=path, quantity=1, kind='装机', PETG_color='橙色',
                           sha256=record['stl_sha256'], size_mm=[88, 73.435, 9]))
    for k in ['STL_types', 'distinct_installed_types', 'total_entities']:
        q[k] += 1
    # 最终重量包括外沿和支撑，另列模型质量避免把拆除的支撑计入整车。
    for k, mass in q['installed_estimates_g'].items():
        q['installed_estimates_g'][k] = round(mass+record['mass'][k], 3)
    assert len(q['parts']) == 20 and sum(r['quantity'] for r in q['parts']) == 17
    assert len([r for r in q['parts'] if r['quantity']]) == 14
    v11.save('print_quantities.json', q)
    # 纸样按实际比例校验槽中心，文件读回后再核四个可用框，避免左右镜像错位。
    paper = ET.parse(ROOT/'board-fit.svg').getroot()
    assert (paper.get('width'), paper.get('height'), paper.get('viewBox')) == ('210mm', '297mm', '0 0 210 297')
    for kind, w, h in [('slot', 5.4, 3.4), ('safe', 2, .4)]:
        marks = [r for r in paper.iterfind('.//{*}rect') if r.get('class') == kind]
        assert len(marks) == 4
        centers = {(round(float(r.get('x'))-130+w/2, 2), round(98-float(r.get('y'))-h/2, 2)) for r in marks}
        assert centers == {(x, y) for x in [-47.5, -2.5] for y in [-24.9, 24.9]}
        assert all(float(r.get('width')) == w and float(r.get('height')) == h for r in marks)
    # 两张图随包给出孔位和锁头姿态，避免代打误把整车查看件打印。
    for name in ['slots.png', 'fit.png', 'detail.png']:
        with Image.open(ROOT/name) as im:
            assert im.size == (1450, 1000)
            im.verify()
    for name in ['board-fit.svg', 'print_quantities.json', 'PRINT_GUIDE.txt', 'slots.png', 'fit.png']:
        files[name] = (ROOT/name).read_bytes()
    # 逐个写入上版冻结清单和本版更新文件，不遍历工作目录，避免混入杂项。
    with zipfile.ZipFile(ZIP, 'w') as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 0
            archive.writestr(info, data, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(ZIP) as archive:
        # CRC、逐件字节、装机总数三者均须一致，冻结网格与新增小框不得同名覆盖。
        assert archive.testzip() is None and len(archive.namelist()) == 26
        assert all(archive.read(k) == v for k, v in files.items())
        assert {k for k in files if k.endswith('.stl')} == {r['path'] for r in q['parts']}
        assert all(hashlib.sha256(files[r['path']]).hexdigest() == r['sha256'] for r in q['parts'])
    print('PASS ZIP 14 types 17 installed + 6 coupons', q['installed_estimates_g'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    # 所有可写配置显式改至新目录，旧脚本仅借用哈希、工具调用和几何验证。
    v11.ROOT, v11.PARTS = ROOT, {'opi_frame': None}
    if args.build:
        cad(ROOT/'opi_frame.stl', 'print')
        v11.slice_parts(['opi_frame'])
    # 剖视与示意读取实导网格，预览前必须已经有本版本的新小框。
    if args.preview:
        preview()
    record, checks = verify()
    pack(record)
    # 输出只含三维几何、测算边界和字节验证。扎带松弛、线材及实车仍待试配。
    v11.save('verification.json', dict(checks=checks, view_sha256=v11.sha(VIEW),
                                      zip_sha256=v11.sha(ZIP), frame_sha256=record['stl_sha256']))
