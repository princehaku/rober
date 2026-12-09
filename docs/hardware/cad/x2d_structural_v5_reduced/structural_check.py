"""从v5实际网格复算截面、打印几何质心、载荷及条件倾覆。"""
# 本脚本不给PETG许用强度、弹性模量、安全系数或实车稳定认证。
# 只读v4纯数学函数；输入源与实际STL逐字节绑定，质量仍需称重。
# 打印坐标先加回归零平移，再逆打印姿态，不能把打印Z当装车高度。
# 两片止推片和左右压条计入；集成V形夹面已计入支架，试片不装车。
# 轴套是几何隔离与载荷路径，预紧和长期蠕变仍未知。
from pathlib import Path
from collections import Counter
import hashlib,importlib.util,json,re
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# 复用截面积分定义，不用旧版几何值替代本版实际截面。
# 每个网格从本目录读取，且先核导出清单的字节哈希。
def load_py(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj

V=load_py('v5_struct_params',ROOT/'verify.py')
OLD=load_py('v4_struct_math',ROOT.parent/'x2d_simple_fasteners_v4/structural_check.py')
PARS=V.parameters();CACHE=json.loads((ROOT/'exports/mesh_check.json').read_text(encoding='utf-8'))
P,A,_,_,_=V.state(PARS,0);G=9.80665


# 齐次矩阵先转局部方向再平移，便于逆回制造姿态。
# 打印归零是另一平移，求逆前必须加回。
def matrix(r=None,t=(0,0,0)):
    m=np.eye(4);m[:3,:3]=np.eye(3) if r is None else r;m[:3,3]=t;return m


def rx(a):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])


def record(name):
    # 相同零件名在清单中唯一，禁止误读历史输出。
    found=[(k,v) for k,v in CACHE['parts'].items() if Path(k).stem==name]
    assert len(found)==1,name
    key,data=found[0];assert sha(ROOT/'exports'/key)==data['sha256']
    return key,data


def print_matrix(name):
    # 下表对应当前print_part中的真实刚变换，归零量单独从网格记录取。
    top=PARS['pillar_height']+PARS['deck_thickness']
    front=PARS['bucket_center_x']+PARS['bucket_length']/2-PARS['pivot_x']
# 此表逐项对应SCAD打印入口，未知硬件质量不参与。
# 后筒大肩朝床，装车沿Y，需单独转轴。
    trans={'base':[115,78,-50],'bucket':[70,75,front],'lidar_bracket':[-74,30,-top],
      'camera_bracket':[-22,50,0],'side_frame_right':[43,-43,-22],'side_frame_left':[43,76,-22],
      'carrier_right':[60,-31.5,-14],'carrier_left':[60,43,-14],'board_tray':[60,34,-16.3],
      'board_strap_right':[53,-25.5,-22.3],'board_strap_left':[53,34.1,-22.3]}
    if name in trans:return matrix(V.rotation(-90) if name=='bucket' else None,trans[name])
    if name=='lower_shell':return matrix(rx(-90))
    if name=='upper_shell':return matrix(rx(90))
    if name=='slider':return matrix(t=[0,0,-23])
    if name=='input_gear':return matrix(t=[0,0,-2.2])
    if name=='shaft_cap':return matrix(t=[6,0,-8.1])
    if name=='rear_barrel':return matrix(rx(-90))@matrix(t=[0,-88,0])
    if name=='rear_nut_cap':return matrix(rx(90))@matrix(t=[0,-72.65,0])
    if name in ['lower_sleeve','upper_sleeve']:
        return matrix(rx(90))@matrix(t=[0,6.5 if name=='lower_sleeve' else 7.5,0])
    raise AssertionError(name)


def source_mesh(name):
    key,data=record(name);m=trimesh.load_mesh(ROOT/'exports'/key,process=True)
# 旧内轴保留XY原心，不能重复减包围盒半宽。
# 只加回打印入口减去的轴向六毫米，止推片保持原心。
    if name=='screw':m.apply_translation([0,0,6]);return m
    if name=='washer':return m
    # 旧复用轴和止推片保留XY原心，新件才整体XYZ归零。
