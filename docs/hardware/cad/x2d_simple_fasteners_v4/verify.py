# 四种SKU的数量来自真实CSG实体调用回声，不依赖截图数点。
# 生成表与JSON逐字绑定，用户改清单后不能静默沿用旧模型。
# 整车入口验证导入模块的长度极限，避免词法作用域漏改驱动。
# 十组安装点逐一核足牙，最短杆与最厚垫同时取极限。
# 反向检查最长杆配薄垫，尤其后轴尖与斗底边缘的关系。
# 固定侧框的头母包络加入新增平垫，不能沿用旧无垫高度。
# 两个横铰轴统一三十，平垫直径也进入真实外界。
# 新夹套扫掠由实际最大头、普通母和最长尾界定。
# 驱动下轴颈保持五毫米以上支承，避免为统一五金削弱支承长度。
# 齿形和螺纹的数学模块逐体绑定，只有确实未改的证据复用。
# 下座前角局部让位后分区检查，整块底座不获碰撞豁免。
# 板托外移承轨的前低边单独处理，前相机臂不能被忽略。
# 衬片端肩的座面只允许零体积接触，回填实体必须检出。
# 普通螺母不自动获得防松认证，后续仍需要逐级空载试配。
# 原车质量不包含新配件，数值报告不计算未知的整车重心。
# 先试夹轴和螺纹，再空载传动；空载转动不能当带载通过。
"""X2D一体打印模型的运动、安装叠层与设备空间验证。"""
# 旧模型的数学工具只读复用，制造接口在本文件额外核验。
# 材料已改PETG，数值空间通过不会自动证明打印公差或强度。
# 原四孔来自本地WAVE ROVER DXF，短螺杆长度来自用户。
# 全程驱动内部沿用旧几何，不重复宣称一次真实电机测试。
# 新版替换上层板，避免把旧板厚叠在短螺杆上。
# 一体耳座和真实转轴的三维接触由export另行检查。
# 解析盒使用保守边界，不能把孔的存在当整件豁免理由。
# 相同车体外盒和垃圾路径假设用于与上一版可比。
# 原车质量不能推出新增附件后的整车重心。
# 条件材料路径通过不代表柔性垃圾会自行滑出。
# 主喷嘴可用范围与双喷嘴交集分别记录。
# 先验四孔薄台和设备试片，再决定打印整套。
# 新外翼盒替换旧后杆预算，旧杆最小间隙字段不继续使用。
# 改动的数学依赖也绑定哈希，防止静默读取更新后的旧脚本。
# 真实薄螺母端面贴合由三维检查作局部接触处理。
# 输出只报告离散角度，不外推连续形变或动态载荷。
# 没有实际切片环境时，明确保留切片缺口。
# 侧框最低衬片肩比相机端杆高一点五毫米，按实体预算检查。
# 内盖外表面离电子盒只有半毫米，不能另加未建模螺母垫片。
# 三角筋改变局部刚度路径，不改变轮胎的真实接地区。
# 新打印斗尺寸缩小，不把相同五百克质量随体积比例降低。
# 后出口纵向位置保持，直接竖落的风险也继续保留。
# 只有合法的五十五毫米货物顶高进入本轮载荷点比较。
# 旧高于装载面的偏载点不混入合规场景。
# 新增侧框体积不能从整套材料对比中遗漏。
# 参考密度仅用于实心等效，实际切片填充重量另测。
# 主体网格的正确世界坐标质心由导出逆变换获得。
# 试片不装车，不参与装车打印件的体积与质心总和。
# 两侧夹件围绕中心对称，但实物线束和设备重量可能不对称。
# 同一纵向载荷点的静态力矩不因收窄斗宽而改变。
# 未知总重心不输出保证坡度或保证载荷值。
# PCB底面独立留三点五毫米预算，绝不把SD卡座当零厚度。
# 后窗贯通到板边，抽出后仍有真实卡片退出方向。
# 四个边支点分别避开当前端口预算，装板前须核实际元件。
# 压片顶面随板厚共用同一基准，M2长度同步核足牙。
# 固定承轨和移动托盘只在轨隙关系中检查，不豁免实体相交。
# 锁母窝的敞开方向是装配条件，标准件须在车外预装。
# 两侧导轨包含旧内盖功能，完整BOM不再重复四个独立盖。
# 热沉高度和接口中心无厂家尺寸，只标显式设计预算。
# 线束侧移并配真实绑带孔，不能把删除盘线当成可装证明。
# 通过后仍需空载全角和温升试验，不能上调载荷认证。
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import subprocess
import tempfile
from collections import Counter
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'simple_dump.scad'
REPO=ROOT.parents[3]
spec=importlib.util.spec_from_file_location('legacy',ROOT.parent/'compact_dump_v2/verify.py')
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
drive_spec=importlib.util.spec_from_file_location('simple_drive',ROOT/'drive_verify.py')
new_drive=importlib.util.module_from_spec(drive_spec);drive_spec.loader.exec_module(new_drive)
legacy.drive=new_drive;legacy.drive_p=new_drive.parameters()
OLD_GEOMETRY=legacy.geometry


