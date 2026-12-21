"""后卸斗独立回读与离线切片。在仓库根按本目录 README 执行。"""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from math import atan, cos, degrees, radians, tan
import argparse
import importlib.util
import io
import json
import subprocess
import zipfile

import numpy as np
import trimesh
from sweep import sweep, tip

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1]
# 基线机械接口来自 V7 的 upright_dump、drive_v7 及其前代主斗，
# 只读引用可以让铰孔、上驱动耳与原配件同步。
V7 = CAD/'x2d_upright_v7'
# 上一版已经固定官方 X2D 0.4 主喷嘴、PETG 和支撑。复用其工具校验及解析器，
# 将输出重定向到本目录，历史对照数据一律只读。
spec = importlib.util.spec_from_file_location('bucket_v11', CAD/'x2d_m3_posts_v11/build.py')
v11 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v11)
v11.ROOT = HERE
v11.PARTS = {'bucket': ('bucket', None)}
# 以面邻接识别独立实体。单看封闭性会漏掉坡壁夹层藏着的独立腔。
components = v11.load('piece_math', CAD/'x2d_lightweight_v6/export.py').components
# 打印时前墙贴床，回车面只交换轴和刚性平移。Z=0 为四柱底面，非轮胎接地面。
TO_CAR = [[0,0,-1,60], [0,1,0,-85], [1,0,0,62], [0,0,0,1]]
PIN = np.array([-107., 0., 77.])


def render(tmp, name):
    # 单独构建扫掠包络，工具退出、解析和布尔错误必须上报，不把探针交给切片器。
    file = tmp/(name+'.stl')
    # 使用二进制格式减少文本小数位截断造成的共线面和孔轮廓误差。
    cmd = [v11.EXE, '--export-format', 'binstl', '-o', str(file)]
    if name=='bucket':
        cmd += [str(HERE/'bucket.scad')]
    else:
        # 夹头随壳体一起运动，活动眼随滑块运动，两件须拆开求各自变换。
        cmd += ['-D', f'probe="{name}"', str(HERE/'drive_check.scad')]
    p = subprocess.run(cmd, capture_output=True, encoding='utf8', errors='replace', timeout=180)
    log = p.stdout+p.stderr
    # 正式检查中不允许 CGAL 报告非简单几何，即使它碰巧能写出 STL。
    assert not p.returncode and 'ERROR:' not in log and 'Simple:        yes' in log, log
    return trimesh.load_mesh(file)


def build(tmp, rebuild):
    # 重新生成时合并布尔共面的重复点，万分之一毫米取整使微小三角退化可识别。
    # 常规验收比较网格尺寸、体积、点集与装配三角网格，保留冻结文件和切片哈希。
    raw = render(tmp, 'bucket')
    raw.vertices = raw.vertices.round(4)
    raw.merge_vertices()
    # 只有合并顶点后才能确定微小三角形是否已经退化成线段。
    raw.update_faces(raw.nondegenerate_faces())
    assert raw.is_volume and raw.is_watertight and components(raw)==1
    part, car = HERE/'bucket.stl', HERE/'world.stl'
    # 可独立重建首件，已导出的文件由几何与切片签名保护。
    if rebuild or not part.exists():
        raw.export(part)
    new = trimesh.load_mesh(part)
    # 归零和尺寸校验都放在打印坐标，装车后最小值应随位置而改变。
    assert new.is_volume and new.is_watertight and components(new)==1 and new.area_faces.min()>0
    assert abs(new.volume-raw.volume)<.5 and np.allclose(new.bounds[0],0)
    assert set(map(tuple,raw.vertices.astype('f4')))==set(map(tuple,new.vertices.astype('f4')))
    new.apply_transform(TO_CAR)
    if rebuild or not car.exists():
        new.export(car)
    world = trimesh.load_mesh(car)
    assert np.array_equal(new.triangles.astype('f4'), world.triangles.astype('f4'))
    # 仅当几何改变或单独要求时才重跑官方切片。常规核验也要校对机型和输入摘要。
    record = HERE/'slicing.json'
    if rebuild or not record.exists():
        v11.slice_parts(['bucket'])
    job = json.loads(record.read_text('utf8'))
    # 切片输入必须为打印版。装车版包含负坐标且旋转方向不同。
    data = job['parts']['bucket']['record']
    assert data['stl_sha256']==v11.sha(part) and not data['warning_message']
    # 标称三轴顺序由打印姿态的 X、Y、Z 还原为车面 Z、Y、X。
    assert np.allclose(data['bounds']['extents_mm'],new.extents[[2,1,0]])
    return world, job, data