# 新件出口整体归零，清单记录原始最小点。
# 先加回再逆制造变换，避免几何质心重复归中。
    m.apply_translation(data['native_print_min_mm']);m.apply_transform(np.linalg.inv(print_matrix(name)))
    return m


# 两条压条在SCAD生成时已分别定位和镜像，不再镜像或移动其网格质心。
FIXED={n:source_mesh(n) for n in ['base','bucket','lidar_bracket','camera_bracket',
    'side_frame_right','side_frame_left','carrier_right','carrier_left','board_tray',
    'board_strap_right','board_strap_left']}
DRIVE={n:source_mesh(n) for n in ['lower_shell','upper_shell','slider','input_gear','shaft_cap','screw','washer']}


def rz(a):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])


# 实体数量对应装车套件，不含样片和金属。
# 均匀体积加权只作几何指标，不用填充比猜实重。
def installed(a):
    entities=[]
    def add(n,m,r=None,t=(0,0,0)):
        q=m.center_mass if r is None else r@m.center_mass
        entities.append({'name':n,'volume_mm3':float(m.volume),'cg_mm':(q+t).tolist()})
    for n,m in FIXED.items():
        if n=='bucket':add(n,m,V.rotation(a),P)
        else:add(n,m)
    _,anchor,b,u,length=V.state(PARS,a);delta=length-PARS['actuator_closed']
# 驱动局部轴随两铰方向转动，局部X沿车横向。
# 丝杆与齿轮按导程转动，偏心件质心随之变化。
    orient=np.array([[0,-u[2],u[0]],[1,0,0],[0,u[0],u[2]]])
    for n,m in DRIVE.items():
        r=np.eye(3);shift=np.zeros(3)
        if n=='slider':shift[2]=delta
        if n in ['input_gear','shaft_cap']:r=rz(180*delta+9);shift[0]=20
        if n=='screw':r=rz(-180*delta)
# 两打印止推片在轴肩两面各一片，不能漏第二片。
# 采购的金属M3平垫不混入打印体积。
        if n=='washer':
            for z in [7.4,11.1]:add('printed_thrust_washer',m,orient,anchor+orient@np.array([0,0,z]))
        else:add(n,m,orient@r,anchor+orient@shift)
# 后筒和帽在两侧分别镜像，负侧不能照搬正侧坐标。
# 两套帽和上下套均计入装车实体。
    for side in [-1,1]:
        for n in ['rear_barrel','rear_nut_cap']:add(n,source_mesh(n),np.diag([1,side,1]),P)
    add('lower_sleeve',source_mesh('lower_sleeve'),t=anchor)
    add('upper_sleeve',source_mesh('upper_sleeve'),V.rotation(a),b)
# 装车数量断言防止重复计入集成夹面、旧压片或新试片。
# 真实质量需分组称重，历史七百克可能已有传感器。
    assert len(entities)==25
    vol=sum(v['volume_mm3'] for v in entities)
    cg=sum(v['volume_mm3']*np.array(v['cg_mm']) for v in entities)/vol
    return {'entities':entities,'volume_mm3':vol,'uniform_volume_geometric_cg_mm':cg.tolist(),'actual_mass_kg':None}


def statics(a,local,mass=.5):
    # 前托为零表示刚离座或抬举中；最大角止挡贴合后的冗余分配另属未知。
    pivot,anchor,b,u,length=V.state(PARS,a);cargo=pivot+V.rotation(a)@local
# 叉积给有符号力臂，后高位工况可能需要拉住。
# 轴向力是内力，不能重复算作整车外推力。
    lever=(b[0]-pivot[0])*u[2]-(b[2]-pivot[2])*u[0]
    axial=mass*G*(cargo[0]-pivot[0])/lever;fb=axial*u
# 剩余竖力由后轴分担，侧偏引起一正一负滚转差。
# 横向距离用实际眼中心，不能套轮胎宽或旧耳距。
    hz=mass*G-fb[2];roll=mass*G*cargo[1]/82
    hp=np.array([-fb[0]/2,0,(hz+roll)/2]);hm=np.array([-fb[0]/2,0,(hz-roll)/2])
    net=-fb-hp-hm