def geometry(p,a):
    # 公共斗/驱动变换不变；替换已取消的杆和安装件，加入真实新增固定包络。
    g=OLD_GEOMETRY(p,a)
    g['supports']=[]
    g['mount_bolts']=[]
    top=p['pillar_height']+p['deck_thickness'];ax=p['pivot_x']+p['fixed_pin_u']
    g['lower_mount']=legacy.box([ax-14,-22,top],[ax+5,22,top+3])
    g['remaining_mounts']=[legacy.box([ax+5,-22,top],[ax+14,7.5,top+3])]
    g['hinge_pins']=[legacy.box([g['A'][0]-3.5,-14.1,g['A'][2]-3.5],[g['A'][0]+3.5,19.5,g['A'][2]+3.5]),legacy.box([p['moving_pin_u']-3.5,-16.1,p['moving_pin_z']-3.5],[p['moving_pin_u']+3.5,22,p['moving_pin_z']+3.5],(p['pivot_x'],0,g['P'][2]),a)]
    bottom=p['pillar_height'];top=bottom+p['deck_thickness']
    g['frame'] += [legacy.box([-113,y,bottom],[-85,y+p['wing_outer']-65,top]) for y in [-p['wing_outer'],65]]
    g['sensors']=g['sensors'][1:]
    g['sensors'] += [legacy.box([p['lidar_mount_x']-7,-30,top],[p['lidar_mount_x']+7,30,top+4])]
    plate=p['lidar_scan_z']-p['lidar_height']/2-5
    g['sensors'] += [legacy.box([79,y,top+3],[123,y+4,plate]) for y in [-16,12]]
    # 夹盖、衬片和真实螺头/母的最内面保留在灰盒外，不压缩电子预算。
    g['brace_boxes']=[]
    for side in [-1,1]:
        ranges=lambda a,b: (a,b) if side>0 else (-b,-a)
        ya,yb=ranges(36.5,56.55)
        for x in [-29,29]:
            g['brace_boxes'].append(legacy.box([x-13.2,ya,p['brace_bottom']-.5],[x+13.2,yb,p['brace_bottom']+10.5]))
            ya2,yb2=ranges(49,76)
            g['brace_boxes'].append(legacy.box([x-10,ya2,p['brace_top']-7.55],[x+10,yb2,p['brace_top']+12]))
        ya3,yb3=ranges(49,53)
        g['brace_boxes'].append(legacy.box([-31.5,ya3,p['brace_bottom']+2.5],[31.5,yb3,p['brace_top']]))
    g['frame'] += g['brace_boxes']
    return g


legacy.geometry=geometry


def parameters():
    # 新源为参数入口，继承工具不会读取旧模型的布局值。
    s=SOURCE.read_text(encoding='utf-8')
    p={m[1]:float(m[2]) for m in re.finditer(r'^([a-z_]+)=(-?[\d.]+);',s,re.M)}
    p['base_cg_x_actual']=None
    p['tray_locked']=bool(re.search(r'^tray_locked=true;',s,re.M))
    p['tray_supported']=bool(re.search(r'^tray_supported=true;',s,re.M))
    return p


