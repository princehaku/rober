"""M2.5 车柱套件。默认复核并重写查看件和试装包，所有切片仅在本地执行。"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import ezdxf
import numpy as np
import trimesh
from PIL import Image

# 复用已验的板孔、车壳、斜撑、运动和切片算法，旧目录不产生任何输出。
ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent/'m3_40_stack'
spec = importlib.util.spec_from_file_location('prior_stack', PREV/'release.py')
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
opi, braced, base, v11 = prev.opi, prev.braced, prev.base, prev.v11
# 上版函数把路径从模块级变量读取，改变输出根后才允许调用。
# 旧车模从冻结 SHA 和明确区间读取，新视图不允许使用整组保留的快捷方式。
prev.ROOT = braced.ROOT = v11.ROOT = ROOT
VIEW = ROOT/'M25-40-stack-VIEW-ONLY.stl'
ZIP = ROOT/'M25-40-stack-X2D-PETG.zip'
# 先出小件。备用样柱供量出对边 4.5 后另导全组时试配。
PARTS = {'coupon': prev.PARTS['coupon'], 'coupon_af45': prev.PARTS['coupon'],
         'mount_coupon': (0, '白色', [76, 104, 10]), **prev.PARTS}
prev.PARTS = v11.PARTS = PARTS
# 同轴图和装车图复用前版视角，新增剖面只用于显示安装顺序与接触边界。
SHOTS = [*prev.SHOTS, ('shoulder', [81, 0, 0], [11, 0, 34], 105)]


def cad(file, name, options=()):
    # 唯一单独切换柱身对边的成品是第二档试件，避免默认主件混入粗柱套孔。
    args = ['-D', 'post_af=4.5'] if name == 'coupon_af45' else []
    prev.cad(file, name, [*args, *options])


def export():
    # 先按同一坐标系重导全部真实单件，再交由固定版本 X2D 离线切片。
    for name in PARTS:
        cad(ROOT/(name+'.stl'), name)
        print('Exported', name, flush=True)
        v11.slice_parts([name])


rim = prev.rim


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
        area = braced.area_in_box(contact, np.array([-40, y-3]), np.array([40, y+3]))
        # 窄底与柱根开口相交会分成三片着地区，不能把整条外包面积计入。
        assert abs(area-249.1575) < .01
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


def top_check(upper, x, y):
    # 正式上段和试配件均核对柱肩、顶口、井与完整轴向通道。
    assert not base.COMMON.vertical_intervals(upper, x, y)
    assert np.allclose(base.COMMON.vertical_intervals(upper, x+2, y), [[40, 42]])
    # 验孔底、孔顶和工具井开口，最后一段呈喇叭口，不能用直井尺寸代替。
    for z, r in [(18.05, 3.55), (19, 2.7), (33.2, 2.7), (39.9, 2.7),
                 (40.9, 1.45), (43.1, 4.3), (49.999, 5.2835)]:
        rim(upper, x, y, z, r)
    # 轴向接触面从 Z18 开始，即便柱顶母未上也不能有薄膜封孔。
    assert np.allclose(base.COMMON.vertical_intervals(upper, x+6.2, y)[0], [18, 50])


def interfaces(rails, middle, upper, coupon, foam):
    # 双孔下条整段套入后中圈落座，Ø8.2 根部让位至 Z2，斜面在 Z3.4 回到 Ø5.4。
    # 最小径向余量采用对边 4.0 正六角理论外包络，顶端另核 M2.5 螺杆。
    top_check(coupon, 0, 0)
    # 名义居中余量只覆盖铜柱横截面，四柱实际平行度和打印偏心需要试装。
    margin = 100.
    for x, y in base.POSTS:
        rail = rails[int(y > 0)]
        for mesh in [rail, middle, foam]:
            assert not base.COMMON.vertical_intervals(mesh, x, y)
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
            assert abs(base.COMMON.vertical_intervals(rail, px, py)[-1][-1]-8) < .001
            assert np.allclose(base.COMMON.vertical_intervals(middle, px, py), [[8, 17]])
            assert np.allclose(base.COMMON.vertical_intervals(foam, px, py), [[17, 18]])
            assert abs(base.COMMON.vertical_intervals(upper, px, py)[0][0]-18) < .001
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
        for x, y in base.POSTS:
            assert opi.closest([x, y], edges) > 9.48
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
    # 保留前控件验证。低位三角顶点须在新柱身外，另用截面核查棱边的内切半径。
    for x, y in base.POSTS:
        # 孔的开口、挡台和工具井在新件实测，不能由旧件的通道通过反推。
        top_check(main, x, y)
        assert np.linalg.norm(low[:, :, :2] - [x, y], axis=2).min() > 2.699
    print('PASS sleeve, antenna, front controls, vertical install', tool_gap)
    return round(tool_gap, 3)


def assembly(rails, middle, upper, devices, foam, car, posts, caps):
    # 在未经改动的加固版整车中只保留原厂、相机、胶、斗、驱动和雷达。
    # 以不可变散列和各分组位置核对旧底盘，完全剔除旧盖、旧插头与旧无孔占位。
    src = PREV.parent/'m3_40_braced/M3-40-braced-VIEW-ONLY.stl'
    assert v11.sha(src) == '0472e5368d4fd0592860d42ef8c362286169d3853965590e911944b543260812'
    mesh = trimesh.load_mesh(src, process=False)
    z = -car.bounds[0, 2]
    assert np.allclose(mesh.triangles[:546006], car.triangles+[0, 0, z], atol=.001)
    assert len(mesh.faces) == 612820
    # 原车最后一面之后跳过历史四柱。相机和胶之后跳过旧插头。
    # 雷达之后为旧母垫、旧框和旧电子件，都由新件替代。
    faces = np.concatenate([mesh.faces[:546006], mesh.faces[546598:546826], mesh.faces[548402:596734]])
    kept = trimesh.Trimesh(vertices=mesh.vertices, faces=faces, process=False)
    # 路面归零仅作用在整车文件，验证仍以厂家顶面为 Z0。
    # 三段的打印原点不同，前面已分别回转和平移。所有五金现在使用模型车坐标。
    current = trimesh.util.concatenate([*rails, middle, upper, devices, foam, posts, caps]).apply_translation([0, 0, z])
    out = trimesh.util.concatenate([kept, current])
    VIEW.write_bytes(b'WAVE ROVER M2.5 AF4 three-level sleeves | VIEW ONLY | NOT FOR PRINTING'.ljust(80)+out.export(file_type='stl')[80:])
    # 查看件允许多个独立网格，关键是整车位置及面序可逐三角回读。
    actual = trimesh.load_mesh(VIEW, process=False)
    assert abs(actual.bounds[0, 2]) < .001 and np.allclose(actual.triangles, out.triangles, atol=.001)
    print('PASS vehicle', len(actual.faces))
    return len(actual.faces)


def check():
    rails, middle, upper, coupon = prev.mesh_set()
    # 厂家车体保留所有轮胎、控件、天线、排针及共面电子部分。
    car = trimesh.load_mesh(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    land = verify_foundation(rails, car)
    # 确认未误改四个前后矩形脚、斜撑、顶面工具井和前方四控件接近通道。
    braced.footprint(car, upper)
    control = clearance(upper, car)
    chord = braced.section(upper, [190, 2816.886, 319.527])
    with tempfile.TemporaryDirectory() as directory:
        # 仅用临时文件携带非 PETG 组件，避免独立软环被误打成硬塑料。
        def part(name):
            file = Path(directory)/(name+'.stl')
            cad(file, name)
            return trimesh.load_mesh(file)
        foam, devices = part('soft'), part('devices')
        posts, nut, washer = part('posts'), part('nut'), part('washer')
        # 四块矩形垫按已校核足印建模，受压厚度 1 mm。它们和软环都不打印。
        pads = part('pads')
        assert base.MESH.components(pads) == 4 and abs(pads.volume-816) < .001

        caps = trimesh.util.concatenate([nut, washer])
    # 以真实网格比较从底板到软环的接触，再独立核对主板的四角和插头。
    # 接触验证只证明理想平面相合，不能将软材压缩量当作已知。
    radius = interfaces(rails, middle, upper, coupon, foam)
    foam = trimesh.util.concatenate([foam, pads])
    result = prev.board_service(middle, upper, devices, car)
    # 位置误差按径向分别记录，不能把过柱余量和过牙余量相加。
    result.update(hardware=hardware(posts, nut, washer, upper), dxf=dxf_check(), rail_land_mm2=land,
                  control_tool_min_gap_mm=control, post_body_radial_min_mm=radius,
                  pillar_pitch_mm=[58, 86], section_mm=chord, stack_mm=[8, 9, 1, 22],
                  vehicle_faces=assembly(rails, middle, upper, devices, foam, car, posts, caps))
    return result



def dxf_check():
    # 旧上板和车面按同一组孔定位。图纸视向相差九十度，须先从实体坐标转世界坐标。
    data = base.read(ROOT.parent/'ground_dump_v0/mount_reference.json')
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
        assert len(centers) == 4 and set(centers) == {tuple(p) for p in base.POSTS}
        result[label] = dict(holes=[h['handle'] for h in plate['holes']], diameter_mm=diameter)
    print('PASS DXF', result)
    return result


def hardware(posts, nut, washer, upper):
    # 防止仅改图注。每一件铜柱和每一组母垫均需真实写入整车模型。
    assert all(m.is_volume and base.MESH.components(m) == 4 for m in (posts, nut, washer))
    caps = trimesh.util.concatenate([nut, washer])
    # 柱身和螺杆为一体，螺牙取最大包络。母垫穿孔带可见细缝以防查看件混壳。
    assert np.allclose(posts.bounds[:, 2], [0, 46]) and np.allclose(caps.bounds[:, 2], [42, 44.55])
    # 四孔样板只试顶口，需先移回以四柱中心为零点的装车坐标。
    sample = trimesh.load_mesh(ROOT/'mount_coupon.stl').apply_translation([-38, -52, 40])
    larger = trimesh.load_mesh(ROOT/'coupon_af45.stl').apply_translation([-11, -11, 18])
    # 粗柱试件保留同一顶孔，只有过柱直径独立变为六毫米。
    assert rim(larger, 0, 0, 26, 3)-2.25/np.cos(np.pi/6) > .39
    rim(larger, 0, 0, 41, 1.45)
    rim(larger, 0, 0, 43, 4.3)
    for x, y in base.POSTS:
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
        assert not base.COMMON.vertical_intervals(sample, x, y)
        for z, r in [(40.1, 1.45), (41.9, 1.45), (42.1, 4.3), (49.999, 5.2835)]:
            rim(sample, x, y, z, r)
        # 从梁上方放入工具，不能只测井底口径。上盖里其它高位支座也必须避让。
        opi.empty(upper, [x-3.75, y-3.75, 50.001], [x+3.75, y+3.75, 141])
        for a in np.arange(1, 360, 10)*np.pi/180:
            # Ø3.5 检测环在对边四毫米的柱肩内，确认上盖及四孔样片整周坐实。
            px, py = x+1.75*np.cos(a), y+1.75*np.sin(a)
            for m, band in [(posts, [0, 40]), (upper, [40, 42]), (sample, [40, 42]), (washer, [42, 42.55]), (nut, [42.55, 44.55])]:
                assert np.allclose(base.COMMON.vertical_intervals(m, px, py), [band], atol=.001)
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

def package():
    # 复用完整传动、斗、止推片和配套样件，禁止从目录遍历加入旧安装件。
    src = PREV/'M3-40-stack-X2D-PETG.zip'
    assert v11.sha(src) == 'd6b558e327754ad33acfaec8399f53983c5fe3d78f4f1bae95a5560d33691da1'
    # 冻结上版的正式件及样件路径，先核对散列后再借用斗、齿轮和轴套。
    with zipfile.ZipFile(src) as archive:
        previous = json.loads(archive.read('print_quantities.json'))
        rows = [r for r in previous['parts'] if r['id'] not in PARTS]
        files = {r['path']: archive.read(r['path']) for r in rows}
    # 从旧清单去掉两条底条、中框和盖的实际切片质量，试件没有装机消耗。
    materials = previous['installed_estimates_g']
    for name, count in [('bottom', 2), ('middle', 1), ('upper', 1)]:
        ref = base.read(PREV/'slicing.json')['parts'][name]['record']
        for k in materials:
            materials[k] -= ref['mass'][k]*count
    # 纸样中的绘图路径可能含与螺纹代号相同的字符，逐元素比较几何属性。
    for path in ['board-fit.svg', 'footprint.svg']:
        def geometry(folder):
            return [(e.tag, e.attrib) for e in ET.parse(folder/path).getroot().iter()]
        assert geometry(ROOT) == geometry(PREV)
    # 旧四柱及四孔试件与本版同名，强制确认所有更新文件均已换新。
    old_hash = {r['sha256'] for r in previous['parts'] if r['id'] in PARTS}
    # 一旦旧套筒、旧样柱、旧试板有任一网格漏换，发布必须失败。
    assert len(old_hash) == 5
    assert 'M3' not in ' '.join(ET.parse(ROOT/'footprint.svg').getroot().itertext())
    for name, (count, color, size) in PARTS.items():
        rec = base.read(ROOT/'slicing.json')['parts'][name]['record']
        assert rec['stl_sha256'] not in old_hash
        # 不把上段试片计入装机数量，避免误作额外支承。
        path = ('01_parts/' if count else '02_fit_tests/')+name+'.stl'
        rows.append(dict(id=name, path=path, quantity=count, kind='装机' if count else '试片',
                         PETG_color=color, sha256=rec['stl_sha256'], size_mm=size))
        files[path] = (ROOT/(name+'.stl')).read_bytes()
        for k in materials:
            materials[k] += rec['mass'][k]*count
    materials = {k: round(v, 3) for k, v in materials.items()}
    assert len(rows) == 22 and sum(r['quantity'] for r in rows) == 19 and sum(r['quantity'] > 0 for r in rows) == 15
    # 纸样按原尺寸保留四个主板槽和脚垫。新添四环与纸孔分开标明。
    svg = ET.parse(ROOT/'board-fit.svg').getroot()
    assert (svg.get('width'), svg.get('height'), svg.get('viewBox')) == ('210mm', '297mm', '0 0 210 297')
    for r in ['slot', 'safe']:
        def marks(root):
            return [e.attrib for e in root.iterfind('.//{*}rect') if e.get('class') == r]
        assert len(marks(svg)) == 4 and marks(svg) == marks(ET.parse(PREV/'board-fit.svg').getroot())
    assert {(int(e.get('cx')), float(e.get('r'))) for e in svg.iterfind('.//{*}circle')} == {
        (x, r) for x in [88, 105, 122, 139] for r in [4.5, 6.5]}
    # 车上原有四柱下端按既有固定方式复核，不计入新购螺钉。
    # 传动与主板分别统计，防止换柱时将其它关节的尺寸跟着改小。
    hardware_list = dict(chassis=dict(M25x40_plus6_AF4=4, M25_nut=4, M25_OD6_washer=4),
                         board=dict(M25x14=4, M25_nut=4, OD4_5_insulator=4, OD5x5_spacer=4, OD7_washer=8),
                         actuator_and_bucket=dict(M3x16=5, M3x30=4, M3_nut=13, M3_washer=12))
    # 数量表是装机数量的唯一机器可读入口，照片中的软垫和铜柱不归打印件。
    v11.save('print_quantities.json', dict(units='mm', STL_types=len(rows), distinct_installed_types=15,
            total_entities=19, installed_estimates_g=materials, hardware=hardware_list, parts=rows))
    # 整车彩图单独随查看文件交付，印件压缩包只收装配图。
    with Image.open(ROOT/'vehicle.png') as image:
        assert image.size == (1450, 1000)
        image.verify()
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
        assert archive.testzip() is None and len(archive.namelist()) == 30
        assert all(archive.read(k) == v for k, v in files.items())
        assert {k for k in files if k.endswith('.stl')} == {r['path'] for r in rows}
        assert all(hashlib.sha256(files[r['path']]).hexdigest() == r['sha256'] for r in rows)
    print('PASS ZIP 15 types, 19 installed, 7 fit tests', materials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if args.build:
        # 以导出 STL 原姿态和主热端固定参数实际切片。缓存按网格字节和配置决定。
        export()
    # 渲染严格在 STL 之后执行，使用回读模型展示三段关系。
    if args.preview:
        # 整车图在压缩包外，避免把查看网格误认作装机打印件。
        for name, angles, target, dist in [*SHOTS, ('vehicle', [66, 0, 44], [0, 0, 52], 950)]:
            cad(ROOT/(name+'.png'), name, ['--preview', '--projection=o', '--colorscheme=Tomorrow',
                '--imgsize=1450,1000', '-D', f'$vpr={angles}', '-D', f'$vpt={target}', '-D', f'$vpd={dist}'])
    # 默认路径也做完整验证，只有全部检查通过才刷新发布包。
    checks = check()
    # 核验通过才刷新清单和压缩包，散列与落盘产物一一对应。
    package()
    v11.save('verification.json', dict(checks=checks, view_sha256=v11.sha(VIEW), zip_sha256=v11.sha(ZIP)))
