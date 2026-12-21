"""低位试装版。回读真实装车网格，核验与实体切片一致后，在当前目录重建查看件和打印包。"""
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

# 老版作为只读库使用。母垫及试板检验仍指向老版，只有固定参数切片器需要重定向。
# 柱距、底口与工具井均与已发布的对边 4 版一致，未按螺纹值推断柱身。
# 零件下方绝缘距离的依据见本地 Orange Pi 机械参考及板孔交叉核对。
ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent/'m25_40_stack'
spec = importlib.util.spec_from_file_location('stack_reference', PREV/'release.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
base, opi, braced, v11 = old.base, old.opi, old.braced, old.v11
# 当前目录只导出两种改过的主件。子件在各自的子目录生成。
PARTS = {'middle': (1, '橙色', [72, 100, 9]), 'upper': (1, '灰色', [188, 244, 126])}
v11.ROOT, v11.PARTS = ROOT, PARTS
VIEW = ROOT/'M25-low-VIEW-ONLY.stl'
ZIP = ROOT/'M25-low-X2D-PETG.zip'
# 车面高度按厂家车模最低胎纹取值，与后轮旋转圆的轮心高度分开。
# 主板移动量独立于车轮，后轴与驱动铰点都不随板平移。
G = 88.52225025
DX = 30


def cad(target, mode, options=()):
    # 独立开关不能复用旧版的同名入口，否则会混入未移动的主板和旧斗。
    # 按文件扩展名选二进制格式，避免文本近似令相邻部件共面处出现缝隙。
    flags = ['--export-format', 'binstl'] if target.suffix == '.stl' else []
    proc = subprocess.run([v11.EXE, *flags, '-o', str(target), *options, '-D', f'low_view="{mode}"',
                           str(ROOT/'stack.scad')], capture_output=True, timeout=330)
    # 旧模块的同名覆盖提示允许。内核错误、未定义模块和无效壳不得放行。
    assert not proc.returncode and not any(s in proc.stderr for s in (
        b'ERROR:', b'EXPORT-WARNING', b'not a valid 2-manifold', b'Ignoring unknown module',
        b"Can't open", b'unable to open')), proc.stderr[-2000:]


def export(names):
    # 仅导出本轮主件，校核尺寸及实体性后才实际离线切片，避免坏网格自动修补。
    for name in names:
        target = ROOT/(name+'.stl')
        # 再导出时若只有三角面写出次序变化，保留先前逐字节核过实切的同一几何。
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory)/target.name
            cad(fresh, name)
            # 比较完整有向三角形，不能只比较体积与边界。改了孔口的实体可能仍有相同外廓。
            def faces(path):
                mesh = trimesh.load_mesh(path, process=False)
                return sorted(tuple(f.flatten()) for f in mesh.triangles)
            if not target.exists() or faces(fresh) != faces(target):
                target.write_bytes(fresh.read_bytes())
        # 封闭性和正向体积只能排除开口及反面，另按共边连接数排除独立碎块。
        m = trimesh.load_mesh(target)
        assert m.is_volume and m.is_watertight and base.MESH.components(m) == 1
        assert np.allclose(m.bounds, [[0, 0, 0], PARTS[name][2]], atol=.001), m.bounds
        print('PASS solid', name, m.extents, m.volume, flush=True)
        v11.slice_parts([name])



# 同一零件的实际打印朝向是唯一上车源，辅助查看件须按以下刚体变换映射回来。
# 主盖较长的一边沿床面 Y，底面四个矩形脚装车时距车面一毫米。
# 逆转 90 度后，车上 X 正向指向摄像头，Y 正向指向主板 26 针一侧。
UPPER = [[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]]
# 合斗与举斗渲染共享装机原点，局部图为让出文字区单独调整相机。
SHOTS = [('exploded', [69, 0, -118], [-9, -28, 66], 550),
         ('middle_view', [37, 0, -100], [-6, 0, 20], 319),
         ('vehicle', [68, 0, 35], [0, 0, 50], 947),
         ('tipped', [84, 0, -25], [-7, 0, 70], 980)]


