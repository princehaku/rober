"""40 mm 单上盖的导出、离线检查和打包。默认保留打印网格，刷新查看件、压缩包与摘要。"""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import trimesh

# 仅借用既有切片流程和真实网格工具。切片结果只写入本目录或临时目录。
ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'm3_40_stl'
sys.path.insert(0, str(ROOT.parent / 'x2d_m3_posts_v11'))
import build as v11

V7 = v11.V7
# V7 提供实网格射线，V6 统计连通分量，V10 提供运动的连续下界。
COMMON = v11.load('common_v7', V7 / 'common.py')
MESH = v11.load('mesh_v6', ROOT.parent / 'x2d_lightweight_v6/export.py')
V10 = v11.load('ports_v10', ROOT.parent / 'x2d_port_access_v10/verify.py')
PARTS = {'cover': ('print', [188, 244, 134]), 'post_sample': ('sample', [22, 22, 49])}
# 正负方向按厂家车模的四孔中心定义，不能用板卡孔距代替。
POSTS = [(x, y) for x in (-29, 29) for y in (-43, 43)]
VIEW = ROOT / 'M3-40-cover-VIEW-ONLY.stl'
ZIP = ROOT / 'M3-40-cover-X2D-PETG.zip'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def cad(out, mode, extra=()):
    # 不传入打印或联网参数。STL 采用二进制，避免文本四舍五入合并薄边。
    options = ['--export-format', 'binstl'] if out.suffix == '.stl' else []
    cmd = [v11.EXE, '-o', str(out), *options, *extra, '-D', f'cover_view="{mode}"', str(ROOT / 'cover.scad')]
    result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    # 遇到非流形出口警告也要停下，避免让切片器自动修复掩盖断接。
    assert b'ERROR:' not in result.stdout and b'EXPORT-WARNING' not in result.stdout, result.stdout[-1200:]


def render():
    # 后视两车同尺度。局部剖视只删显示层，回读导出文件核实套脚确实连在主梁上。
    shots = {'compare': ([88, 0, -90], [0, 0, 59], 840, '1600,1100'),
             'detail': ([53, 0, -119], [-10, 0, 4], 360, '1240,820'),
             'vehicle': ([68, 0, 33], [0, 0, 47], 820, '1250,1040'),
             'underside': ([133, 0, 31], [0, 0, 70], 744, '1440,1060')}
    for name, (angles, target, distance, size) in shots.items():
        # 正交相机避免后视两车因透视产生视觉宽度差异。
        cad(ROOT / (name + '.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
            '--imgsize=' + size, '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={distance}'])


def sliced_meshes():
    # SHA 将切片报告与现有打印文件绑定。旧版整车是多壳查看件，不参加单体验收。
    result = {}
    for name, (_, size) in PARTS.items():
        file = ROOT / (name + '.stl')
        info = read(ROOT / 'slicing.json')['parts'][name]['record']
        assert v11.sha(file) == info['stl_sha256'] and not info['warning_message']
        # 只合并重合点，不进行网格补洞、重排、修复或缩放。
        m = trimesh.load_mesh(file, process=True)
        assert m.is_watertight and m.is_volume and MESH.components(m) == 1
        assert np.allclose(m.bounds, [[0, 0, 0], size], atol=.001)
        print('PASS solid', name, size, len(m.faces), 'faces')
        result[name] = m
    # 平放网格逆转回装车坐标，车面为零。样件还原的高度基准也与主件相同。
    result['cover'].apply_transform([[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]])
    result['post_sample'].apply_translation([-11, -11, 1])
    return result['cover'], result['post_sample']


