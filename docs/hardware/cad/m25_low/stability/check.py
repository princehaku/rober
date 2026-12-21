"""按发布 STL、切片和厂家车模比较两版前轮载荷。只在本目录写结果。"""
from pathlib import Path
from dataclasses import asdict, replace
from math import atan2, cos, degrees, radians, sin
import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import zipfile

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
BASE = KIT.parent/'m25_40_stability'
VIEW = KIT/'M25-low-VIEW-ONLY.stl'
ZIP = KIT/'M25-low-X2D-PETG.zip'
# 旧程序的入口带有写文件逻辑，只导入其厂家车轮拟合、冻结网格分组和通用质量参数。
# 本版直接求各质量块的法向力矩，再用旧档中每个工况的最低轮压独立对照。
spec = importlib.util.spec_from_file_location('frozen_m25', BASE/'simulate.py')
old = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = old
spec.loader.exec_module(old)
# G 沿用旧程序的离地高度，单位为毫米。重力加速度只参与比值，公式里已消掉。
G = old.G
# 空斗由独立零质量行表示，保持两车比较的总行数可预知。
LOADS = [(0, 'empty')] + [(w, c) for w in (250, 500) for c in ('center', 'lip', 'hang')]
# 附件螺纹用实心光杆近似，7.85 为钢件估算密度，螺钉实重需另称。
STEEL = 7.85


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xyz(mesh):
    # 子件坐标均按车壳面归零，所有稳定性计算统一使用相对地面的法向高度。
    return mesh.center_mass[[0, 2]] + [0, G]


def build_data():
    # 旧档对厂家 WAVE ROVER_MODEL_STL.stl 重新拟合四轮轮心，并验证 58×86 柱位。
    # 旧车 STL 及切片来源若已变化，应冻结新对照后再比较，禁止自动吞下版本差异。
    src, _ = old.source_data()
    assert np.isclose(src['model_g'], old.read(BASE/'results.json')['geometry']['model_g'])
    # 采用左右平均轴线，胎面花纹的最低点随滚动变化，取另一接触线的效果另测。
    support = dict(rear=src['rear'], front=src['front'], pitch=src['wheelbase'],
                   radius=float(np.mean(np.asarray(src['axle_xz'])[:, 1])))
    # 实装件仅使用 X2D 的 model_g。分散目录都以原文件哈希校验，不含支撑或附着。
    component = {'middle': KIT, 'upper': KIT, 'bucket': KIT/'bucket', 'skid': KIT/'skid'}
    new = {}
    # 装机的不变件沿用哈希核实过的传动、两端铰件、两下条。
    # 新脚和斗有各自独立的切片档，主目录只有上盖和中框的本轮切片。
    masses = src['parts_g'].copy()
    hashes = {}
    for name, path in component.items():
        record = old.read(path/'slicing.json')['parts'][name]['record']
        stl = path/(name + '.stl')
        hashes[name] = digest(stl)
        assert hashes[name] == record['stl_sha256'], name
        # 两脚是相同打印件，通过翻面共用。厂家切片记录按单件给出。
        masses[name] = record['mass']['model_g'] * (2 if name == 'skid' else 1)
        solid = trimesh.load_mesh(stl)
        assert solid.is_volume
        if name in ('bucket', 'skid'):
            # 装车件额外核实体积，防止把一个打印脚当成已经镜像成对的世界网格。
            new[name] = trimesh.load_mesh(path/'world.stl')
            count = 2 if name == 'skid' else 1
            assert np.isclose(new[name].volume, count * solid.volume, rtol=1e-4)
        elif name == 'upper':
            # 上盖为适配热床已旋转九十度，不能只平移其包围盒中心。
            new[name] = solid.apply_transform([[0, 1, 0, -116], [-1, 0, 0, 94],
                                               [0, 0, 1, 1], [0, 0, 0, 1]])
        else:
            # 两边对称中框的安装基准取柱套中心，板上四个槽相对车体另核。
            new[name] = solid.apply_translation([-36, -50, 8])
    # 支脚耳属于上盖，额外计重只有两脚和四套紧固件，硬件无需打印。
    new['hardware'] = trimesh.load_mesh(KIT/'skid/hardware.stl')
    assert all(q.is_volume for q in new.values())
    # 五金与双脚都是完整左右组，其世界网格的体积心无需二次镜像。
    # 体积单位立方毫米，除一千化为立方厘米再乘以假设密度。
    hardware_g = new['hardware'].volume * STEEL/1000
    positions = {k: xyz(q).tolist() for k, q in new.items()}
    positions['bottom'] = src['bottom_xz']
    # 铰轴、两驱动销和后壳均未移。坡脚、后壁上缘和延长舌尖须在新网格真实存在。
    # 长坡内伸 64、高差 27.5、导舌外延 20.25，坡面与导舌共线。
    # 实际卸料位置取斜面中心线延长终点，禁用外侧加高挡边的最远角。
    lip = [-120.25, G+77+3+27.5*(1+20.25/64)]
    vertices = new['bucket'].vertices[:, [0, 2]]+[0, G]
    for q in [lip, [-100, G+107.5], [-36, G+80], [60, G+127]]:
        assert np.linalg.norm(vertices-q, axis=1).min() < .002, q
    # 验证斗最前缘在整个角度范围内与低塔及未来雷达占位的横向间隙。
    # 来自上盖实导顶点的最小 X 排除低于 Z50 的固定轨。雷达最近 X 取半径 32.5。
    mast = new['upper'].vertices
    mast = mast[(mast[:, 0] > 70) & (mast[:, 2] > 50.001)]
    assert np.isclose(mast[:, 2].max(), 127)
    # 最高点按角度逐次求，X 方向与 Z 方向极值可能来自不同顶点。
    envelope = np.array([old.rotate(vertices, angle).max(0) for angle in np.linspace(0, 40, 401)])
    # 低于轴心的底部筋在起步时会向前探出约 0.027。对每个顶点在闭区间求最大值。
    x, z = (vertices-old.PIN).T
    # 只看两个端点会漏掉弧线极值。完整路径取两端点和正向驻点的并集。
    # atan2 在负半轴会换支，显式补齐末端，确保负 X 侧的点不会遗漏。
    peak = np.clip(np.arctan2(-z, x), 0, radians(40))
    front = max(envelope[0, 0], envelope[-1, 0], np.max(x*np.cos(peak)-z*np.sin(peak))+old.PIN[0])
    assert abs(front-envelope[:, 0].max()) < .001 and np.isclose(mast[:, 0].min(), 72)
    # 装上实际雷达后固定座和线材还会改变间隙，图中的圆柱没有计重。
    # 此处给出的 X 间隙界略保守，最低的底筋和雷达本体不在同一高度。
    geometry = dict(no_radar_mm=max(envelope[0, 1], G+127), radar_mm=G+167,
                    tipped_mm=envelope[:, 1].max(), arc_mast_x_mm=mast[:, 0].min()-front,
                    arc_device_x_mm=67.5-front, lip_40=old.rotate(lip, 40).tolist())
    # 旧、新都使用同一套核心车重和归一化驱动质心。保留每组坐标供独立复算。
    frozen = dict(mass=src['parts_g'], hardware_g=0., pi_shift=0., lip=src['lip'],
                  center={k: src[k+'_xz'] for k in ('middle', 'bottom', 'upper', 'bucket')})
    current = dict(mass=masses, hardware_g=hardware_g, pi_shift=30., lip=lip,
                   center=positions, hashes=hashes, envelope=geometry)
    return support, frozen, current, new