def preview(names):
    # 斜视装车图含雷达占位，侧后方的举升图明确显示无雷达的当前配置。
    for name, angles, target, dist in SHOTS:
        if name in names:
            # 该角同时驱动翻斗和 N20 齿轮传动总成，不能只旋转橙色零件。
            angle = 40 if name == 'tipped' else 0
            cad(ROOT/(name+'.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
                '--imgsize=1450,1000', '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={dist}',
                '-D', f'dump_angle={angle}'])
            print('PASS preview', name, flush=True)


def exact_empty(mesh, a, b):
    # 主板孔槽在板框移动后重新三角化。有些三角形的外接框伸入槽口，要再裁实际边。
    # 先用外接框保守筛选，随后用六个有向平面对每个候选三角形逐次裁切。
    tri = mesh.triangles
    for polygon in tri[((tri.min(1) < b) & (tri.max(1) > a)).all(1)]:
        # 同一算法检查板下套筒和空槽。所有探针从实体外部起算，因此表面无交点即可证明通路。
        for axis in range(3):
            for sign, bound in [(1, a[axis]), (-1, b[axis])]:
                if not len(polygon):
                    break
                result = []
                # 多边形每次与半平面求交后保持凸性，下一步只需遍历剩余顶点。
                for p, q in zip(polygon, np.roll(polygon, -1, axis=0)):
                    u, v = sign*(p[axis]-bound), sign*(q[axis]-bound)
                    if u >= 0:
                        result.append(p)
                    if (u >= 0) != (v >= 0):
                        # 跨界边只需一个交点，防止旧筛选误拒绝斜边跨过的空域。
                        result.append(p + (q-p)*u/(u-v))
                polygon = result
        assert not len(polygon), (a, b, polygon)


def board_service(middle, upper, devices, car):
    # 三组试配资料仍是旧板坐标系。退回 30 后测量杆、头、隔柱，套柱位置另在整车系核对。
    local = middle.copy().apply_translation([-DX, 0, 0])
    # 从独立模块实例调用原板孔资料，以便将宽松的三角外接框筛选细化为真实相交检测。
    fast = v11.load('board_slot_reference', PREV.parent/'m3_40_opi/release.py')
    fast.empty = exact_empty
    seating = fast.fasteners(local)
    # 正控防漏判。把槽内探针偏到实体座上，必须发现真实侧壁。
    try:
        exact_empty(middle, [-18, 26.3, 7], [-17, 28.3, 12])
    except AssertionError:
        pass
    else:
        raise AssertionError('孔壁探针漏报')
    # 位移正确且端口仍朝后。电子件含四个窄插头和整套板件螺丝。
    assert np.allclose(devices.bounds, [[-51, -28.5, 4.6], [31, 28.5, 33.5]], atol=.001), devices.bounds
    # 螺尖最矮按薄板 1.2 估算，最高按 1.6；给出各角下方厂家整车的保守最高点。
    tri = car.triangles
    lo, hi = tri.min(1), tri.max(1)
    assert hi[(lo[:, 0] < 37) & (hi[:, 0] > -37), 2].max() < 2.001
    # 原车板针只在局部伸出。底面按四个螺钉分别取 8 毫米方形区域内的最高障碍。
    tips = []
    for x in [-17.5, 27.5]:
        for y in [-25, 25]:
            roof = hi[((lo[:, :2] < [x+4, y+4]) & (hi[:, :2] > [x-4, y-4])).all(1), 2].max()
            # 检查实际装配中的螺丝位置以及下端长度，不能只把板框的槽移过去。
            assert abs(base.COMMON.vertical_intervals(devices, x, y)[0][0]-4.6) < .001
            assert roof < 2.001
            tips.append(round(4.2-roof, 3))
    # 插拔服务盒按板背 TF、车尾四口直拔 130 含卡扣、散热器顶面分别验。
    # 线材只能在所有几何叠合之后插入。此处检查裸插头尺寸，不推算线缆弯曲半径。
    for m in [car, upper, middle]:
        opi.empty(m, [17.7, -21.55, 13], [67, -9.95, 16.4])
        opi.empty(m, [-182, -23, 15], [-21, 23, 38.5])
        opi.empty(m, [2, -10, 32.2], [22, 10, 39.99])
    # 车顶罩下的垂直接近范围覆盖插头端面最外点和紧固组件最宽垫片。
    opi.empty(upper, [-53, -29, 0], [32, 29, 39.99])
    # 额外检查滑入带板中框时，柱套、斜撑和开关没有扫过 PCB 元器件。
    # 按接头中心距减相邻两个半宽，宽头 HDMI 可能与供电线挤在一起。
    gaps = np.diff(opi.XPORT)-np.convolve(opi.WIDTH, [.5, .5], 'valid')
    assert min(gaps) > .65
    assert all(not base.COMMON.vertical_intervals(middle, x, y) for x, y in base.POSTS)
    print('PASS board +30 / tips / four plugs / TF / latch', tips, gaps)
    return dict(board_shift_mm=DX, board_pcb_xy=[[-20, -27.5], [30, 27.5]], tip_budget_min_mm=tips,
                hole_head_spacer_mm=seating, plug_gaps_mm=gaps.round(3).tolist(), top_clearance_mm=6.5,
                latch_tool_clearance_mm=1.5, tf_exit_x_mm=[17.7, 67])


