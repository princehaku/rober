"""实际M3柱座、夹持、相机脚及继承端口的最小验证。"""
# 几何通过只证明设计预算，实物牙长、角向、预紧与PETG摩擦仍需试装。
# 所有旧版、厂家图纸和工具都只读，临时世界网格不交给用户误打。
from pathlib import Path
import concurrent.futures,hashlib,json,math,tempfile
import numpy as np
import trimesh
from build import ROOT,V7,SOURCE,cad,sha,save,load
COMMON=load('v11_old_common',V7/'common.py')
EXPORT=json.loads((ROOT/'exports.json').read_text())
# 导出清单中的原最小点是刚体合同的一部分，相机缩口后的最小点不同于旧版。


def world(name):
    # 所有计算回到车体坐标，避免把打印层高误用作装车高度。
    # 先加回归零量，再逆打印刚体变换；相机新开口改变了最小X，不能猜常数。
    row=EXPORT[name];p=ROOT/(name+'.stl');assert sha(p)==row['sha256']
    m=trimesh.load_mesh(p,process=True);m.apply_translation(row['native_min_mm'])
    # 底座打印绕Z九十度，逆变换保留前后左右四孔对应关系。
    if name=='integrated_base':m.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,32],[0,0,0,1]])
    elif name=='camera_bracket':m.apply_translation([22.5,-49.5,0])
    elif name.startswith('liner'):m.apply_translation([-6,37,21.5])
    elif name=='mount_coupon':m.apply_translation([-38,-52,0])
    elif name=='single_coupon':m.apply_translation([-9,-9,0])
    else:m.apply_translation([-13.2,43.3 if name=='clamp_outer' else 35,22])
    return m


def ring(m,x,y,z):
    # 同一Z层分别测正式件、四孔片和单孔片，防止试片只保留相似外观。
    # 真三角形截线求内圈极值，避免用源参数冒充打印STL实际孔径。
    points=[]
    for tri in m.triangles:
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            if min(a[2],b[2])<z<max(a[2],b[2]):
                t=(z-a[2])/(b[2]-a[2]);p=a+t*(b-a)
                # 七毫米半径只收集孔边，不把外圈柱座边误当内径。
                if np.linalg.norm(p[:2]-[x,y])<7:points.append(p[:2])
    p=np.array(points);assert len(p)>0
    return (p.max(0)-p.min(0)).tolist()