def parts(axle, model, p, angle):
    # 原车 700 g 已含相机、板和柱，先扣再分。相机改质量时，总称重保持不变。
    # 车体坐标以柱组为原点，裸车质心假设为轮轴中点，两者相差约 22.64。
    # 采用 Orange Pi 用户手册中约 30 g 的板重。插线和旧件更换净值暂取零。
    core = p.weighed_g-p.camera_g-p.pi_g-p.old_posts_g
    result = [[core, (axle['front']+axle['rear'])/2+p.core_x_from_mid, p.core_ground_z],
              [p.camera_g, 103, G+45], [p.pi_g, -25+model['pi_shift'], G+20],
              [p.old_posts_g+p.net_change_g, 0, G+20]]
    # 中框和上盖按实导各自几何中心近似材料的体积心。两条下轨的 XZ 位置相同。
    m, c = model['mass'], model['center']
    for k in ('upper', 'middle', 'bottom'):
        result.append([m[k], *c[k]])
    # 滑脚未接触地面时仍作为随车质量贡献俯仰力矩，但不增加静态轴距。
    if 'skid' in m:
        result += [[m['skid'], *c['skid']], [model['hardware_g'], *c['hardware']]]
    # 只有铰套及端盖按铰心计重。避免把两滑脚纳入驱动的剩余质量。
    pivot = m['rear_barrel'] + m['rear_nut_cap']
    drive = sum(m[k] for k in ('lower_sleeve', 'upper_sleeve', 'lower_shell', 'upper_shell',
                                'slider', 'input_gear', 'shaft_cap', 'screw', 'washer'))
    # A 为下座固定销，B 随斗绕后铰轴旋转。驱动质量集中于两销之间的 45%。
    # N20 重量取本地商品图约 9.5 g，只作为同组质量，不据此推断实际输出力。
    drive_xz = old.A+p.drive_fraction*(old.rotate(old.B0, angle)-old.A)
    result += [[pivot+p.rear_fastener_g, *old.PIN], [drive+p.motor_g+p.drive_fastener_g, *drive_xz],
               [m['bucket'], *old.rotate(c['bucket'], angle)]]
    # 用称重守恒校验，确保固定五金、滑脚或电机不会漏算或重复。
    expect = (p.weighed_g+p.net_change_g+sum(m.values())+p.rear_fastener_g+
              p.motor_g+p.drive_fastener_g+model['hardware_g'])
    assert core > 0 and abs(sum(r[0] for r in result)-expect) < 1e-6
    return np.asarray(result)


