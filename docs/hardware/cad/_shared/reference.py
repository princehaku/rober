"""四轮同高接地的准静态比较。只读发布件，不涉及行车指令、实机或打印任务。"""
from pathlib import Path
from dataclasses import dataclass
import hashlib
import io
import json
from math import cos, radians, sin

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
KIT = HERE/'baseline'
# X 朝相机，Z 向上。计算用离地高度。STL 车面坐标换到地面后再做力矩。
G = 88.52225025
PIN = np.array([-107., G+77])
# 转换到同一坐标便于直接查实导顶点。料口为坡面顶缘，跳过侧墙与下方加强筋。
LIP = np.array([-120., G+77+3+25+20*25/45])
A = np.array([-50., G+62])
B0 = np.array([35., G+67])


@dataclass(frozen=True)
class Inputs:
    # 用户给出的旧车含电池、主板和立柱。独立展开后严格从旧车总重中扣回。
    weighed_g: float = 700
    pi_g: float = 30
    camera_g: float = 50
    old_posts_g: float = 20
    # 旧车上层架和新柱、线材等净变化未知，可在重称后按约定增减。
    # 此处用净替换量，不会再把旧柱质量加一遍。
    net_change_g: float = 0
    core_x_from_mid: float = 0
    core_ground_z: float = 45
    # 手册与商家图只有板和电机的参考重量，前置相机、螺丝及软垫均为假设值。
    rear_fastener_g: float = 10
    drive_fastener_g: float = 10
    motor_g: float = 9.5
    # 以两铰间归一化位置近似传动质心，默认值取自合拢时的实网格质心投影。
    drive_fraction: float = .45
    radar_g: float = 0
    load_g: float = 500
    # 装在主斗中部的代表质点高于平底 25 mm。挂料时采用另一独立不利包络。
    load_height_mm: float = 25
    overhang_mm: float = 25
    raised_mm: float = 25
    # 外轮毂轴心投影作为名义接地点。接触线移动另作敏感性分析。
    rear_line_shift_mm: float = 0


def read(path):
    # 从磁盘重读当前清单，避免把上次执行的缓存误作新切片输入。
    return json.loads(path.read_bytes())


# 保留原装车面序的区间，截去底盘和无关末段，避免保留可误印的旧整车。
# 零起点半开区间与发布脚本一致，原 546006 个底盘面由 vendor 原件补回。
# 对照面组和清单共同冻结。切片条件、数量或接触面改动后需重新建立基线。
LOCKS = {
    "drive.json": "23b509e9268a03db32245a02c6e93164870d53f34f5bb162d9ca02fdb1b98c4e",
    "geometry.npz": "1d9ae100a4a5506d6fb2fe60dc5698a2105310d684be330ca57d32c600f35555",
    "print_quantities.json": "4061d5090d41ce90c1d02ea11848f4f9c65af23699542007542bcf79abb8cfc2",
    "results.json": "f3b1e70901fbc81da2276a20b06e7a1888d744030802d2339223e3e21bade9e7",
    "shoulder.png": "875c288200bf4b7419a5f82b8943bdc17d7bb2471cda69ba9b53c1c598740a55",
    "slicing.json": "4ec715c2ac9c1a637bcda220e582c65807168ac01255be9a5f4892821397578c",
    "slicing_comparison.json": "1e5768042a680f74dbab5d76e8abe4579b2de2127ed5502cef92a9bfca908b61"
}


def frozen_triangles():
    # 底盘由厂家 STL 还原，先做独立指纹校验以识别错误版本和变换。
    for name, digest in LOCKS.items():
        assert hashlib.sha256((KIT/name).read_bytes()).hexdigest() == digest, name
    shell = trimesh.load_mesh(HERE.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    shell.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359+G], [0, 0, 0, 1]])
    body = shell.triangles.astype('<f4')
    assert hashlib.sha256(body.tobytes()).hexdigest() == (
        'dec29116560a35e45a4527c292e1c81730928d93bfc5cafcf22002daceca54a3')
    # 恢复二进制 STL 读入的浮点精度。分组面号与原稳定性记录完全一致。
    with np.load(KIT/'geometry.npz', allow_pickle=False) as data:
        return np.concatenate([body, data['frozen']]).astype(float)


def upper_mesh():
    # 体积分布必须取归零前的完整打印拓扑，装车面组只用于坐标校对。
    with np.load(KIT/'geometry.npz', allow_pickle=False) as data:
        payload = data['upper_stl'].tobytes()
    return trimesh.load_mesh(io.BytesIO(payload), file_type='stl')


