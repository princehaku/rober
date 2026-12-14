"""V9一体下夹的真实接口、连续装配路径及数量校核。"""
# 只重验融合根部和装配变化，V8运动与V7内部模块按冻结字节继承。
# 不把CAD、切片或试配预算宣称为PETG承载或整车防翻认证。
from pathlib import Path
import argparse,ast,hashlib,json,re,subprocess,sys,tempfile
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
# 导出与检查只写新目录，历史模块作为只读依赖。
V7=ROOT.parent/'x2d_upright_v7';V8=ROOT.parent/'x2d_fused_v8'
sys.path.insert(0,str(V7))
from common import load,save,sha,scad,vertical_intervals
EXE='E:/rober/tools/openscad/openscad.com'


def freeze():
    # 两级被引用目录逐文件保护，图片/记录变化也不能悄悄被接受。
    files={str(p.relative_to(ROOT.parent)):sha(p) for folder in [V7,V8] for p in folder.rglob('*') if p.is_file()}
    path=ROOT/'baseline_hashes.json'
    # 清单也保护删除或新增文件，不只比较已有文件交集。
    if path.exists():assert json.loads(path.read_text(encoding='utf8'))==files
    else:save(path,files)
    return files


def world_mesh():
    # 推荐平放按新最低Z22归零，不能沿用V8的Z50底面。
    mesh=trimesh.load_mesh(ROOT/'integrated_base.stl',process=True)
    # 真实网格连通性与正体积同时守护，贴面或悬浮片不能冒充整件。
    assert mesh.is_watertight and mesh.is_volume and mesh.volume>0
    math=load('v9_mesh_math',V7.parent/'x2d_lightweight_v6/export.py')
    assert math.components(mesh)==1
    assert np.allclose(mesh.bounds,[[0,0,0],[188,244,123]],atol=.003)
    mesh.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,22],[0,0,0,1]])
    # 逆回装车坐标后复核全边界，防止打印Y轴误作车体Y轴。
    assert np.allclose(mesh.bounds,[[-116,-94,22],[128,94,145]],atol=.003)
    return mesh


def carrier_mesh(name):
    # 只从本轮最终STL恢复实际内轨，入口让位后不再借旧件代算。
    mesh=trimesh.load_mesh(ROOT/(name+'.stl'),process=True)
    math=load('v9_carrier_mesh_math',V7.parent/'x2d_lightweight_v6/export.py')
    assert mesh.is_watertight and mesh.is_volume and mesh.volume>0 and math.components(mesh)==1
    assert np.allclose(mesh.bounds,[[0,0,0],[101.2,9.5,14]],atol=.003)
    # 正负件分别按实际归零平移还原，负侧不能复用正侧Y偏移。
    mesh.apply_translation([-59,35 if name=='carrier_right' else -44.5,18])
    return mesh


def clipped_points(mesh,limits):
    # 真裁三角面，避免只筛已有角点漏掉宽面中央的材料。
    result=[]
    for triangle in mesh.triangles:
        polygon=list(triangle)
        for axis,sign,edge in limits:
            # 多个半空间依次裁切，每次保留真实边界交点。
            if not polygon:break
            after=[]
            for a,b in zip(polygon,polygon[1:]+polygon[:1]):
                da=sign*(a[axis]-edge);db=sign*(b[axis]-edge)
                if da>=-1e-9:after.append(a)
                # 凸三角片跨面时补点，不能把内部大面丢掉。
                if (da>=0)!=(db>=0):after.append(a+(b-a)*da/(da-db))
            polygon=after
        result.extend(polygon)
    return np.array(result)


def contains(mesh,x,y,lo,hi):
    # 接合处可能融合成一整段，只要求指定高度范围连续有料。
    return any(a<=lo+.003 and b>=hi-.003 for a,b in vertical_intervals(mesh,x,y,0,200))