def solve(axle, model, p, angle, weight, case, grade, shock):
    # 正坡表示车头高。沿车头方向的加速度，在车体系中等效为向车尾的惯性项。
    # 前后轮压力来自 MIT 斜面静力矩平衡，外加扰动是单独的设计假设。
    # 后支点前漂 4 mm 时前轮位置不动，取变化后的有效轴距。
    rear = axle['rear']+p.rear_line_shift_mm
    length = axle['front']-rear
    a = radians(grade)
    # 所有力按重力加速度归一。shock 为沿坡前向加速与 g 之比，无量纲。
    k = (sin(a)+shock)/cos(a)
    empty = parts(axle, model, p, angle)
    lip = old.rotate(model['lip'], angle)
    # 挂袋的质心在车体坐标中比唇口后探、抬高各 25。四种位置独立，不虚设滑落瞬间。
    location = dict(center=old.rotate([-20, G+80+p.load_height_mm], angle), empty=lip,
                    lip=lip, hang=lip+[-p.overhang_mm, p.raised_mm])[case]
    table = np.vstack((empty, [weight, *location]))
    g, x, z = table.T
    total = g.sum()
    cx, cz = g@x/total, g@z/total
    # 后轮接地投影线取矩，每组的 X 距离产生恢复矩，Z 距离放大向后的坡度项。
    # 先对各自质量块求和，再用总重心直接验证，防止上下坐标系混用。
    moment = g@((x-rear)*cos(a)-z*(sin(a)+shock))
    # 负号指示前轮已经不能维持接地，不将负数解读为真实的秤读数。
    arm = cx-rear-k*cz
    assert abs(total*cos(a)*arm-moment) < .0001
    # 末行是货物。接触料斗时全部质量随车，完全脱落单独按空载求解。
    # 不允许把卡袋时的峰值、释放过程和完全落地的结果取平均。
    dry = g[:-1]@(x[:-1]-rear-k*z[:-1])
    lever = location[0]-rear-k*location[1]
    # 临界质量是四轮接地模型的零余量边界。双秤验证仅可在平地使用。
    critical = -dry/lever if lever < 0 and weight else None
    threshold = max(0., weight*(rear-location[0])/length)
    dry_flat = g[:-1]@(x[:-1]-rear)/length
    # 水平地面上，空载前秤读数减门槛就是实际货物工况的理论前秤值。
    # 只有唇口等位于支点后侧的货物才会抬头，居中载荷在平地不应用此公式。
    if not grade and not shock and threshold:
        assert abs(moment/length-(dry_flat-threshold)) < .001
    # 坡道静态倾覆临界角由重心到后轮接地点的连线给出。
    # 前轮分担率除以总法向力，等效秤值直接由力矩除以轴距，两者差一项坡度余弦。
    return dict(front_pct=100*arm/length, front_equivalent_g=moment/length,
                arm_mm=arm, mass_g=total, cx=cx, cz=cz, critical_g=critical,
                pitch_deg=degrees(atan2(cx-rear, cz)), accel_limit_g=(cx-rear)*cos(a)/cz-sin(a),
                dry_front_flat_g=dry_flat, dry_threshold_flat_g=threshold)


