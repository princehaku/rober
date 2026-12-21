"""四轮同高接地的准静态比较。只读发布件，不涉及行车指令、实机或打印任务。"""
from pathlib import Path
import argparse
from dataclasses import dataclass, asdict, replace
import hashlib
import json
from math import atan2, cos, degrees, radians, sin, tan

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
KIT = HERE.parent/'m25_40_stack'
# X 朝相机，Z 向上。计算用离地高度。STL 车面坐标换到地面后再做力矩。
G = 88.52225025
PIN = np.array([-107., G+77])
# 转换到同一坐标便于直接查实导顶点。料口为坡面顶缘，跳过侧墙与下方加强筋。
LIP = np.array([-120., G+77+3+25+20*25/45])
A = np.array([-50., G+62])
B0 = np.array([35., G+67])
RAMP = degrees(atan2(25, 45))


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
    return json.loads(path.read_bytes())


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
    vf = KIT/'M25-40-stack-VIEW-ONLY.stl'
    proof = read(KIT/'verification.json')
    assert hashlib.sha256(vf.read_bytes()).hexdigest() == proof['view_sha256'] == (
        'cb919fb4bcdd8524a55326e008163db83b8ec898dffe30ae0d85e27ed575e182')
    assert proof['checks']['pillar_pitch_mm'] == [58, 86]
    view = trimesh.load_mesh(vf, process=False)
    assert np.allclose(view.triangles[:546006], shell.triangles, atol=.001)
    # 复用上一版装车分组，两下条相同只平移。查看件中的雷达只是圆柱占位。
    # 体积心来自每个分组自身的面，不能对整车按同密度求心。
    def group(start, end):
        triangles = view.triangles[start:end]
        return trimesh.Trimesh(triangles.reshape(-1, 3), np.arange(3*len(triangles)).reshape(-1, 3))
    bucket = group(549714, 553384)
    # 整车二次编码后部分共边在浮点坐标下合并，单件仍按原始打印网格计算。
    # 比对整车全部上盖顶点后使用未搬移的单体拓扑，避免浮点焊接丢面。
    upper = trimesh.load_mesh(KIT/'upper.stl').apply_transform(
        [[0, 1, 0, -116], [-1, 0, 0, 94], [0, 0, 1, G+1], [0, 0, 0, 1]])
    assert np.allclose(view.triangles[602218:613026], upper.triangles, atol=.00002)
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
    records = {i['id']: i['candidate'] for i in read(HERE.parent/'x2d_upright_v7/exports/slicing_comparison.json')['parts']}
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
                 max_with_radar=view.bounds[1, 2], max_no_radar=upper.bounds[1, 2],
                 bucket_top=bucket.bounds[1, 2])
    for key, mesh in [('upper', upper), ('bucket', bucket), ('bottom', bottom), ('middle', middle)]:
        stats[key+'_xz'] = mesh.center_mass[[0, 2]].tolist()
    return stats, bucket.vertices[:, [0, 2]]


def rotate(p, angle):
    # 正角使前端升高，唇口向后转出。
    c, s = cos(radians(angle)), sin(radians(angle))
    return (np.asarray(p)-PIN)@np.array([[c, s], [-s, c]])+PIN