def baseline(job, data):
    # 旧版 ZIP 的实际打印方向和底壁台阶用于对照，不能拿插图或总车的包围盒估算。
    old = json.loads((V7/'exports/slicing_comparison.json').read_text('utf8'))
    # 卸除支撑后留在小车上的质量取 model_g，整次打印消耗另取 total_g。
    record = next(v['candidate'] for v in old['parts'] if v['id']=='bucket')
    assert data['resolved_sha256']==record['resolved_sha256']
    # 对照旧版时必须保持同一机型、喷头、支撑和耗材，避免误把设置差当减重。
    assert job['inputs']==old['inputs']
    with zipfile.ZipFile(CAD/'m25_40_stack/M25-40-stack-X2D-PETG.zip') as z:
        buf = z.read('01_parts/bucket.stl')
    # 先比对实际字节，防止前代发布包换件后沿用过期工艺报告。
    assert sha256(buf).hexdigest()==record['stl_sha256']
    mesh = trimesh.load_mesh(io.BytesIO(buf), file_type='stl')
    mesh.apply_transform(TO_CAR)
    return mesh, record


def section(mesh, xz, y, radius):
    # 在两侧耳厚度的中面截孔。量圆心到多边形边段的距离，避免高估通规。
    cut = trimesh.intersections.mesh_plane(mesh,[0,1,0],[0,y,0])[:, :, [0,2]]-xz
    d = cut[:,1]-cut[:,0]
    # 垂足越界只取端点，延长线会虚构对孔心更近的约束。
    t = -(cut[:,0]*d).sum(1)/(d*d).sum(1)
    inner = np.linalg.norm(cut[:,0]+t.clip(0,1)[:,None]*d,axis=1).min()
    assert radius-.01 < inner <= radius, (y,inner)
    # 此值限于理想 CAD 截面，未包含 PETG 实际收缩和毛刺。
    return inner*2


def contact(mesh, upper):
    # 双前托 12×12，每个采 11×11 个内点。两实件在同一平面且法向相反。
    def covers(m, name, sign):
        tri = m.triangles
        mask = (abs(tri[:,:,2]-77)<.0002).all(1) & (m.face_normals[:,2]*sign>.999)
        # 对每一侧同步采样，漏一个面就可能出现只有单边接触的偏载。
        for y in [-65,65]:
            grid = np.mgrid[31:42,y-5:y+6].reshape(2,-1).T
            xy = tri[mask,:,:2]
            # 三条有向边同号表示落在三角形内，边界点允许浮点误差。
            e = np.roll(xy,-1,axis=1)-xy
            p = grid[:,None,None,:]-xy
            inside = (e[:,:,0]*p[:,:,:,1]-e[:,:,1]*p[:,:,:,0])*sign
            assert (inside>=-.0001).all(2).any(1).all(), (name,y)
    covers(mesh,'斗底',-1)
    covers(upper,'双前托',1)
    # 40° 时两止挡均转到水平，不能只看全斗最低点。
    v = (mesh.triangles-PIN)@tip(40).T+PIN
    z = ((tip(40)@[-14,0,-10])+PIN)[2]
    areas = []
    for side in [-1,1]:
        # 去掉投影后面积变化的影响，计算运动件自身实际三角面面积。
        mask = (abs(v[:,:,2]-z)<.001).all(1)&((side*v[:,:,1])>=79).all(1)
        areas.append(mesh.area_faces[mask].sum())
        assert np.isclose(areas[-1],36,atol=.003)
        # 运动触面宽六，固定止挡宽七，两侧各约半毫米。
        assert np.max(abs(v[mask,:,0]+111.29675))<=3.001
        assert np.count_nonzero((abs(upper.vertices[:,2]-z)<.001)&
                                (side*upper.vertices[:,1]>=79))>=2
    return dict(rear_gauge_mm=[section(mesh,[-107,77],s*82,4.2) for s in [-1,1]],
                top_gauge_mm=[section(mesh,[35,67],s*9.5,1.7) for s in [-1,1]],
                lower_gauge_mm=[section(upper,[-50,62],s*8,1.7) for s in [-1,1]],
                stop_contact_mm2=areas, front_seat_samples=242)