def numeric():
    # 先核统一装车高度，再逐孔核承压台和不同深度的真实内径。
    base=world('integrated_base');coupon=world('mount_coupon');single=world('single_coupon')
    assert np.allclose(base.bounds,[[-116,-94,32],[128,94,155]],atol=.003)
    # 四孔都参与，不以单孔样片替代整组孔位确认。
    reads=[]
    for x in [-29,29]:
        for y in [-43,43]:
            # 承压台只在Z60..62，通孔中心全高为空，外牙不夹入十毫米梁厚。
            assert not COMMON.vertical_intervals(base,x,y,60,70)
            intervals=COMMON.vertical_intervals(base,x+2,y,59,71)
            assert any(abs(a-60)<.003 and abs(b-62)<.003 for a,b in intervals)
            row={'xy':[x,y]}
            for z,d in [(61,3.4),(63,9.6),(69.999,11.566885)]:
                diameter=ring(base,x,y,z);assert np.allclose(diameter,[d,d],atol=.003)
                compare=ring(coupon,x,y,z-60);assert np.allclose(compare,diameter,atol=.003)
                assert np.allclose(ring(single,0,0,z-60),diameter,atol=.003)
                row[str(z)]={'base':diameter,'four_coupon':compare}
            reads.append(row)
    # 正六角理论对角取较大值，覆盖图示5.2的近似，不反向缩小柱体。
    af=4.6;radius=af/(2*math.cos(math.pi/6));depth=5.2/(2*math.sin(math.radians(75)))+.08
    # 两条V法向包住全部正六角角向，最坏外接圆不应硬顶。
    gap_min=depth-radius/math.sin(math.radians(75));gap_max=depth-radius
    assert gap_min>0 and gap_max<.3
    old_d7_gap=7/(2*math.sin(math.radians(75)))+.08-radius/math.sin(math.radians(75))
    assert old_d7_gap>.6
    # 单边内轨移动按最坏方向减小侧隙和承托重叠，未假设外夹同步移动。
    # 完整双侧消隙与单侧首次触碰不同，还要求柱或衬片有相对移位空间。
    takeup=2*gap_max
    wall_gap=.3-takeup;bearing=1-takeup
    assert wall_gap>.06 and bearing>.76
    # 普通母、平垫按厚度上限；名义6毫米以外的有效牙长需实物量。
    thread_remainder=6-2-.55-2.4
    assert thread_remainder>=.5 and 5.0<2+.55+2.4+.5
    # 此面积只是假定平整柱端的理想承压几何，未换算PETG许用载荷。
    area=math.sqrt(3)/2*af**2-math.pi*1.7**2
    return {'mount_mesh_reads':reads,'floor_mm':2,'hole_pitch_mm':[58,86],'body_mm':60,'external_thread_nominal_mm':6,
        'post_AF_mm':af,'theoretical_corner_d_mm':2*radius,'label_corner_d_mm':5.2,
        'bearing_area_ideal_flat_end_mm2':area,'minimum_radial_flat_land_mm':2.3-1.7,
        'thread_beyond_max_full_nut_mm':thread_remainder,'minimum_effective_thread_for_extra_pitch_mm':5.45,
        'tool_budget_d_mm':8.6,'well_d_mm':9.6,'washer_OD_mm':7,'washer_well_radial_gap_mm':1.3,
        'D5p2_outer_fixed_nominal_gap_range_mm':[gap_min,gap_max],'D7_min_gap_mm':old_d7_gap,'D7_rejected_as_loose':True,
        'inner_first_contact_max_mm':gap_max,'ideal_two_sided_takeup_mm':takeup,'required_relative_post_or_liner_shift_mm':gap_max,
        'tray_worst_wall_gap_mm':wall_gap,'tray_worst_bearing_overlap_mm':bearing,
        'drop_start_lift_mm':40,'drop_min_start_world_Z_mm':68,'post_tip_world_Z_mm':66,'camera_min_Z_mm':float(world('camera_bracket').bounds[0,2])}


