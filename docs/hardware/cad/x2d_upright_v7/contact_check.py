"""只重验v7改变邻接，并以连续角度包络保护旧运动件。"""
# 旧驱动内部和七十七项接口保留原证据标签，不伪装本轮重跑。
# 所有实际布尔以正式模块生成，空结果只接受OpenSCAD的明确空实体。
from pathlib import Path
import itertools,json,tempfile
import numpy as np
import trimesh
from common import ROOT,BASE,SOURCE,DRIVE,OUT,sha,save,load,parameters,scad,world_mesh


def clipped_vertices(mesh):
    # 逐三角面做三个半空间裁切，避免可选SciPy依赖或只选原顶点漏面。
    result=[]
    for triangle in mesh.triangles:
        poly=list(triangle)
        for axis,sign,edge in [(0,1,118),(1,1,-16.01),(1,-1,16.01)]:
            if not poly:break
            clipped=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                da,db=sign*(a[axis]-edge),sign*(b[axis]-edge)
                if da>=-1e-10:clipped.append(a)
                # 边跨裁切面时补交点，得到真实中央横梁表面的位置。
                if (da>=0)!=(db>=0):clipped.append(a+(b-a)*da/(da-db))
            poly=clipped
        result.extend(poly)
    return np.array(result)


def continuous_envelopes(extra):
    # 历史STL刚变换独立于v7/base打印旋转，避免基线同错自洽。
    old=load('v7_motion_bound',BASE/'structural_check.py');v=old.V;p=old.PARS
    # 先确认历史主框世界位置，再借用它的运动学定义。
    assert np.allclose(old.FIXED['base'].bounds,[[-116,-94,50],[87,94,96]],atol=.003)
    b=old.FIXED['bucket'];radius=float(np.linalg.norm(b.vertices[:,[0,2]],axis=1).max())
    # 体素或肉眼估计不够，直接取所有斗顶点对转轴的最远半径。
    step=.25;angles=np.arange(0,40+step/2,step);max_bucket=[];max_drive=[]
    closed=p['actuator_closed'];maximum=v.state(p,40)[-1];stroke=maximum-closed
    # 用两端轴向上界包含滑块，旋转齿轮/夹套用径向包络包含所有相位。
    bounds=[]
    # 同时保护未转动外壳和随丝杆相位转动的偏心件。
    for name,m in old.DRIVE.items():
        vertices=m.vertices.copy()
        if name=='slider':vertices=np.vstack([vertices,vertices+[0,0,stroke]])
        if name in ['input_gear','shaft_cap','screw']:
            # 使用绕轴半径，所以即使齿轮相位落在两采样帧之间也被包含。
            radial=float(np.linalg.norm(vertices[:,:2],axis=1).max())
            assert radial+(20 if name!='screw' else 0)<50
        else:assert abs(vertices[:,:2]).max()<50
        bounds.append([float(vertices[:,2].min()),float(vertices[:,2].max())])
    # 止推片和合壳杆均保留实际轴向范围，不能只检查打印外壳。
    # 电机和合壳五金由实际CGAL网格读入，未把示意机身尺寸当真实电机。
    assert abs(extra.vertices[:,:2]).max()<50
    bounds.append(extra.bounds[:,2].tolist())
    assert min(q[0] for q in bounds)>=-12 and max(q[1] for q in bounds)<=maximum+12
    for angle in angles:
        # 每个角度从原铰点求刚体轴，不把伸缩件简化为竖直升降。
        P,A,B,u,L=v.state(p,float(angle))
        max_bucket.append(float((b.vertices@v.rotation(angle).T+P)[:,0].max()))
        # X局部沿车横向，对世界X无贡献；局部Y最坏取负五十。
        max_drive.append(float(B[0]+12*u[0]+50*u[2]))
    # 单位角度导数界用于样本间隙，最近采样点最多差半步。
    arm=float(np.hypot(p['moving_pin_u'],p['moving_pin_z']))
    Lmin=min(v.state(p,float(a))[-1] for a in angles)
    # 导数界用最短轴长，避免较长姿态给出过于乐观的方向变化速度。
    assert abs(Lmin-closed)<1e-6
    # L²导数在0..40为正，故不能在采样间突然缩到更短。
    monotone=[8244*np.sin(np.radians(a))+1560*np.cos(np.radians(a)) for a in angles]
    assert min(monotone)>0
    half=np.radians(step/2);drive_rate=arm+np.hypot(12,50)*arm/Lmin
    bucket_bound=max(max_bucket)+radius*half;drive_bound=max(max_drive)+drive_rate*half
    # 只要连续上界仍小于新增区最小X，所有中间角度都不会碰到改件。
    assert bucket_bound<75 and drive_bound<75
    return {'angle_range_deg':[0,40],'step_deg':step,'samples':len(angles),
            'positive_new_material_min_x_mm':75,'bucket_sample_max_x_mm':max(max_bucket),
            'bucket_continuous_upper_x_mm':bucket_bound,'bucket_derivative_radius_mm_per_rad':radius,
            'drive_sample_max_x_mm':max(max_drive),'drive_continuous_upper_x_mm':drive_bound,
            'drive_derivative_bound_mm_per_rad':drive_rate,'drive_local_envelope':{'transverse_abs_max':50,'axial_from':-12,'axial_to':'L+12'},
            'actual_drive_local_z_bounds_mm':bounds,'closed_length_is_minimum':True,
            'sweep_scope':'delta only; old interfaces remain v6 evidence; vertical bucket insertion does not change X',
            'v6_base_world_bounds_mm':old.FIXED['base'].bounds.tolist(),
            'v6_base_print_rotation_is_identity':True}