# 下点和两后轴反作用求和，应只剩货物重量矩。
# 守恒断言可抓出把执行器内力当外力的错误。
    moment=np.cross(anchor,-fb)+np.cross(pivot+[0,82,0],-hp)+np.cross(pivot+[0,-82,0],-hm)
    assert np.linalg.norm(net-[0,0,-mass*G])<1e-9
    assert np.linalg.norm(moment-np.cross(cargo,[0,0,-mass*G]))<1e-7
    return {'angle_deg':float(a),'local_payload_mm':list(local),'payload_world_mm':cargo.tolist(),
      'required_axis_N':float(axial),'direction_A_to_B':u.tolist(),'arm_mm':float(lever),'on_bucket_B_N':fb.tolist(),
      'on_bucket_rear_plus_N':hp.tolist(),'on_bucket_rear_minus_N':hm.tolist(),
      'internal_force_cancels':True,'mass_scope':'cargo only; bin/drive/accessory actual mass unknown'}


def stress(section,point,force,cut_z):
    # 单耳在该耳实际轴承点施力，避免中央半载额外产生人造扭矩。
    q=np.r_[section['centroid_plane_mm'],cut_z];f=np.array(force);moment=np.cross(np.array(point)-q,f)
# 这里只合轴向和单平面弯曲正应力分量，单位MPa。
# 未合扭转、孔边及层间，不能叫等效强度或安全系数。
    value=abs(f[2])/section['area_mm2']+abs(moment[1])/section['S_first_coordinate_min_mm3']
    return {'force_N':f.tolist(),'moment_Nmm':moment.tolist(),'axial_plus_bending_normal_MPa':float(value),
      'not_equivalent_or_allowable_strength':True}


def stability(planes,with_chute=False):
    # 固定七百克是假设输入，输出可接受CG条件而非实测CG或安全载荷。
    front=max(planes,key=lambda x:x['n'][0]);rear=min(planes,key=lambda x:x['n'][0])
    low=(-1e9,None);high=(1e9,None)
# 桶内点采用本版合法货高宽，导流承托情景另算。
# 两侧都扫描，因为厂家候选支撑不是正交矩形。
    rear_u=7.;points=[(u,y,z) for u,z in [(rear_u,28),(rear_u,50),(167,3),(167,50)] for y in [-72,72]]
    if with_chute:points += [(-13,y,28+20*25/45) for y in [-72,72]]
    for a in np.linspace(0,40,801):
        for p in points:
            world=P+V.rotation(a)@p
            for edge,is_rear in [(rear,True),(front,False)]:
# 令支撑边恢复矩为零，反解未知固定X质心阈值。
# 质量与Y质心是明示假设，阈值不冒充实测位置。
                n=np.array(edge['n']);c=edge['c'];bound=(c+.5/.7*(c-n@world[:2]))/n[0]
                case={'angle_deg':float(a),'local_point':list(p),'world_point':world.tolist()}
# 后边求最大下界、前边最小上界，取全程交集。
# 只查端点或单侧会漏斜边上更不利情景。
                if is_rear and bound>low[0]:low=(float(bound),case)
                if not is_rear and bound<high[0]:high=(float(bound),case)
    return {'conditional_fixed_Xcg_interval_mm':[low[0],high[0]],'rear_worst':low[1],'front_worst':high[1],
      'assumptions':{'fixed_mass_kg':.7,'payload_kg':.5,'fixed_Ycg_mm':0,'other_accessory_moments':0},'real_stability':'unknown'}


def main():
    # 先绑定当前几何源，避免旧五金布局的网格被误作本版结构证据。
    assert CACHE['source_sha256']==sha(ROOT/'structural_dump.scad')
    for name,data in CACHE['parts'].items():assert sha(ROOT/'exports'/name)==data['sha256']
    cg0,cg40=installed(0),installed(40)
    # 对照导出装机表核查每种实体及其倍数，避免漏件被另一种同数误计抵销。
    manufactured=Counter({Path(name).stem:quantity for name,quantity in
                          CACHE['installed_quantities'].items() if quantity})
    for assembly in (cg0,cg40):
        installed_names=Counter('washer' if item['name']=='printed_thrust_washer' else item['name']
                                for item in assembly['entities'])
        assert installed_names==manufactured,(installed_names,manufactured)
    # 斗体用原质心核对逆变换；两条压条必须转换回各自正确的板边。
    assert np.isclose(cg0['volume_mm3'],cg40['volume_mm3'])
    # 跨版本三角化的质心漂移约0.0011毫米，容差仍可检出错误方向和位移。
    assert np.allclose(FIXED['bucket'].center_mass,[81.65896354,.005031263,14.41232987],
                       atol=.002,rtol=0)
    for side,name in [(1,'board_strap_right'),(-1,'board_strap_left')]:
        outer_edge=PARS['electronics_width']/2
        inner_tip=min(side*FIXED[name].vertices[:,1])
        assert outer_edge-2.01<=inner_tip<outer_edge,(name,inner_tip)
    base=FIXED['base'];frame=FIXED['side_frame_right']
