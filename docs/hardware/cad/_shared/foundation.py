"""现行底条、柱顶、控制区和传动净空核验。"""
from pathlib import Path
import importlib.util
import subprocess

import ezdxf
import numpy as np
import trimesh

# 按文件定位共享库，允许从不同工作目录运行，避免导入同名外部模块。
ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('build_tools', ROOT/'build.py')
v11 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v11)
geom = v11.load('mechanical_geometry', ROOT/'geometry.py')
refs = v11.load('baseline_data', ROOT/'reference.py')
rim = geom.rim


def cad(file, name, options=()):
    # 每次只开一个分组。板与软环始终留在查看件，不能冒充 PETG。
    # 二进制减少柱孔边界被截断的风险，三张 PNG 只用正交投影。
    flags = ['--export-format', 'binstl'] if file.suffix == '.stl' else []
    p = subprocess.run([v11.EXE, *flags, '-o', str(file), *options, '-D', f'stack_view="{name}"',
                        str(ROOT/'stack.scad')], capture_output=True, timeout=260, check=True)
    # 导出工具有时写出失效网格仍返回零，必须同时核对模型和内核错误。
    assert not any(s in p.stderr for s in [b'ERROR:', b'EXPORT-WARNING', b'not a valid 2-manifold']), p.stderr[-1000:]


def verify_foundation(rails, car):
    # 厂家独立中央板可能与车壳共面。只允许支承于已知壳面上、下两层均完整的区域。
    shell = [car.triangles[278:684], car.triangles[35210:35616]]
    # 额外保存各条真实接触面积，壳面硬度及平面度仍须实测。
    footprints = []
    for rail, y in zip(rails, (-43, 43)):
        contact = rail.triangles[np.max(abs(rail.triangles[:, :, 2]), axis=1) < .001]
        # 整个着地投影限定在宽 4 的窄条。中心孔有 Ø8.2 让位，壳上原孔只落于让位内部。
        assert abs(contact[:, :, 1]-y).max() < 2.001
        # 沿底面三角形裁切，核对联梁本体与两端短足面积总和。
        area = geom.area_in_box(contact, np.array([-40, y-3]), np.array([40, y+3]))
        # 窄底与柱根开口相交会分成三片着地区，不能把整条外包面积计入。
        assert abs(area-249.1575) < .01
        footprints.append(round(area, 3))
        # 车面上的三块连续矩形覆盖全部接触投影，Y 两侧额外各放宽 1 mm。
        # 在两处柱孔正下方保留宽六毫米排除区，必须先证实投影避开它。
        for x in (-29, 29):
            assert geom.area_in_box(contact, np.array([x-3, y-2]), np.array([x+3, y+2])) < .0001
        for a, b in [(-40, -32), (-26, 26), (32, 40)]:
            for surface in shell:
                assert abs(geom.area_in_box(surface, np.array([a, y-3]), np.array([b, y+3]))-(b-a)*6) < .001
        # 全区域与原车最高凸起比较，轮胎、中心板和天线均保留。
        geom.empty(car, [-40, y-7.01, .001], [40, y+7.01, 48])
    print('PASS full chassis lands', footprints, 'mm2')
    return footprints


def top_check(upper, x, y):
    # 正式上段和试配件均核对柱肩、顶口、井与完整轴向通道。
    assert not geom.vertical_intervals(upper, x, y)
    assert np.allclose(geom.vertical_intervals(upper, x+2, y), [[40, 42]])
    # 验孔底、孔顶和工具井开口，最后一段呈喇叭口，不能用直井尺寸代替。
    for z, r in [(18.05, 3.55), (19, 2.7), (33.2, 2.7), (39.9, 2.7),
                 (40.9, 1.45), (43.1, 4.3), (49.999, 5.2835)]:
        rim(upper, x, y, z, r)
    # 轴向接触面从 Z18 开始，即便柱顶母未上也不能有薄膜封孔。
    assert np.allclose(geom.vertical_intervals(upper, x+6.2, y)[0], [18, 50])


