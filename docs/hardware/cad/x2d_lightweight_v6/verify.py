"""v5实际参数、采购实体、空间与结构接口前置校验。"""
# 本脚本只复用已审的距离函数与未改板托预算，不继承旧整车布局。
# 真实耳根、轴套和止挡接触在export中做CGAL，解析盒不豁免接口。
# 体积、材料强度与整车重心不能互相替代，未知字段显式保留。
from pathlib import Path
from collections import Counter
import argparse,hashlib,importlib.util,json,re,subprocess,tempfile
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]
SOURCE=ROOT/'lightweight_dump.scad'
# 外部工具必须直启原安装路径，已知Windows junction会触发旧Boost错误。
OPENSCAD=Path('E:/rober/tools/openscad/openscad.com')
BASELINE=ROOT.parent/'x2d_structural_v5'


def sha(path):
    # 源依赖绑定实际字节，避免几何已变却仍引用旧报告。
    return hashlib.sha256(path.read_bytes()).hexdigest()


# 旧函数仅复用距离定义，实际布局仍从新版源读取。
def load_py(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj


OLD=load_py('v5_board_math',ROOT.parent/'x2d_simple_fasteners_v4/verify.py')
MATH=OLD.legacy
DRIVE=load_py('v5_drive_check',ROOT/'drive_verify.py')


def parameters():
    # 只有数值参数从当前源读取，未知实车重心不会默认为零。
    text=SOURCE.read_text(encoding='utf-8')
    p={m[1]:float(m[2]) for m in re.finditer(r'^([a-z_]+)=(-?[\d.]+);',text,re.M)}
# 锁止和承轨都是真实装配前提，不能以浮空板托通过。
    p['tray_locked']=bool(re.search(r'^tray_locked=true;',text,re.M))
    p['tray_supported']=bool(re.search(r'^tray_supported=true;',text,re.M))
    return p


# 正X在抬斗时向上，矩阵符号对应SCAD负Y转角。
def rotation(a):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    return np.array([[c,0,-s],[0,1,0],[s,0,c]])


def state(p,a):
    # 板高变化一起移动两铰，闭距与行程仍由当前杆位独立计算。
    pivot=np.array([p['pivot_x'],0,p['pillar_height']+p['deck_thickness']+p['pivot_above_deck']])
    anchor=pivot+[p['fixed_pin_u'],0,p['fixed_pin_above_deck']-p['pivot_above_deck']]
    b=pivot+rotation(a)@np.array([p['moving_pin_u'],0,p['moving_pin_z']])
# 铰点三维差决定长度及单位方向，随后用于力臂和包络。
    length=np.linalg.norm(b-anchor);u=(b-anchor)/length
    return pivot,anchor,b,u,length


def require(p):
    # 四孔、板尺寸和短牙是既有接口，不能为通过检查悄悄缩改。
# 主斗大小按本轮验收固定，不能再缩斗掩盖空间问题。
    assert p['bucket_length']==160 and p['bucket_width']==150 and p['bucket_height']==50
    assert p['electronics_length']==50 and p['electronics_width']==55
    assert p['board_thickness']==0 and p['mount_floor']==1.6
# 最厚垫、最大螺母和一牙组成最差短牙栈，柱肩仍未知。
    assert p['stud_length']>=p['mount_floor']+.55+2+.45
# 八毫米工具另给直径余量，不凭未知套筒薄壁猜能安装。
    assert 8.4<=p['mount_tool_d']<=8.8 and p['mount_tool_d']>=8+.5
    # 侧肋全厚接入XZ立杆；仅相碰一毫米的旧方案不能通过此条件。
    assert 3.5<=p['yz_web_thickness']<=4.5
    assert p['xz_leg_width']>=2*(5+p['yz_web_thickness'])
# 下夹避开相机柱套，柱高变参时侧框顶也必须一起移动。
    assert p['brace_top']==p['pillar_height'] and p['brace_bottom']>=22
    assert p['brace_bottom']+10<p['brace_top']-15
    assert p['brace_bottom']-.5-(p['camera_bracket_z']+3)>=1
    # 后套动孔有径向跑隙，外径与孔不可混成同值过盈假设。
    assert p['bearing_d']==8 and 8.3<=p['hinge_bore']<=8.8
    assert p['hinge_bore']-p['bearing_d']>=.3
    assert 4<=p['insert_size']<=8 and .4<=p['clamp_gap']<=1.2
    assert 0<=p['insert_clearance']<=.15 and 50<=p['pillar_height']<=55
    assert p['bottom_service']>=3.5 and 1.2<=p['pcb_thickness']<=2
    assert p['thermal_top']+5<=p['pillar_height']
    assert p['tray_locked'] and p['tray_supported'] and .2<=p['tray_clearance']<=.5
    assert p['plug_front']<=35 and 19.5<=p['chute_run']<=22
    assert p['max_angle']==40 and np.degrees(np.arctan2(p['ramp_rise'],p['ramp_run']))<p['max_angle']
    assert p['allowed_load_height']<=p['bucket_height']
    # 普通母最大厚度、最厚垫与额外一牙同时进入长度条件。
    assert 29.58-23-2*.55-2*2.4>=.5
    assert 15-13.6-.5>=.8 and 13-11.6-.5>=.8
# 闭距与当前杆位相互约束，不能沿用旧杆位的行程数。
    closed=state(p,0)[-1]
    assert abs(closed-p['actuator_closed'])<1e-7
# 全过程采样，防止只验端点遗漏中间姿态。
    for a in np.linspace(0,40,161):
        assert closed-1e-7<=state(p,a)[-1]<=closed+p['actuator_stroke']+1e-7
    # 新皮与帽型横肋的范围同时写进数值及SCAD护栏，不能只改显示标签。
    assert 2<=p['shell_skin']<=p['wall'] and 2.4<=p['rib_width']
    assert 24<=p['rib_pitch']<=30 and 0<=p['floor_rib_drop']<=2
    assert p['side_rib_out']<=2 and 5.4<=p['rim_out']<=8
    assert 14<=p['cross_flange_width']<=16 and p['cross_flange_height']==2
    assert 84<=p['middle_cross_u']<=88 and p['lidar_skin']>=3 and p['lidar_slot_band']>=8
    return True


def chassis_bounds(p):
    # 厂家全模型只作保守障碍盒，轮胎支撑域由结构脚本另提。
    f=REPO/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl'
    raw=trimesh.load_mesh(f,process=False).vertices
# 厂家参考车只作刚体变换，不缩放其尺寸。
    xyz=np.c_[raw[:,1]+p['body_offset_x'],-raw[:,0],raw[:,2]-p['vendor_top_z']]
    return xyz.min(axis=0),xyz.max(axis=0)


def spaces(p):
    require(p);lo,hi=chassis_bounds(p);chassis=MATH.box(lo,hi)
# 活动斗及导流分区查空间，接口留给实际布尔。
    rear=p['bucket_center_x']-p['bucket_length']/2-p['pivot_x'];front=rear+p['bucket_length']
    boxes=OLD.board_budgets(p)
    # 线束改走空间肋外侧Y81，保留原十六毫米高预算，不压薄线。
# 线束保留原高度预算，外移避肋没有压成零厚度。
    boxes['wire_lane_1']=MATH.box([-65,79,24],[60,83,40])
    boxes['wire_lane_-1']=MATH.box([-65,-83,24],[60,-79,40])
    camera=MATH.box([88,-32,20],[122,32,60]);mast=MATH.box([79,-35,60],[130,35,p['lidar_scan_z']])
    dp=DRIVE.parameters();minimum={};poses=[]
    for a in np.linspace(0,40,161):
        pivot,anchor,b,u,length=state(p,a);delta=length-p['actuator_closed']
# 驱动局部包络随轴转动，不用大世界盒虚构干涉。
        phi=np.degrees(np.arctan2(u[2],u[0]))
        # 将每个驱动区域按实际轴向旋转，避免退化成宽大的世界盒。
        db=[(n,MATH.box(x,y,anchor,phi)) for n,x,y in DRIVE.envelopes(dp,delta)]
        moving=[('bucket',MATH.box([rear,-75,0],[front,75,50],pivot,a)),
          ('chute',MATH.box([rear-p['chute_run'],-75,25],[rear,75,50],pivot,a)),
          # 底筋与外翻边实际扩出的空间另列，不沿用旧斗外盒漏掉它们。
          ('floor_ribs',MATH.box([50,-72,-p['floor_rib_drop']],[front-3,72,1.3],pivot,a))]
        for side in [-1,1]:
            rim_lo,rim_hi=sorted([side*75,side*(75+p['rim_out'])])
            moving.append(('top_rim'+str(side),MATH.box([27,rim_lo,47],[front-2,rim_hi,50],pivot,a)))
            rib_lo,rib_hi=sorted([side*75,side*(75+p['side_rib_out'])])
            moving.append(('side_ribs'+str(side),MATH.box([24.6,rib_lo,4],[front-2,rib_hi,49],pivot,a)))
        # 孔/耳/止挡靠CGAL核对，此处只查非接口电子、前传感器和车壳。
        for name,part in moving+db:
            for label,target in [('chassis',chassis),('camera',camera),('lidar',mast)]:
                gap=MATH.separation(part,target)
                assert gap>.05,(name,label,float(a),gap)
# 每类障碍分别记最小间隙，便于追查最紧服务区。
                key=name+'__'+label;minimum[key]=min(minimum.get(key,1e9),gap)
            for label,target in boxes.items():
                gap=MATH.separation(part,target);assert gap>.05,(name,label,float(a),gap)
        poses.append({'angle_deg':float(a),'length_mm':float(length),'extension_mm':float(delta)})
    # 真实导流端点与固定后耳最外X同时用于有限块竖落诊断。
    pivot=state(p,40)[0]
    lip=pivot+rotation(40)@np.array([rear-p['chute_run'],0,3+p['ramp_rise']+p['chute_run']*p['ramp_rise']/p['ramp_run']])
# 新增固定后耳若更靠后，就由新固定部决定落料边界。
    fixed_back=min(lo[0],p['pivot_x']-9,p['frame_rear'])
# 五十毫米物块仅作竖落几何诊断，袋体接触及轨迹未知。
    margin=fixed_back-(lip[0]+p['bag_width']/2)
    assert margin>.5,('有限块竖落碰固定后部',margin)
    return {'pose_count':len(poses),'poses':poses,'minimum_noninterface_gaps_mm':minimum,
      'board_service_budget_count':len(boxes),'chute_lip_world_40_mm':lip.tolist(),
      'finite_50_block_vertical_drop_x_margin_mm':float(margin),
      'flow_boundary':'geometric vertical clearance only; friction/bag snag/sliding trajectory unknown'}


def inventory(p):
    # 表驱动与模型实体回声分别核对，不以同一表加两遍充当独立验证。
# 先逐字核生成BOM，再独立查实体回声防表模脱节。
    bt=load_py('v5_bom',ROOT/'bom_tools.py');data=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'))
    assert (ROOT/'fasteners.scad').read_text(encoding='utf-8')==bt.render_bom(data)
    assert len(data['sku'])==4
    echoes={};exe=OPENSCAD
# 实际求SCAD三档杆长回声，覆盖use导入后的词法参数。
    for error in [-1,0,1]:
        with tempfile.TemporaryDirectory(prefix='v5-bom-') as tmp:
            r=subprocess.run([str(exe),'-o',str(Path(tmp)/'bom.csg'),'-D','hardware_emit=true','-D',f'bolt_error={error}',str(SOURCE)],capture_output=True,text=True,encoding='utf-8',errors='replace')
            assert r.returncode==0 and 'ERROR:' not in r.stderr,r.stderr
            log=r.stdout+r.stderr;counts=Counter(re.findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
            for group in data['groups']:
                for kind in ['bolts','nuts','washers']:assert counts[(group['id'],kind)]==group[kind],(group,kind,counts)
# 逐连接组核杆长，避免总数正确但某组仍旧常数。
            values={name:float(v) for name,v in re.findall(r'LENGTH\|([^|]+)\|([\d.]+)',log)}
            for group in data['groups']:
                expected=data['sku'][group['bolt_sku']]['length_min' if error<0 else ('length_max' if error>0 else 'length')]
                assert abs(values[group['id']]-expected)<1e-6
            echoes[error]=values
    totals={'M3x16':0,'M3x30':0,'M3_nut':0,'M3_washer':0}
    for row in data['groups']:
        totals[row['bolt_sku']]+=row['bolts'];totals['M3_nut']+=row['nuts'];totals['M3_washer']+=row['washers']
    assert totals=={'M3x16':25,'M3x30':4,'M3_nut':33,'M3_washer':32}
# 足牙使用最短杆、最厚垫、最大螺母，负余直接失败。
    extra={'board_clips':15.65-14.3-.55,'tray_locks':15.65-13-.55,'post_clamps':15.65-14.5-.55,
      'brace_top':15.65-13-.55,'lidar_feet':15.65-13.5-.55,'drive_shell':15.65-13.4-.55,'drive_clamp':15.65-11.8,
      'rear_axles':29.58-19.55-1.1-4.8,'lower_hinge':29.58-21-1.1-4.8,'upper_hinge':29.58-23-1.1-4.8}
# 多一牙是装配几何要求，预紧与防松依旧待试。
    assert min(extra.values())>=.5-1e-8
    # 标准三十毫米半牙的光杆上限十二，第一母必须落在后段完整牙。
    assert min(19.55+.9,21+.9,23+.9)>12+.5
    return {'new_SKUs':4,'installed':totals,'spares':data['spares'],
      'suggested_purchase':{k:v+data['spares'][k] for k,v in totals.items()},
      'model_entity_count_and_length_extremes':echoes,'minimum_tip_beyond_full_nuts_mm':extra,
      'short_M2p5_stud_required_mm':4.6,'actual_locking_preload_creep':'unknown'}


def module_text(text,name):
    # 数学模块逐字比较，只复用确实未改变的齿形/螺纹与内部件。
    start=text.index('module '+name+'(');brace=text.index('{',start);depth=1;i=brace+1
    while depth:depth+=(text[i]=='{')-(text[i]=='}');i+=1
    return text[start:i]


def math_proof():
    old=ROOT.parent/'x2d_simple_fasteners_v4/drive_v4.scad';new=ROOT/'drive_v6.scad'
    a,b=old.read_text(encoding='utf-8'),new.read_text(encoding='utf-8');result={}
# 牙形与内部轴肩逐模块精确比对，不把整个新壳声明未变。
    for name in ['gear','helical_thread','screw','input_gear','shaft_cap','washer','thread_coupon','shaft_coupon']:
        aa,bb=module_text(a,name),module_text(b,name);assert aa==bb,name
        result[name]=hashlib.sha256(bb.encode()).hexdigest()
    return {'baseline_source_sha256':sha(old),'current_source_sha256':sha(new),'identical_modules':result}


# 制造复用证明同时包含全局参数、旧模块原文和交付网格字节。
# 这样可保留未变螺纹，避免昂贵重建后反而引入精度漂移。
# 原底座采用直通包装层，窗孔反增切片材料后已整体回退。
# 所有备用衬片仍进入交付清单，但装机统计只选定七毫米档。
# 同朝向切片另有真实输出，本脚本的解析盒不替代切片耗材。
# 新底筋最低点在原斗外，数值运动包络也必须一起更新。
# 工具和铜柱来源预算只证明空间，预紧滑移仍待实物。
# 合法变参必须保持机械基准，非法例用于拒绝危险的输入组合。
def manufacturing_reuse_proof():
    # 只改斗和雷达，不能用整源哈希刷新冒充三十个未改件复验。
    old=(BASELINE/'structural_dump.scad').read_text(encoding='utf-8')
    new=SOURCE.read_text(encoding='utf-8')
    globals_of=lambda t:dict(re.findall(r'^(\$?[A-Za-z_]\w*)=(.*);(?:[^\n]*)$',t,re.M))
    old_globals,new_globals=globals_of(old),globals_of(new)
    for name,value in old_globals.items():assert new_globals[name]==value,('基线全局参数改变',name)
    # 两份旧实体模块保留原文，外加减料和筋不会改写原载荷/安装基准。
    for name in ['base_body','bucket_body','lidar_bracket']:
        assert module_text(new,name+'_v5').replace('module '+name+'_v5(','module '+name+'(',1)==module_text(old,name)
    changed={'base_body','bucket_body','lidar_bracket'}
    matched={}
    for name in re.findall(r'module\s+(\w+)\s*\(',old):
        if name in changed:continue
        aa,bb=module_text(old,name),module_text(new,name);assert aa==bb,name
        matched[name]=hashlib.sha256(bb.encode()).hexdigest()
    # 底座只有直通包装层，完整梁和节点的制造定义与基线相同。
    body=module_text(new,'base_body');assert body.count('base_body_v5();')==1 and 'difference' not in body
    assert sha(ROOT/'drive_v6.scad')==sha(BASELINE/'drive_v5.scad')
    for name in ['joints.scad','fasteners.scad','bom.json']:
        assert sha(ROOT/name)==sha(BASELINE/name),name
    manifest=json.loads((BASELINE/'exports/mesh_check.json').read_text(encoding='utf-8'))
    reused={};modified={'new_parts/bucket.stl','new_parts/lidar_bracket.stl'}
    for rel,data in manifest['parts'].items():
        if rel in modified:continue
        assert sha(ROOT/'exports'/rel)==data['sha256'],rel
        reused[rel]=data['sha256']
    assert len(reused)==30
    # 原打印姿态入口逐字相同，不能把换朝向收益算成几何节省。
    assert module_text(new,'print_part')==module_text(old,'print_part')
    return {'baseline_source_sha256':sha(BASELINE/'structural_dump.scad'),'source_sha256':sha(SOURCE),
      'unchanged_manufacturing_modules':matched,'global_parameters_unchanged':old_globals,
      'reused_STL_bytes':reused,'changed_parts':sorted(modified),'old_source_and_exports_not_written':True}


def main():
    global OPENSCAD
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',default=str(OPENSCAD));args=parser.parse_args()
    OPENSCAD=Path(args.openscad);assert OPENSCAD.is_file()
    p=parameters();default=spaces(p);stock=inventory(p);drive=DRIVE.validate(DRIVE.parameters())
    # 层高/扫描高度一起变参，保持真实PCB及插头预算不变。
# 调高层间时保持PCB及线束预算，不靠压缩电子空间通过。
    variant=spaces(dict(p,pillar_height=55,brace_top=55,lidar_scan_z=170))
# 错误配置与默认状态分开，拒绝记录不能计作成功运动姿态。
    rejected=[]
    cases=[('短牙',{'stud_length':4}),('叠旧板',{'board_thickness':2}),('薄台加厚',{'mount_floor':2.5}),
      ('工具井太小',{'mount_tool_d':7}),('工具井跨度退化',{'mount_tool_d':12}),('YZ根只搭一点',{'xz_leg_width':12}),
      ('肋过薄',{'yz_web_thickness':2}),('动眼无径向隙',{'hinge_bore':8}),('衬片超范围',{'insert_size':9}),
      ('夹口关死',{'clamp_gap':0}),('柱夹碰相机',{'brace_bottom':17}),('散热无余',{'thermal_top':49}),
      ('前插头碰框',{'plug_front':85}),('托未锁',{'tray_locked':False}),('无承轨',{'tray_supported':False}),
      ('轨无间隙',{'tray_clearance':0}),('板底不足',{'bottom_service':1.7}),('行程不足',{'actuator_stroke':1}),
      ('后坡不能下滑',{'ramp_rise':45}),('导流过短',{'chute_run':10}),('薄皮不足',{'shell_skin':1.8}),('小沿失去U守护',{'rim_out':1.2}),
      ('帽翼不足',{'cross_flange_width':8}),('帽筋太前',{'middle_cross_u':96}),('底筋越界',{'floor_rib_drop':3}),('槽条太窄',{'lidar_slot_band':6})]
# 非法输入针对失效边界，确保断言实际能拒绝错误。
    for label,changes in cases:
        try:require(dict(p,**changes))
        except AssertionError:rejected.append(label)
        else:raise AssertionError('非法配置未拒绝:'+label)
# 验证报告仅落到本轮目录，旧证据保持可追溯。
    out=ROOT/'exports';out.mkdir(exist_ok=True)
# 运行依赖绑定哈希，旧数学脚本漂移也会使报告过期。
    dependencies=[ROOT/'drive_verify.py',ROOT/'bom_tools.py',ROOT.parent/'x2d_simple_fasteners_v4/verify.py',ROOT.parent/'compact_dump_v2/verify.py',ROOT.parent/'dump_kinematics_v1/verify.py']
    report={'source_sha256':sha(SOURCE),'drive_source_sha256':sha(ROOT/'drive_v6.scad'),'joints_sha256':sha(ROOT/'joints.scad'),
      'script_sha256':sha(Path(__file__)),'parameters':p,'fasteners':stock,'default':default,'variation':variant,
      'driver':drive,'reused_math':math_proof(),'manufacturing_reuse':manufacturing_reuse_proof(),'rejected_invalid':rejected,
      'dependencies_sha256':{str(f.relative_to(REPO)):sha(f) for f in dependencies},
      'geometry_scope':'322 sampled poses including outer rims/ribs vs chassis/camera/lidar/board; changed interfaces via actual CGAL; 30 parts byte-reused by proof',
      'not_proven':['PETG physical strength/preload/wear','actual material mass and CG/contact patch','N20 working torque/500g','sliding friction/snags','actual slicing/printing']}
    (out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS 322 poses / BOM 25x16+4x30+33nuts+32washers / 26 invalid / unchanged thread-tooth math')
    print(json.dumps({'drop_margin_mm':default['finite_50_block_vertical_drop_x_margin_mm'],'tip_mm':stock['minimum_tip_beyond_full_nuts_mm'],'capacity':'unknown'},ensure_ascii=False))


if __name__=='__main__':main()