def mass_groups(data, p, angle, pi=0, bucket=0, down=0, strip=False, relocate=0, tower_drop=0):
    # 只挪主机时，主板四孔和框需另改。挪斗表示斗、铰、执行器和载荷整体等量平移。
    # relocate 表示车辆连轮轴相对于上部装置向车头移动。用轮轴系计算时上部必须向后。
    # 一件下条质量在清单读取时已乘二。投影共用同一位置，不再复制第二份。
    # 以车架核心质心相对轴距中点的偏置为未知量，两轴在地面的投影保持不变。
    m = data['parts_g']
    # 旧车称重包含主板和相机；换柱、删旧板可按实物补填净变化。
    # 不确定项不由厂商孔距或者材料标称密度反推重量。
    bare = p.weighed_g-p.camera_g-p.pi_g-p.old_posts_g
    assert bare > 0 and p.load_g > 0 and 0 <= p.drive_fraction <= 1
    groups = [(bare, (data['front']+data['rear'])/2+p.core_x_from_mid, p.core_ground_z)]
    # 这里对负质量的使用只限于等质量重定位或减去塔架，不允许无依据增配重。
    # 两组分立支承参照系使移主板和移整个底盘有不同的后翻效应。
    def add(mass, center, offset=0, dz=None):
        groups.append((mass, center[0]+offset-relocate, center[1]-(down if dz is None else dz)))
    # 相机随前梁。板和两条下段仍独立落在壳面，理想降高时不随梁下降。
    add(p.pi_g, [-25, G+20], pi, 0)
    add(p.camera_g, [103, G+45])
    add(p.old_posts_g+p.net_change_g, [0, G+20], dz=down/2)
    for name in ['bottom', 'middle', 'upper']:
        add(m[name], data[name+'_xz'], dz=down if name == 'upper' else 0)
    if strip:
        assert p.radar_g == 0
        add(-data['tower_g'], data['tower_xz'])
    # 压低塔顶只是一种等质量假设，动量表中以同一质量移出移入，不能抵消原件前置质量。
    # 取整个塔架质量均下降 8 mm 是理想降高收益上界，真实塔脚依然在原位。
    if tower_drop:
        assert not strip
        add(-data['tower_g'], data['tower_xz'])
        add(data['tower_g'], data['tower_xz'], dz=down+tower_drop)
    add(p.radar_g, [100, G+155], dz=down+tower_drop)
    # 驱动以独立杆组处理，后轴两类小件与固定五金均位于铰轴。
    hinge = m['rear_barrel']+m['rear_nut_cap']
    drive = sum(m.values())-sum(m[k] for k in ['bucket', 'bottom', 'middle', 'upper'])-hinge
    add(hinge+p.rear_fastener_g, PIN, bucket)
    add(drive+p.motor_g+p.drive_fastener_g, A+p.drive_fraction*(rotate(B0, angle)-A), bucket)
    add(m['bucket'], rotate(data['bucket_xz'], angle), bucket)
    # 加总平衡防止把含主板的旧车又加一块主板或未扣除打印支撑。
    total = (p.weighed_g+p.net_change_g+p.radar_g+sum(m.values())+p.motor_g+
             p.rear_fastener_g+p.drive_fastener_g-(data['tower_g'] if strip else 0))
    assert abs(total-sum(i[0] for i in groups)) < .001
    return groups


def solve(d, p, angle, case, grade=0, shock=0, **layout):
    # 每个工况独立求解。卡在料口属极限包络，不假设载荷随角度瞬间移动。
    parts = mass_groups(d, p, angle, **layout)
    # 斗轴和唇口一起平移。货物与唇口位姿的差只受斗角影响，避免平移量算两遍。
    # 某袋仍卡在末唇且外悬的定义按车体坐标，不随料斗翻转而旋转该偏移。
    lip = rotate(LIP, angle)+[layout.get('bucket', 0)-layout.get('relocate', 0), -layout.get('down', 0)]
    load = {'center': rotate([-20, G+80+p.load_height_mm], angle)-rotate(LIP, angle)+lip,
            'lip': lip, 'hang': lip+[-p.overhang_mm, p.raised_mm], 'empty': lip}[case]
    # 车头高为正坡度，前向加速度使惯性项向车尾。后翻线按车轴中心，可实测覆盖。
    a = radians(grade)
    k = tan(a)+shock/cos(a)
    rear = d['rear']+p.rear_line_shift_mm
    span = d['front']-rear
    assert span > 0 and cos(a) > 0
    # 先合计干车相对于坐标原点的一阶矩，再换至后轮支点。
    # 以克和毫米计算等效力矩，比例中重力常量相消，不直接输出牛米。
    mx, mz = [sum(g*t[i] for g, *t in parts) for i in range(2)]
    mass = sum(t[0] for t in parts)
    dry_moment = mx-mass*rear-k*mz
    lever = load[0]-k*load[1]-rear
    # 临界载荷仅是失去前轮压力的数学边界。前倾边界应另看后轮是否还有正力。
    critical = -dry_moment/lever if lever < 0 else None
    weight = 0 if case == 'empty' else p.load_g
    cx, cz = (mx+weight*load[0])/(mass+weight), (mz+weight*load[1])/(mass+weight)
    arm = cx-k*cz-rear
    # 两种独立力矩公式应相合。负压力代表已离开四点支承，不能继续当作实测轮压。
    assert abs(arm*(mass+weight)-(dry_moment+weight*lever)) < .001
    return dict(angle=angle, case=case, grade=grade, shock=shock, total_g=mass+weight, cx=cx, cz=cz,
                lip_x=lip[0], lip_z=lip[1], load_x=load[0], load_z=load[1],
                arm=arm, front_pct=100*arm/span, pitch_limit=degrees(atan2(cx-rear, cz)),
                accel_limit_g=cos(a)*(cx-rear)/cz-sin(a), critical_g=critical if weight else None,
                empty_front_floor_g=(mx-mass*rear)/span, min_empty_front_floor_g=max(0, weight*(rear-load[0])/span))