def run(exe):
    # 源、探针与公差值一起做缓存键，任何输入变化自动失效。
    checkpoint=OUT/'contact_check.json';records=[]
    cached=json.loads(checkpoint.read_text(encoding='utf-8')).get('actual',[]) if checkpoint.exists() else []
    # 进行中报告可以恢复已完成案例，但不能代替末尾完整状态。
    known={r['key']:r for r in cached};source=ROOT/'tool_probe.scad'
    with tempfile.TemporaryDirectory(prefix='v7-contact-') as temp:
        def check(kind,angle=0,defs=(),positive=False):
            key=sha(SOURCE)+sha(DRIVE)+sha(ROOT/'fasteners.scad')+sha(source)+str((kind,angle,defs,positive))
            if key in known:records.append(known[key]);return
            target=Path(temp)/(str(len(records))+'.stl')
            # 临时STL不进入制造包，避免调试碰撞碎片被当作打印部件。
            path,log=scad(exe,target,['part="none"',f'probe="{kind}"',f'dump_angle={angle}',*defs],source=source,allow_empty=True)
            row={'kind':kind,'angle_deg':angle,'definitions':list(defs),'key':key,'origin':'actual_v7_CGAL'}
            if path is None:
                # 失败日志不会进本分支，只有明确空交集可标记无接触。
                assert not positive,kind
                row.update(empty=True,volume_mm3=0)
            else:
                # 零体积接触仍须检查其平面，不能因质量积分为零就全盘放行。
                mesh=trimesh.load_mesh(path,process=False)
                # 直接积分有向四面体，零厚接触无需计算未定义的零体积质心。
                tri=mesh.triangles;volume=abs(float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6))
                if positive:assert volume>.01,(kind,volume)
                else:
                    # 接触面只允许垫圈压脚和螺母压窝顶两处，不能整面豁免。
                    assert kind=='feet' and volume<1e-5,(kind,volume,mesh.bounds.tolist())
                    assert np.all(np.minimum(abs(mesh.vertices[:,2]-64),abs(mesh.vertices[:,2]-52.9))<.003)
                row.update(empty=False,volume_mm3=volume,bounds_mm=mesh.bounds.tolist())
            records.append(row)
            save(checkpoint,{'status':'in_progress','actual':records})
            print('PASS v7 actual',kind,angle,defs,flush=True)
        for kind in ['camera','camera_view','camera_cable','board_cables','tools']:check(kind)
        for bolt,washer,nut in itertools.product([-1,1],[-1,1],[2.15,2.4]):
            # 八个极限组合覆盖杆长、垫厚与普通螺母厚度的独立变化。
            check('feet',defs=(f'bolt_error={bolt}',f'washer_error={washer}',f'nut_h={nut}'))
        for angle in [0,20,40]:check('bucket',angle)
        check('unsafe_view',positive=True)
        # 电机和紧固件只导一次小实体，其余旋转部件直接读冻结网格。
        path,log=scad(exe,Path(temp)/'extras.stl',['part="none"','probe="drive_extras"'],source=source)
        continuous=continuous_envelopes(trimesh.load_mesh(path,process=True))
    p=parameters();base,post=world_mesh('base'),world_mesh('lidar_bracket')
    # 横梁角点在Y±56，直接筛顶点会漏掉中央实体，必须真正裁切三角网格。
    near=clipped_vertices(base)
    # 最近处从最终STL读取，不能只用名义梁底推算镜头余量。
    assert len(near) and near[:,2].min()>=55-.003
    # 上部结构实际侧缘在工具内缘之外一毫米，台缘至少九毫米。
    upper=post.vertices[post.vertices[:,2]>=64.55-.001]
    assert abs(upper[:,1]).max()<=43.003
    clearance=55-(40+9+10*np.tan(np.radians(25)))
    report={'status':'v7_changed_interfaces_verified','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE),
            'probe_sha256':sha(source),'script_sha256':sha(Path(__file__)),'mesh_check_sha256':sha(OUT/'mesh_check.json'),
            'actual':records,'continuous_motion_delta_proof':continuous,
            'camera_budget_mm':[[88,-32,20],[118,32,60]],'camera_cable_budget_mm':[[68,-12,24],[88,12,44]],
            'camera_cable_budget_requires_actual_port_and_bend_check':True,
            'FOV_budget_deg':[70,50],'aperture_start_x_mm':118,'aperture_diameter_mm':18,
            'front_tie_actual_bottom_mm':float(near[:,2].min()),'FOV_at_x128_upper_z_mm':55-clearance,'nominal_FOV_gap_mm':clearance,
            'tool_diameter_mm':8,'tool_to_stand_min_gap_mm':44-float(abs(upper[:,1]).max()),'tool_to_top_plate_gap_mm':9,
            'camera_to_bridge_nominal_gap_mm':6,'v6_inherited_contact_report_sha256':sha(BASE/'exports/contact_check.json'),
            'reuse_scope':'v6 old contacts are retained, not rerun or relabelled; new positive material strictly forward of every moving envelope',
            'not_proven':['real camera housing/lens/FOV/cable fit','actual tool body and reach','real lidar retaining mount','PETG flex/creep/fastener preload']}
    save(checkpoint,report)
    # 仅此处写完整状态，运行中断留下的报告不会被包装入口接受。
    print('PASS changed camera/aperture FOV/cable/tools/8 hardware extremes/3 bucket booleans/continuous delta envelopes',flush=True)
    return report