def interfaces(rails, middle, upper, coupon, foam):
    # 双孔下条整段套入后中圈落座，Ø8.2 根部让位至 Z2，斜面在 Z3.4 回到 Ø5.4。
    # 最小径向余量采用对边 4.0 正六角理论外包络，顶端另核 M2.5 螺杆。
    top_check(coupon, 0, 0)
    # 名义居中余量只覆盖铜柱横截面，四柱实际平行度和打印偏心需要试装。
    margin = 100.
    for x, y in geom.POSTS:
        rail = rails[int(y > 0)]
        for mesh in [rail, middle, foam]:
            assert not geom.vertical_intervals(mesh, x, y)
        # 柱根先过大孔，之后是接近 45° 的过渡，最后检查柱体直孔。
        for z in [.1, 1.99, 2.7, 3.41, 7.9]:
            rim(rail, x, y, z, max(2.7, min(4.1, 6.1-z)))
        # 中段底部的小倒角利于分离首层外沿和顺着六角柱滑入。
        for z in [8.1, 9.01, 12.2, 16.9]:
            d = rim(middle, x, y, z, max(2.7, 11.3-z))
            margin = min(margin, d-2.0/np.cos(np.pi/6))
        # 实际接触路径按 36 条径向射线核实，四环只接触下段顶面和中段软环。
        for a in np.arange(1, 361, 10)*np.pi/180:
            px, py = x+5.5*np.cos(a), y+5.5*np.sin(a)
            assert abs(geom.vertical_intervals(rail, px, py)[-1][-1]-8) < .001
            assert np.allclose(geom.vertical_intervals(middle, px, py), [[8, 17]])
            assert np.allclose(geom.vertical_intervals(foam, px, py), [[17, 18]])
            assert abs(geom.vertical_intervals(upper, px, py)[0][0]-18) < .001
        # 四柱间的铜柱位置和角向不变。软环须居中，外缘与内缘都要落在平面。
        rim(foam, x, y, 17.5, 4.5)
        assert 7*np.cos(np.pi/64)-6.5 > .49 and 4.5*np.cos(np.pi/64)-4 > .49
    # 铜柱肩上段按螺纹大径计，六角截面按对边换算出的对角宽度计。
    assert margin > .38 and 1.45*np.cos(np.pi/64)-1.25 > .19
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
        for x, y in geom.POSTS:
            assert geom.closest([x, y], edges) > 9.48
    print('PASS three sleeves, shoulder and pad contact', round(margin, 4))
    return round(margin, 4)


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
            start, end = geom.vertical_intervals(main, x, a*y)[0]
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
    # 保留前控件验证。低位三角顶点须在新柱身外，另用截面核查棱边的内切半径。
    for x, y in geom.POSTS:
        # 孔的开口、挡台和工具井在新件实测，不能由旧件的通道通过反推。
        top_check(main, x, y)
        assert np.linalg.norm(low[:, :, :2] - [x, y], axis=2).min() > 2.699
    print('PASS sleeve, antenna, front controls, vertical install', tool_gap)
    return round(tool_gap, 3)


def dxf_check():
    # 旧上板和车面按同一组孔定位。图纸视向相差九十度，须先从实体坐标转世界坐标。
    data = refs.read(ROOT/'mount_reference.json')
    result = {}
    for label, diameter in [('upper', 2.6), ('lower', 2.05)]:
        plate = data['plates'][label]
        doc = ezdxf.readfile(ROOT.parents[3]/plate['file'])
        centers = []
        # 确认所用数据是本地厂家图上八个实体圆的原始标注，未按用户照片缩放。
        for item in plate['holes']:
            e = doc.entitydb[item['handle']]
            assert e.dxftype() == 'CIRCLE' and abs(2*e.dxf.radius-diameter) < .0001
            u, v, _ = e.ocs().to_wcs(e.dxf.center)
            point = (u-130.837759, v-220.264173) if label == 'upper' else (v-466.694635, 292.645451-u)
            centers.append(tuple(np.round(point, 5)))
        # 两图重合仅代表柱位一致，孔径不能识别牙型或是否攻牙。
        assert len(centers) == 4 and set(centers) == {tuple(p) for p in geom.POSTS}
        result[label] = dict(holes=[h['handle'] for h in plate['holes']], diameter_mm=diameter)
    print('PASS DXF', result)
    return result


