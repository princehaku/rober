"""一件门架底座的实际网格、接口及同配置离线切片核验。"""
# 数学与切片协议直接引用冻结v7，当前目录只保存本次增量。
# 设备外形是预算，材料承载、防脱和真实工具仍需试配。
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,subprocess,sys,tempfile,zipfile
import numpy as np
import trimesh
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
# 所有输出与当前增量目录绑定，导入模块始终只读v7路径。
V7=ROOT.parent/'x2d_upright_v7'
sys.path.insert(0,str(V7))
from common import load,sha,save,vertical_intervals,scad
EXE='E:/rober/tools/openscad/openscad.com'


def source_guard():
    # 当前基线已发布；逐文件冻结，避免后续v7改动悄悄影响include结果。
    record=ROOT/'baseline_hashes.json'
    current={p.relative_to(V7).as_posix():sha(p) for p in V7.rglob('*') if p.is_file()}
    if record.exists():assert json.loads(record.read_text(encoding='utf8'))==current
    # 第一次执行留下完整字节快照，后续验证拒绝版本漂移。
    else:save(record,current)
    return current


def interval(mesh,x,y,a,b):
    # 允许原来相接的实体合成更长区间，只要求整个目标段有实料。
    return any(lo<=a+.003 and hi>=b-.003 for lo,hi in vertical_intervals(mesh,x,y,0,200))


def continuous():
    # 沿用实际旧斗及执行器运动定义，原始网格和参数仍由v7冻结保护。
    old=load('v8_kinematics',V7.parent/'x2d_lightweight_v6/structural_check.py')
    sample=json.loads((V7/'exports/contact_check.json').read_text(encoding='utf8'))['continuous_motion_delta_proof']
    # 设备的最小X按直径预算独立取值，不用顶部外包络替代。
    assert sample['bucket_continuous_upper_x_mm']<67.5
    assert sample['drive_continuous_upper_x_mm']<72
    # 设备从Z145开始，执行器全高包络略有X重叠，需要单独裁取高处。
    arm=np.hypot(old.PARS['moving_pin_u'],old.PARS['moving_pin_z'])
    # 采样间最近点只有半步，导数界同时扩张X和裁切高度。
    margin=sample['drive_derivative_bound_mm_per_rad']*np.radians(.125)
    maxima=[];scan={}
    for angle in np.arange(0,40.01,.25):
        # 每个姿态从两铰求轴，不能把伸缩轴始终当竖直或水平方向。
        P,A,B,u,L=old.V.state(old.PARS,float(angle))
        polygon=[np.array([A[0]-u[2]*y+u[0]*z,A[2]+u[0]*y+u[2]*z]) for y,z in [(-50,-12),(50,-12),(50,L+12),(-50,L+12)]]
        clipped=[]
        # 凸包边穿过高于设备底的平面时补交点，防止只选顶点漏重叠。
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):
            da=a[1]-(145-margin);db=b[1]-(145-margin)
            if da>=0:clipped.append(a)
            if (da>=0)!=(db>=0):clipped.append(a+(b-a)*da/(da-db))
        if clipped:maxima.append(max(q[0] for q in clipped)+margin)
    assert maxima and max(maxima)<67.5
    # 高位驱动仍与设备预算分离，整体X包络重叠不会被静默忽略。
    for angle in [0,40]:
        m=old.FIXED['bucket'].copy();matrix=np.eye(4);matrix[:3,:3]=old.V.rotation(angle);matrix[:3,3]=old.P;m.apply_transform(matrix)
        # 扫描平面穿过抬起的斗时如实报告遮挡，不能声称全周无遮挡。
        # 只需三角面截线，不构造依赖可选SciPy图遍历的Path对象。
        cut=trimesh.intersections.mesh_plane(m,plane_origin=[0,0,165],plane_normal=[0,0,1])
        points=cut.reshape((-1,3))
        # 算的是模型几何遮挡扇区，真实雷达发射面未知，不能替代实扫。
        half=0 if len(points)==0 else float(np.degrees(np.arctan2(abs(points[:,1]),100-points[:,0])).max())
        scan[str(angle)]={'bucket_intersects_scan_plane':bool(len(points)),'rear_sector_half_angle_deg':half}
    return {'bucket_to_device_min_x_gap_mm':67.5-sample['bucket_continuous_upper_x_mm'],
            'drive_to_portal_min_x_gap_mm':72-sample['drive_continuous_upper_x_mm'],
            'drive_high_z_continuous_upper_x_mm':max(maxima),'scan_plane_165':scan,
            'scan_model_boundary':'budget plane only; stop/scan interlock while dumping remains unimplemented'}