# 三列的惯性项只是假设的连续等效加速度，未模拟卸料碰撞或轮胎离地后的运动。
CONDITIONS = [('flat', 0, 0), ('slope', 5, 0), ('disturb', 5, .05)]
CASES = ['center', 'lip', 'hang', 'empty']


def report(d, vertices, p):
    # 每度一组。只在三列工况内逐组找前后两侧最小余量，避免只验最后一个姿势。
    all_rows = []
    worst = {}
    for weight in [p.load_g, p.load_g/2]:
        for case in CASES:
            for label, incline, shock in CONDITIONS:
                rows = [solve(d, replace(p, load_g=weight), a, case, incline, shock) for a in range(41)]
                for row in rows:
                    row['nominal_load_g'] = weight
                all_rows.extend(rows)
                q = min(rows, key=lambda row: row['front_pct'])
                worst[f'{weight:g}_{case}_{label}'] = dict(angle=q['angle'], front_pct=q['front_pct'],
                                                            rear_pct_min=100-max(r['front_pct'] for r in rows))
    # 额外扫查五十毫米方块在现版车尾竖落时的纵向投影。横向错开时不一定实际碰撞。
    lip_x = rotate(LIP, 40)[0]
    clearance = {}
    for shift in [0, 5, 10, 15, 20]:
        # 斗前上角绕后铰的半径。雷达包络及塔顶后缘下角给出保守侧视圆弧间距。
        # 当负值出现时外包重叠，需要重新设计；不能按二维结果直接承诺真实三维碰撞。
        radius = np.hypot(167, 50)
        clearance[str(shift)] = dict(
            fixed_50_mm=d['fixed_back_x']-(lip_x+shift+25),
            shell_50_mm=d['tail_x']-(lip_x+shift+25),
            radar_arc_mm=np.hypot(174.5-shift, 58)-radius,
            support_arc_mm=np.hypot(179-shift, 53)-radius)
    # 直接按实导斗体各顶点求高度，避免按斗体壁高相加而漏算举升高度。
    height = [rotate(vertices, a)[:, 1].max() for a in range(41)]
    # 校核运动最高点与斜坡角的独立结果，若上游换斗需先修改几何提取分组。
    # 理想无外力块体的极限静摩擦系数在坡面方向计算，未测材料只报告几何界限。
    assert abs(height[-1]-311.17) < .01 and abs(RAMP-29.0546) < .001
    assert clearance['0']['fixed_50_mm'] > 1 and clearance['10']['shell_50_mm'] < 0
    # 所有位移都是控制变量推算，不能用几何碰撞的方案生成打印输出。
    layouts = dict(original={}, pi30=dict(pi=30), tower8=dict(tower_drop=8), useful=dict(pi=30, tower_drop=8), bucket10=dict(bucket=10), bucket15=dict(bucket=15),
                   bucket20=dict(bucket=20), lower10=dict(down=10),
                   chassis_forward15=dict(relocate=15), chassis_back15=dict(relocate=-15),
                   combined_ideal=dict(pi=30, bucket=10, down=10))
    if not p.radar_g:
        layouts['strip_tower'] = dict(strip=True)
    # 轻载基准严格只改变货物重量，保持机架和相机不变。
    variants = dict(half=replace(p, load_g=p.load_g/2),
                    core_back_high=replace(p, core_x_from_mid=-15, core_ground_z=65),
                    core_forward=replace(p, core_x_from_mid=15),
                    camera25=replace(p, camera_g=25), remove20=replace(p, net_change_g=-20),
                    contact_forward4=replace(p, rear_line_shift_mm=4),
                    drive_rear=replace(p, drive_fraction=.25))
    comparisons = {}
    # 在空载和载荷两种情况下，必要条件是两轴总反力符号均为正。
    # 等效扰动沿车长施加，反向刹车不能直接沿用这一列。
    # 前轮离地后重力投影仍会继续移动，后续转角不在本次计算范围内。
    # 轮胎不打滑、车体不挠曲为模型前提，织物挂袋会改变实际受力位置。
    # 各列都在相同角度、相同卡料位置比较，结果包括前轮总反力比例和绕后轮力臂。
    # 布局表聚焦两种卡料情况，中心和卸空的各角度结果另在逐角表中。
    # 不把天线旋转、线缆摆动、摩擦接触的变化隐含在质量参数中。
    for label in [*layouts, *variants]:
        par, layout = variants.get(label, p), layouts.get(label, {})
        comparisons[label] = {
            case: [solve(d, par, 40, case, grade, shock, **layout) for _, grade, shock in CONDITIONS]
            for case in ['lip', 'hang']}
    # 位置变化的解析结果与质量矩数值积分交叉验证，前后方向不能搞反。
    f = comparisons['original']['lip'][0]
    gain = comparisons['pi30']['lip'][0]['arm']-f['arm']
    assert abs(gain-p.pi_g*30/f['total_g']) < 1e-6
    assert abs(comparisons['lower10']['lip'][0]['arm']-f['arm']) < 1e-6
    assert comparisons['chassis_forward15']['lip'][0]['arm'] < f['arm'] < comparisons['chassis_back15']['lip'][0]['arm']
    assert comparisons['bucket20']['lip'][0]['arm'] > comparisons['bucket10']['lip'][0]['arm'] > f['arm']
    # 以临界质量再算一次，结果应恰好位于前轴卸载边界，不把临界质量当作额定载重。
    for case in ('lip', 'hang'):
        for _, grade, shock in CONDITIONS:
            critical = solve(d, p, 40, case, grade, shock)['critical_g']
            if critical and critical > 0:
                assert abs(solve(d, replace(p, load_g=critical), 40, case, grade, shock)['arm']) < 1e-6
    # 逐个工况验证秤读数的临界值。将空斗前轮反力换成以克表示的质量等效读数。
    # 地面要保持水平且两秤等高，两个轮轴不能放在两种不同标高的表面上。
    # 实测值可直接覆盖未知的整车自重分布，水平工况才可使用这里的简化式。
    scale = {}
    for case in ['lip', 'hang']:
        row = comparisons['original'][case][0]
        span = d['wheelbase']-p.rear_line_shift_mm
        boundary = row['min_empty_front_floor_g']
        measured = row['empty_front_floor_g']
        if boundary > 0:
            assert abs((measured-boundary)*span-row['total_g']*row['arm']) < .0001
        scale[case] = dict(empty_front_g=measured, threshold_g=boundary)
    # 横向偏装只算独立的水平面分量。轮胎花纹决定左右接地中心的实测位置。
    # 以胎面最低点的左右平均值求名义半轮距，忽略轮胎变形和悬架不等沉降。
    # 默认其余质量全部在车宽中心，不据此预测某一只车轮的独立轮压。
    # 以袋中心向一边偏五十毫米作敏感性边界，载荷实际分布有待实测。
    toes = np.array(d['lowest_xy'])
    half_track = np.ptp(toes[:, 1])/2
    lateral_shift = p.load_g*50/f['total_g']
    assert 64 < half_track < 66
    lateral = dict(half_track_mm=half_track, load_offset_mm=50, mass_center_offset_mm=lateral_shift,
                   minimum_margin_mm=half_track-lateral_shift)
    # 偏载不消除纵向危险。得到的轮压只计算两前轮之和，不主张四个轮子均未失载。
    # 低塔方案单独检查运输高度和正前方斗沿。斗外侧加强筋、线材、传感器壳需实配。
    # 下移后的雷达底边与斗沿等高，不能继续套用原高度的扫掠余量。
    # 空间相交时实际压低方案需另建模，此处不改变旧打印文件或释放下料许可。
    low_tower = dict(no_lidar_height_mm=max(d['bucket_top'], d['max_no_radar']-8),
                     future_lidar_height_mm=d['max_with_radar']-8,
                     lip_to_potential_radar_x_mm=67.5-60, face_to_tower_x_mm=72-60)
    # 升降上总成只在坡面和扰动时改变前后轴载荷。全部质量等高下降的理论上界另给。
    # 刚体平移无法用来移动四柱连接，假设可达到的降幅仅用作方案对照。
    # 最大降十毫米下的力臂增量小于整车全部质量都下降十毫米时的结果。
    upper_gain = comparisons['lower10']['lip'][1]['arm']-comparisons['original']['lip'][1]['arm']
    assert 0 < upper_gain < 10*tan(radians(5))
    return dict(inputs=asdict(p), geometry=d, worst=worst, comparisons=comparisons,
                low_tower=low_tower, lateral=lateral, scale=scale,
                conditions=CONDITIONS, clearance=clearance, bucket_heights_mm=height,
                ramp_deg=RAMP, downslope_flat_deg=40-RAMP, friction_max_flat=tan(radians(40-RAMP))), all_rows