def mounting(p):
    # 最大厚垫片和螺母，加一整牙外露形成明确的短牙装配条件。
    required=p['mount_floor']+.55+2+.45
    assert p['board_thickness']==0,'新版替换原板，不能叠装'
    assert 1.5<=p['mount_floor']<=2
    assert p['stud_length']>=required,'柱顶有效螺杆不足'
    assert 3.3<=p['hinge_bore']<=3.8
    assert p['post_bore']>=7.4
    # 内外耳之间一毫米间隙，螺栓和薄螺母都在斗体外侧。
    assert p['wing_outer']==p['bucket_width']/2+17
    assert (p['wing_outer']-6)-(p['bucket_width']/2+10)>=.5
    tip=p['wing_outer']-.6+.55-16;nut_inner=p['bucket_width']/2+1.9
    assert tip>=p['bucket_width']/2+.5 and nut_inner-tip>=.5
    assert p['clamp_seat_d']==10 and 4<=p['insert_size']<=8
    assert .4<=p['clamp_gap']<=1.2 and 0<=p['insert_clearance']<=.15
    assert p['brace_bottom']-.5-(p['camera_bracket_z']+3)>=1
    assert p['brace_top']==p['pillar_height'] and p['brace_bottom']+10<p['brace_top']-15
    assert 4.9-(8/(2*np.sin(np.radians(75)))+p['insert_clearance'])>=.6
    # 雷达头底74配十六毫米杆，穿过底部普通螺母后仍有余量。
    top=p['pillar_height']+p['deck_thickness']
    tip_lidar=top+4-16;nut_lidar=p['pillar_height']+.5
    assert tip_lidar<nut_lidar and tip_lidar>p['electronics_bottom_z']+p['electronics_height']
    return {'replaces_existing_upper_board':True,'mount_floor_mm':p['mount_floor'],
            'stud_required_mm':required,'user_stud_nominal_mm':p['stud_length'],
            'nominal_reserve_mm':p['stud_length']-required,'tool_well_diameter_mm':12,
            'hinge_side_gap_mm':1,'hinge_bore_mm':p['hinge_bore'],
            'hinge_bolt':'左右M3x16+0.5垫片+普通M3母，局部头窝.6/母面.3',
            'hinge_nut_tip_protrusion_mm':nut_inner-tip,
            'lidar_bolt_tip_z':tip_lidar,'mounting_status':'nominal_fit_only',
            'brace_camera_vertical_budget_mm':p['brace_bottom']-.5-(p['camera_bracket_z']+3),
            'brace_inner_shell_to_electronics_mm':36.5-p['electronics_width']/2,
            'clamp_type':'固定10mm座加可换150度V衬片，外包络直径设计目标4至8，未知铜柱试夹选档',
            'clamp_status':'未实物夹持，不把7毫米显示柱当实测',
            'new_fasteners':'8颗M3x16夹合+4颗M3x16侧框上连接'}


def legal_loads(p):
    # 只使用符合55毫米装载预算的点；旧出口加70/35诊断不当作合法载荷。
    g=geometry(p,0);cases={}
    points={'center_15':[90,0,15],'rear_surface':[0,0,28],'front_edge_15':[180,0,15],
            'allowed_upper_rear':[0,p['bucket_width']/2-p['wall'],p['allowed_load_height']]}
    for name,point in points.items():
        assert point[2]<=p['allowed_load_height']
        states=[geometry(p,a)['world'](point).tolist() for a in range(41)]
        cases[name]={'local_point':point,'end_xyz_mm':states[-1],'min_x_mm':min(v[0] for v in states)}
    return {'status':'not_certified','base_mass_user_measured_kg':.7,'payload_target_kg':.5,
            'actual_base_cg':None,'attachment_mass_cg_actual':'unknown','legal_budget_cases':cases,
            'excluded_legacy_cases':'出口28加35或70毫米超过本版55装载预算，不计入合法比较'}