# 从实际三角网格剖切，孔、裁角与肋都参与积分。
# 仅同一受力截面可合轮廓，避免把离散小耳虚增惯性矩。
    sections={
      'lower_root':OLD.section(base,2,64.1,lambda v:6<v[:,1].mean()<11 and -70<v[:,0].mean()<-30),
      'rear_root':OLD.section(base,2,61.5,lambda v:87<v[:,1].mean()<95),
      'side_leg_with_YZ':OLD.section(frame,2,36.2,lambda v:v[:,0].mean()<-20),
      'main_rails_at_minus75':OLD.section(base,0,-75.25)}
    # 在三角内部逐点穿线，旧XZ架的高端在这些位置没有材料。
    continuous=[]
    for side in [-1,1]:
        mesh=FIXED['side_frame_right' if side>0 else 'side_frame_left']
        for x in [-36,-22,22,36]:
            for t in np.linspace(0,1,17):
                y=side*(50.5+20.5*t);z=33.17+15.96*t
# 穿线位于三角肋内部，避开共面三角边界。
# 逐点确认连续实体，只有节点连线不能通过。
                hits=OLD.ray_axis(mesh,0,[0,y,z]);assert np.searchsorted(hits,x)%2==1,(side,x,y,z,hits)
            continuous.append({'side':side,'x':x,'solid_samples':17})
    # 实测井边与台厚，不把铜柱肩面假设加入弯曲模型。
    rays=OLD.ray_axis(base,0,[0,43,51.7]);near=[v for v in rays if 20<v<38]
    assert np.allclose(near,[24.7,33.3],atol=.003),near
    pad=OLD.ray_axis(base,2,[31.2,43,0]);assert np.allclose(pad,[50,51.6],atol=.003)
    # 同一1N均布环形拉拔的径向扇区悬臂近似，不包含环向板效应。
# 单位力均布于假定垫圈环，厚环作为约束根。
# 忽略环向板及未知柱肩，不能推出许用拉拔载荷。
    r1,r2,t=1.45,3.,1.6;p=1/(np.pi*(r2*r2-r1*r1))
    pad_result={}
    for name,r in [('v4',6.),('v5',4.3)]:
# 根矩随约束半径变，法向分量和剪切各自列出。
# 缩井减少跨度也减少剪切周长，剪切需求可能增加。
        sigma=6*p/t**2*((r2*r2-r1*r1)/2-(r2**3-r1**3)/(3*r))
        pad_result[name]={'unsupported_radial_gap_from_washer_mm':r-r2,'radial_sector_normal_MPa_per_N':float(sigma),
          'root_average_shear_MPa_per_N':1/(2*np.pi*r*t)}
    old_json=json.loads((ROOT.parent/'x2d_simple_fasteners_v4/exports/structural_check.json').read_text(encoding='utf-8'))
# 同一参考力将减载和加截面的收益分开。
# 力施在该耳轴承点，避免中央半载造成假力偶。
    reference=old_json['worst_cargo_only'];force=np.array(reference['on_frame_A_N'])/2
    same_lower=stress(sections['lower_root'],[-50,8.5,72],force,64.1)
    same_rear=stress(sections['rear_root'],[-107,91,87],reference['on_frame_rear_plus_N'],61.5)
    # 同力与当前更小斗实际需求分列，不能把减载收益都归功于加筋。
    front=statics(0,[167,0,15]);f=-np.array(front['on_bucket_B_N'])/2
    current_lower=stress(sections['lower_root'],[-50,8.5,72],f,64.1)
    current_rear=stress(sections['rear_root'],[-107,91,87],-np.array(front['on_bucket_rear_plus_N']),61.5)