def touchdown(axle, foot, worst):
    # 以后轮轮轴投影为原点。两侧名义半径相同，圆胎不下沉，轮心高度保持不变。
    # 若轮子锁在车架上并沿地面纯滚，轮轴也会平移，轴到脚的水平差不受这项平移影响。
    r = axle['radius']
    X, Z = foot.vertices[:, [0, 2]].T
    x, z = X-axle['rear'], Z+G-r
    assert np.all(x < 0) and min(z)+r > 0

    # 轮心坐标随车体沿坡平动可整体消掉。本计算仅解转过给定角度后的相对位置。
    # 表面起伏、轮胎沉降、锁轮滑移和软脚压缩须另做实车测量。
    def project(t):
        return x*cos(t)-z*sin(t), r+x*sin(t)+z*cos(t)

    # 网格为分片三角平面，任一角度的最低点必可在顶点中找到。
    # 二分取第一处触地，不用离后轴最远的 X 和最低的 Z 拼出虚构尖角。
    lo, hi = 0., radians(12)
    assert project(hi)[1].min() < 0
    for _ in range(55):
        t = (lo+hi)/2
        if np.min(project(t)[1]) <= 0:
            hi = t
        else:
            lo = t
    # 圆角最先触地处通常与水平姿态下的最外尖端错开数毫米。
    # 后轴到实际触点的水平距离才是第二套支承几何的力臂。
    dx, height = project(hi)
    index = int(height.argmin())
    base = -dx[index]
    assert 0 < base and abs(height[index]) < .0001
    # 用后轮到双脚的距离反算法向分担，限于触地后的理想姿态。
    # 当合力在后轮前方时，脚的反力不能为负，车身趋向回落。
    after = {}
    for label, grade, shock in old.CONDITIONS:
        w = worst['500_hang_'+label]
        a = radians(grade)
        cx, cz = w['cx']-axle['rear'], w['cz']-r
        # 假定载荷继续挂住，车体与整组质量刚性转动。坡度和惯性仍相对原坡面。
        # 这是额外施加触地姿态的静力平衡，不含落下瞬间的动能和冲击峰值。
        projected = (cx*cos(hi)-cz*sin(hi) -
                     (r+cx*sin(hi)+cz*cos(hi))*(sin(a)+shock)/cos(a))
        share = -projected/base
        # 调用方将负值标为回落，不把强制压脚的结果当作已触发状态。
        after[label] = dict(tendency='settle' if share < 0 else 'over' if share > 1 else 'support',
                            initial_lift=bool(w['front_pct'] <= 0), margin_to_skid_mm=projected+base,
                            pair_pct=100*share if 0 <= share <= 1 else None)
    # 采用相同轮径时，前轮中心和胎面最低处升高相同。
    return dict(gap_mm=min(z)+r, pitch_deg=degrees(hi), front_lift_mm=axle['pitch']*sin(hi),
                x_at_rest_mm=X[index], axle_to_skid_mm=base, hang_500=after)


def summary(axle, versions, foot):
    p = old.Inputs()
    reference = old.read(BASE/'results.json')
    rows = []
    # 表格含新旧版、每度与每个工况。空斗只算一次，不按名义载重重复计数。
    report = dict(axles=axle, assumptions=dict(**asdict(p), steel_g_cm3=STEEL))
    # 相同的前倾边界、扰动方向和重量输入同时应用于两版。
    for version, model in versions.items():
        worst = {}
        for weight, case in LOADS:
            for label, grade, shock in old.CONDITIONS:
                record = []
                for angle in range(41):
                    q = solve(axle, model, p, angle, weight, case, grade, shock)
                    record.append(dict(angle=angle, **q))
                    rows.append(dict(version=version, load=weight, case=case, grade=grade, shock=shock,
                                     angle=angle, **q))
                # 最差点保留未舍入值，角度在整数网格上选择。首个失载采样只精确至一度。
                key = f'{weight}_{case}_{label}'
                limit = min(record, key=lambda item: item['front_pct'])
                # 下降穿过零值仅描述该位置一直挂住的数学工况，不推断实际触发时刻。
                limit = dict(limit, min_rear_pct=100-max(item['front_pct'] for item in record),
                             first_loss_sample_deg=next((q['angle'] for q in record if q['front_pct'] <= 0), None))
                assert limit['angle'] == 40 and limit['min_rear_pct'] > 0
                if version == 'old':
                    # 用独立逐项力矩算式复核冻结档比例，确保对照组的质量假设和角度不漂移。
                    baseline = reference['worst'][f'{weight or 500}_{case}_{label}']
                    assert abs(limit['front_pct']-baseline['front_pct']) < 1e-5
                # 将临界载荷回代到独立的逐项力矩公式，若符号颠倒则不能归零。
                if weight and limit['critical_g'] is not None:
                    zero = solve(axle, model, p, 40, limit['critical_g'], case, grade, shock)
                    assert abs(zero['front_pct']) < .0001
                worst[key] = limit
        # 两种误差分别重算，考虑相机更轻时从旧车总质量扣减的数也更少。
        # 为便于归因不叠加敏感性项，不把这两个独立例子作为加工公差或误差上限。
        variants = dict(camera25=replace(p, camera_g=25), shift4=replace(p, rear_line_shift_mm=4))
        sensitivity = {name: {label: solve(axle, model, sample, 40, 500, 'hang', grade, shock)
                              for label, grade, shock in old.CONDITIONS} for name, sample in variants.items()}
        report[version] = dict(parts=model, worst=worst, sensitivity=sensitivity)
    report['touch'] = touchdown(axle, foot, report['new']['worst'])
    return report, rows