def board_budgets(p):
    # 绿色PCB是已证轮廓；连接器、散热和现有直插头分开作为设计预算。
    specs={
        'tray_ring':([-55,-36,20.3],[5,36,22.3]),
        'pcb':([-50,-27.5,p['pcb_bottom']],[0,27.5,p['pcb_bottom']+p['pcb_thickness']]),
        'components_and_thermal':([-43,-27,p['pcb_bottom']+p['pcb_thickness']],[2,27,p['thermal_top']]),
        'USB_straight_plug':([2,-9,28],[31,5,36]),
        'TypeC_straight_plug':([1,8,28],[23,16,35]),
        'RJ45_optional_service':([1,-27,27.6],[p['plug_front'],-11,43.6]),
        'microHDMI_optional_service':([1,19,27.6],[p['plug_front'],25,37.6]),
        'top_header_service':([-43,-30,35.6],[-13,30,p['thermal_top']]),
    }
    specs.update({'underside_central':([-44,-21,22.5],[-12,21,p['pcb_bottom']]),'underside_26pin':([-43,22,22.5],[-13,26,p['pcb_bottom']]),'underside_13pin':([-43,-26,22.5],[-25,-22,p['pcb_bottom']]),'TF_rear_service':([-65,-23.5,22.5],[-46,23.5,p['pcb_bottom']])})
    for side in [-1,1]:
        yr=lambda a,b:(a,b) if side>0 else (-b,-a)
        a,b=yr(35,39);specs[f'rail_{side}']=([-56,a,18],[8.5,b,24.6]);specs[f'rail_front_{side}']=([8.5,a,21],[35,b,24.6])
        a,b=yr(37.8,44.5);specs[f'lock_ear_{side}']=([-59,a,18],[-51,b,28])
        a,b=yr(28,37.5);specs[f'tray_lock_tab_{side}']=([-59,a,20.3],[-51,b,27.3])
        a,b=yr(59,63);specs[f'wire_lane_{side}']=([-65,a,24],[60,b,40])
    return {name:legacy.box(lo,hi) for name,(lo,hi) in specs.items()}


def board_check(p,chassis):
    # 安装接触面在实际CGAL单独核验；这些外包络只与非接口障碍比较。
    assert p['electronics_length']==50 and p['electronics_width']==55
    assert p['bottom_service']>=3.5 and p['pcb_bottom']-p['bottom_service']>=22.5
    assert 1.2<=p['pcb_thickness']<=2 and p['thermal_top']+5<=p['pillar_height']
    assert 31<=p['plug_front']<p['frame_front']-10
    assert .2<=p['tray_clearance']<=.5 and p['tray_supported'] and p['tray_locked']
    g=geometry(p,0);budgets=board_budgets(p);mins={}
    for name,part in budgets.items():
        targets=[('chassis',chassis),('camera_body',g['camera']),('camera_lens',g['lens'])]
        targets += [('upper_frame',b) for b in g['frame'][:7]]
        best=1e9
        for label,target in targets:
            gap=legacy.separation(part,target);assert gap>.05,(name,label,gap);best=min(best,gap)
        # 前相机杆采用胶囊半径；旧雷达横杆不属于板托邻域。
        for a,b,r in g['sensor_arms'][1:]:
            gap=legacy.segment_box_distance(a,b,part)-r;assert gap>.05,(name,'camera_arm',gap);best=min(best,gap)
        for angle in range(41):
            gg=geometry(p,angle)
            assert legacy.separation(part,gg['envelope'])>.05,(name,'moving_bucket',angle)
            for drive_name,drive_part in gg['drive_boxes']:
                gap=legacy.separation(part,drive_part);assert gap>.05,(name,drive_name,angle,gap);best=min(best,gap)
        mins[name]=best
    # 水平M3锁头在Y41外侧，轴位于PCB后方，可从车尾两侧进工具。
    assert -55+3.35<-50 and 41+3<43+3.5
    assert 33+.45-16.35>chassis[1][2]+1
    return {'PCB_vendor_size_mm':[50,55],'PCB_thickness_design_budget_mm':p['pcb_thickness'],
            'tray_main_mm':[60,72,2],'tray_with_lock_ears_xy_mm':[64,75],
            'PCB_bottom_z_mm':p['pcb_bottom'],'underside_component_design_budget_mm':p['bottom_service'],'TF_window':'向-X贯通后板边，SD精确位置未证','thermal_wire_top_design_z_mm':p['thermal_top'],
            'thermal_to_platform_bottom_mm':p['pillar_height']-p['thermal_top'],
            'rail_tray_side_and_vertical_clearance_mm':.3,'M3_clip_bolt':'4x M3x16+普通母+0.5垫，承压塔顶33',
            'M3_longest_clip_tip_above_chassis_mm':33+.45-16.35-chassis[1][2],
            'tray_lock':'2x M3x16, face Y44.5+washer; 普通母31.5..33.9',
            'clip_adjustment_slot_x_mm':[-4,5],'PCB_hole_pitch':'unknown; no precise PCB mounting holes invented',
            'minimum_non_interface_budget_clearances_mm':mins,
            'drawer_service':'断电拔USB/TypeC等线，移除两颗横锁，向-X抽出；SD/底面元件在车外检查',
            'wire_route':'侧边独立扎带耳，现有直插线；实际线长与最小弯曲半径未验'}