# 五场景共二百零五条，含侧偏、后高和沿端承托。
# 本分配适用于前托及最大角止挡均不承担反力的状态。
    cases={n:[statics(a,p) for a in range(41)] for n,p in {'center':[87,0,15],'front':[167,0,15],
      'front_side':[167,72,15],'rear_high_side':[7,-72,50],'chute_tip':[-13,-72,28+20*25/45]}.items()}
    assert cases['rear_high_side'][-1]['required_axis_N']<0
# 等比载荷检验符号单位，拉力工况也必须守恒。
# 电机堵转力未知，条件推力不是结构载荷上界。
    assert np.allclose(np.array(statics(0,[167,72,15],1)['on_bucket_B_N']),2*np.array(statics(0,[167,72,15])['on_bucket_B_N']))
# 工具井薄缘和承压芯分开穿线量壁厚。
# 薄孔缘不能代替全芯截面，也不能忽略破边风险。
    shell=DRIVE['upper_shell'];nut_side=OLD.ray_axis(DRIVE['lower_shell'],0,[0,-7,28.1]);outer=OLD.ray_axis(shell,0,[0,7,28.1]);core=OLD.ray_axis(shell,0,[0,3,28.1])
    assert abs((outer[1]-outer[0])-2.1)<.003
    # 下眼局部韧带仍只有1.8，孔两侧绕行实体与扩大外圆另计，不能写成6.3。
    lower_throat=OLD.ray_axis(shell,2,[0,.01,0])
    assert any(abs(x-5)<.003 for x in lower_throat)
    dp=V.DRIVE.parameters();upper_eye_ligament=dp['void_end_margin']-3.2
    upper_hits=OLD.ray_axis(DRIVE['slider'],2,[0,0,0]);web_hits=[q for q in upper_hits if 70<q<85]
    assert len(web_hits)==2 and abs(web_hits[1]-web_hits[0]-6.3)<.003,upper_hits
# 从实际孔底与螺杆最高端求余量，不只比注释参数。
# 上眼六点三和下眼一点八韧带分别保留，避免混同。
    actual_tip_clearance=web_hits[0]-DRIVE['screw'].bounds[1,2]
    assert actual_tip_clearance>1.64
    sp=OLD.support();assert OLD.stability(sp['planes'])['status']=='unknown'
    assert cases['front_side'][0]['on_bucket_rear_minus_N'][2]<0
# 强制两后轴平分时保留非零滚转残差作为负例。
# 正常模型已平衡此矩，不能再追加为整车外矩。
    wrong_roll_residual=.5*G*72;assert wrong_roll_residual>350
    bucket_only=stability(sp['planes']);with_chute=stability(sp['planes'],True)
    # 临界输入只表示中性，真实固定CG缺失时继续使用unknown字段。
    assert bucket_only['conditional_fixed_Xcg_interval_mm'][0]<with_chute['conditional_fixed_Xcg_interval_mm'][0]