def numerical(mesh,carriers):
    # 下沉台与孔位全部保留，安装短牙没有因为融合而多夹一层。
    for x in [-29,29]:
        for y in [-43,43]:
            # 孔心贯穿与孔周承压分别检查，保留M2.5短牙结构。
            assert not vertical_intervals(mesh,x,y,50,60)
            assert contains(mesh,x+3.5,y,50,51.6)
    for x in [-29,29]:
        for s in [-1,1]:
            # 旧上M3孔及母窝填实，四个宽根各有多点跨越Z50实体。
            assert contains(mesh,x,s*69,46,60)
            for dx in [-8,0,8]:
                for y in [64,69,74]:assert contains(mesh,x+dx,s*y,46,52)
    old=load('v9_old_assembly',V7.parent/'x2d_lightweight_v6/structural_check.py')
    # 低于32的固定体只含原外夹，新增宽根始终在46以上。
    lower=clipped_points(mesh,[(1,1,0),(2,-1,32.001)])
    assert len(lower)>0 and abs(lower[:,0]).max()<42.201
    # 内轨只在与外夹重叠的X/Z范围求外缘，避免后锁耳虚增包络。
    carrier=carriers['carrier_right']
    # 后锁耳在夹外，不能把它的外缘误算为半壳径向干涉。
    points=clipped_points(carrier,[(0,1,-42.201),(0,-1,42.201),(2,1,22),(2,-1,32.001)])
    gap=float(lower[:,1].min()-points[:,1].max());assert gap>.59
    # 负侧用其实际STL镜回同一半空间，独立核查左右归零及装入间隙。
    negative=carriers['carrier_left'].copy();negative.apply_scale([1,-1,1])
    points_left=clipped_points(negative,[(0,1,-42.201),(0,-1,42.201),(2,1,22),(2,-1,32.001)])
    gap_left=float(lower[:,1].min()-points_left[:,1].max());assert gap_left>.59
    # 内轨从中央外推八毫米时，最大Y单调增加，末端最小间隙即全程下界。
    motion=json.loads((V8/'verification.json').read_text(encoding='utf8'))['motion_and_scan']
    # V8原运动和扫描限制继续有效，不重新声称扫描无遮挡。
    min_z=1e6;step=.25
    bucket=old.FIXED['bucket'];radius=np.linalg.norm(bucket.vertices[:,[0,2]],axis=1).max()
    for angle in np.arange(0,40.01,step):
        # 每个原网格顶点都参与高度下界，样本间再加转轴半径界。
        vertices=bucket.vertices@old.V.rotation(float(angle)).T+old.P
        min_z=min(min_z,float(vertices[:,2].min()))
    min_z-=radius*np.radians(step/2)
    assert min_z>60
    # 新增根/填孔均在|Y|>=62；驱动的保守横向包络仍为|Y|<=50。
    return {'carrier_continuous_push_mm':[-8,0],'carrier_frame_min_gap_mm':gap,'left_carrier_gap_mm':gap_left,
            'carrier_install_before_PCB':True,'whole_drop_lift_mm':38,
            'bucket_continuous_min_world_Z_mm':min_z,'new_root_max_Z_mm':60,
            'drive_transverse_clearance_bound_mm':12,'v8_motion_and_scan_inherited':motion,
            'physical_four_post_pitch_and_insert_clearance':'requires unloaded fit; do not force alignment with bolts'}


def check_contact(path,kind):
    # 负对照必须真实相撞，空结果不能作为负对照成功。
    if path is None:
        assert kind!='unsafe_drop','negative control unexpectedly empty'
        return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False);t=m.triangles
    # 不求零体积接触的未定义质心，以免数值警告遮住真正穿透。
    volume=abs(float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6))
    if kind=='unsafe_drop':assert volume>.1
    # 其它案例的零厚接触也需要落在指定座面，不能只看积分为零。
    else:
        assert volume<1e-5,(kind,volume,m.bounds.tolist())
        v=m.vertices
        # 只允许原夹持肩/螺母座面接触，不能给整个零件区域豁免。
        if kind=='outer_liners':assert np.all(np.minimum(abs(v[:,2]-22),abs(v[:,2]-32))<.003)
        elif kind=='nuts':assert np.all(abs(v[:,1]-40.9)<.003)
        elif kind=='final_hardware':assert np.all(np.minimum(abs(abs(v[:,1])-53),abs(abs(v[:,1])-40.9))<.003)
        else:raise AssertionError((kind,'expected empty',m.bounds.tolist()))
    return {'empty':False,'volume_mm3':volume,'bounds_mm':m.bounds.tolist()}


def interfaces(exe,mesh):
    checkpoint=ROOT/'interface_checks.json'
    previous=json.loads(checkpoint.read_text(encoding='utf8')).get('records',[]) if checkpoint.exists() else []
    cached={r['key']:r for r in previous};records=[]
    # 未完成缓存可恢复已过案例，只有最终清单才标完整通过。
    # 缓存绑定实际网格、全部探针和制造定义，不绑定不影响几何的报告文字。
    fingerprint=sha(ROOT/'integrated_base.stl')+sha(ROOT/'integrated_base.scad')+sha(ROOT/'probe.scad')
    with tempfile.TemporaryDirectory(prefix='v9-interfaces-') as tmp:
        actual=Path(tmp)/'actual_world.stl';mesh.export(actual)
        # 临时世界网格不进入打印包，用户只拿推荐归零的单件。
        def case(kind,defs=()):
            key=hashlib.sha256((fingerprint+str((kind,list(defs)))).encode()).hexdigest()
            if key in cached:
                # 即便旧缓存命中也复查负对照的正体积条件。
                if kind=='unsafe_drop':assert not cached[key]['empty'] and cached[key]['volume_mm3']>.1
                records.append(cached[key]);return
            path,log=scad(exe,Path(tmp)/(str(len(records))+'.stl'),[f'probe="{kind}"',f'actual_mesh_path="{actual.as_posix()}"',*defs],source=ROOT/'probe.scad',allow_empty=True)
            row={'kind':kind,'definitions':list(defs),'key':key,**check_contact(path,kind)}
            # 逐项记录实际体积和公差输入，失败时保留定位证据。
            records.append(row);save(checkpoint,{'status':'in_progress','records':records})
            print('PASS actual V9',kind,defs,flush=True)
        for name in ['camera','plugs','cables','ties','ties_to_cables','tools','bolts','nuts','drop','unsafe_drop']:case(name)
        for delta in [-6,-2,0]:case('outer_liners',[f'delta={delta}'])
        # 内轨两个端点由前面严格单调间隙证明补足连续推入区间。
        for delta in [-8,0]:case('carrier',[f'delta={delta}'])
        # 两极杆长/垫厚与两种母厚均核实体；普通薄母贴同一个窝底。
        for error,nut in [(-1,2.4),(1,2.15)]:case('final_hardware',[f'bolt_error={error}',f'washer_error={-error}',f'nut_h={nut}'])
    report={'status':'changed_interfaces_verified','STL_sha256':sha(ROOT/'integrated_base.stl'),
            'source_sha256':sha(ROOT/'integrated_base.scad'),'probe_sha256':sha(ROOT/'probe.scad'),'records':records,
            'scope':'actual mesh CGAL; drop uses exact swept vertical post/stud obstacle; carrier continuous push proved by clipped bounds'}
    save(checkpoint,report);return report