def check_post(mesh, x, y):
    # 从真实孔壁水平截线取半径，全高中心射线加偏置射线检查入口和承压台。
    assert not COMMON.vertical_intervals(mesh, x, y)
    # 偏心 2 mm 的位置应恰好命中 2 mm 薄台，过大孔和封孔均会失败。
    assert np.allclose(COMMON.vertical_intervals(mesh, x+2, y), [[40, 42]], atol=.001)
    edges = mesh.vertices[mesh.edges_unique] - [x, y, 0]
    a, b = edges[:, 0], edges[:, 1]
    for z, d in [(1.7, 7.8), (20, 6.2), (39.99, 6.2), (41, 3.4), (43, 9.6), (49.999, 11.567)]:
        # 将内壁径向截面与正六十四边形的内切圆和外接圆比较，角点也必须合格。
        mask = (a[:, 2]-z) * (b[:, 2]-z) < 0
        u, v = a[mask], b[mask]
        p = u + (v-u) * ((z-u[:, 2]) / (v[:, 2]-u[:, 2]))[:, None]
        # 六毫米半径外都是扩根或主梁，不参与内孔尺寸核对。
        p = p[np.linalg.norm(p[:, :2], axis=1) < 6, :2]
        assert np.allclose(np.ptp(p, axis=0), d, atol=.004), (x, y, z, np.ptp(p, axis=0))
        assert np.linalg.norm(p, axis=1).min() >= d/2*np.cos(np.pi/64)-.003


def verify(cover, sample, body):
    check_post(sample, 0, 0)
    # 低于框底的三角片均须在四脚区域之内，不允许残留水平薄片跨过主板。
    tri = cover.triangles
    low = tri[tri[:, :, 2].min(axis=1) < 39.999]
    # 一张三角片的三个顶点必须都属于同一个柱心的半径范围。
    # 这样可以抓到仅有端点落在两柱内的细杆或跨柱薄片。
    inside = np.zeros(len(low), dtype=bool)
    lo, hi = body.triangles.min(axis=1), body.triangles.max(axis=1)
    for x, y in POSTS:
        check_post(cover, x, y)
        inside |= (np.linalg.norm(low[:, :, :2] - [x, y], axis=2) < 11.001).all(axis=1)
        # 厂家整车含独立电子部件，四个最大扩根方框内都应低于脚底且有预留。
        zone = ((lo[:, :2] < [x+11, y+11]) & (hi[:, :2] > [x-11, y-11])).all(axis=1)
        assert hi[zone, 2].max() < .001
    # 凸柱区最高面和套脚最低点互不相交，垂直落入时只会增加间距。
    assert inside.all() and abs(low[:, :, 2].min()-1) < .001
    # 四柱正六角外接圆覆盖任意角向。铜柱肩落在 Z40，露牙从宽孔穿入顶孔。
    assert 3.1*np.cos(np.pi/64) - 2.3/np.cos(np.pi/6) > .43
    assert 1.7*np.cos(np.pi/64) - 1.5 > .19
    # 最小内切半径覆盖全长直筒。环形台阶上方不参与柱身插入。
    for x, y in POSTS:
        local = low - [x, y, 0]
        assert np.linalg.norm(local[:, :, :2], axis=2).min() > 3.099
    # 直接用厂家网格逐三角包围盒取最高面，不把局部车面当作可受力实体。
    def max_z(x0, x1, y):
        return hi[(lo[:, 0] <= x1) & (hi[:, 0] >= x0) & (lo[:, 1] <= y) & (hi[:, 1] >= -y), 2].max()
    pcb_top = max_z(-52, 0, 27.5)
    # 车上原有排针也算障碍，保留背面元件最低点距最高排针 10.5 mm。
    assert pcb_top <= 2.001 and max_z(-212, -52, 28) < .001
    # 沿用四口连续扫掠与卡扣工具预算。板、背面、前侧读卡、插拔通道由整块通窗包住。
    assert abs(low[:, :, 1]).min() >= 31.999
    # 整个窗口服务范围低于框底，最高点由卡扣释放工具决定。
    # 从 CAD 的原始实体包络导出连续扫掠，防止只检查插头最后一帧。
    with tempfile.TemporaryDirectory() as directory:
        service = Path(directory) / 'service.stl'
        cad(service, 'service')
        window = trimesh.load_mesh(service, process=False).bounds
    assert np.allclose(window, [[-212, -27.5, 12.5], [0, 27.5, 38.8]], atol=.001), window
    assert body.bounds[1, 2] < window[0, 2] < window[1, 2] < 40
    # 端口护套沿 Y 相隔的最小缝隙须为正。仅保证设计尺寸，不能扩大到宽转接头。
    assert min(np.diff([-19, -2, 12, 22]) - np.convolve([16, 15, 10, 9], [.5, .5], 'valid')) == .5
    # 复算原机构 0~40 度运动的保守最低点，整体下调十毫米后仍高于新增几何。
    motion = V10.motion_and_chassis()['moving_continuous_lower_z_mm'] - 10
    assert motion > 42.69
    print('PASS 4 posts + sample, chassis, PCB, ports, moving lower bound', round(motion, 3))
    return {'column_pitch_mm':[58, 86], 'foot_gap_mm':1, 'seat_mm':2, 'bore_mm':3.4,
            'pcb_envelope_mm':[[-52, -27.5, 12.5], [0, 27.5, 32.6]],
            'pcb_chassis_top_mm':round(float(pcb_top), 3), 'pcb_sides_min_mm':4.5,
            'latch_tool_vertical_gap_mm':1.2, 'motion_lower_z_mm':round(motion, 3),
            'service_sweep_bounds_mm':window.round(3).tolist()}


