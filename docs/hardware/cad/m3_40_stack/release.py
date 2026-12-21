"""三段导套。默认从实切件复核，更新整车查看件、数量、压缩包及报告，不向设备下发。"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import trimesh
from PIL import Image

# 复用上一版板孔、厂家壳面裁切、轮胎和工具探针算法。旧目录只读。
ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent/'m3_40_opi'
spec = importlib.util.spec_from_file_location('previous_frame', PREV/'release.py')
opi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(opi)
braced, base, v11 = opi.old, opi.base, opi.v11
# 所有切片记录和纸样入口定向到新目录，禁止覆盖前三版。
braced.ROOT = v11.ROOT = ROOT
VIEW = ROOT/'M3-40-stack-VIEW-ONLY.stl'
ZIP = ROOT/'M3-40-stack-X2D-PETG.zip'
# 数量为零表示随包但不装车的样柱。其余三类零件都与历史套筒不通用。
PARTS = {'bottom': (2, '绿色', [78, 14, 8]), 'middle': (1, '橙色', [89.5, 100, 9]),
         'upper': (1, '灰色', [188, 244, 134]), 'coupon': (0, '白色', [22, 22, 32])}
v11.PARTS = PARTS
# 第一张图按三段沿同一轴拔出，仅截取灰色上盖中央。第二张仅去上框，实际位置不变。
SHOTS = [('exploded', [69, 0, -118], [-9, -28, 70], 505), ('assembled', [61, 0, -114], [-9, 0, 15], 338),
         ('middle_view', [44, 0, -106], [-9, 0, 12], 261)]


def cad(file, name, options=()):
    # 每次只开一个分组。板与软环始终留在查看件，不能冒充 PETG。
    # 二进制减少柱孔边界被截断的风险，三张 PNG 只用正交投影。
    flags = ['--export-format', 'binstl'] if file.suffix == '.stl' else []
    p = subprocess.run([v11.EXE, *flags, '-o', str(file), *options, '-D', f'stack_view="{name}"',
                        str(ROOT/'stack.scad')], capture_output=True, timeout=260, check=True)
    # 导出工具有时写出失效网格仍返回零，必须同时核对模型和内核错误。
    assert not any(s in p.stderr for s in [b'ERROR:', b'EXPORT-WARNING', b'not a valid 2-manifold']), p.stderr[-1000:]


def mesh_set():
    # 将各自平放的切片网格恢复到统一装车坐标。底条复制两次，方向完全相同。
    records = base.read(ROOT/'slicing.json')['parts']
    meshes = {}
    # 核实切片输入和真实 STL 是同一版，外形正确但摘要不同也必须重切。
    for name, (_, _, size) in PARTS.items():
        path, rec = ROOT/(name+'.stl'), records[name]['record']
        m = trimesh.load_mesh(path)
        assert rec['stl_sha256'] == v11.sha(path) and not rec['warning_message']
        # 所有用于打印的单件均不能有浮岛、开口或多个不接触的壳体。
        assert m.is_volume and m.is_watertight and base.MESH.components(m) == 1
        assert np.allclose(m.bounds, [[0, 0, 0], size], atol=.001)
        print('PASS solid', name, len(m.faces), size, round(rec['mass']['total_g'], 4), 'g')
        meshes[name] = m
    # 中圈顶面为 Z17，底面 Z8。样柱截去的下段未混入下条和中段。
    rails = [meshes['bottom'].copy().apply_translation([-39, y-7, 0]) for y in (-43, 43)]
    # 上盖 X、Y 在打印时旋转过 90 度，柱脚和板架则只做平移。
    upper = meshes['upper'].apply_transform([[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]])
    return rails, meshes['middle'].apply_translation([-53.5, -50, 8]), upper, meshes['coupon'].apply_translation([-11, -11, 18])


def verify_foundation(rails, car):
    # 厂家独立中央板可能与车壳共面。只允许支承于已知壳面上、下两层均完整的区域。
    shell = [car.triangles[278:684], car.triangles[35210:35616]]
    # 额外保存各条真实接触面积，壳面硬度及平面度仍须实测。
    footprints = []
    for rail, y in zip(rails, (-43, 43)):
        contact = rail.triangles[np.max(abs(rail.triangles[:, :, 2]), axis=1) < .001]
        # 整个着地投影限定在宽 4 的窄条。中心孔有 Ø9 让位，壳上原孔只落于让位内部。
        assert abs(contact[:, :, 1]-y).max() < 2.001
        # 沿底面三角形裁切，核对联梁本体与两端短足面积总和。
        area = braced.area_in_box(contact, np.array([-40, y-3]), np.array([40, y+3]))
        # 窄底与柱根开口相交会分成三片着地区，不能把整条外包面积计入。
        assert abs(area-242.507) < .01
        footprints.append(round(area, 3))
        # 车面上的三块连续矩形覆盖全部接触投影，Y 两侧额外各放宽 1 mm。
        # 在两处柱孔正下方保留宽六毫米排除区，必须先证实投影避开它。
        for x in (-29, 29):
            assert braced.area_in_box(contact, np.array([x-3, y-2]), np.array([x+3, y+2])) < .0001
        for a, b in [(-40, -32), (-26, 26), (32, 40)]:
            for surface in shell:
                assert abs(braced.area_in_box(surface, np.array([a, y-3]), np.array([b, y+3]))-(b-a)*6) < .001
        # 全区域与原车最高凸起比较，轮胎、中心板和天线均保留。
        opi.empty(car, [-40, y-7.01, .001], [40, y+7.01, 48])
    print('PASS full chassis lands', footprints, 'mm2')
    return footprints


def rim(mesh, x, y, z, radius):
    # 截面最近边给任意角向柱身最小内径，不只取正交四点的名义半径。
    lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    # 取整圈内切距离，圆柱离散为六十四边形后不直接使用外接半径。
    d = opi.closest([x, y], lines)
    assert radius-.01 < d < radius+.002, (x, y, z, d, radius)
    return d


def top_check(upper, x, y):
    # 与旧版相同的孔台、工具井，短上段从 Z18 才开始，故换用本批截面检查。
    assert not base.COMMON.vertical_intervals(upper, x, y)
    assert np.allclose(base.COMMON.vertical_intervals(upper, x+2, y), [[40, 42]])
    # 验孔底、孔顶和工具井开口，最后一段呈喇叭口，不能用直井尺寸代替。
    for z, r in [(18.05, 3.95), (19, 3.1), (33.2, 3.1), (39.9, 3.1),
                 (40.9, 1.7), (43.1, 4.8), (49.999, 5.7835)]:
        rim(upper, x, y, z, r)
    # 轴向接触面从 Z18 开始，即便柱顶母未上也不能有薄膜封孔。
    assert np.allclose(base.COMMON.vertical_intervals(upper, x+6.2, y)[0], [18, 50])


def interfaces(rails, middle, upper, coupon, foam):
    # 双孔下条整段套入后中圈落座，Ø9 根部让位至 Z2，斜面在 Z3.4 回到 Ø6.2。
    # 最小径向余量采用对边 4.6 正六角理论外包络，顶端另核 M3 螺杆。
    top_check(coupon, 0, 0)
    # 名义居中余量只覆盖铜柱横截面，四柱实际平行度和打印偏心需要试装。
    margin = 100.
    for x, y in base.POSTS:
        rail = rails[int(y > 0)]
        for mesh in [rail, middle, foam]:
            assert not base.COMMON.vertical_intervals(mesh, x, y)
        # 柱根先过大孔，之后是接近 45° 的过渡，最后检查柱体直孔。
        for z in [.1, 1.99, 2.7, 3.41, 7.9]:
            rim(rail, x, y, z, max(3.1, min(4.5, 6.5-z)))
        # 中段底部的小倒角利于分离首层外沿和顺着六角柱滑入。
        for z in [8.1, 9.01, 12.2, 16.9]:
            d = rim(middle, x, y, z, max(3.1, 11.7-z))
            margin = min(margin, d-2.3/np.cos(np.pi/6))
        # 实际接触路径按 36 条径向射线核实，四环只接触下段顶面和中段软环。
        for a in np.arange(1, 361, 10)*np.pi/180:
            px, py = x+5.5*np.cos(a), y+5.5*np.sin(a)
            assert abs(base.COMMON.vertical_intervals(rail, px, py)[-1][-1]-8) < .001
            assert np.allclose(base.COMMON.vertical_intervals(middle, px, py), [[8, 17]])
            assert np.allclose(base.COMMON.vertical_intervals(foam, px, py), [[17, 18]])
            assert abs(base.COMMON.vertical_intervals(upper, px, py)[0][0]-18) < .001
        # 四柱间的铜柱位置和角向不变。软环须居中，外缘与内缘都要落在平面。
        rim(foam, x, y, 17.5, 4.5)
        assert 7*np.cos(np.pi/64)-6.5 > .49 and 4.5*np.cos(np.pi/64)-4 > .49
    # 铜柱肩上段按螺纹大径计，六角截面按对边换算出的对角宽度计。
    assert margin > .44 and 1.7*np.cos(np.pi/64)-1.5 > .19
    # 低于 Z18 的上盖只有外伸脚和斜撑，落盖经过中框时须在整个出入投影外。
    t = upper.triangles
    # 保留跨越切面的大三角形，避免漏掉倾斜肋跨入的局部。
    for tri in t[t[:, :, 2].min(1) < 17.999]:
        pts = [p for p in tri if p[2] <= 18]
        for a, b in zip(tri, np.roll(tri, 1, axis=0)):
            if (a[2]-18)*(b[2]-18) < 0:
                pts.append(a+(b-a)*(18-a[2])/(b[2]-a[2]))
        # 截断长斜撑，检查所有顶点和截点。Y 方向不跨中心线。
        assert min(abs(p[1]) for p in pts) > 45
        # 圆环到前斜撑的最短距离需同时计入 X 偏移，只看侧向投影会误判。
        edges = np.array([(a, b) for a in pts for b in pts])
        for x, y in base.POSTS:
            assert opi.closest([x, y], edges) > 9.48
    print('PASS three sleeves, shoulder and pad contact', round(margin, 4))
    return round(margin, 4)


def board_service(middle, upper, devices, car):
    # 板、双面平垫和 14 mm 小螺丝几何完全继承，板角与 Ø4.5 头部分区不放宽。
    # 四角试算条件与前版相同，禁止根据未标注孔距直接固定点位。
    fasteners = opi.fasteners(middle)
    assert np.allclose(devices.bounds[:, 2], [4.6, 33.5], atol=.001)
    # 板框随四柱垂直落下。中央车面可能有控制器、排针，按真实最高点核对最低尖端。
    t = car.triangles
    mask = (t[:, :, 0].min(1) < 37) & (t[:, :, 0].max(1) > -54)
    assert t[mask, :, 2].max() < 2.001
    for m in [car, upper, middle]:
        # 板背 TF 服务盒在负 Y。卡片朝车头直出，横档在其下方。
        opi.empty(m, [-12.3, -21.55, 13], [37, -9.95, 16.4])
        # 窄插头持续直拔 130，包含卡扣工具和护套手持空间。
        opi.empty(m, [-212, -23, 15], [-51, 23, 38.5])
        opi.empty(m, [-28, -10, 32.2], [-8, 10, 39.99])
    # 保留全部板角和顶面接近空间，开口中不能存在薄片或旧托架余件。
    opi.empty(upper, [-55, -28, 0], [40, 28, 39.99])
    # 最高的卡扣工具平面与上盖余 1.5，四个护套必须同时容纳。
    gaps = np.diff(opi.XPORT)-np.convolve(opi.WIDTH, [.5, .5], 'valid')
    assert min(gaps) > .65
    # 上代运动边界采用 50 高基准，套用本次 40 高需将其下移 10。
    motion = base.V10.motion_and_chassis()['moving_continuous_lower_z_mm']-10
    assert motion > 42.69 > 40 > 38.5
    print('PASS card, ports, tip, motion', gaps, motion)
    return dict(wall_head_spacer_min_mm=fasteners, plug_gaps_mm=gaps.round(3).tolist(),
                tip_nominal_gap_mm=[2.2, 2.6], movement_min_z_mm=round(motion, 3))


def assembly(rails, middle, upper, devices, foam, car):
    # 在未经改动的加固版整车中只保留原厂、铜柱、相机、胶、斗、驱动、雷达及顶母垫。
    # 以不可变散列和各分组位置核对旧底盘，完全剔除旧盖、旧插头与旧无孔占位。
    src = PREV.parent/'m3_40_braced/M3-40-braced-VIEW-ONLY.stl'
    assert v11.sha(src) == '0472e5368d4fd0592860d42ef8c362286169d3853965590e911944b543260812'
    mesh = trimesh.load_mesh(src, process=False)
    z = -car.bounds[0, 2]
    assert np.allclose(mesh.triangles[:546006], car.triangles+[0, 0, z], atol=.001)
    assert len(mesh.faces) == 612820
    # 前段截止插头之前。后段从插头结束到最后一片柱顶垫圈为止。
    # 597582 为刚好开始旧主框的首面，之后的旧电子件也不沿用。
    faces = np.concatenate([mesh.faces[:546826], mesh.faces[548402:597582]])
    kept = trimesh.Trimesh(vertices=mesh.vertices, faces=faces, process=False)
    current = trimesh.util.concatenate([*rails, middle, upper, devices, foam]).apply_translation([0, 0, z])
    out = trimesh.util.concatenate([kept, current])
    VIEW.write_bytes(b'WAVE ROVER three-level sleeves | VIEW ONLY | NOT FOR PRINTING'.ljust(80)+out.export(file_type='stl')[80:])
    # 查看件允许多个独立网格，关键是整车位置及面序可逐三角回读。
    actual = trimesh.load_mesh(VIEW, process=False)
    assert abs(actual.bounds[0, 2]) < .001 and np.allclose(actual.triangles, out.triangles, atol=.001)
    print('PASS vehicle', len(actual.faces))
    return len(actual.faces)


def check():
    rails, middle, upper, coupon = mesh_set()
    # 厂家车体保留所有轮胎、控件、天线、排针及共面电子部分。
    car = trimesh.load_mesh(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    land = verify_foundation(rails, car)
    # 确认未误改四个前后矩形脚、斜撑、顶面工具井和前方四控件接近通道。
    braced.footprint(car, upper)
    # 只替换本次校验进程中的上段孔检函数，短上段不再有旧版底面入口。
    base.check_post = top_check
    control = braced.clearance(upper, car)
    chord = braced.section(upper, [190, 2816.886, 319.527])
    with tempfile.TemporaryDirectory() as directory:
        # 仅用临时文件携带非 PETG 组件，避免独立软环被误打成硬塑料。
        def part(name):
            file = Path(directory)/(name+'.stl')
            cad(file, name)
            return trimesh.load_mesh(file)
        foam, devices = part('soft'), part('devices')
    radius = interfaces(rails, middle, upper, coupon, foam)
    result = board_service(middle, upper, devices, car)
    result.update(rail_land_mm2=land, control_tool_min_gap_mm=control, post_body_radial_min_mm=radius,
                  pillar_pitch_mm=[58, 86], section_mm=chord, stack_mm=[8, 9, 1, 22],
                  vehicle_faces=assembly(rails, middle, upper, devices, foam, car))
    return result


def package():
    # 复用完整传动、斗、止推片和配套样件，禁止从目录遍历加入旧安装件。
    src = PREV/'M3-40-opi-X2D-PETG.zip'
    assert v11.sha(src) == '6a762eef85e54f39311e8e7c1ecf2aa0a7af4e11e07da9106a2913bc6d7d9a94'
    # 冻结上版的正式件及样件路径，先核对散列后再借用斗、齿轮和轴套。
    with zipfile.ZipFile(src) as archive:
        previous = json.loads(archive.read('print_quantities.json'))
        rows = [r for r in previous['parts'] if r['id'] not in ('cover', 'post_sample', 'opi_frame')]
        files = {r['path']: archive.read(r['path']) for r in rows}
    # 用上一批实际切片质量扣除原版上盖和绑带框。未装车的试片不计入耗材。
    materials = previous['installed_estimates_g']
    for folder, name in [(PREV, 'opi_frame'), (PREV.parent/'m3_40_braced', 'cover')]:
        ref = base.read(folder/'slicing.json')['parts'][name]['record']
        for k in materials:
            materials[k] -= ref['mass'][k]
    for name, (count, color, size) in PARTS.items():
        rec = base.read(ROOT/'slicing.json')['parts'][name]['record']
        # 不把上段试片计入装机数量，避免误作额外支承。
        path = ('01_parts/' if count else '02_fit_tests/')+name+'.stl'
        rows.append(dict(id=name, path=path, quantity=count, kind='装机' if count else '试片',
                         PETG_color=color, sha256=rec['stl_sha256'], size_mm=size))
        files[path] = (ROOT/(name+'.stl')).read_bytes()
        for k in materials:
            materials[k] += rec['mass'][k]*count
    materials = {k: round(v, 3) for k, v in materials.items()}
    assert len(rows) == 21 and sum(r['quantity'] for r in rows) == 19 and sum(r['quantity'] > 0 for r in rows) == 15
    # 纸样按原尺寸保留四个主板槽和脚垫。新添四环与纸孔分开标明。
    svg = ET.parse(ROOT/'board-fit.svg').getroot()
    assert (svg.get('width'), svg.get('height'), svg.get('viewBox')) == ('210mm', '297mm', '0 0 210 297')
    for r in ['slot', 'safe']:
        def marks(root):
            return [e.attrib for e in root.iterfind('.//{*}rect') if e.get('class') == r]
        assert len(marks(svg)) == 4 and marks(svg) == marks(ET.parse(PREV/'board-fit.svg').getroot())
    assert {(int(e.get('cx')), float(e.get('r'))) for e in svg.iterfind('.//{*}circle')} == {
        (x, r) for x in [88, 105, 122, 139] for r in [4.5, 6.5]}
    # 数量表是装机数量的唯一机器可读入口，照片中的软垫和铜柱不归打印件。
    v11.save('print_quantities.json', dict(units='mm', STL_types=len(rows), distinct_installed_types=15,
            total_entities=19, installed_estimates_g=materials, parts=rows))
    for name, *_ in SHOTS:
        with Image.open(ROOT/(name+'.png')) as image:
            assert image.size == (1450, 1000)
            image.verify()
        files[name+'.png'] = (ROOT/(name+'.png')).read_bytes()
    for name in ['board-fit.svg', 'footprint.svg', 'print_quantities.json', 'PRINT_GUIDE.txt']:
        files[name] = (ROOT/name).read_bytes()
    # 仅按清单重建，排除上版图、旧打印件和整车查看件。
    with zipfile.ZipFile(ZIP, 'w') as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 0
            archive.writestr(info, data, zipfile.ZIP_DEFLATED)
    # 同时验证 CRC、逐件字节和数量表所列摘要，防止同名旧件混入。
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == 28
        assert all(archive.read(k) == v for k, v in files.items())
        assert {k for k in files if k.endswith('.stl')} == {r['path'] for r in rows}
        assert all(hashlib.sha256(files[r['path']]).hexdigest() == r['sha256'] for r in rows)
    print('PASS ZIP 15 types, 19 installed, 6 fit tests', materials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.build:
        # 以导出 STL 原姿态和主热端固定参数实际切片。缓存按网格字节和配置决定。
        for name in PARTS:
            cad(ROOT/(name+'.stl'), name)
            v11.slice_parts([name])
    # 渲染严格在 STL 之后执行，使用回读模型展示三段关系。
    if args.preview:
        for name, angles, target, dist in SHOTS:
            cad(ROOT/(name+'.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
                '--imgsize=1450,1000', '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={dist}'])
    # 默认路径也做完整验证，只有全部检查通过才刷新发布包。
    checks = check()
    # 核验通过才刷新清单和压缩包，散列与落盘产物一一对应。
    package()
    v11.save('verification.json', dict(checks=checks, view_sha256=v11.sha(VIEW), zip_sha256=v11.sha(ZIP)))