def source_data():
    # 原车真实 STL 保留四轮胎纹。四个轴心以最外圈顶点拟合圆，分开前后、左右。
    shell = trimesh.load_mesh(HERE.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl', process=False)
    shell.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359+G], [0, 0, 0, 1]])
    pts = shell.vertices
    assert abs(pts[:, 2].min()) < .001
    centers, toes = [], []
    # 原厂轮毂外端突出胎侧，截取两侧最外端同心圆，不借助截图推比例。
    # 原车模型的两侧轮毂存在微小的纵向偏移，平均后仅用于侧视支点线。
    for sx in (-1, 1):
        for sy in (-1, 1):
            zone = pts[(sx*(pts[:, 0]+22) > 0) & (sy*pts[:, 1] > 45)]
            q = np.unique(zone[sy*zone[:, 1] > 86], axis=0)[:, [0, 2]]
            x, z, _ = np.linalg.lstsq(np.column_stack([2*q, np.ones(len(q))]),
                                      np.sum(q*q, axis=1), rcond=None)[0]
            centers.append([x, z])
            # 纹块离散最低点和轮心投影会偏开，应同时记录，避免把胎纹姿态当成全程支点。
            toes.append(zone[zone[:, 2] < .001].mean(0)[:2].tolist())
    rear, front = np.array(centers).reshape(2, 2, 2).mean(1)[:, 0]
    assert abs(front-rear-96.998) < .001 and np.allclose(np.array(centers)[:, 1], 40.58635, atol=.001)
    assert np.allclose(np.diff(np.array(toes)[:, 0].reshape(2, 2), axis=0), front-rear, atol=.001)
    # 校验原厂柱位和末次实导文件。固定面号只在本次冻结 SHA 下有效。
    view = frozen_triangles()
    assert np.allclose(view[:546006], shell.triangles, atol=.001)
    # 复用上一版装车分组，两下条相同只平移。查看件中的雷达只是圆柱占位。
    # 体积心来自每个分组自身的面，不能对整车按同密度求心。
    def group(start, end):
        triangles = view[start:end]
        return trimesh.Trimesh(triangles.reshape(-1, 3), np.arange(3*len(triangles)).reshape(-1, 3))
    bucket = group(549714, 553384)
    # 整车二次编码后部分共边在浮点坐标下合并，单件仍按原始打印网格计算。
    # 比对整车全部上盖顶点后使用未搬移的单体拓扑，避免浮点焊接丢面。
    upper = upper_mesh().apply_transform(
        [[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, G+1], [0, 0, 0, 1]])
    assert np.allclose(view[602218:613026], upper.triangles, atol=.00002)
    middle = group(597822, 602218)
    bottom = group(594566, 596194)
    assert all(g.is_volume for g in (upper, bucket, bottom, middle))
    # 后轴圆柱中心、斜坡下端、上端和延长唇直接比对装车 STL。
    axle = group(546234, 549714)
    assert np.allclose(axle.bounds.mean(0)[[0, 2]], PIN, atol=.001)
    for p in [LIP, [-100, G+105], [-55, G+80]]:
        assert np.linalg.norm(bucket.vertices[:, [0, 2]]-p, axis=1).min() < .001
    # 套孔以上和中央板两侧保持 58×86。用实导柱心反算，不采用屏幕截图比例。
    for x in [-29, 29]:
        for y in [-43, 43]:
            q = middle.vertices
            r = np.linalg.norm(q[:, :2]-[x, y], axis=1)
            assert abs(r.min()-2.7) < .001
    # 通过摘要匹配旧机构的原切片记录，只有 model_g 随车运动。
    records = {i['id']: i['candidate'] for i in read(KIT/'slicing_comparison.json')['parts']}
    records.update({k: v['record'] for k, v in read(KIT/'slicing.json')['parts'].items()})
    manifest = read(KIT/'print_quantities.json')
    masses = {}
    # 结构总质量必须和发布清单相符。裙边、支撑及单独试板不随车上路。
    # 按零件标识和二进制摘要双重匹配，防止出现旧斗和新盖混算。
    for row in manifest['parts']:
        if row['quantity']:
            k = row['id']
            assert row['sha256'] == records[k]['stl_sha256']
            masses[k] = row['quantity']*records[k]['mass']['model_g']
    assert len(masses) == 15 and abs(sum(masses.values())-manifest['installed_estimates_g']['model_g']) < .002
    # 对塔架局部按体积比例计重。两条柱脚切于车面上方 50，补平切口在原点平面，锥体积为零。
    t = upper.triangles
    tower = t[(t[:, :, 0].min(1) > 70) & (t[:, :, 2].max(1) > G+50.001)]
    origin = np.array([100., 0., G+50])
    assert abs(tower[:, :, 2].min()-origin[2]) < .001
    u = tower-origin
    dv = np.linalg.det(u)/6
    tower_center = (dv@u.sum(1))/(4*dv.sum())+origin
    tower_mass = masses['upper']*dv.sum()/upper.volume
    # 原厂车尾和固定灰色后耳分开计。50 mm 方块取全宽最保守投影。
    stats = dict(axle_xz=centers, lowest_xy=toes, rear=rear, front=front, wheelbase=front-rear,
                 tail_x=shell.bounds[0, 0], fixed_back_x=upper.bounds[0, 0], ground_to_deck=G,
                 pivot=PIN.tolist(), lip=LIP.tolist(), model_g=sum(masses.values()), parts_g=masses,
                 tower_g=tower_mass, tower_xz=tower_center[[0, 2]].tolist(),
                 max_with_radar=view[:, :, 2].max(), max_no_radar=upper.bounds[1, 2],
                 bucket_top=bucket.bounds[1, 2])
    for key, mesh in [('upper', upper), ('bucket', bucket), ('bottom', bottom), ('middle', middle)]:
        stats[key+'_xz'] = mesh.center_mass[[0, 2]].tolist()
    return stats, bucket.vertices[:, [0, 2]]


def rotate(p, angle):
    # 正角使前端升高，唇口向后转出。
    c, s = cos(radians(angle)), sin(radians(angle))
    return (np.asarray(p)-PIN)@np.array([[c, s], [-s, c]])+PIN



# 保持前后两组重心试算的坡度与扰动一致，便于直接核对轮载变化。
CONDITIONS = [('flat', 0, 0), ('slope', 5, 0), ('disturb', 5, .05)]