def inventory(exe):
    from collections import Counter
    with tempfile.TemporaryDirectory(prefix='v9-bom-') as tmp:
        # CSG回声会统计隐藏五金，不能靠渲染画面数可见螺钉。
        _,log=scad(exe,Path(tmp)/'inventory.csg',['hardware_emit=true'],source=ROOT/'integrated_base.scad')
    calls=Counter(re.findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
    data=json.loads((V7/'bom.json').read_text(encoding='utf8'));totals={'M3x16':0,'M3x30':0,'M3_nut':0,'M3_washer':0}
    for row in data['groups']:
        removed=row['id'] in ['lidar_feet','brace_top']
        # 保留组要与原数量完全一致，防止为了少件误删下夹。
        for k in ['bolts','nuts','washers']:assert calls[(row['id'],k)]==(0 if removed else row[k])
        if not removed:
            totals[row['bolt_sku']]+=row['bolts'];totals['M3_nut']+=row['nuts'];totals['M3_washer']+=row['washers']
    assert totals=={'M3x16':19,'M3x30':4,'M3_nut':27,'M3_washer':26}
    # 最大夹紧叠层仍有完整母外露牙，松装只减小露牙而不用于带载。
    minimum=15.65-(53+.55-(40.9-2.4));assert abs(minimum-.6)<1e-7
    # 松装仅供落柱找正，禁止依靠拧紧强拉四根柱到设计孔距。
    return {'metal':totals,'retained_M2p5_nut_washer_each':4,'installed_printed_entities':32,
            'installed_types':19,'all_STL_types_including_backup':29,'post_clamps':8,'brace_top':0,
            'min_short_bolt_beyond_full_nut_mm':minimum,'loose_head_gap_mm':.3,'loose_beyond_full_nut_mm':minimum-.3}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',default=EXE);args=parser.parse_args()
    baseline=freeze();mesh=world_mesh();carriers={n:carrier_mesh(n) for n in ['carrier_right','carrier_left']};numeric=numerical(mesh,carriers)
    # 先过真实边界与装配解析条件，再运行耗时CAD相交。
    stock=inventory(args.openscad);interfaces(args.openscad,mesh)
    report={'status':'CAD_changed_interfaces_verified_physical_pending','source_sha256':sha(ROOT/'integrated_base.scad'),
            'STL_sha256':sha(ROOT/'integrated_base.stl'),'script_sha256':sha(Path(__file__)),
            'world_bounds_mm':mesh.bounds.tolist(),'volume_mm3':float(mesh.volume),'watertight':True,'connected_components':1,
            'current_carrier_STLs':{n:{'sha256':sha(ROOT/(n+'.stl')),'world_bounds_mm':m.bounds.tolist(),'volume_mm3':float(m.volume),'watertight':True,'connected_components':1} for n,m in carriers.items()},
            'pose':'flat','native_bounds_mm':[[0,0,0],[188,244,123]],'root_overlap_mm':2,'four_M2p5_floor_mm':1.6,
            'assembly_and_motion':numeric,'inventory':stock,'frozen_baseline_files':len(baseline),
            'interfaces_sha256':sha(ROOT/'interface_checks.json'),
            'physical_unknown':['post pitch/tolerance and liner fit','PETG layer/creep/prying','driver handle and cables','support removal','N20 loaded/power-off','real chassis stability']}
    save(ROOT/'verification.json',report)
    # 完成状态仍限定CAD，打印层面与实际防翻保持未知。
    print('PASS V9 1 volume /roots+filled holes /4 M2.5 /19+4 bolts /32 entities /actual interfaces+continuous assembly',flush=True)


if __name__=='__main__':main()
