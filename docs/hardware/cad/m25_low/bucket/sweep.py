"""按实件三角面抽查主斗与静止上盖及随动推杆之间的交叉。"""
import numpy as np


def group(tri):
    # 平衡树按可用最长轴二分，末层重复尾面补齐。父节点只做粗筛。
    # 同一零件后续只更新刚体变换后包围盒，避免为每个倾角重排序。
    n = len(tri)
    # 补到二的幂，保证每次分裂都有左右两个子组。
    k = 1 << (n-1).bit_length()
    centroids = tri.mean(1)
    ids = np.arange(k).clip(max=n-1).reshape(1, -1)
    while ids.shape[1] > 1:
        # 每个组分别挑跨度最大的坐标排序，不要求局部结构方向一致。
        v = centroids[ids]
        d = np.ptp(v, axis=1).argmax(1)
        key = np.take_along_axis(v, d[:, None, None], axis=2)[:, :, 0]
        ids = np.take_along_axis(ids, key.argsort(axis=1), axis=1)
        ids = ids.reshape(2*len(ids), -1)
    return tri[ids.ravel()]


def boxes(tri):
    # 每一层均用实际三角形的最小外包盒，允许非凸的零件和空腔。
    a, b = tri.min(1), tri.max(1)
    levels = [(a, b)]
    while len(a) > 1:
        # 父节点范围包住两边的全部顶点。没有交集时整组可以排除。
        a = np.minimum(a[::2], a[1::2])
        b = np.maximum(b[::2], b[1::2])
        levels.append((a, b))
    return levels


def crossing(a, b, tol=.001):
    # 以三角面法线和九个边对的叉积作分离轴，单位为毫米。
    # 正容差排除相切面，负容差要求至少有一条分离轴留下指定投影间隙。
    # 后者是三角面距离的保守下界，可能把合格的近邻也判作不通过。
    la, lb = boxes(a), boxes(b)
    # 同时遍历不同深度的树。较浅的树在根部等待，最后一层均为三角面。
    i = j = np.array([0])
    for h in range(max(len(la), len(lb))-1, -1, -1):
        # 候选编号同步展开成子节点的笛卡尔积，避免遗漏左右交叉配对。
        if h+1 < len(la):
            i = np.repeat(i*2, 2)+np.tile([0, 1], len(i))
            j = np.repeat(j, 2)
        if h+1 < len(lb):
            j = np.repeat(j*2, 2)+np.tile([0, 1], len(j))
            i = np.repeat(i, 2)
        amin, amax = la[min(h, len(la)-1)]
        bmin, bmax = lb[min(h, len(lb)-1)]
        mask = ((amax[i] > bmin[j]+tol) & (bmax[j] > amin[i]+tol)).all(1)
        # 一条正交轴即可把两包围盒分开，不要求三条轴都存在间隙。
        i, j = i[mask], j[mask]
        if not len(i):
            return None
    # 不依赖点在外部库中的包围体测试，批量计算候选面。
    a, b = a[i], b[j]
    ea = a-np.roll(a, 1, axis=1)
    eb = b-np.roll(b, 1, axis=1)
    for k in range(11):
        # 每轮只处理还没有找到分离轴的候选对，降低长行程验证时间。
        if k<2:
            e = ea if not k else eb
            axis = np.cross(e[:, 0], e[:, 1])
        else:
            s, t = divmod(k-2, 3)
            axis = np.cross(ea[:, s], eb[:, t])
        length = np.linalg.norm(axis, axis=1)
        # 轴并未归一化，比较时要把毫米公差乘轴长，避免大三角面放宽界限。
        u = np.einsum('ijk,ik->ij', a, axis)
        v = np.einsum('ijk,ik->ij', b, axis)
        # 平行边叉积为零，在该方向无法分离两面。
        mask = ((u.max(1)-v.min(1) > tol*length) &
                (v.max(1)-u.min(1) > tol*length)) | (length < 1e-10)
        if not mask.any():
            return None
        a, b, ea, eb = a[mask], b[mask], ea[mask], eb[mask]
    return a[0], b[0]