def capacity(mesh, run, rise, tongue, step):
    # 从实际网格回读平底、主坡和舌尖。对旧版额外的 3 mm 水平台阶积分扣减；
    # 新版必须完全同坡，对照底、前壁及双侧壁面积，防止减重槽贯穿承载面。
    x,y,z = mesh.triangles.transpose(2,0,1)
    k = rise/run
    start = -100+run
    lip = np.array([-100-tongue,0.,80+rise+tongue*k])
    # 中心出口可能没有顶点。改查同高的内壁与舌尖交线，排除误取护边顶端。
    assert np.linalg.norm(mesh.vertices-(lip+[0,72,0]),axis=1).min()<.001
    ramp = (abs(z-80-(start-x)*k)<.001).all(1)&(mesh.face_normals[:,2]>0)
    # 内平底和检修区同高，必须从坡脚向前截取装载区。
    flat = (abs(z-80)<.001).all(1)&(x.min(1)>start-.001)&(mesh.face_normals[:,2]>0)
    top = (abs(z-80-rise)<.001).all(1)&(mesh.face_normals[:,2]>0)
    projection = mesh.area_faces*mesh.face_normals[:,2]
    # 共面三角形的投影面积必须覆盖整段，无支撑孔和反向台阶。
    expected = np.array([run+tongue-step, 157-run, step])*144
    assert np.allclose([projection[m].sum() for m in (ramp,flat,top)],expected,atol=.001)
    # 两侧护墙在舌尖留 10 mm。三角余量来自旧水平横梁对同一坡面的侵占。
    section_mm2 = ((157-run)*47+(47-rise/2)*run+
                   (47-rise+10)*tongue/2-step**2*k/2)
    for s in [-1,1]:
        side = (abs(y-72*s)<.001).all(1)&(mesh.face_normals[:,1]*s<0)
        assert abs(mesh.area_faces[side].sum()-section_mm2)<.01
    front = (abs(x-57)<.001).all(1)&(mesh.face_normals[:,0]<0)
    assert abs(mesh.area_faces[front].sum()-144*47)<.01
    # 两种容量均按理想静止水平料面，不折算为垃圾袋的装载能力。
    def litres(dx):
        # 直段贡献矩形面积，坡段至填充界线为三角形。立方毫米转升。
        return ((157-run+(run+dx)/2)*(rise+dx*k)-step**2*k/2)*144/1e6
    alpha = 40-degrees(atan(k))
    # 正切仅给出理想单质点自滑条件，不包含袋膜勾挂或侧壁挤压。
    return dict(level_main_l=litres(0), level_to_spill_l=litres(tongue),
                lip_mm=lip.tolist(), tilted_lip_mm=(tip(40)@(lip-PIN)+PIN).tolist(),
                horizontal_projected_ramp_mm2=projection[ramp].sum(),
                step_height_mm=step*k, down_deg=alpha, ideal_mu_threshold=tan(radians(alpha)))