def verify_gaps(meshes):
    # 真实厂家底盘网格只变换坐标。对候选服务盒和各三角形做保守的包围盒排斥。
    # 候选区采用原版四口窄头和 TF 服务通道，全部向车头平移 30 mm。
    # 插头本体及散热器来自建模预算，实物仍需单独确认。
    shell = trimesh.load_mesh(HERE.parents[3]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl',
                              process=False)
    shell.apply_transform([[0, 1, 0, -22.641541], [-1, 0, 0, 0], [0, 0, 1, -52.7359], [0, 0, 0, 1]])
    # 两条下轨在车宽方向远离板卡。逐面排除剩余各项，不因车壳开洞而忽略内部件。
    for body in [shell, meshes['middle'], meshes['upper'], meshes['skid'], meshes['hardware']]:
        mn, mx = body.triangles.min(1), body.triangles.max(1)
        # 插头与工具朝车尾直拔。TF 卡反向从车头侧抽出。散热器在板上方。
        for lo, hi in [([-182, -23, 15], [-21, 23, 38.5]), ([17.7, -21.55, 13], [67, -9.95, 16.4]),
                       ([2, -10, 32.2], [22, 10, 39.99])]:
            assert not np.any(((mx > lo) & (mn < hi)).all(1)), (lo, hi)
    # 中段四个槽确实只随板前移，不与车柱一起移动。两孔间距沿用试装值。
    for x in (-17.5, 27.5):
        for y in (-24.9, 24.9):
            rim = meshes['middle'].vertices[:, :2]-[x, y]
            # 连续槽的中心线沿 X，圆心间距 2，顶点到线段的最短距离等于刀具半径。
            d = np.hypot(np.maximum(abs(rim[:, 0])-1, 0), rim[:, 1])
            assert abs(d.min()-1.7) < .001
    print('PASS rear ports, card path, heatsink, four moved slots')