def comparison(p):
    # 本轮以v3为基线：统一M3会扩大托盘并抬板，不能包装成进一步缩小。
    return {'baseline':'x2d_board_mount_v3','PCB_vendor_both_mm':[50,55],
        'tray_main_before_after_mm':[[60,65],[60,72]],'tray_with_ears_before_after_mm':[[64,68],[64,75]],
        'tray_main_area_change_pct':100*(72/65-1),'PCB_bottom_before_after_mm':[22,26],
        'top_service_budget_before_after_z_mm':[40,44],'platform_bottom_unchanged_mm':50,
        'benefit':'新增采购统一四SKU，取消M2/紧定螺钉/沉头/薄母/35mm长度',
        'cost':'托盘宽+7/带耳宽+7、PCB抬4、顶部余量10降6；车框与斗轴高度不变',
        'not_a_mass_or_whole_vehicle_CG_comparison':True}


def reused_math_proof():
    # 复用的是精确齿形与螺纹模块及其参数，不把新夹套冒充旧机构验收。
    old_path=ROOT.parent/'n20_printed_drive_v0/drive.scad';old=old_path.read_text(encoding='utf-8');new=(ROOT/'drive_v4.scad').read_text(encoding='utf-8')
    def body(text,name):
        a=text.index('module '+name+'(');a=text.index('{',a);depth=1;b=a+1
        while depth:
            if text[b]=='{':depth+=1
            if text[b]=='}':depth-=1
            b+=1
        code=re.sub(r'//[^\n]*','',text[a:b]);return re.sub(r'\s+','',code)
    result={}
    for name in ['gear','helical_thread','screw','washer']:
        assert body(old,name)==body(new,name),name
        result[name]=hashlib.sha256(body(new,name).encode()).hexdigest()
    parse=lambda text:{m[1]:float(m[2]) for m in re.finditer(r'^([a-z_]+)=(-?[\d.]+);',text,re.M)}
    a,b=parse(old),parse(new)
    for name in ['thread_d','lead','thread_depth','thread_clearance','axial_clearance','thread_start','thread_end','nut_start','nut_length','closed_length','working_stroke','guide_end','gear_module','screw_teeth','motor_teeth','backlash']:assert a[name]==b[name],name
    return {'exact_normalized_module_sha256':result,'gear_thread_parameters_unchanged':True,'old_source_sha256':hashlib.sha256(old_path.read_bytes()).hexdigest(),'boundary':'新壳/夹套/检修孔另验，旧牙形不重复昂贵CGAL'}