# 落座且零执行器预载时，前托与后轴分担运输载荷。
# 贴最大角止挡后为冗余接触，反力分配仍未知。
    flat_front=.5*G*167/143
    report={'status':'conditional_calculation_complete; strength_stability_and_N20_unknown',
      'source_sha256':sha(ROOT/'structural_dump.scad'),'drive_sha256':sha(ROOT/'drive_v5.scad'),'joints_sha256':sha(ROOT/'joints.scad'),
      'script_sha256':sha(Path(__file__)),'mesh_records_sha256':sha(ROOT/'exports/mesh_check.json'),
      'dependencies_sha256':{f.relative_to(V.REPO).as_posix():sha(f) for f in [ROOT/'verify.py',ROOT.parent/'x2d_simple_fasteners_v4/structural_check.py']},
      'installed_geometric_weights':{'angle0':cg0,'angle40':cg40},'v4_installed_geometry':old_json['geometry_weights'],
      'sections':sections,'YZ_continuity':continuous,'short_pad_unit_load_model':pad_result,
      'same_reference_force':{'reference_axis_N':reference['signed_axial_required_N'],'lower_root':same_lower,'rear_root':same_rear,
        'v4_demands':old_json['nominal_solid_stress_demands']},
      'current_cargo_only_root_demand':{'lower':current_lower,'rear':current_rear},'cargo_only_cases':cases,
      'seated_zero_preload_front_payload':{'front_rest_x':36,'front_pair_N':flat_front,'rear_pair_N':.5*G-flat_front},
      'housing':{'tool_outer_wall_actual_mm':outer[1]-outer[0],'mid_core_wall_actual_mm':core[1]-core[0],'nut_well_outer_wall_actual_mm':nut_side[1]-nut_side[0],
        'lower_throat_axis_intersections_mm':lower_throat,'lower_eye_min_central_ligament_nominal_mm':1.8,
        'lower_eye_axial_bypass_width_each_mm':2.55,'lower_eye_negative_end_clipped_s_mm':-8,'upper_eye_nominal_ligament_mm':upper_eye_ligament,
        'upper_screw_tip_to_cavity_end_mm':dp['closed_length']-dp['void_end_margin']-dp['thread_end'],
        'upper_eye_actual_axial_intersections_mm':upper_hits,'upper_eye_actual_web_mm':web_hits[1]-web_hits[0],
        'actual_screw_tip_to_cavity_mm':actual_tip_clearance},
# 九毫米单搭接偏置大于旧版，新增耦矩必须显式列。
# 筒、螺杆和键座分担未知，全给筒仅作单项场景。
      'rear_single_lap':{'moving_bearing_y':82,'fixed_bearing_y':91,'eccentricity_mm':9,
        'reference_force_equivalent_couple_Nmm':np.cross([0,-9,0],reference['on_frame_rear_plus_N']).tolist(),
        'OD8_ID3p4_tube_area_mm2':float(np.pi/4*(8**2-3.4**2)),
        'tube_I_mm4':float(np.pi/64*(8**4-3.4**4)),'tube_S_mm3':float(np.pi/64*(8**4-3.4**4)/4),
        'whole_9mm_reference_couple_on_tube_normal_MPa_if_assigned_all':float(np.linalg.norm(np.cross([0,-9,0],reference['on_frame_rear_plus_N']))/(np.pi/64*(8**4-3.4**4)/4)),
        'tube_bolt_key_load_sharing':'unknown; above is an explicit conservative allocation scenario','key_seat_axial_thickness_mm':2.75},
      'candidate_support':sp,'bucket_only_CG_conditions':bucket_only,'supported_chute_end_CG_conditions':with_chute,
# 外包络与限深散料容量分开，壁高不等于料深。
# 限料面到主坡顶是装载约束，不能暗藏在稳定收益里。
      'capacity':{'main_outer_box_L_v4':1.683,'main_outer_box_L_v5':1.2,'outer_main_box_change_percent':(1.2/1.683-1)*100,
        'rear_main_slope_top_mm':28,'final_chute_lip_mm':28+20*25/45,'suggested_loose_material_level_budget_mm':28,
        'ideal_geometric_volume_below_28L_v4':.63304,'ideal_geometric_volume_below_28L_v5':.48384,
        'actual_usable_bag_capacity':'unknown; 50mm main body height is not loose fill depth'},
      'not_proven':['actual PETG layered section and creep','preload and wear/locking','actual group mass/CG/ground contacts',
        'N20 working and stall torque, electrical limits, power-off holding','friction/snags and finite bag supported CG']}
    (ROOT/'exports/structural_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS actual sections/25 entities/statics conservation/801-angle both-side CG bounds; actual capacity and stability unknown')
    print(json.dumps({'printed_volume':cg0['volume_mm3'],'CG0':cg0['uniform_volume_geometric_cg_mm'],'CG40':cg40['uniform_volume_geometric_cg_mm'],
      'front_push_N':front['required_axis_N'],'same_force_lower_MPa':same_lower['axial_plus_bending_normal_MPa'],
      'same_force_rear_MPa':same_rear['axial_plus_bending_normal_MPa'],'bucket_CG':bucket_only['conditional_fixed_Xcg_interval_mm'],
      'chute_CG':with_chute['conditional_fixed_Xcg_interval_mm']},ensure_ascii=False))


if __name__=='__main__':main()