def check(exe):
    frozen=source_guard();mesh=trimesh.load_mesh(ROOT/'fused_base.stl',process=True)
    # 实际文件先核闭合体，再对装车反变换后的材料逐点取证。
    # 此STL已由SCAD真实归零，不再在Python中平移或缩放它。
    tools=load('v8_mesh_math',V7.parent/'x2d_lightweight_v6/export.py')
    record=tools.mesh_record(ROOT/'fused_base.stl')
    assert np.allclose(mesh.bounds,[[0,0,0],[188,244,95]],atol=.003)
    world=mesh.copy();world.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,50],[0,0,0,1]])
    # 正式打印已经床内转九十度，世界X不能从打印X直接读取。
    # 四柱孔保持贯通，下沉薄台必须真实保留一毫米六。
    for x in [-29,29]:
        for y in [-43,43]:
            # 半径三点五位于薄台承压环，且在上方工具窝内部。
            assert not vertical_intervals(world,x,y,50,60)
            assert interval(world,x+3.5,y,50,51.6)
            assert not vertical_intervals(world,x+3.5,y,51.61,60)
    # 旧孔填到框面，前排无残留四毫米脚垫；中央下桥/横连也清除。
    for x in [96,120]:
        # 连续实体必须填到框顶，不能只盖住孔口而留下隐藏母窝。
        for y in [-48,48]:assert interval(world,x,y,50,60)
    for y in [-48,48]:assert not vertical_intervals(world,120,y,60.01,64)
    assert not vertical_intervals(world,100,0,60,139)
    assert not vertical_intervals(world,125,0,50,60)
    # 双腿和轨根有五毫米实交叠，侧窗两旁均有连续柱脚。
    for x in [90,110]:
        for y in [-48,48]:assert interval(world,x,y,55,124)
    for y in [-22,22]:
        # 槽中心须为空、连续边带须有材料，这两个条件分别核验。
        assert not vertical_intervals(world,100,y,140,145)
        assert interval(world,90,y,140,145)
    actual=[]
    with tempfile.TemporaryDirectory(prefix='fused-v8-') as tmp:
        # 临时相交碎片不交给用户打印，不污染纯净单件STL目录。
        for kind in ['camera','view','cables','camera_mount','top_tools']:
            # 线束检查强制开启显示预算，整车预览关线不能使探针漏检。
            defs=[f'probe="{kind}"']+(['show_wires=true'] if kind=='cables' else [])
            path,log=scad(exe,Path(tmp)/(kind+'.stl'),defs,source=ROOT/'probe.scad',allow_empty=True)
            assert path is None,(kind,log);actual.append(kind)
            print('PASS actual fused',kind,flush=True)
        # 斗与原框的支承接触保留，只允许原来窄承压面的零体积接触。
        for angle in [0,20,40]:
            # 只允许原休止支承面接触，其他有体积交叉均由旧接触规则拒绝。
            path,log=scad(exe,Path(tmp)/f'bucket_{angle}.stl',['probe="bucket"',f'dump_angle={angle}'],source=ROOT/'probe.scad',allow_empty=True)
            tools.PARAMS=load('v8_params',V7/'verify.py').parameters()
            tools.contact_record(path,'motion_intersection',angle);actual.append('bucket_'+str(angle))
            print('PASS actual fused bucket',angle,flush=True)
        # 通过真实模块回声确认不会再装四套雷达脚五金。
        _,log=scad(exe,Path(tmp)/'inventory.csg',['hardware_emit=true'],source=ROOT/'fused_base.scad')
        assert 'BOM|lidar_feet|' not in log
        from collections import Counter
        counts=Counter(re.findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
        # 同时核对所有组，避免漏掉雷达脚后又误删其它隐蔽紧固件。
        bom=json.loads((V7/'bom.json').read_text(encoding='utf8'))
        for row in bom['groups']:
            for key in ['bolts','nuts','washers']:assert counts[(row['id'],key)]==(0 if row['id']=='lidar_feet' else row[key])
    motion=continuous()
    # 数量由删除两件增加一件得到，保留件继续从v7清单领取。
    report={'status':'CAD_verified_physical_pending','source_sha256':sha(ROOT/'fused_base.scad'),'probe_sha256':sha(ROOT/'probe.scad'),
            'script_sha256':sha(Path(__file__)),'mesh':record,'world_bounds_mm':world.bounds.tolist(),
            'actual_CGAL_checks':actual,'four_M2p5_holes_and_1p6_floor_preserved':True,
            'no_old_lidar_holes_feet_bridge':True,'root_positive_overlap_mm':5,'motion_and_scan':motion,
            'quantities':{'installed_entities':34,'installed_types':21,'all_STL_types_including_v7':31,
                          'M3x16':23,'M3x30':4,'M3_nuts':31,'M3_washers':30,'old_M2p5_nut_washer_each':4},
            'baseline_file_count':len(frozen),'physical_print_and_real_device_retention':'not verified; offline slice reported separately'}
    save(ROOT/'verification.json',report);print('PASS single connected volume /188x244x95 /roots /4 M2.5 floors /filled holes /no feet+bridge /slots /8 CGAL /BOM /continuous motion',flush=True)
    return report


def slicing(slicer):
    # 只切一件并减去v7的两个替换件，不套旧三十五件硬编码入口。
    s=load('v8_slice_protocol',V7/'slice_compare.py');profiles=V7/'slicing_profiles'
    # 原解析器版本和实际工具同时锁定，不能只传一个相同配置名称。
    provenance=json.loads((profiles/'provenance.json').read_text(encoding='utf8'))
    assert sha(Path(slicer))==provenance['exe_sha256']
    assert sha(Path(slicer).with_name('BambuStudio.dll'))==provenance['dll_sha256']
    inputs={'contract':s.CONTRACT,'tool_exe_sha256':provenance['exe_sha256'],'tool_dll_sha256':provenance['dll_sha256'],
            'profiles_sha256':{n:s.sha(profiles/n) for n in ['machine.json','process.json','filament.json']},
            'orientation':'exported STL, translation only','bed':'Textured PEI Plate'}
    # 整套固定JSON须与来源表字节一致，没降低支撑、边沿或墙数。
    assert inputs['profiles_sha256']==provenance['profiles_sha256']
    s.ROOT=V7
    cache=Path(tempfile.gettempdir())/'rober-x2d-v6-slice-cache'
    # 官方旧入口同时返回缓存来源和工件目录，质量字段在第一项record内。
    result,reused,folder=s.slice_one(Path(slicer),ROOT/'fused_base.stl',cache,inputs,s.sha(V7/'slice_compare.py'))
    baseline=json.loads((V7/'exports/slicing_comparison.json').read_text(encoding='utf8'))
    replaced=sum(r['candidate']['mass']['total_g'] for r in baseline['parts'] if r['id'] in ['base','lidar_bracket'])
    whole=baseline['totals']['candidate']['total_g']-replaced+result['mass']['total_g']
    # 支撑和附着计入耗材，不能把这些拆除材料留作车上配重。
    report={'status':'one_part_offline_sliced','source_sha256':sha(ROOT/'fused_base.scad'),'record':result,
            'v7_replaced_two_total_g':replaced,'v7_whole_g':baseline['totals']['candidate']['total_g'],
            'v8_whole_34_entities_estimate_g':whole,'delta_whole_g':whole-baseline['totals']['candidate']['total_g'],
            'scope':'same settings; native Rz90; model/support/brim separated; no print submission',
            'support_removal_physical':'not verified; bay open forward/back and 12mm side windows are geometry budgets; actual support review separate'}
    report.update(cache_reused=reused,raw_cache_directory=str(folder))
    save(ROOT/'slicing.json',report);print('PASS actual one-part slice',json.dumps(report,ensure_ascii=False),flush=True)


def support_review():
    # 从实际G-code抽取正挤出支撑路径，图只表达走线，不冒充实物拆除。
    sliced=json.loads((ROOT/'slicing.json').read_text(encoding='utf8'))
    folder=Path(sliced['raw_cache_directory']);archive=folder/'sliced.3mf'
    with zipfile.ZipFile(archive) as z:
        code=z.read('Metadata/plate_1.gcode').decode()
        (ROOT/'slice_preview.png').write_bytes(z.read('Metadata/plate_1.png'))
    # 3MF已通过两级单位旋转守护，实例平移从实际解析结果读取。
    offset=np.array(sliced['record']['transforms'][1][-3:]);position=np.zeros(3)
    rows=[];role='';active=False
    def world(q):return np.array([q[1]-offset[1]-116,94-(q[0]-offset[0]),q[2]-offset[2]+50])
    for line in code.splitlines():
        # 起始校准区不参与支撑观察，和官方角色计量采用同一层内边界。
        if line.startswith('; CHANGE_LAYER'):active=True
        if line.startswith('; FEATURE:'):role=line.split(':',1)[1].strip()
        text=line.split(';',1)[0].strip()
        if not re.match(r'G[01] ',text):continue
        values={k:float(v) for k,v in re.findall(r'\b([XYZE])([-\d.]+)',text)}
        previous=position.copy()
        # 缺失坐标保持前一个绝对位置，不能每段都从原点起画。
        for i,k in enumerate('XYZ'):
            if k in values:position[i]=values[k]
        # 跳过仅恢复E的动作，和冻结计量协议使用同一正挤出条件。
        if active and values.get('E',0)>0 and any(k in values for k in 'XY') and (role.startswith('Support') or role=='Bridge'):
            rows.append((role,world(previous),world(position)))
    supports=[r for r in rows if r[0].startswith('Support')]
    assert supports
    mids=np.array([(r[1]+r[2])/2 for r in supports])
    in_bay=(mids[:,0]>87)&(mids[:,0]<122)&(abs(mids[:,1])<40)&(mids[:,2]>60)&(mids[:,2]<140)
    windows=(mids[:,0]>94)&(mids[:,0]<106)&(abs(mids[:,1])>40)&(abs(mids[:,1])<56)&(mids[:,2]>76)&(mids[:,2]<123)
    # 中央支撑从外侧大开口可接近；侧窗顶是十二毫米桥，不能误称有支撑承托。
    assert in_bay.sum()>100
    levels=sorted({round(r[2][2],4) for r in supports if abs(r[2][2]-139.6)<1})
    # 使用真实最高接口层，图示高度不从名义层高猜算。
    roof=sorted({round(r[2][2],4) for r in rows if r[0]=='Bridge' and abs(r[2][2]-123)<1})
    selected=[max(levels),min(roof,key=lambda x:abs(x-123)) if roof else 123.0]
    canvas=Image.new('RGB',(1500,730),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
    mesh=trimesh.load_mesh(ROOT/'fused_base.stl',process=True);mesh.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,50],[0,0,0,1]])
    for panel,height in enumerate(selected):
        # 两视图共用坐标比例，支撑与实体截线可直接对齐。
        def xy(p):return (panel*750+50+(p[0]-65)*8,620-(p[1]+60)*4)
        # 背景用实际同高STL截线，不用示意方盒替代门柱位置。
        segments=trimesh.intersections.mesh_plane(mesh,plane_origin=[0,0,height],plane_normal=[0,0,1])
        for a,b in segments:draw.line([xy(a),xy(b)],fill='#777777',width=2)
        for role,a,b in rows:
            if abs(b[2]-height)<.005:draw.line([xy(a),xy(b)],fill='#eb7c19' if role.startswith('Support') else '#279342',width=2)
        draw.text((panel*750+25,15),f'实际路径 Z={height:.3f} mm / 灰=实体截线',font=font,fill='black')
    draw.text((25,665),'橙=支撑；绿=桥接。仅画真实挤出中心线，支撑拆除、12mm桥质量须PETG试打。',font=font,fill='black')
    canvas.save(ROOT/'support_layers.png')
    report={'status':'actual_sliced_paths_reviewed','script_sha256':sha(Path(__file__)),'sliced_3mf_sha256':sha(archive),
            'Gcode_sha256':hashlib.sha256(code.encode()).hexdigest(),'support_segments':len(supports),
            'between_columns_segments':int(in_bay.sum()),'inside_12mm_side_windows_support_segments':int(windows.sum()),
            'illustrated_world_Z_mm':selected,'first_support_world_Z_mm':float(mids[:,2].min()),
            'last_support_world_Z_mm':float(mids[:,2].max()),'actual_removal':'unverified; front/back access in open central bay; side windows bridge 12mm',
            'source_sha256':sha(ROOT/'fused_base.scad'),'STL_sha256':sha(ROOT/'fused_base.stl')}
    save(ROOT/'support_review.json',report);print('PASS actual support path review',json.dumps(report,ensure_ascii=False),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',default=EXE);parser.add_argument('--slicer');a=parser.parse_args()
    check(a.openscad)
    if a.slicer:
        slicing(a.slicer)
        support_review()
