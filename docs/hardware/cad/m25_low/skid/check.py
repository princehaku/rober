"""固定后脚的几何复核与 X2D PETG 离线切片，所有交付文件写在当前子目录。"""
from pathlib import Path
import importlib.util
import json
import tempfile

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
# 厂家资料与旧版冻结模板都以仓库相对路径只读引用，避免本机工作盘漂移。
CAD = HERE.parent.parent
VENDOR = CAD.parents[1] / 'vendor'
# 复用原车冻结切片协议，禁止默认输出回到历史批次。
spec = importlib.util.spec_from_file_location('skid_v11', CAD/'x2d_m3_posts_v11/build.py')
v11 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v11)
v11.ROOT = HERE
# 以同一张单件打印两份，防止把查看件导入切片器作为同一件。
v11.PARTS = {'skid': (2, '绿色', [32.5, 114.02, 5])}
# 工具目录未安装额外图库，使用历史脚本按共边检查连通性。
components = v11.load('skid_parts', CAD/'x2d_lightweight_v6/export.py').components


def triangles(mesh):
    # 保留世界坐标，忽略三角形的写出次序和环绕起点，避免变换被误视为同一件。
    return sorted(tuple(sorted(map(tuple, f))) for f in mesh.triangles.astype(np.float32))


def render(name):
    # 先在独立临时目录得到新几何，导出失败时保留已验件。
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp)/(name+'.stl')
        _, log = v11.cad(path, [f'skid_view="{name}"'], HERE/'skid.scad')
        # 几何内核报警后仍可能写出文件，禁止继续传入总成。
        assert 'WARNING:' not in log, log
        part = trimesh.load_mesh(path)
        assert part.is_volume and part.is_watertight, name
        # OpenSCAD 写出取整造成微小偏移，平移回原点以便统一复核。
        if name == 'skid':
            part.apply_translation(-part.bounds[0])
        # 只有一张需要摆床，另外两份数据是装配坐标，供整车引用。
        if name != 'ears':
            file = HERE/path.name
            if not file.exists() or triangles(trimesh.load_mesh(file)) != triangles(part):
                part.export(file)
            # 后续只使用磁盘件，以覆盖导出时的浮点截断。
            part = trimesh.load_mesh(file)
            assert part.is_volume and part.is_watertight, name
        print('PASS', name, part.bounds.tolist(), 'cm3', round(part.volume/1000, 4),
              'centre', part.center_mass.round(4).tolist(), 'pieces', components(part), flush=True)
        return part


def rims(mesh, y):
    # 在平面上提取只出现一次的边，仅这些边会限制垫片座或通孔。
    faces = mesh.faces[(abs(mesh.triangles[:, :, 1]-y) < .0001).all(axis=1)]
    # 对顶点编号排序保留边段本身，不能逐分量对坐标排序。
    pairs = np.concatenate([faces[:, [a, b]] for a, b in [(0, 1), (1, 2), (2, 0)]])
    edges, count = np.unique(np.sort(pairs, axis=1), axis=0, return_counts=True)
    for x, z in [(-109, 24), (-103, 9)]:
        lines = mesh.vertices[edges[count == 1]][:, :, [0, 2]]-[x, z]
        # 比对孔中心到边段的距离，避免将多边形外接半径当作通规半径。
        delta = lines[:, 1]-lines[:, 0]
        t = -(lines[:, 0]*delta).sum(1)/np.sum(delta*delta, axis=1)
        r = np.linalg.norm(lines[:, 0]+np.clip(t, 0, 1)[:, None]*delta, axis=1)
        # 直径 3.5、48 边形的内接半径约 1.746，满径 M3 仍留径向间隙。
        assert (r < 2).sum() == 48 and np.allclose(r[r < 2], 1.746, atol=.001)
        # 平垫最大半径 3.5，周围至少还要有 1.9 实料支承。
        assert r[r > 2].min() > 5.4