def fastener_check(p,chassis):
    # 以真实装配CSG中的杆、母、垫回声计数，不只对表自身求和。
    spec=importlib.util.spec_from_file_location('bom_tools',ROOT/'bom_tools.py')
    bom_tools=importlib.util.module_from_spec(spec);spec.loader.exec_module(bom_tools)
    b=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'))
    assert (ROOT/'fasteners.scad').read_text(encoding='utf-8')==bom_tools.render_bom(b)
    exe=REPO/'tools/openscad/openscad.com';actual={};length_checks={}
    for error in [-1,0,1]:
        with tempfile.TemporaryDirectory(prefix='v4-bom-') as tmp:
            r=subprocess.run([str(exe),'-o',str(Path(tmp)/'inventory.csg'),'-D','hardware_emit=true','-D',f'bolt_error={error}',str(SOURCE)],capture_output=True,text=True,encoding='utf-8',errors='replace')
            assert r.returncode==0 and 'ERROR:' not in r.stderr,r.stderr
            log=r.stdout+r.stderr
            c=Counter(re.findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
            for g in b['groups']:
                for k in ['bolts','nuts','washers']:assert c[(g['id'],k)]==g[k],(g['id'],k,c)
            observed={name:float(length) for name,length in re.findall(r'LENGTH\|([^|]+)\|([0-9.]+)',log)}
            for g in b['groups']:
                sku=b['sku'][g['bolt_sku']];expected=sku['length_min' if error<0 else ('length_max' if error>0 else 'length')]
                assert abs(observed[g['id']]-expected)<1e-6,(error,g['id'],observed)
            length_checks[error]=observed
    totals={'M3x16':0,'M3x30':0,'M3_nut':0,'M3_washer':0}
    for g in b['groups']:
        totals[g['bolt_sku']]+=g['bolts'];totals['M3_nut']+=g['nuts'];totals['M3_washer']+=g['washers']
    assert totals=={'M3x16':27,'M3x30':2,'M3_nut':29,'M3_washer':30}
    # 最短杆配厚垫核完整普通母和额外一牙，最长杆配薄垫核侵入。
    protrusions={'board_clips':15.65-14.3-.55,'tray_locks':15.65-13-.55,
        'post_clamps':15.65-14.5-.55,'brace_top':15.65-13-.55,'lidar_feet':15.65-13.5-.55,
        'rear_axles':15.65-14.5-.55,'drive_shell':15.65-13.4-.55,'drive_clamp':15.65-11.8,
        'lower_hinge':29.58-21-2*.55-2.4,'upper_hinge':29.58-25-2*.55-2.4}
    assert min(protrusions.values())>=.5-1e-8
    rear_min_tip=102-.6+.45-16.35;assert rear_min_tip>=p['bucket_width']/2+.5-1e-8
    clip_min_tip=33+.45-16.35;assert clip_min_tip>chassis[1][2]+1
    # 转动头母和最长尾分别给实际扫掠上界；新下轴颈承托没有缩成两毫米。
    head_radius=np.hypot(4.5+5.68/2,6.3+3)
    tail_radius=np.hypot(4.5+1.5,16.35-6.3)
    assert max(head_radius,tail_radius)<11.9 and 20-12.3-6.3>=1.4-1e-8
    assert 7.8-2.2>=5.5
    return {'new_SKUs':4,'installed':totals,'spares':b['spares'],
        'suggested_purchase':{k:v+b['spares'][k] for k,v in totals.items()},
        'actual_CSG_groups_match':True,'actual_length_extremes_including_use_import':length_checks,
        'minimum_protrusion_beyond_complete_nut_mm':protrusions,'rear_longest_tip_min_abs_y':rear_min_tip,
        'clip_longest_tip_above_chassis_mm':clip_min_tip-chassis[1][2],
        'clamp_hardware_max_rotating_radius_mm':max(head_radius,tail_radius),'input_journal_bearing_overlap_min_mm':5.6,
        'ordinary_nut_locking_status':'未验证防松；没有隐藏锁母或紧定螺钉'}


def main():
    p=parameters()
    # 直接读厂家全部网格顶点得到车体外盒，不使用图片像素推尺寸。
    raw=trimesh.load_mesh(REPO/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl',process=False).vertices
    v=np.c_[raw[:,1]+p['body_offset_x'],-raw[:,0],raw[:,2]-p['vendor_top_z']]
    lo,hi=v.min(axis=0),v.max(axis=0);chassis=legacy.box(lo,hi)
    fasteners=fastener_check(p,chassis)
    drive_result=new_drive.validate(new_drive.parameters())
    drive_rejected=[]
    for name,changes in [('旧小合壳柱',{'shell_boss_r':3.4}),('夹套无扫掠隙',{'clamp_radius_budget':12.5}),('夹口顶死',{'clamp_gap':0})]:
        try:new_drive.validate(dict(new_drive.parameters(),**changes))
        except AssertionError:drive_rejected.append(name)
        else:raise AssertionError('驱动非法配置未拒绝:'+name)
    result=legacy.scan(p,chassis,lo[2])
    layout=board_check(p,chassis)
    camera=legacy.camera_check(p,chassis,lo[2])
    g=geometry(p,0)
    extra_gap=1e9
    for brace in g['brace_boxes']:
        for target in [g['electronics'],chassis,g['camera'],g['lens']]:
            gap=legacy.separation(brace,target);assert gap>.05;extra_gap=min(extra_gap,gap)
        for a,b,r in g['sensor_arms']:
            gap=legacy.segment_box_distance(a,b,brace)-r;assert gap>.05;extra_gap=min(extra_gap,gap)
    # 核侧框对打印驱动真实分件包络，不能因都在二层下方就不检查。
    for a in range(41):
        gg=geometry(p,a)
        for name,drive_box in gg['drive_boxes']:
            for fixed in gg['remaining_mounts']:assert legacy.separation(drive_box,fixed)>.05,('下座剩余前角',a,name)
        for brace in gg['brace_boxes']:
            for name,drive_box in gg['drive_boxes']:
                assert legacy.separation(brace,drive_box)>.05,('侧框碰驱动',a,name)
    material=legacy.material_check(p,chassis,lo[2])
    # 旧杆已经删除，不能把旧字段的无穷哨兵当成实测间隙。
    result['minimum_clearances'].pop('support_rods',None)
    # 改柱高和扫描高度一起变参，复核可调层高没有断开执行器。
    variant=dict(p,pillar_height=55,brace_top=55,lidar_scan_z=170,ramp_run=50,ramp_rise=20)
    changed=legacy.scan(variant,chassis,lo[2]);mounting(variant);board_check(variant,chassis)
    rejected=[]
    cases=[('短螺杆',{'stud_length':4}),('叠装旧板',{'board_thickness':2}),
           ('后轴无间隙',{'hinge_bore':3}),('低雷达',{'lidar_scan_z':130}),
           ('行程不足',{'actuator_stroke':1}),('后坡不能下行',{'ramp_rise':45}),('衬片超范围',{'insert_size':9}),('夹口无关闭余量',{'clamp_gap':0}),('侧夹压相机',{'brace_bottom':17}),('顶部热沉无余量',{'thermal_top':49}),('前插头撞框',{'plug_front':85}),('板托未锁止',{'tray_locked':False}),('板托无承托',{'tray_supported':False}),('滑轨无间隙',{'tray_clearance':0}),('底部元件预算不足',{'bottom_service':1.7})]
    for name,changes in cases:
        # 负例改变实际装配或运动条件，不能只改显示开关。
        try:
            q=dict(p,**changes);mounting(q);board_check(q,chassis);legacy.scan(q,chassis,lo[2])
        except AssertionError:rejected.append(name)
        else:raise AssertionError('非法输入未拒绝:'+name)
    out=ROOT/'exports';out.mkdir(exist_ok=True)
    report={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'drive_source_sha256':hashlib.sha256(legacy.drive.SOURCE.read_bytes()).hexdigest(),
            'mechanical_reference_sha256':{str(f.relative_to(REPO)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [REPO/'docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md',REPO/'docs/vendor/bambu_x2d/PRINT_REFERENCE.md']},
            'bom_source_sha256':hashlib.sha256((ROOT/'bom.json').read_bytes()).hexdigest(),
            'old_drive_source_sha256':hashlib.sha256((ROOT.parent/'n20_printed_drive_v0/drive.scad').read_bytes()).hexdigest(),
            'fork_source_sha256':hashlib.sha256((ROOT/'drive_v4.scad').read_bytes()).hexdigest(),
            'generated_fasteners_sha256':hashlib.sha256((ROOT/'fasteners.scad').read_bytes()).hexdigest(),
            'verification_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'math_dependencies_sha256':{str(f.relative_to(REPO)):hashlib.sha256(f.read_bytes()).hexdigest()
                for f in [ROOT.parent/'compact_dump_v2/verify.py',ROOT.parent/'dump_kinematics_v1/verify.py',ROOT.parent/'n20_printed_drive_v0/verify.py',ROOT/'drive_verify.py',ROOT/'bom_tools.py']},
            'driver_rejected_invalid':drive_rejected,'fasteners':fasteners,'reused_math':reused_math_proof(),'new_drive_geometry':drive_result,'material':'PETG','printer':'Bambu Lab X2D','main_build_mm':[256,256,260],
            'dual_intersection_mm':[235.5,256,256],'parameters':p,'vendor_bounds':[lo.tolist(),hi.tolist()],
            'geometry':result,'variation':changed,'mounting':mounting(p),'rejected_invalid':rejected,
            'camera':camera,'fixed_layout_budget':layout,'materials':material,'loads':legal_loads(p),'compact_installation_comparison':comparison(p),
            'additional_geometry_scope':'82姿态覆盖公共斗/驱动包络、收短外翼、双web包络及侧框/夹盖/衬片/硬件；真实轴耳及板托夹片与承轨锁止由实际CGAL补查',
            'not_proven':['实际PETG配合及耐久','电机带载扭矩与限位','整车CG/防翻/0.5kg承载','实际切片及打印','柔性垃圾摩擦和倒净']}
    (out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS default/variant 82 poses; actual BOM27/2/29/30; all10groups length extremes; 18 invalid inputs')
    print(json.dumps({'mounting':report['mounting'],'minimum_clearances':result['minimum_clearances']},ensure_ascii=False))


if __name__=='__main__':main()