def tip(angle):
    # 沿 -Y 右手转动，车头抬起、车尾出料。
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def band_peak(v, lo=52, hi=71):
    # 新旧坡脚之间只改了这 19 毫米。用两道平面截三角形，连跨界的
    # 长面也计入最高点，以整个带宽斗底最低的 -2 为保守净空间基准。
    f = v[:, [1, 2, 0]]
    peak = v[:, :, 2][(v[:, :, 0]>=lo)&(v[:, :, 0]<=hi)].max(initial=-np.inf)
    for x in [lo, hi]:
        # 两端点异号表示横跨截面，沿该条边做精确线性插值。
        cut = (v[:, :, 0]-x)*(f[:, :, 0]-x) < 0
        s, t = v[cut], f[cut]
        if len(s):
            w = (x-s[:, 0])/(t[:, 0]-s[:, 0])
            peak = max(peak, (s[:, 2]+(t[:, 2]-s[:, 2])*w).max())
    return peak


def sweep(bucket, upper, housing, slider):
    # 固定铰在车面上 62 mm，原上销中心 35、67，后轴从原车坐标量起。
    a, pin = np.array([-50., 0., 62.]), np.array([-107., 0., 77.])
    stem = np.array([142., 0., -10.])
    shell, rod = group(housing.triangles), group(slider.triangles)
    moving = group(bucket.triangles)-pin
    base = group(upper.triangles)
    lengths, gaps = [], []
    # 夹头附近纵筋已缩浅。分出中肋和两侧支撑带，以真实最低面为准，
    # 防止把不同 Y 位置的最高夹头与最低中肋当作同一处。
    bands = [(52,61.4,-42,42), (61.4,71,-1.5,1.5),
             (61.4,71,1.5,42), (61.4,71,-42,-1.5)]
    def floor(x0, x1, y0, y1):
        # 跨分界的面不裁切，直接计入整面最低点，所得间隙更保守。
        x, y, z = moving.transpose(2, 0, 1)
        return z[(x.max(1)>x0)&(x.min(1)<x1)&(y.max(1)>y0)&(y.min(1)<y1)].min()
    floors = [floor(*bounds) for bounds in bands]
    # 止挡和托面有意接触，驱动外壳与移动滑块单独留工艺裕量。
    limits = {'upper':.001, 'N20':-.85, 'rod':-.44}
    for angle in np.arange(0., 40.01, .5):
        # 在两个铰点之间重建推杆本体和滑块，不能只在行程两端验空隙。
        r = tip(angle)
        b = pin + r @ stem
        length = np.linalg.norm(b-a)
        lengths.append(length)
        x, _, z = (b-a)/length
        # 局部 Z 沿驱动轴，X 指向车右侧。保持正交，不能用缩放改变行程。
        drive = np.array([[0, -z, x], [1, 0, 0], [0, x, z]])
        body = moving @ r.T + pin
        # 滑块网格的原点在闭合状态下铰，换算到运动上铰后再旋转。
        for name, tri in [('upper', base), ('N20', shell @ drive.T + a),
                          ('rod', (rod-[0., 0., lengths[0]]) @ drive.T + b)]:
            hit = crossing(body, tri, limits[name])
            assert hit is None, (name, angle, hit)
            if name!='upper':
                # 同一带宽内按斗底法向测量，不能用车体竖直方向替代倾转后的净空。
                v = (tri-pin)@r
                y = v[:, :, 1]
                for (lo, hi, y0, y1), zmin in zip(bands, floors):
                    strip = v[(y.min(1)<y1)&(y.max(1)>y0)]
                    gaps.append((zmin-band_peak(strip,lo,hi), name, angle))
    # 负对照要求越过止挡时真实穿入，防止坐标错位造成伪通过。
    assert crossing(moving @ tip(40.5).T + pin, base) is not None
    # 原推杆实际所需行程由两铰点距离差给出，同时检查全过程单调伸长。
    assert np.min(np.diff(lengths)) > 0
    assert abs(lengths[-1]-lengths[0]-29.364886617532) < .0001
    gap, name, theta = min(gaps)
    # 这是坡脚改动带内的独立判据。其余外表面的净空由分离轴单独校核。
    assert gap > 1.1, (gap, name, theta)
    return dict(steps=len(lengths), stroke_mm=lengths[-1]-lengths[0],
                drive_to_ramp_band_mm=gap, nearest=name, nearest_at_deg=theta,
                angle_step_deg=.5, overrun_40p5_intersects=True, tolerance_mm=.001,
                shell_guard_mm=-limits['N20'], slider_guard_mm=-limits['rod'])