def inner_gap(mesh, sy, lo, hi):
    # 用上下界切线及带内全部顶点检查连续空间，不仅抽查几个截面。
    v = mesh.vertices
    # 三角形带内最低点只可能位于原顶点或两截面的边上。
    planes = [trimesh.intersections.mesh_plane(mesh, [0, 1, 0], [0, sy*y, 0])
              for y in (lo, hi)]
    samples = [v[(sy*v[:, 1] >= lo) & (sy*v[:, 1] <= hi)]]
    return np.concatenate(samples+[p.reshape(-1, 3) for p in planes])[:, 2].min()


def fit(upper, meshes):
    # 车面 Z0，X 为纵向，Y 向车侧，打印版面与车面之间只作刚体变换。
    world, single, hardware = (meshes[k] for k in ('world', 'skid', 'hardware'))
    assert components(world) == 2 and components(hardware) == 4
    # 主盖两耳必须与主体为同一个闭合体，独立落下的耳板不可接受。
    assert upper.is_volume and components(upper) == 1
    assert np.allclose(upper.bounds[:, 1], [-94, 94])
    assert np.allclose(hardware.bounds[:, 1], [-102.55, 102.55])
    assert np.isclose(abs(hardware.vertices[:, 1]).min(), 83.55)
    for sy in (-1, 1):
        # 从单件反变换匹配两侧所有顶点。每边两个孔，内外各验两个平面。
        points = world.vertices[world.vertices[:, 1]*sy > 0]
        # 外侧贴合面不许浮空或内穿。平躺打印时厚度方向为 Z。
        assert np.isclose(abs(points[:, 1]).min(), 94)
        native = points[:, [0, 2, 1]]*[1, 1, -sy]+[130, 84.52, 99]
        distances = np.linalg.norm(native[:, None, :]-single.vertices, axis=2)
        assert distances.shape[0] == distances.shape[1]
        assert max(distances.min(0).max(), distances.min(1).max()) < .001
        for mesh, sides in [(upper, (88.5, 94)), (world, (94, 99))]:
            for face in sides:
                rims(mesh, sy*face)
        # 最长杆配最薄外垫，杆端在 |Y|83.10。扳手由后向前平推，螺钉头外侧完全敞开。
        assert np.isclose(99+.45-16.35, 83.10)
        assert inner_gap(upper, sy, 83.1, 88.499) > 24+1.5
        # 薄扳手按头宽 12、厚 2 预留，另一螺钉中心在高度方向相距 15。
        # 内垫位置随厚度移动，给薄扳手多预留十分之一毫米轴向空间。
        assert inner_gap(upper, sy, 85.55, 88.05) > 24+6
        assert 24-9 > 6+3.5
    # 最短杆配最大母及最厚双垫，名义塑件厚度之外保留至少一牙。
    spare = 15.65-5.5-5-2*.55-2.4
    assert spare >= .5
    print('PASS 4 bolts / 16 rims, thread left', round(spare, 2), 'mm, width',
          round(float(hardware.extents[1]), 2), 'mm')