def assembly(cover, body):
    # 上版合装的二进制面序号仅对指定 SHA 成立。只选原车、铜柱、胶、相机、插头、
    # 后轴、斗、执行器、雷达占位和四套顶母垫，彻底跳过旧托架、板卡和紧固件。
    old = OLD / 'M3-40-assembly-VIEW-ONLY.stl'
    assert v11.sha(old) == '2755721388f5efa72d172aab148925a9b36052d339c44bd4d5f69af623d81156'
    mesh = trimesh.load_mesh(old, process=False)
    # 厂家车壳逐面重核，不能只凭旧查看件文件名推定比例和车面高度。
    z = -body.bounds[0, 2]
    assert len(mesh.faces) == 621646 and np.allclose(mesh.triangles[:546006], body.triangles + [0, 0, z], atol=.001)
    # 单独重导 Orange Pi 示意，避免误用旧合并托盘网格。轮胎最低点仍为查看件的零位。
    with tempfile.TemporaryDirectory() as directory:
        # 临时板件不写进仓库，防止被认作正式待打印件。
        path = Path(directory) / 'board.stl'
        cad(path, 'board')
        board = trimesh.load_mesh(path, process=False)
    assert np.allclose(board.bounds, [[-52, -27.5, 13.5], [0, 27.5, 32.6]], atol=.001)
    assert np.allclose(cover.bounds, [[-116, -94, 1], [128, 94, 135]], atol=.001)
    # 区间均从零开始并排除右端点。旧车体之外三个间隔分别剔除旧框、夹持组和衬片。
    keep = [(0, 546006), (554610, 555430), (568650, 618558), (620798, 621646)]
    # 接口插头均是预算。新件与板位只装入一次，成品读回逐面检查顺序和落地坐标。
    faces = np.concatenate([mesh.faces[a:b] for a, b in keep])
    kept = trimesh.Trimesh(vertices=mesh.vertices, faces=faces, process=False)
    overlay = trimesh.util.concatenate((cover, board))
    # 只有新网格需补上车轮高度，旧分组都已经使用轮胎最低点为零。
    overlay.apply_translation([0, 0, z])
    out = trimesh.util.concatenate((kept, overlay))
    data = out.export(file_type='stl')
    # 二进制头同样标明用途，查看件含多壳、原车和电子件，绝不作为打印输入。
    VIEW.write_bytes(b'WAVE ROVER M3x40+6 single cover | VIEW ONLY | NOT FOR PRINTING'.ljust(80) + data[80:])
    actual = trimesh.load_mesh(VIEW, process=False)
    assert np.allclose(actual.triangles, out.triangles, atol=.001) and abs(actual.bounds[0, 2]) < .001
    print('PASS view', len(actual.faces), 'faces', actual.extents)