def main_parts():
    # 原车 STL 的轴交换和顶面 Z0 来自原始机械参考。全部原车几何参加净空检查。
    car = trimesh.load_mesh(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    upper = trimesh.load_mesh(ROOT/'upper.stl').apply_transform(UPPER)
    middle = trimesh.load_mesh(ROOT/'middle.stl').apply_translation([-36, -50, 8])
    # 同一条底条两件，无须镜像。试柱只校核顶端接口，不放进装车图。
    # 上下叠放次序与车辆坐标绑定。两条底轨的中线分别穿过同侧两柱。
    rails = [trimesh.load_mesh(PREV/'bottom.stl').apply_translation([-39, y-7, 0]) for y in (-43, 43)]
    coupon = trimesh.load_mesh(PREV/'coupon.stl').apply_translation([-11, -11, 18])
    # 脚垫测试必须加载新纸样，防止回读旧图通过但新板位的标注发生错位。
    braced.ROOT = ROOT
    braced.footprint(car, upper)
    # 只读取旧模块几何定义，输出显式重定向到临时路径，全程不写历史目录。
    with tempfile.TemporaryDirectory() as directory:
        # 软环、四垫、铜柱和紧固件沿用冻结版脚本，只有主板从本批独立入口导出。
        def part(name):
            out = Path(directory)/(name+'.stl')
            if name == 'board':
                cad(out, name)
            else:
                old.cad(out, name)
            return trimesh.load_mesh(out)
        foam, devices, posts, nut, washer, pads = map(part, ['soft', 'board', 'posts', 'nut', 'washer', 'pads'])
    # 前垫为 10 乘 12，后垫为 18 乘 16，名义厚度各一毫米。
    assert base.MESH.components(pads) == 4 and abs(pads.volume-816) < .001
    facts = board_service(middle, upper, devices, car)
    # 各种底部避让检查直接读新版三角形，不按上版通过状态推断。
    facts.update(rail_land_mm2=old.verify_foundation(rails, car), dxf=old.dxf_check(),
                 control_clearance_mm=old.clearance(upper, car),
                 hardware=old.hardware(posts, nut, washer, upper),
                 sleeve_clearance_mm=old.interfaces(rails, middle, upper, coupon, foam),
                 frame_section=braced.section(upper, [190, 2816.886, 319.527]))
    return dict(car=car, bottom_left=rails[0], bottom_right=rails[1], middle=middle, upper=upper,
                devices=devices, foam=trimesh.util.concatenate([foam, pads]), posts=posts,
                caps=trimesh.util.concatenate([nut, washer])), facts



def groups(new):
    # 按冻结摘要复用整车中不变的原厂壳、摄像头、转轴、传动和雷达示意。
    # 臂、脚、板、斗、套筒、母垫从实际新件或与其配套的真实网格重新装配。
    # 面序取决于旧件导出工具，整车文件摘要变动即拒绝复用。
    assert v11.sha(old.VIEW) == 'cb919fb4bcdd8524a55326e008163db83b8ec898dffe30ae0d85e27ed575e182'
    before = trimesh.load_mesh(old.VIEW, process=False)
    # 厂家原车包括天线、轮组及中心元件，按实座标校验，避免用删减模型夸大净空。
    assert np.allclose(before.triangles[:546006], new['car'].triangles+[0, 0, G], atol=.00002)

    def group(start, end, dz=0):
        # 面序不可合并，旧件路面 Z0 先退回车面 Z0，便于验证模块之间的真实间隙。
        vertices = before.triangles[start:end].reshape(-1, 3)-[0, 0, G-dz]
        return trimesh.Trimesh(vertices, np.arange(len(vertices)).reshape(-1, 3), process=False)

    # 前段仍以完整原车开头，其余运动组分开，供独立计算载荷力矩。
    body = new.pop('car')
    # 装车装配件与打印件由两个独立小组交付。按实际放置的刚体变换再作复核。
    bucket = trimesh.load_mesh(ROOT/'bucket/world.stl')
    skid = trimesh.load_mesh(ROOT/'skid/world.stl')
    fix = trimesh.load_mesh(ROOT/'skid/hardware.stl')
    # 翻斗前壁贴床，世界系上沿对应打印 X；两侧脚在 XZ 面内仅平移。
    printed = trimesh.load_mesh(ROOT/'bucket/bucket.stl')
    printed.apply_transform([[0, 0, -1, 60], [0, 1, 0, -85], [1, 0, 0, 62], [0, 0, 0, 1]])
    # 比对每个顶点的坐标，允许二进制重排三角形。脚型前后不对称，不能直接左右颠倒。
    # 比较打印姿态与装车姿态的体积比，防止毫米被误解释为英寸。
    def correspond(actual, proper):
        assert np.allclose(actual.bounds, proper.bounds, atol=.0005)
        assert len(actual.faces) == len(proper.faces) and abs(actual.volume/proper.volume-1) < .0001
        # 使用小批次最近点避免非标准 CAD 库依赖，并检查每个实导顶点都有对应点。
        for a, b in [(actual, proper), (proper, actual)]:
            for j in range(0, len(a.vertices), 100):
                gap = abs(a.vertices[j:j+100, None, :]-b.vertices[None, :, :]).max(2).min(1)
                assert gap.max() < .001, gap.max()
    correspond(bucket, printed)
    foot = trimesh.load_mesh(ROOT/'skid/skid.stl')
    # 同一脚片沿宽度反向移入另一侧，两处安装孔关于车身中央平面对称。
    installed = [foot.copy().apply_transform([[1, 0, 0, -130], [0, 0, s, s*94],
                                               [0, 1, 0, -84.52], [0, 0, 0, 1]]) for s in (-1, 1)]
    correspond(skid, trimesh.util.concatenate(installed))
    # 最外侧是头部，越障参考面由脚尖决定，两处均在原轮外。
    assert base.MESH.components(skid) == 2
    assert np.allclose(fix.extents[1], 205.1) and abs(skid.bounds[0, 2]+G-4) < .005
    return dict(car=body, camera=group(546006, 546234), axle=group(546234, 549714),
                bucket=bucket, drive=group(553384, 594474), radar=group(594474, 594566, -8),
                **new, skid=skid, skid_hardware=fix)


def assembly(parts):
    # 路面在查看件归零，分组表便于独立按三角形回读。此文件绝不能整车送切片。
    # 不跨部件合并顶点，保留紧靠的软环、脚垫、耳座间独立接触面。
    boundaries = {}
    start = 0
    for label, obj in parts.items():
        # 临时导出的板、胶和柱顶五金在不同进程中会重排面序。按有向三角坐标归一，
        # 使重复重验不因显示组件的写出顺序改变整车散列。实体打印件不作此处理。
        if label in ('devices', 'foam', 'posts', 'caps'):
            tr = obj.triangles
            first = np.lexsort((tr[:, :, 2], tr[:, :, 1], tr[:, :, 0]), axis=1)[:, 0]
            seq = (first[:, None]+np.arange(3)) % 3
            flat = tr[np.arange(len(tr))[:, None], seq].reshape(-1, 9)
            vertices = flat[np.lexsort(flat.T[::-1])].reshape(-1, 3)
            parts[label] = trimesh.Trimesh(vertices, np.arange(len(vertices)).reshape(-1, 3), process=False)
        end = start+len(obj.faces)
        boundaries[label] = [start, end]
        start = end
    mesh = trimesh.util.concatenate(list(parts.values())).apply_translation([0, 0, G])
    # 仅使用 STL 标准 80 字节文件头，零件数量按打印清单及分组面序检查。
    VIEW.write_bytes(b'WAVE ROVER M2.5 low | GROUND Z0 | VIEW ONLY | NOT FOR PRINTING'.ljust(80)
                     + mesh.export(file_type='stl')[80:])
    # 回读同时检查底端未下穿地面，展示件允许不同材料的网格彼此接触。
    after = trimesh.load_mesh(VIEW, process=False)
    assert len(after.faces) == start
    assert abs(after.bounds[0, 2]) < .001 and np.allclose(after.triangles, mesh.triangles, atol=.00002)
    # 顶面为传感器预算，拆去黑色圆柱时，闭斗高度仍由前墙和平台共同决定。
    assert np.allclose(after.bounds[1, 2], 167+G) and np.allclose(after.extents[1], 205.1)
    print('PASS assembly', start, after.bounds)
    return boundaries


def clearance(parts):
    # 新斗与原驱动分别取极限下界。限位和双脚的核对另见两个子件脚本。
    bucket, top, radar = (parts[k] for k in ('bucket', 'upper', 'radar'))
    assert np.allclose(radar.bounds, [[67.5, -32.5, 127], [132.5, 32.5, 167]], atol=.001)
    assert np.allclose(parts['axle'].bounds.mean(0)[[0, 2]], [-107, 77], atol=.001)
    assert np.allclose([bucket.bounds[1, 2], top.bounds[1, 2]], 127)
    # 上段 Z50 以上的塔身和外扩肩均位于 X72 以外。前伸的相机只到 |Y|32。
    # 分离前塔和前梁时只保留两个扩肩及立柱，防止把横向车梁当作塔高。
    tower = top.triangles
    tower = tower[(tower[:, :, 0].max(1) > 70) & (tower[:, :, 2].max(1) > 50.001)]
    assert abs(tower[:, :, 0].min()-72) < .001
    assert parts['camera'].bounds[1, 1] < 32.001
    # 车面 Z50 是梁顶。前掌沿 X 的根部截面由旧 24 延展至 56，肩上部不增重。
    # 在梁顶上方 0.01 毫米检查立柱根部截线，以避开共面三角化的重复边。
    width = []
    for deck in [trimesh.load_mesh(PREV/'upper.stl').apply_transform(UPPER), top]:
        for sign in [-1, 1]:
            edges = trimesh.intersections.mesh_plane(deck, [0, 0, 1], [0, 0, 50.01])
            sector = edges[(edges[:, :, 0].min(1) > 70) & ((sign*edges[:, :, 1]).min(1) > 39)]
            width.append(np.ptp(sector[:, :, 0]))
    assert np.allclose(width, [24, 24, 56, 56], atol=.02), width
    # 对所有新斗表面采样，包括止挡、唇尖、前墙和活动上耳，轴心在 (-107,77)。
    # 转轴方向沿 Y，车头一侧在正角时上升，车尾沿斜坡向后伸出。
    p = bucket.vertices[:, [0, 2]]-[-107, 77]
    front, ceiling, bottom = [], [], []
    for angle in np.arange(0, 40.01, .1):
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        x, z = (p @ [[c, s], [-s, c]]+[-107, 77]).T
        front.append(x.max())
        ceiling.append(z.max())
        bottom.append(z.min())
    # 连续公差界。X 正向不超过 167，向下的耳点最多低 15。
    # X 轴投影对低于转轴的所有点另取包络半径上界，避免间隔帧中间擦碰。
    low_r = np.linalg.norm(p[p[:, 1] < 0], axis=1).max()
    # 底筋低于转轴三毫米，旋转初期向前扫出 0.027。雷达位于 Z127 以上，
    # 下半部任一点到雷达最近角的距离下界由两者到转轴的半径差给出。
    dx = 174.5-low_r
    assert dx > 7.47 and np.hypot(174.5, 50)-low_r > 7.5
    assert abs(max(front)-(low_r-107)) < .001 and np.max(p[:, 0]) <= 167.001
    # 上半部全角度 X 不超过 60，在平斗上沿处实达到与黑色圆柱的最小距离。
    # 驱动包络沿用原始安装 Z50 基准，仅该部分需再下移 10，斗使用本版绝对坐标。
    drive = base.V10.motion_and_chassis()['drive_continuous_lower_z_mm']
    zmin = min(77 + min(0., p[:, 0].min())*np.sin(np.radians(40)) + min(0., p[:, 1].min()),
               min(drive.values())-10)
    # 转动件均高于板口服务区，侧脚及其最高的硬件也不进入斗内。
    assert zmin > 40 and min(bottom) > 42 and parts['skid'].bounds[1, 2] < zmin
    print('PASS mast / radar / drive / 401 positions', width, 67.5-max(front), max(ceiling)+G, zmin)
    return dict(mast_root_mm=np.round(width, 2).tolist(), min_radar_gap_mm=7.5, radar_x_bound_mm=round(dx, 3),
                min_mast_x_bound_mm=round(179-low_r, 3),
                closed_mm=round(127+G, 3), with_placeholder_mm=round(167+G, 3),
                lifted_mm=round(max(ceiling)+G, 3), moving_continuous_lower_z_mm=round(zmin, 3),
                skid_ground_mm=round(parts['skid'].bounds[0, 2]+G, 3))



def paper():
    # 模板纸轴系不同。车体图中 X 向上、Y 向左，板孔图中 X 向右、Y 向上。
    # 转回世界坐标，避免图形仍用旧板位置，虽单独对孔正确但整车示意错位。
    pcb = ET.parse(ROOT/'board-fit.svg').getroot()
    assert (pcb.get('width'), pcb.get('height'), pcb.get('viewBox')) == ('210mm', '297mm', '0 0 210 297')
    body = ET.parse(ROOT/'footprint.svg').getroot()
    # 板长边沿车宽，纸上零点为横 105 纵 130。前移后板最前边应在纸上纵 100。
    rect = next(e for e in body.iterfind('.//{*}rect') if e.get('id') == 'board')
    assert [float(rect.get(k)) for k in ('x', 'y', 'width', 'height')] == [77.5, 100, 55, 50]
    # 两个套柱纵列同时对正纸样十字。主板实际四孔中心未获厂家公差，槽尺寸用于试配。
    marks = [e.get('d') for e in pcb.iterfind('.//{*}path') if 'h6 M' in e.get('d')]
    for x, y in base.POSTS:
        assert f'M{x+97} {98-y}h6 M{x+100} {95-y}v6' in marks
    # 红框表示真实槽，绿框仅指螺杆中心的首选范围。螺头与焊耳还需要实配。
    for cls, width, height in [('slot', 5.4, 3.4), ('safe', 2, .4)]:
        points = set()
        for elem in pcb.iterfind('.//{*}rect'):
            if elem.get('class') == cls:
                assert float(elem.get('width')) == width and float(elem.get('height')) == height
                points.add((round(float(elem.get('x'))+width/2-100, 2), round(98-float(elem.get('y'))-height/2, 2)))
        assert points == {(x, y) for x in (-17.5, 27.5) for y in (-24.9, 24.9)}
    assert sorted(float(e.get('r')) for e in pcb.iterfind('.//{*}circle')) == [4.5]*4+[6.5]*4
    print('PASS A4 posts / 4 slots / 4 foam rings')


def package():
    # 从上版按白名单继承下条、试件与驱动。上盖中框和斗即使同名也绝不继承。
    assert v11.sha(old.ZIP) == '74765a5ac571ba5acbf2d0d5433c82382317fe0e57cf0124935027da2304e991'
    replacements = {**PARTS, 'bucket': (1, '橙色', [65, 170, 183.298]),
                    'skid': (2, '绿色', [32.5, 114.02, 5])}
    with zipfile.ZipFile(old.ZIP) as archive:
        previous = json.loads(archive.read('print_quantities.json'))
        rows = [r for r in previous['parts'] if r['id'] not in replacements]
        files = {r['path']: archive.read(r['path']) for r in rows}
        # 柱顶样件和软垫尺寸保持不动。上盖爆炸图与主板图都要新做。
        files['shoulder.png'] = archive.read('shoulder.png')
    # 同名旧文件不能因为仍在仓库中就进入新包，逐件以打印网格字节校验。
    old_hash = {r['sha256'] for r in previous['parts'] if r['id'] in replacements}
    # 追溯所有装机打印件的实切数据，不能把支撑和试件的质量计为防倾配重。
    records = {v['id']: v['candidate'] for v in base.read(
        PREV.parent/'x2d_upright_v7/exports/slicing_comparison.json')['parts']}
    records.update({k: v['record'] for k, v in base.read(PREV/'slicing.json')['parts'].items()})
    for name, (count, color, size) in replacements.items():
        # 斗和防倾脚的装机网格另行导出。此处只允许切片坐标的单个模型进入压缩包。
        folder = ROOT if name in PARTS else ROOT/name
        src, meta = folder/(name+'.stl'), base.read(folder/'slicing.json')
        assert meta['inputs'] == base.read(PREV/'slicing.json')['inputs']
        rec = records[name] = meta['parts'][name]['record']
        assert rec['stl_sha256'] == v11.sha(src) and not rec['warning_message']
        solid = trimesh.load_mesh(src)
        assert solid.is_volume and solid.is_watertight and base.MESH.components(solid) == 1
        assert np.allclose(solid.bounds, [[0, 0, 0], size], atol=.001)
        path = '01_parts/'+name+'.stl'
        rows.append(dict(id=name, path=path, quantity=count, kind='装机', PETG_color=color,
                         sha256=rec['stl_sha256'], size_mm=size))
        files[path] = src.read_bytes()
    # 只允许七个试件及十六种装机件相加。数量为二的部件必须按件数乘实际单件质量。
    assert len(rows) == 23 and len({r['id'] for r in rows}) == len(rows)
    assert sum(r['quantity'] for r in rows) == 21 and sum(r['quantity'] > 0 for r in rows) == 16
    assert not old_hash.intersection(r['sha256'] for r in rows)
    # 逐件汇总能防止迭代多次按四舍五入的材料总量相减而累积误差。
    totals = dict.fromkeys(previous['installed_estimates_g'], 0.)
    for row in rows:
        if row['quantity']:
            rec = records[row['id']]
            assert row['sha256'] == rec['stl_sha256']
            for k in totals:
                totals[k] += row['quantity']*rec['mass'][k]
    totals = {k: round(v, 3) for k, v in totals.items()}
    # 脚的圆柱头朝外，独立计入每侧两套。原轴与主板的螺丝数量不改。
    hardware = previous['hardware']
    hardware['skid'] = dict(M3x16=4, M3_nut=4, M3_washer=8)
    v11.save('print_quantities.json', dict(units='mm', STL_types=len(rows), distinct_installed_types=16,
             total_entities=21, installed_estimates_g=totals, hardware=hardware, parts=rows))
    # 装配图包含占位和软垫。图片不会扩大切片清单，也不能用作实体刃口尺寸图。
    for name, *_ in SHOTS:
        with Image.open(ROOT/(name+'.png')) as image:
            assert image.size == (1450, 1000)
            image.verify()
        files[name+'.png'] = (ROOT/(name+'.png')).read_bytes()
    for name in ['board-fit.svg', 'footprint.svg', 'print_quantities.json', 'PRINT_GUIDE.txt']:
        files[name] = (ROOT/name).read_bytes()
    # 侧脚压紧方向单独示意，避免把车内普通母装到车外螺钉头一侧。
    files['skid-fit.png'] = (ROOT/'skid/fit.png').read_bytes()
    # 发布包只收白名单内容。无整车、世界坐标件、预览五金或发送至设备的文件。
    with zipfile.ZipFile(ZIP, 'w') as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 0
            archive.writestr(info, data, zipfile.ZIP_DEFLATED)
    # 回读核验内部路径、内容和数量，避免压缩包完整却误收装车坐标的模型。
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == 33
        assert all(archive.read(k) == v for k, v in files.items())
        assert {k for k in files if k.endswith('.stl')} == {r['path'] for r in rows}
        assert all(hashlib.sha256(archive.read(r['path'])).hexdigest() == r['sha256'] for r in rows)
    print('PASS ZIP 16 types / 21 installed / 7 fit tests', totals)
    return totals


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.build:
        export(PARTS)
    if args.preview:
        preview([s[0] for s in SHOTS])
    # 默认路径复查几何和文件，重建整车、数量表、打印包和校验记录，不重切。
    modules, checks = main_parts()
    combined = groups(modules)
    checks.update(clearance(combined))
    paper()
    indices = assembly(combined)
    mass = package()
    # 面序是零基、左闭右开。外部独立评估脚本可以按件回读和复核重心。
    v11.save('verification.json', dict(checks=checks, groups=indices, installed_estimates_g=mass,
             view_sha256=v11.sha(VIEW), zip_sha256=v11.sha(ZIP)))