def check_contact(path,name):
    # 干涉体积取三角面积分绝对值，不依赖零体积面未定义的质心。
    positive=name.startswith('unsafe_')
    # 真阳性为空立即失败，正常案例若非空则逐点核声明的接触平面。
    if path is None:
        assert not positive;return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False);t=m.triangles
    volume=abs(float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6))
    if name=='change_outside':
        # STL十进制重写会形成微薄对称差，不能直接把非零数当成改梁，也不能只放宽体积。
        old=trimesh.load_mesh(ROOT.parent/'x2d_integrated_v9/integrated_base.stl',process=True)
        old.apply_transform([[0,1,0,-116],[-1,0,0,94],[0,0,1,32],[0,0,0,1]])
        report_path=ROOT/'outside_surface_review.json'
        previous=json.loads(report_path.read_text()) if report_path.exists() else {}
        matches=previous.get('residual_stl_sha256')==sha(path) and previous.get('old_base_sha256')==sha(ROOT.parent/'x2d_integrated_v9/integrated_base.stl') and previous.get('new_base_sha256')==sha(ROOT/'integrated_base.stl')
        # 只有残差、旧基线和新底座三份实际字节都相同才复用距离结果。
        if matches:maximum=previous['max_actual_old_surface_distance_mm'];count=previous['unique_sample_points']
        else:
            # 残差跨原三角形时，使用真实旧表面最近距离；逐块限制内存。
            points=np.unique(np.concatenate([t.reshape((-1,3)),t.mean(1),(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2]),axis=0)
            maximum=0.;count=len(points)
            for i in range(0,count,16):maximum=max(maximum,float(trimesh.proximity.closest_point_naive(old,points[i:i+16])[1].max()))
        # 保留原零点零零三毫米网格容差，普通干涉判据不跟着改变。
        assert maximum<.003,(name,volume,maximum)
        return {'empty':False,'rounding_residue_volume_mm3':volume,'surface_points_checked':count,'max_actual_old_surface_distance_mm':maximum,'within_existing_0p003mm_mesh_tolerance':True}
    if positive:assert volume>.01
    else:
        assert volume<1e-5,(name,volume,m.bounds.tolist())
        # 每类接触只允许自己的座面，不给整个柱座或夹子区域豁免。
        planes={'top':[60],'metal':[62],'tools':[62.55],'drop':[60],'liners':[32,42]}.get(name)
        assert planes is not None,(name,'unexpected nonempty result',m.bounds.tolist())
        assert np.min(abs(m.vertices[:,2,None]-np.array(planes)),axis=1).max()<.003
    return {'empty':False,'volume_mm3':volume,'bounds_mm':m.bounds.tolist(),'positive_control':positive}


def interfaces(numbers):
    # 两个过规格真阳性会产出正体积，确保检查不能无条件返回成功。
    # 输出缓存同时绑定最终三实际网格、源与探针；相同文件名不构成复用许可。
    bind={n:sha(ROOT/(n+'.stl')) for n in EXPORT}
    bind.update(source=sha(SOURCE),probe=sha(ROOT/'probe.scad'))
    key=hashlib.sha256(json.dumps(bind,sort_keys=True).encode()).hexdigest()
    temp=Path(tempfile.gettempdir())/'rober-m3-v11'/key;temp.mkdir(parents=True,exist_ok=True)
    # 临时网格仅为布尔恢复世界坐标，正式STL保持冻结。
    for name in ['integrated_base','camera_bracket','liner_m3_d5p2']:world(name).export(temp/(name+'.stl'))
    common=[f'actual_base="{(temp/"integrated_base.stl").as_posix()}"',f'actual_camera="{(temp/"camera_bracket.stl").as_posix()}"',f'actual_liner="{(temp/"liner_m3_d5p2.stl").as_posix()}"']
    cases=[(n,0) for n in ['top','metal','tools','drop','unsafe_stud','liners','pole_fit','unsafe_pole','camera_pole','camera_upper','camera_fov','change_outside']]
    cases += [(n,s*numbers['ideal_two_sided_takeup_mm']) for n in ['rail_tray','rail_outer'] for s in [-1,1]]
    def run(case):
        name,delta=case;label=name+'_'+str(round(delta,6));cache=temp/(label+'.json')
        # 缓存仅复用已过实体结果，反例每次仍核正体积，不接受空标记。
        if cache.exists():result=json.loads(cache.read_text())
        else:
            path=temp/(label+'.stl')
            # 同输入缓存已有实际残差输出时，只修复后处理，不重算整车布尔。
            if not(name=='change_outside' and path.exists()):path,log=cad(path,[*common,f'test="{name}"',f'rail_delta={delta}'],source=ROOT/'probe.scad',empty=True)
            result={'name':name,'rail_delta_mm':delta,**check_contact(path,name)}
            cache.write_text(json.dumps(result),encoding='utf8')
        if name.startswith('unsafe_'):assert not result['empty'] and result['volume_mm3']>.01
        print('PASS interface',label,flush=True);return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:result=list(pool.map(run,cases))
    return {'inputs':bind,'records':result}


def inherit_ports():
    # 旧夹轨、板托和插拔预算按已验函数继承，不重做不变的整车批次。
    # 全部后向端口、托盘、排针和收纳段继承V10函数，整体平移十毫米。
    v10=ROOT.parent/'x2d_port_access_v10';old=json.loads((v10/'verification.json').read_text())
    assert old['status']=='all_geometry_checks_passed'
    assert sha(v10/'port_access.scad')==old['inputs_sha256']['x2d_port_access_v10/port_access.scad']
    # 新孔座修改最低Z60，高于端口工具最高58.8；新增衬料远离|Y|<=27口区。
    assert 60>old['envelopes']['port_tool_upper_z_mm']+10
    assert 43-5.4>27
    assert 4.6/math.cos(math.pi/6)<7
    # 相机脚留车面且与后向口区有轴向分离；缩柱包络包含于原七毫米障碍。
    assert world('camera_bracket').bounds[0,0]>-52
    return {'source_V10_verification_sha256':sha(v10/'verification.json'),'V10_21_cases_inherited':True,'upper_translation_mm':[0,0,10],
        'port_tool_upper_world_Z_mm':58.8,'changed_seat_min_Z_mm':60,'new_liner_min_abs_Y_bound_mm':37.6,
        'old_post_circular_obstacle_d_mm':7,'new_post_corner_d_mm':4.6/math.cos(math.pi/6),
        'camera_kept_on_chassis':True,'scope':'same V10 upper functions; disjoint new material and reduced posts; physical plug/tool/cables still unmeasured'}


def inventory():
    # 新增的四母四垫与原螺钉组分开统计，避免重复安装历史顶件。
    # 用实际装配CSG回声统计，避免文档已改M3但模型还画旧母垫。
    from collections import Counter
    p=Path(tempfile.mkdtemp(prefix='v11-bom-'))/'inventory.csg'
    _,log=cad(p,['v11_view="assembly"','hardware_emit=true'])
    calls=Counter(__import__('re').findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
    old=json.loads((V7/'bom.json').read_text())['groups'];totals={'M3x16':0,'M3x30':0,'ordinary_M3_nuts':4,'M3_flat_washers_0p5':4,'existing_M3_standoffs':4}
    # 两个删除组应保持零，四柱新上母垫每种应恰好四个。
    assert calls['post_top_m3','nuts']==4 and calls['post_top_m3','washers']==4
    for row in old:
        skip=row['id'] in ['brace_top','lidar_feet']
        for kind in ['bolts','nuts','washers']:assert calls[row['id'],kind]==(0 if skip else row[kind]),(row['id'],kind)
        if not skip:
            totals[row['bolt_sku']]+=row['bolts'];totals['ordinary_M3_nuts']+=row['nuts'];totals['M3_flat_washers_0p5']+=row['washers']
    assert totals=={'M3x16':19,'M3x30':4,'ordinary_M3_nuts':31,'M3_flat_washers_0p5':30,'existing_M3_standoffs':4}
    return totals


def main():
    # 最终报告必须与九份实切及冻结件相同，任何重导出都要重切再验。
    # 几何和九种实切字节全部对应后才可标完成，数量与打包另外核对。
    sliced=json.loads((ROOT/'slicing.json').read_text())
    for name,row in EXPORT.items():assert row['sha256']==sha(ROOT/(name+'.stl'))==sliced['parts'][name]['record']['stl_sha256']
    n=numeric();contact=interfaces(n)
    save('verification.json',{'status':'M3_design_geometry_verified_physical_pending','source_sha256':sha(SOURCE),'script_sha256':sha(Path(__file__)),
        'exports':EXPORT,'numeric':n,'interfaces':contact,'ports':inherit_ports(),'installed_printed_entities':32,
        'hardware':inventory(),
        'lower_interface':'precondition: four actual posts already reliably fixed; no chassis thread/adapter proof',
        'physical_unknown':['effective 6mm thread and end chamfer','post tolerances and pitch','V-liner preload/rotation and tray fit','camera strap','PETG/creep/support removal','higher CG and vehicle stability']})
    print('PASS V11 9 meshes/slices, M3 seats/tool/drop, paired liners/rail travel, camera posts/FOV and V10 port inheritance',flush=True)


if __name__=='__main__':main()