def chart(path, result, rows):
    # 折线及表格直接读同一组角度记录。用两倍像素排版，保证汉字和小数在缩图后清楚。
    canvas = Image.new('RGB', (3200, 1900), '#f3f5f7')
    draw = ImageDraw.Draw(canvas)
    ink, muted, teal, amber, red = '#172d36', '#465f6c', '#087668', '#a75b06', '#b7303a'
    regular = next((Path(p) for p in ['C:/Windows/Fonts/msyh.ttc',
                    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                    '/System/Library/Fonts/PingFang.ttc'] if Path(p).exists()), None)
    if regular is None:
        raise FileNotFoundError('需要微软雅黑、苹方或 Noto Sans CJK 字体')
    bold = regular.with_name('msyhbd.ttc')
    fonts = {}

    def text(x, y, label, size=22, color=ink, strong=False, align='lm'):
        # 非 Windows 环境使用已有字库，报告数据不依赖字体。
        key = (size, strong)
        if key not in fonts:
            fonts[key] = ImageFont.truetype(str(bold if strong and bold.exists() else regular), size*2)
        draw.text((2*x, 2*y), str(label), fill=color, font=fonts[key], anchor=align)

    def line(a, b, color, width=1):
        draw.line([(2*x, 2*y) for x, y in (a, b)], color, width=2*width)

    def box(x1, y1, x2, y2, fill='white', radius=16):
        draw.rounded_rectangle([n*2 for n in [x1, y1, x2, y2]], 2*radius, fill=fill)

    text(48, 60, '后卸时，前轮还承担多少重量？', 42, strong=True)
    text(1552, 54, 'WAVE ROVER    /    M2.5  低位版', 22, muted, True, 'rm')
    text(50, 118, '假设袋子挂在斗口，重心比末唇向后、向上各 25 mm。前轮分担率降到 0% 时，车头开始抬起。', 25, muted)
    # 数据表按相同载荷相邻排列，避免用两个独立量纲混淆车架和负载变化。
    box(48, 167, 896, 683)
    box(918, 167, 1552, 683)
    text(80, 211, '新版  ·  前轮分担率随斗角变化', 25, strong=True)
    # 用同一纵轴比较不同载荷，水平红线标识四轮接地数学边界。
    def pt(angle, pct):
        return (157+angle*17, 628-(pct+10)*8.2)
    # 负区着色仅用来表示前轮压力无法满足静态平衡，不能用作拉力估计。
    box(157, pt(0, 0)[1], 837, 628, '#fff2ef', 0)
    for y in range(-10, 31, 10):
        line(pt(0, y), pt(40, y), red if not y else '#dce4e7', 2 if not y else 1)
        text(137, pt(0, y)[1], f'{y}%', 20, red if not y else muted, align='rm')
    for x in range(0, 41, 10):
        text(pt(x, 0)[0], 654, f'{x}°', 19, muted, align='mm')
    for x, load, accel, title, color in [(81, 250, 0., '250 g  后低 5°', teal),
                                         (321, 500, 0., '500 g  后低 5°', amber),
                                         (566, 500, .05, '500 g  同坡 + 0.05g', red)]:
        # 三条线仅绘新版，右侧表格同时给出新旧版最终角度的差异。
        line((x, 257), (x+30, 257), color, 5)
        text(x+41, 257, title, 19, color, True)
        points = [pt(r['angle'], r['front_pct']) for r in rows if r['version'] == 'new' and
                  r['load'] == load and r['case'] == 'hang' and r['grade'] == 5 and r['shock'] == accel]
        # 每条线覆盖 0 至 40 度，区间外无法从本图外推驱动能力。
        assert len(points) == 41
        for a, b in zip(points, points[1:]):
            line(a, b, color, 4)
        u, v = points[-1]
        draw.ellipse((2*u-10, 2*v-10, 2*u+10, 2*v+10), fill=color)
    text(172, 606, '低于零线时，前轮已无法保持接地', 19, red)
    text(950, 211, '40° 挂袋  ·  两前轮合计', 25, strong=True)
    cols = (1216, 1365, 1517)
    for x, title in zip(cols, ['平地', '后低 5°', '再加扰动']):
        text(x, 263, title, 20, muted, align='rm')
    # 旧版坡上前轮接近零，舍入直接标约零，避免渲染出无实测意义的额外小数位。
    for i, (version, load, name) in enumerate([('old', 500, '旧版  500 g'), ('new', 500, '新版  500 g'),
                                              ('old', 250, '旧版  250 g'), ('new', 250, '新版  250 g')]):
        y = 315+i*59
        line((950, y-29), (1520, y-29), '#dce4e7')
        text(950, y, name, 21, muted if version == 'old' else ink, version == 'new')
        for x, (s, _, _) in zip(cols, old.CONDITIONS):
            value = result[version]['worst'][f'{load}_hang_{s}']['front_pct']
            color = red if value <= 0 else amber if value < 1 else ink
            text(x, y, '约 0%' if abs(value) < .005 else f'{value:.2f}%', 23, color, version == 'new', 'rm')
    # 理论挂袋质量是零余量对应的质量，图中单列，不换算为推荐载重量。
    box(945, 540, 1527, 655, '#f5f7f8')
    text(963, 574, '新版前轮刚好离地的理论挂袋质量', 20, muted)
    for x, (s, _, _) in zip(cols, old.CONDITIONS):
        g = result['new']['worst']['500_hang_'+s]['critical_g']
        text(x-10, 622, f'{g:.0f} g', 24, ink, True, 'rm')
    # 触地前后状态分开绘示。图中的轮胎半径、脚端和轴距按几何比例缩放。
    box(48, 706, 1552, 906)
    contact = result['touch']
    scale, pivot = 1.78, 238
    rad = result['axles']['radius']*scale
    fall = radians(contact['pitch_deg'])
    x2 = pivot+result['axles']['pitch']*scale*cos(fall)
    lift = contact['front_lift_mm']*scale
    # 示意图的后轮保持接地，按触地角计算前轮滚动圆中心的垂向位移。
    for x, y in [(pivot, 891-rad), (x2, 891-rad-lift)]:
        draw.ellipse([2*v for v in (x-rad, y-rad, x+rad, y+rad)], fill=ink)
        draw.ellipse([2*v for v in (x-rad/2, y-rad/2, x+rad/2, y+rad/2)], fill='#9fb4b8')
    line((75, 892), (507, 892), muted, 2)
    line((pivot, 891-rad), (x2, 891-rad-lift), '#566974', 8)
    # 示意杆只标识支脚触点，螺栓与脚的真实形状在装配图和 STL 中查看。
    foot = pivot-contact['axle_to_skid_mm']*scale
    line((foot, 890), (159, 735), teal, 10)
    line((155, 735), (258, 727), teal, 10)
    text(83, 763, '后脚', 19, teal, True)
    text(473, 746, '车头', 18, muted)
    text(539, 751, f"滑脚距地 {contact['gap_mm']:.1f} mm，车体后仰约 {contact['pitch_deg']:.2f}° 才触地", 28, strong=True)
    text(540, 808, f"此时前轮已抬高约 {contact['front_lift_mm']:.1f} mm。脚能否承受冲击仍需实测。", 23)
    text(540, 858, '扰动取沿坡向前加速 0.05g。数据来自准静态计算，未验证实际载重。', 21, muted)
    # 输出后重新打开确认 PNG 完整，避免验收材料只有半截图片。
    canvas.resize((1600, 950), Image.Resampling.LANCZOS).save(path)
    with Image.open(path) as image:
        assert image.size == (1600, 950)
        image.verify()