def hardware(posts, nut, washer, upper):
    # 防止仅改图注。每一件铜柱和每一组母垫均需真实写入整车模型。
    assert all(m.is_volume and v11.components(m) == 4 for m in (posts, nut, washer))
    caps = trimesh.util.concatenate([nut, washer])
    # 柱身和螺杆为一体，螺牙取最大包络。母垫穿孔带可见细缝以防查看件混壳。
    assert np.allclose(posts.bounds[:, 2], [0, 46]) and np.allclose(caps.bounds[:, 2], [42, 44.55])
    # 四孔样板只试顶口，需先移回以四柱中心为零点的装车坐标。
    sample = trimesh.load_mesh(ROOT/'parts/mount_coupon.stl').apply_translation([-38, -52, 40])
    larger = trimesh.load_mesh(ROOT/'parts/coupon_af45.stl').apply_translation([-11, -11, 18])
    # 粗柱试件保留同一顶孔，只有过柱直径独立变为六毫米。
    assert rim(larger, 0, 0, 26, 3)-2.25/np.cos(np.pi/6) > .39
    rim(larger, 0, 0, 41, 1.45)
    rim(larger, 0, 0, 43, 4.3)
    for x, y in geom.POSTS:
        # 内切半径证明六角对边，外牙计算按公称大径上界。
        rim(posts, x, y, 30, 2)
        rim(posts, x, y, 45, 1.25)
        rim(caps, x, y, 42.22, 1.35)
        rim(caps, x, y, 43, 1.275)
        # 按实际顶面截线的外角最大半径核螺母外接圆与垫圈实际直径。
        for z, radius in [(42.3, 3), (43.5, 2.5/np.cos(np.pi/6))]:
            edges = trimesh.intersections.mesh_plane(caps, [0, 0, 1], [0, 0, z])
            distances = np.linalg.norm(edges[:, :, :2]-[x, y], axis=-1)
            assert abs(distances[distances < 4].max()-radius) < .001
        # 四孔薄桥验证实际柱距和座深，单柱试件另外验证整段套孔。
        assert not geom.vertical_intervals(sample, x, y)
        for z, r in [(40.1, 1.45), (41.9, 1.45), (42.1, 4.3), (49.999, 5.2835)]:
            rim(sample, x, y, z, r)
        # 从梁上方放入工具，不能只测井底口径。上盖里其它高位支座也必须避让。
        geom.empty(upper, [x-3.75, y-3.75, 50.001], [x+3.75, y+3.75, 141])
        for a in np.arange(1, 360, 10)*np.pi/180:
            # Ø3.5 检测环在对边四毫米的柱肩内，确认上盖及四孔样片整周坐实。
            px, py = x+1.75*np.cos(a), y+1.75*np.sin(a)
            for m, band in [(posts, [0, 40]), (upper, [40, 42]), (sample, [40, 42]), (washer, [42, 42.55]), (nut, [42.55, 44.55])]:
                assert np.allclose(geom.vertical_intervals(m, px, py), [band], atol=.001)
    # 对边四毫米的理想正六角肩面积，扣除完整圆形顶孔。实物还需扣倒角与根部圆弧。
    shoulder = 8*np.sqrt(3)-np.pi*1.45**2
    # 以最大厚度垫、普通母和多一整牙为本版设计预算，五毫米有效牙只有零公差余量。
    needed = 2+.55+2+.45
    # 设计套筒最大外径 7.5，井内按实际多边形的最小内切半径校核。
    # 肩部偏心由牙顶过孔控制，单柱样件和四孔样板需要分别检查。
    tool = 4.3*np.cos(np.pi/64)-3.75
    offset = 1.45*np.cos(np.pi/64)-1.25
    assert needed == 5 and shoulder > 7.24 and tool > .54 and offset > .198
    print('PASS M2.5 shoulder, washer, nut, tool, coupons', shoulder, tool, offset)
    return dict(full_thread_required_mm=needed, shoulder_nominal_mm2=round(shoulder, 3),
                thread_radial_clearance_mm=round(offset, 4), socket_radial_clearance_mm=round(tool, 4))


def drive_bounds():
    # 用现行包内的七个传动件反算局部坐标，对照切片前归零量和打印旋转。
    # 旧版网格核验表仅抽取这七条的摘要及归零量，输入换件时立即拒绝。
    keys = refs.read(refs.KIT/'drive.json')
    offsets = {'slider': [0, 0, 23], 'input_gear': [0, 0, 2.2], 'shaft_cap': [-6, 0, 8.1]}
    bounds = {}
    for name, record in keys.items():
        path = ROOT/'parts'/(name+'.stl')
        assert v11.sha(path) == record['sha256']
        mesh = trimesh.load_mesh(path)
        # 旧内轴只按轴向归零，止推片没有平移，不能二次扣减包围盒。
        if name == 'screw':
            mesh.apply_translation([0, 0, 6])
        elif name != 'washer':
            mesh.apply_translation(record['native_print_min_mm'])
            if name in offsets:
                mesh.apply_translation(offsets[name])
            else:
                # 上下壳分别朝正负 Y 平放。先恢复切片偏移，再绕 X 轴转回。
                angle = {'lower_shell': np.pi/2, 'upper_shell': -np.pi/2}[name]
                mesh.apply_transform(trimesh.transformations.rotation_matrix(angle, [1, 0, 0]))
        # 保留传动连续扫掠下界。主动回转件使用全圆半径，止推片装在局部 Z7.4。
        radial = (np.linalg.norm(mesh.vertices[:, :2], axis=1).max()
                  if name in ('input_gear', 'shaft_cap', 'screw') else abs(mesh.vertices[:, 1]).max())
        zmin = mesh.bounds[0, 2] + (7.4 if name == 'washer' else 0)
        # 未下移的铰点来自 upright_dump.scad 的 deck_top + fixed_pin_above_deck。
        bounds[name] = 72 + min(0., zmin) - radial
    return bounds