def ramp_thickness(mesh):
    # 外侧减重槽只在坡背。寻找平行于坡面的所有朝下内槽底，
    # 以法向投影厚度计而非竖直厚度，要求两侧各 64 mm 和舌尖 138 mm 足宽。
    x, _, z = mesh.triangles.transpose(2,0,1)
    k = 27.5/64
    vertical = 80+(-36-x)*k-z
    mask = (abs(vertical-2.4)<.001).all(1)&(mesh.face_normals[:,2]<0)
    # 两侧留边后主坡背可挖 54，舌板背可挖 12.25，单位均为毫米。
    area = np.dot(-mesh.face_normals[mask,2],mesh.area_faces[mask])
    assert abs(area-(2*54*64+12.25*138))<.01
    # 坡面连续和壳体闭合已单独验过，剩余承托梁和边条均比槽底厚。
    normal = vertical[mask].min()/np.hypot(1,k)
    assert normal>2.20
    return normal


def main(rebuild):
    # 仅在本目录生成可清理的网格，无需将探针与真实装配件一起分发。
    with TemporaryDirectory(dir=HERE) as d:
        tmp = Path(d)
        now, job, current = build(tmp,rebuild)
        old, before = baseline(job,current)
        # 检查真实打印的上盖。先有上盖和后角止挡，才能与主斗做几何联检。
        plate = HERE.parent/'upper.stl'
        upper = trimesh.load_mesh(plate)
        # 打印时上盖水平转过 90 度，还原后按实际定位座高度比对。
        upper.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,1],[0,0,0,1]])
        assert upper.is_volume and np.isclose(upper.bounds[0,0],-116)
        output = dict(upper_sha256=v11.sha(plate), world_sha256=v11.sha(HERE/'world.stl'))
        # 旧版和新版共用同一组安装校核，避免放宽新件验收标准。
        for name, mesh, record, dims in [('old',old,before,(45,25,20,3)),
                                         ('new',now,current,(64,27.5,20.25,0))]:
            part = capacity(mesh,*dims)
            part.update(model_g=record['mass']['model_g'], total_g=record['mass']['total_g'],
                        volume_center_mm=mesh.center_mass.tolist(),sha256=record['stl_sha256'],
                        seats=contact(mesh,upper))
            output[name] = part
            print('PASS',name,round(part['model_g'],3),'g',round(part['level_to_spill_l'],6),
                  'L',round(part['down_deg'],4),'deg',flush=True)
        output['new']['ramp_normal_skin_mm'] = ramp_thickness(now)
        # 减料同时要求实体体积心前移。切片填充不均，装配后的实际重心仍需测量。
        assert now.center_mass[0]>old.center_mass[0] and output['new']['model_g']<output['old']['model_g']
        # 原厂 STL 与整车沿用同一平移旋转。落料诊断仅查刚块中心在唇尖的纵向投影。
        shell = trimesh.load_mesh(CAD.parents[1]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl',
                                  process=False)
        rear = shell.bounds[0,1]-22.641541
        lip_x = output['new']['tilted_lip_mm'][0]
        # 50 mm 刚块中心对齐出唇，右边缘与车壳及上盖尾端分别比较。
        assert np.isclose(rear,-114.19525) and upper.bounds[0,0]-lip_x-25>1.1
        output.update(tail_clearance_50_mm=rear-lip_x-25,frame_clearance_50_mm=upper.bounds[0,0]-lip_x-25)
        # 几何全通过后才保存。本报告无电控和实物举升验证。
        output['motion'] = sweep(now,upper,render(tmp,'housing'),render(tmp,'slider'))
        print('PASS', output['motion'])
        v11.save('geometry.json',output)


if __name__=='__main__':
    # 给重新设计保留显式的导出入口，默认验收不动已切片的 STL。
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='重新导出并离线切片')
    main(parser.parse_args().rebuild)