def draw(path, d, p):
    # 用原始坐标画工程侧视，不变更 CAD。两幅等比例，车轴为坐标基准，斜坡由重力线表达。
    from PIL import Image, ImageDraw, ImageFont
    import os
    # 优先使用本地中文字体，两个字重均需覆盖装配示意所用的中文。
    # 找不到字体时停止生成，以免报告出现空白文字或不可辨的字符。
    root = Path(os.environ.get('WINDIR', 'C:/Windows'))/'Fonts'
    candidates = [(root/'msyh.ttc', root/'msyhbd.ttc'),
                  (Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
                   Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))]
    fonts = next(pair for pair in candidates if all(f.is_file() for f in pair))
    # 双倍分辨率绘制后缩小，避免毫米级力臂标记在小图中出现锯齿。
    # 所有标注只在本图内使用，图形不会叠加到真实孔位图或装配件上。
    scale = 2
    out = Image.new('RGB', (1680*scale, 1090*scale), '#f5f5f0')
    pen = ImageDraw.Draw(out)
    ink, gray, muted = '#162f36', '#50646a', '#839397'
    red, green, orange = '#b73425', '#006b54', '#c8661f'

    # 工程坐标在映射至最终图形前一直保留浮点精度。
    # 只有调用像素网格时舍入，避免不同组件不同步地截断坐标。
    def pts(xy):
        return [(round(x*scale), round(y*scale)) for x, y in xy]

    def write(x, y, txt, size=22, color=ink, bold=False, anchor='lm'):
        font = ImageFont.truetype(str(fonts[int(bold)]), round(size*scale))
        pen.text((x*scale, y*scale), txt, fill=color, font=font, anchor=anchor)

    def line(xy, color, width=2):
        pen.line(pts(xy), fill=color, width=width*scale, joint='curve')

    def dot(x, y, radius, color, border=None):
        pen.ellipse(pts([(x-radius, y-radius), (x+radius, y+radius)]), color, border, width=2*scale)

    write(60, 63, '翻斗举到 40°，垃圾挂在车尾时会怎样？', 42, ink, True)
    label = f'雷达 {p.radar_g:g} g' if p.radar_g else '未装雷达，保留前塔'
    write(61, 121, f'车尾低 5°  /  假设垃圾重心越过唇口 {p.overhang_mm:g} mm、再高 {p.raised_mm:g} mm  /  {label}  /  两图只改载荷', 23, gray)
    # 对照图不挪动任何质量点，仅减半物料重量。用同一角度比较能排除卸料进度差异。
    # 标红只提示接近几何边界，并不将其它百分比视为安全阈值。
    for i, weight in enumerate([p.load_g, p.load_g/2]):
        col = 48+806*i
        cfg = replace(p, load_g=weight)
        r = solve(d, cfg, 40, 'hang', 5)
        # 重力投影落在支点时，图中两个点会完全重合，数值和颜色同时提示。
        risk = red if r['front_pct'] < 1 else green
        pen.rounded_rectangle(pts([(col, 163), (col+775, 855)]), radius=20*scale, fill='white')
        write(col+30, 208, f'挂料 {weight:g} g', 30, ink, True)
        write(col+743, 208, f'前轮负荷约 {r["front_pct"]:.2f}%', 30, risk, True, 'rm')
        line([(col+30, 246), (col+745, 246)], '#e5eae8')
        # 同一缩放将毫米换为屏幕像素，落料侧在左。车体水平仅是所选坐标系。
        def pos(x, z):
            return col+425+1.51*x, 767-1.51*z

        def shape(xz, color, edge=None, width=2):
            xy = [pos(*v) for v in xz]
            pen.polygon(pts(xy), fill=color)
            if edge:
                line(xy+[xy[0]], edge, width)

        def rod(a, b, color, w):
            line([pos(*a), pos(*b)], color, w)

        # 唇口相对车尾的投影和前后轮心直接取实模，简化车壳、塔架、相机和执行器轮廓。
        line([pos(-195, 0), pos(175, 0)], '#a3b1b4', 3)
        shape([(-114, 65), (-89, G), (44, G), (70, 62), (70, 33), (-111, 33)], '#a9b6ba')
        for x in [d['rear'], d['front']]:
            x0, y0 = pos(x, 40.586)
            dot(x0, y0, 61.28, '#34484e')
            dot(x0, y0, 44, '#63747b')
            dot(x0, y0, 16, '#dbe1df')
        for x in (-29, 29):
            rod((x, G), (x, G+40), muted, 12)
        rod((-78, G), (-106, G+40), muted, 8)
        rod((37, G), (94, G+40), muted, 8)
        rod((-115, G+45), (127, G+45), '#586f77', 16)
        rod((-95, G+45), PIN, '#586f77', 13)
        rod((100, G+50), (100, G+134), muted, 22)
        rod((72, G+132), (128, G+132), muted, 8)
        shape([(87, G+25), (122, G+25), (122, G+65), (87, G+65)], '#283c42')
        rod((-50, G+19), (0, G+19), green, 10)
        # 铰接耳与上下铰接头画在各自受力点上，避免误读为独立悬空杆件。
        rod(PIN, rotate([-91, G+79], 40), '#cf803f', 12)
        rod(rotate(B0, 40), rotate([35, G+77], 40), orange, 14)
        rod(A, [-50, G+45], '#677c82', 15)
        rod(A, rotate(B0, 40), '#677c82', 13)
        for joint in [A, rotate(B0, 40)]:
            dot(*pos(*joint), 8, '#42545c')
        # 侧墙半透明效果用浅色实填，深色线显示料面实际需要越过的后坡。
        profile = [[-120, G+126.111], [-100, G+127], [60, G+127], [60, G+77],
                   [-100, G+77], [-100, G+102], [-120, G+113.111]]
        shape(rotate(profile, 40), '#f9d9b8', orange, 3)
        line([pos(*q) for q in rotate([LIP, [-55, G+80], [57, G+80]], 40)], orange, 5)
        dot(*pos(*PIN), 8, ink)
        dot(*pos(r['lip_x'], r['lip_z']), 6, orange)
        write(*pos(-191, 173), '斗唇', 19, orange, True)
        # 载荷点为极端挂袋假设，图标大小不表示包络尺寸。
        x0, y0 = pos(r['load_x'], r['load_z'])
        dot(x0, y0, 15, '#bf5421')
        line([(x0-6, y0-16), (x0-26, y0-51), (x0-78, y0-51)], orange, 2)
        write(x0-79, y0-72, '垃圾重心', 20, orange, True)
        # 平行车体的横轴下，等效投影需向后偏转坡角，两幅使用同一几何标度。
        x1, y1 = pos(r['cx'], r['cz'])
        xf, yf = pos(d['rear']+cfg.rear_line_shift_mm+r['arm'], 0)
        line([(x1, y1), (xf, yf)], risk, 4)
        dot(x1, y1, 10, risk, 'white')
        tx, ty = pos(25, 173)
        line([(x1+4, y1-6), (tx-4, ty+8), (tx+88, ty+8)], risk)
        write(tx, ty-8, '整车重心', 20, risk, True)
        for x, name in [(d['rear']+cfg.rear_line_shift_mm, '后轮支点'), (d['front'], '前轮支点')]:
            dot(*pos(x, 0), 6, ink)
            write(*pos(x, -18), name, 18, gray, False, 'mm')
        dot(xf, yf, 7, risk, 'white')
        write(col+28, 831, '← 卸料', 19, muted)
        write(col+389, 831, f'后轮力臂约 {r["arm"]:.1f} mm', 22, risk, True, 'mm')
        write(col+745, 831, '相机 →', 19, muted, False, 'rm')
    write(61, 903, '前轮负荷为零时，车头开始抬起。负值表示已越过后翻边界。', 27, ink, True)
    # 前轮负荷指左右合计占总法向反力的比例，后轮压力仍需单独检查。
    # 用文字强调车体坐标与地面坡度的对应，避免误读为水平台架结果。
    write(61, 959, '图按车体坐标绘制，斜线为重力方向。前轮负荷是两前轮合计占全车法向力的比例。', 22, gray)
    write(61, 1005, '用于比较的静态估算。车体重量分布、接地位置和挂料形状尚未实测，图中载荷不代表额定值。', 22, gray)
    out.resize((1680, 1090), Image.Resampling.LANCZOS).save(path)