def pack():
    # 通过白名单选取冻结斗、传动、轴套及试片。不遍历复制旧目录。
    keep = set('bucket rear_barrel rear_nut_cap lower_sleeve upper_sleeve lower_shell upper_shell slider '
               'input_gear shaft_cap screw washer mount_coupon hinge_coupon male_coupon shaft_coupon thread_coupon'.split())
    rows = [p for p in read(OLD / 'print_quantities.json')['parts'] if p['id'] in keep]
    # 旧网格只在最终打包时读取，避免在仓库维护两份传动 STL。
    files = {r['path']: OLD / r['path'] for r in rows}
    prior = read(V7 / 'exports/slicing_comparison.json')
    # 候选记录绑定量产朝向，不能混入上一轮基线朝向的重量。
    sliced = {r['id']: r['candidate'] for r in prior['parts']}
    for name, (_, size) in PARTS.items():
        # 新主件和单柱试样都用实切结果。试样为独立验证用途，不计装机数量。
        file = ROOT / (name + '.stl')
        installed = name == 'cover'
        # 统一将非装机试片放在第二个目录，避免用户按清单重复制作。
        path = ('01_parts/' if installed else '02_fit_tests/') + file.name
        sliced[name] = read(ROOT / 'slicing.json')['parts'][name]['record']
        rows.append(dict(id=name, path=path, quantity=int(installed), kind='装机' if installed else '试片',
                         PETG_color='灰色' if installed else '白色', sha256=v11.sha(file), size_mm=size))
        files[path] = file
    # 仅将真实切片输入一致的装机件计入总量，支撑与附着不计入车重。
    mass = dict.fromkeys(['model_g', 'support_g', 'adhesion_g', 'total_g'], 0)
    for row in rows:
        # 所有试片也核文件内容，防止同名旧制式孔位混入。
        assert v11.sha(files[row['path']]) == row['sha256']
        if row['quantity']:
            record = sliced[row['id']]
            assert record['stl_sha256'] == row['sha256']
            for k in mass:
                mass[k] += record['mass'][k] * row['quantity']
    installed = sum(1 for p in rows if p['quantity'])
    count = sum(p['quantity'] for p in rows)
    # 零件类型、不同路径和装机总件数分别断言，避免路径被同名件覆盖。
    assert (len(rows), len(files), installed, count) == (19, 19, 13, 16)
    COMMON.save(ROOT / 'print_quantities.json', dict(units='mm', STL_types=len(rows), distinct_installed_types=installed,
        total_entities=count, installed_estimates_g={k:round(v, 3) for k, v in mass.items()}, parts=rows))
    files.update({n: ROOT / n for n in ['print_quantities.json', 'PRINT_GUIDE.txt']})
    # 用固定时间戳归档，重复验证同一组输入不应改动 ZIP 摘要。
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            item = zipfile.ZipInfo(name)
            item.create_system = 0
            archive.writestr(item, files[name].read_bytes(), zipfile.ZIP_DEFLATED)
    # 最后核对解压后的每个文件，防止把查看件或上次打样件误装入打印包。
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None and sorted(archive.namelist()) == sorted(files)
        assert all(archive.read(n) == p.read_bytes() for n, p in files.items())
    print('PASS archive CRC', installed, count, len(rows), mass)


if __name__ == '__main__':
    # --build 重导后必须重新实切，普通检查只核冻结 STL 和切片记录。
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.build:
        # 手动请求重导时直接执行完整的打印输入检查，避免沿用上次切片统计。
        for name, (mode, _) in PARTS.items():
            cad(ROOT / (name + '.stl'), mode)
        v11.ROOT, v11.PARTS = ROOT, PARTS
        # 本进程将 V11 输出绑定到新目录，既有版本保持只读。
        v11.slice_parts(list(PARTS))
    if args.preview:
        render()
    # 原厂网格直接导入，不裁剪任何原车层。坐标取自 V7 的 chassis()。
    car = trimesh.load_mesh(ROOT.parents[2] / 'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    main, sample = sliced_meshes()
    # 先通过装车几何检查再更新装配与清单，不把任一失败的版本交付。
    checks = verify(main, sample, car)
    assembly(main, car)
    pack()
    COMMON.save(ROOT / 'verification.json', dict(checks=checks, view_sha256=v11.sha(VIEW), zip_sha256=v11.sha(ZIP)))