def verify_package(solid, model):
    # 整车在地面 Z0，世界子件在车面 Z0。成品校验不调用 release，避免重新导出。
    v = old.read(KIT/'verification.json')
    groups = v['groups']
    assert digest(VIEW) == v['view_sha256'] and digest(ZIP) == v['zip_sha256']
    before = trimesh.load_mesh(old.KIT/'M25-40-stack-VIEW-ONLY.stl', process=False)
    after = trimesh.load_mesh(VIEW, process=False)
    # 半开区间须连续且合计面数精确匹配，保证没有夹带第二个底座或旧斗。
    positions = sorted(groups.values())
    assert positions[0][0] == 0 and positions[-1][1] == len(after.faces)
    assert all(a[1] == b[0] for a, b in zip(positions, positions[1:]))
    # 厂家原车、相机和后轴沿用冻结分组。车向和轴位必须在同一参照系内。
    assert np.max(abs(before.triangles[:549714]-after.triangles[:549714])) < .001
    assert np.allclose(after.bounds[:, 2], [0, G+167], atol=.001)

    # 只消掉整车导出时的地面平移，保留各组局部世界坐标。
    def installed(name):
        start, end = groups[name]
        return after.triangles[start:end]-[0, 0, G]

    # 逐三角形核对新版五种网格。原传动总成和雷达仅保留约定的垂向变换。
    for k, mesh in solid.items():
        actual = installed('skid_hardware' if k == 'hardware' else k)
        assert np.max(abs(actual-mesh.triangles)) < .001, k
    assert np.max(abs(installed('drive')-before.triangles[553384:594474]+[0, 0, G])) < .001
    assert np.max(abs(installed('radar')-before.triangles[594474:594566]+[0, 0, G+8])) < .001
    # 左右两根下条沿用旧件原放置。样车各四块矩形垫和圆环不得混入打印件。
    for i, label in enumerate(('bottom_left', 'bottom_right')):
        rail_start = 594566+i*1628
        assert np.max(abs(installed(label)-before.triangles[rail_start:rail_start+1628]+[0, 0, G])) < .001
    pad = installed('foam')
    for x, y, w, depth in [(37, 58, 10, 12), (-78, 56, 18, 16)]:
        for sign in (-1, 1):
            corners = (pad[:, :, :2]-[x, sign*y])/[w/2, depth/2]
            block = pad[abs(corners).max((1, 2)) < 1.001]
            assert len(block) == 12 and np.allclose([block[:, :, 2].min(), block[:, :, 2].max()], [0, 1], atol=.001)
    # 板件可能在布尔重算后调整三角面顺序，实测四插头及四螺尖的局部边界。
    device = installed('devices').reshape(-1, 3)
    for x in [-17.5, 27.5]:
        for y in [-25, 25]:
            near = device[np.linalg.norm(device[:, :2]-[x, y], axis=1) < 1.31]
            assert abs(near[:, 2].min()-4.6) < .001
    # 四组不同长度护套取尾部最高角点，不能只凭主板轮廓判断接口朝向。
    for x, y, width, z in [(-51, -13.67, 16, 33.5), (-50, -1.5, 7, 33.5),
                            (-45, 7.72, 8, 29.5), (-43, 18.43, 9, 24.5)]:
        for side in [-1, 1]:
            assert np.linalg.norm(device-[x, y+side*width/2, z], axis=1).min() < .001
    # 校验整车中四柱接入和封顶无旧粗柱叠加。铜柱六角按最大角径，螺纹按外包直径。
    posts = installed('posts').reshape(-1, 3)
    caps = installed('caps').reshape(-1, 3)
    for x in [-29, 29]:
        for y in [-43, 43]:
            # 圆环紧邻套筒，仅测其自身高度，避免把柱身或脚垫误当作软环。
            ring = pad[np.linalg.norm(pad[:, :, :2]-[x, y], axis=2).max(1) < 6.51]
            assert np.allclose([ring[:, :, 2].min(), ring[:, :, 2].max()], [17, 18], atol=.001)
            dist = np.linalg.norm(posts[:, :2]-[x, y], axis=1)
            assert abs(dist[dist < 6].max()-4/np.sqrt(3)) < .001
            assert abs(dist[(dist < 6) & (posts[:, 2] > 45)].max()-1.25) < .001
            # 螺母与垫片从 Z42 的 2 mm 承压台起算，螺杆端部不计入两者厚度。
            local = caps[np.linalg.norm(caps[:, :2]-[x, y], axis=1) < 5]
            assert np.allclose([local[:, 2].min(), local[:, 2].max()], [42, 44.55], atol=.001)
    # 每个实际装车件都要匹配切片归档；继承件与旧包一一核对，样件绝不能计入总重。
    inherited = {r['id']: r for r in old.read(old.KIT/'print_quantities.json')['parts']}
    with zipfile.ZipFile(ZIP) as archive:
        names = archive.namelist()
        # 除 CRC 外，还要拒绝非预期的同名压缩条目，防止解包时悄悄覆盖。
        assert archive.testzip() is None and len(names) == len(set(names))
        manifest = json.loads(archive.read('print_quantities.json'))
        assert manifest == old.read(KIT/'print_quantities.json')
        # 预览图、爆炸图与卡板纸样也应随主件一起更新。
        for name in ('vehicle.png', 'tipped.png', 'middle_view.png', 'exploded.png',
                     'board-fit.svg', 'footprint.svg', 'PRINT_GUIDE.txt'):
            assert archive.read(name) == (KIT/name).read_bytes()
        # 固定铜柱和滑脚的两张安装图分别沿用旧柱样和本轮新脚，须与对应实物版本一致。
        assert archive.read('shoulder.png') == (old.KIT/'shoulder.png').read_bytes()
        assert archive.read('skid-fit.png') == (KIT/'skid/fit.png').read_bytes()
        assert manifest['hardware']['skid'] == dict(M3x16=4, M3_nut=4, M3_washer=8)
        current = {item['id'] for item in manifest['parts'] if item['quantity']}
        assert current == set(model['mass']) and len(current) == 16
        assert sum(i['quantity'] for i in manifest['parts']) == 21 and len(manifest['parts']) == 23
        # 包内不可附带整车或世界坐标查看件，切片只使用清单给出的打印方向。
        assert set(n for n in names if n.lower().endswith('.stl')) == {i['path'] for i in manifest['parts']}
        for item in manifest['parts']:
            key = item['id']
            assert hashlib.sha256(archive.read(item['path'])).hexdigest() == item['sha256']
            if key in model['hashes']:
                assert item['sha256'] == model['hashes'][key]
                assert item['quantity'] == (2 if key == 'skid' else 1)
            else:
                # 继承的驱动件与七个零数量试样也都要核对，避免同名样件混入旧制式。
                assert item['sha256'] == inherited[key]['sha256']
                assert item['quantity'] == inherited[key]['quantity']
        assert abs(sum(model['mass'].values())-manifest['installed_estimates_g']['model_g']) < .002
    print('PASS vehicle, ports, post caps and ZIP', len(after.faces), len(names), len(current))
    return dict(view_sha256=digest(VIEW), zip_sha256=digest(ZIP), faces=len(after.faces),
                entries=len(names), installed_kinds=len(current))