def motion(car, bucket, meshes):
    # 连续 0..40° 绕 Y 翻转。负向力臂取最大正弦，正向力臂取零，构造斗体高度下界。
    p = bucket.vertices
    # 该下界偏保守，两个分量的最小值不要求发生在同一个斗角。
    floor = (np.minimum(0, p[:, 0]+107)*np.sin(np.deg2rad(40))+np.minimum(p[:, 2], 77)).min()
    assert np.allclose(abs(bucket.bounds[:, 1]), 85) and floor > 42
    # 将新增五金和耳板全部纳入，实际车壳位置与车轮旋转的最坏横向尺寸保持分离。
    for name in ('world', 'hardware', 'ears'):
        mesh = meshes[name]
        # 即便向下延长落料区，刚性侧脚和螺杆也不进入中央 144 毫米。
        assert mesh.bounds[1, 2] < floor and abs(mesh.vertices[:, 1]).min() > 72
    pts, feet = car.vertices, meshes['world'].vertices
    level = pts[:, 2].min()
    # 需保留原车壳面基准。离地 4 毫米不能用后脚模型自身的最小 Z 归零。
    assert np.isclose(level, -88.52225)
    print('PASS bucket lower bound', round(float(floor), 3), 'mm, 144 mm discharge channel')
    for sy in (-1, 1):
        # 与 m25_40_stability/simulate.py 一致，从厂家轮毂两侧最外圆分别拟合轴心。
        axle = []
        for sx in (-1, 1):
            q = np.unique(pts[(sx*(pts[:, 0]+22) > 0) & (sy*pts[:, 1] > 86)], axis=0)[:, [0, 2]]
            axle.append(np.linalg.lstsq(np.column_stack([2*q, np.ones(len(q))]),
                                        np.sum(q*q, axis=1), rcond=None)[0][:2])
        (x, z), (front, _) = axle
        # 在两侧分别校验支点，保留厂家模型左右轮心微小偏移。
        assert np.isclose(front-x, 96.998) and np.isclose(z-level, 40.58635)
        # 轮胎绕轴滚动不改变 Y。对向内超出胎面的少量螺杆和母垫，另验完整旋转包络。
        tip = car.triangles
        band = tip[(tip[:, :, 0].min(1) < -22) & ((sy*tip[:, :, 1]).max(1) > 83)]
        top = z+np.linalg.norm(band[:, :, [0, 2]]-[x, z], axis=2).max()
        # 旋转半径取带内相交三角形全部顶点，保持保守估计。
        assert top < -10 and meshes['hardware'].bounds[0, 2] > 5
        gap = 94-(sy*pts[:, 1]).max()
        assert gap > 7.7 and 88.5-(sy*pts[:, 1]).max() > 2.2
        # 转动车身，轮心相对地面高度不变。求首触地角，不把有间隙的脚当成初始支点。
        legs = feet[sy*feet[:, 1] > 0][:, [0, 2]]-[x, z]
        def height(a):
            return (legs@np.array([np.sin(a), np.cos(a)])).min()+z-level
        # 在此角区间各点高度均下降，所以首个零点可由二分搜索求得。
        lo, hi = 0., np.deg2rad(10)
        assert np.isclose(height(lo), 4., atol=.003) and height(hi) < 0
        for _ in range(36):
            mid = (lo+hi)/2
            if height(mid) > 0:
                lo = mid
            else:
                hi = mid
        print(f'PASS Y{sy:+d} rolling gap {gap:.2f} mm, ground {height(0):.3f} mm, '
              f'touch {np.rad2deg(hi):.3f} deg, front lift {(front-x)*np.sin(hi):.2f} mm')


def run():
    # 每次核对输入 STL 与切片摘要，冻结构件避免仅因面序变化而重复切片。
    meshes = {k: render(k) for k in ('skid', 'ears', 'world', 'hardware')}
    part = meshes['skid']
    assert components(part) == 1 and np.allclose(part.bounds[0], 0)
    assert np.allclose(part.extents, v11.PARTS['skid'][2])
    report = HERE/'slicing.json'
    # 复用上轮已验切片的前提是单件哈希及完整配置都一致。
    prior = json.loads((CAD/'m25_40_stack/slicing.json').read_bytes())
    if (not report.exists() or
            json.loads(report.read_text())['parts']['skid']['record']['stl_sha256'] != v11.sha(HERE/'skid.stl')):
        v11.slice_parts(['skid'])
    saved = json.loads(report.read_bytes())
    assert saved['inputs'] == prior['inputs']
    record = saved['parts']['skid']['record']
    assert record['stl_sha256'] == v11.sha(HERE/'skid.stl')
    # 实切日志中余料和支撑都不能折入上车重量。
    assert record['mass']['support_g'] == 0 and not record['warning_message']
    # 五金假设统一钢密度，牙纹按满杆，实物、内六角孔及钢种须称量后再修订。
    print('PASS PETG', record['mass']['model_g'], 'g per foot, hardware estimate',
          round(meshes['hardware'].volume*7.85/1000, 3), 'g')
    # 装车复核必须从新上盖及新斗体实件读取，避免仅验证独立耳板。
    upper = trimesh.load_mesh(HERE.parent/'upper.stl').apply_transform(
        [[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, 1], [0, 0, 0, 1]])
    fit(upper, meshes)
    # 厂家车模对齐四柱孔中心，采用 m25_40_stack 的 Z0 壳面坐标。
    car = trimesh.load_mesh(VENDOR/'waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    car.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    motion(car, trimesh.load_mesh(HERE.parent/'bucket/world.stl'), meshes)


if __name__ == '__main__':
    run()