def main():
    # 接受局部 JSON 参数覆盖，默认走发布基准。不写车端也不覆盖既有打印包。
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', type=Path)
    parser.add_argument('--out', type=Path, default=HERE)
    args = parser.parse_args()
    # 默认输出落到本轮分析目录，重复运行会更新图表与逐角数据。
    # 可把试验参数指向临时目录，保留本版原始对照结果供查验。
    args.out.mkdir(exist_ok=True)
    p = Inputs(**read(args.inputs)) if args.inputs else Inputs()
    d, vertices = source_data()
    summary, rows = report(d, vertices, p)
    # CSV 逐行保存原始工况以便筛选角度，不用显示层四舍五入后的百分比计算临界值。
    import csv
    with (args.out/'sweep.csv').open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 6) if isinstance(v, float) else v for k, v in row.items()})
    # PNG 和 JSON 同一轮生成。附加参数运行时建议使用独立输出目录。
    draw(args.out/'comparison.png', d, p)
    (args.out/'results.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n', encoding='utf8')
    with (args.out/'sweep.csv').open('r', encoding='utf8') as f:
        assert len(list(csv.DictReader(f))) == len(rows) == 984
    # 校对图使用 PNG 原始完整输出，截断或图形导出失败不能以数据表通过代替。
    # 浮点校验已覆盖临界边界，这里比较最严格工况在文件中是否仍保留记录。
    from PIL import Image
    with Image.open(args.out/'comparison.png') as image:
        assert image.size == (1680, 1090)
        image.verify()
    # 无穷值不写入报告，临界载荷无有限解时用空值。
    assert read(args.out/'results.json')['inputs'] == asdict(p)
    print('PASS 41 angles, 4 load cases, 3 conditions, 2 weights =', len(rows))
    print('PASS printed mass, axle pitch, max bucket height', d['model_g'], d['wheelbase'], max(summary['bucket_heights_mm']))
    for label, values in summary['comparisons'].items():
        print(label, {k: [round(float(row['front_pct']), 3) for row in v] for k, v in values.items()})


if __name__ == '__main__':
    main()