def main():
    # 主包未导出时可以先检查零部件，正式复核默认要求最终整车和包齐全。
    parser = argparse.ArgumentParser()
    parser.add_argument('--parts-only', action='store_true')
    options = parser.parse_args()
    axle, frozen, current, solid = build_data()
    verify_gaps(solid)
    report, rows = summary(axle, {'old': frozen, 'new': current}, solid['skid'])
    # 输出最不利的挂袋分担率及理论临界，不在日志中赋予样机额定值。
    print('PASS old and new cases', len(rows), 'model g', round(sum(current['mass'].values()), 3))
    for label, _, _ in old.CONDITIONS:
        worst = report['new']['worst']['500_hang_'+label]
        print(label, 'pct / limit g', round(worst['front_pct'], 4), round(worst['critical_g'], 3))
    print('PASS skid pitch and front lift', report['touch']['pitch_deg'], report['touch']['front_lift_mm'])
    if options.parts_only:
        return
    # 任一物件或清单验证失败时保留前次确认过的图表。
    report['package'] = verify_package(solid, current)
    chart(HERE/'comparison.png', report, rows)
    # 按角度保存便于现场双秤对照。空行结尾固定用换行符，跨系统保持一致。
    with (HERE/'sweep.csv').open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(x), 6) if isinstance(x, float) else x for k, x in row.items()})
    # 每车七种装载状态、三组道路条件、四十一个姿态。
    with (HERE/'sweep.csv').open(encoding='utf-8') as file:
        assert len(list(csv.DictReader(file))) == len(rows) == 1722
    # JSON 禁止出现非有限数，缺乏临界载荷时写 null。
    path = HERE/'results.json'
    path.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    assert old.read(path)['package']['view_sha256'] == digest(VIEW)


if __name__ == '__main__':
    main()
