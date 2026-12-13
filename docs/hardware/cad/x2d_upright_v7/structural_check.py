"""从v7交付STL核承托、真实截面、逆打印坐标及条件力矩。"""
# 几何指标不赋予未知PETG许用强度，也不认证整车防翻。
# 截面积分沿用冻结数学定义，实际网格始终从本轮路径读取。
from pathlib import Path
import json
import numpy as np
from common import ROOT,BASE,SOURCE,DRIVE,OUT,sha,save,load,parameters,world_mesh,vertical_intervals,frozen_inputs


def has_interval(intervals,lo,hi,tol=.003):
    # 区间可能由接触面并成一段，包含关系比固定端点个数可靠。
    return any(a<=lo+tol and b>=hi-tol for a,b in intervals)


def main():
    p=parameters();records=json.loads((OUT/'mesh_check.json').read_text(encoding='utf-8'))
    # 源字节变化会中断结构证据，禁止用旧剖面支持新制造源。
    assert records['source_sha256']==sha(SOURCE)
    # 基线模块只读加载，含已审的三十五实体装配变换。
    old=load('v7_old_structural_math',BASE/'structural_check.py');math=old.OLD
    base,post=world_mesh('base'),world_mesh('lidar_bracket')
    # 基线仍沿自己的R0反变换，不能把v7的新制造旋转套给历史件。
    assert np.allclose(old.FIXED['base'].bounds,[[-116,-94,50],[87,94,96]],atol=.003)
    for y in [-22,22]:assert not vertical_intervals(old.FIXED['base'],81,y,50,60)
    assert np.allclose(base.bounds,[[-116,-94,50],[128,94,96]],atol=.003)
    assert np.allclose(post.bounds,[[80,-56,60],[150,56,145]],atol=.003)
    # 实测native_min逆回世界后，四孔中心必须为空、孔周同时有承压材料。
    witnesses=[];old_failed=0
    for x in [96,120]:
        # 四个孔都独立探测，前排正确不能掩盖后排悬空。
        for y in [-48,48]:
            assert not vertical_intervals(base,x,y,50,60)
            assert not vertical_intervals(post,x,y,60,64)
            rings=[]
            # 四向承压射线离开孔和六角母窝，读取实际剩余叠层。
            for dx,dy in [(2.5,0),(-2.5,0),(0,2.5),(0,-2.5)]:
                a=vertical_intervals(base,x+dx,y+dy,49,61)
                b=vertical_intervals(post,x+dx,y+dy,59,65)
                assert has_interval(a,52.9,60) and has_interval(b,60,64),(x,y,dx,dy,a,b)
                if not has_interval(vertical_intervals(old.FIXED['base'],x+dx,y+dy,49,61),52.9,60):old_failed+=1
                rings.append({'offset_mm':[dx,dy],'base_solid_z':a,'foot_solid_z':b})
            witnesses.append({'hole_mm':[x,y],'bearing_plane_z':60,'ring_probes':rings})
    assert old_failed==16
    # 历史底座确实不支持这组孔，所以反例有实际几何差异。
    # 桥下间隙和前横连位置均由真实网格射线读取。
    bridge=vertical_intervals(post,115,30,59,80);tie=vertical_intervals(base,125,0,45,65)
    assert np.allclose(bridge,[[66,72]],atol=.003)
    assert np.allclose(tie,[[55,60]],atol=.003)
    assert not vertical_intervals(post,115,0,60,140)
    # 两轨在旧梁交界处须连续，避开四孔后取不被孔打断的穿线。
    root_paths=[]
    # 射线穿过交叠根部和整个延长轨，中途断开会分成多个区间。
    for y in [-43.5,43.5]:
        hits=math.ray_axis(base,0,[0,y,56]);ranges=list(zip(hits[::2],hits[1::2]))
        assert any(a<=75.003 and b>=127.997 for a,b in ranges),(y,hits)
        root_paths.append({'y':y,'z':56,'solid_x_intervals':[[float(a),float(b)] for a,b in ranges]})
    # 关键旧根裁取同一局部，新增前段不能虚增后根的截面。
    selectors={'lower_root':(2,64.1,lambda v:6<v[:,1].mean()<11 and -70<v[:,0].mean()<-30),
               'rear_root':(2,61.5,lambda v:87<v[:,1].mean()<95),
               'main_rails_at_minus75':(0,-75.25,lambda v:True)}
    guards={}
    # 旧后轴根、薄台和原轨分别守护，前部增料不能抵偿这些位置削弱。
    for name,(axis,value,selector) in selectors.items():
        before=math.section(old.FIXED['base'],axis,value,selector)
        after=math.section(base,axis,value,selector)
        for key in ['area_mm2','I_first_coordinate_mm4','I_second_coordinate_mm4','S_first_coordinate_min_mm3','S_second_coordinate_min_mm3']:
            assert np.isclose(before[key],after[key],rtol=2e-5,atol=.002),(name,key,before[key],after[key])
        guards[name]={'v6':before,'v7':after,'same_local_geometry':True}
    # 所有新截面均包含真实孔、通口和两侧路径，分别记录每条轨。
    rails={}
    # 轴孔中心和两侧邻面均截取，最小净截面通常在母窝附近。
    for x in [86.1,87.1,95.9,96,108,119.9,120,123.1,127.8]:
        rails[str(x)]={'pair':math.section(base,0,x)}
        # X剖面的二维坐标为Y/Z；横连处已合成整体，不伪造独立轨。
        if 87<x<122:
            rails[str(x)].update(positive_rail=math.section(base,0,x,lambda v:v[:,0].mean()>35),
                                  negative_rail=math.section(base,0,x,lambda v:v[:,0].mean()<-35))
    # 横向立边在桥下短跨传力，不能只展示上方较粗的箱柱。
    levels=[63.9,64.1,65.9,66.1,71.9,72.1,72.3,80,100,130,137.9,138.1,142.1]
    post_sections={str(z):math.section(post,2,z) for z in levels}
    # 在正交叠前后增加剖面，避免只看健康柱段而漏掉接头。
    # 健康柱段应为26×32减20×26的闭环，剖切须实测312面积。
    for z in [72.3,80,100,130,137.9]:
        assert abs(post_sections[str(z)]['area_mm2']-312)<.004
        assert post_sections[str(z)]['loops']==2
    # 两种方向的竖向切面单列，离散路径不冒充完整闭口梁认证。
    bridge_sections={}
    for axis,value in [(0,103.1),(0,115),(0,126.9),(1,0),(1,15),(1,30),(1,41.5)]:
        bridge_sections[f'{axis}:{value}']=math.section(post,axis,value)
    # 局部净截面不把高处平台和另一条立边算成已共同受力的一根梁。
    local_members={'one_riser_z64p1':math.section(post,2,64.1,lambda v:v[:,1].mean()>0),
                   'one_bridge_span_y30':math.section(post,1,30,lambda v:65.9<v[:,1].mean()<72.1)}
    assert abs(local_members['one_riser_z64p1']['area_mm2']-78)<.003
    assert abs(local_members['one_bridge_span_y30']['area_mm2']-156)<.003
    old_post={str(z):math.section(old.FIXED['lidar_bracket'],2,z) for z in [64.1,80,100,130]}
    # 同高旧剖面作为形状比较，不把不同传力路径的惯性矩直接当承载倍率。
    # 三十五实体只替换两个固定件，其他三十三实体沿原装配刚变换。
    assemblies={};before_after={}
    for angle in [0,40]:
        previous=old.installed(angle);entities=[]
        for entity in previous['entities']:
            row=dict(entity)
            if row['name'] in ['base','lidar_bracket']:
                mesh=base if row['name']=='base' else post
                row.update(volume_mm3=float(mesh.volume),cg_mm=mesh.center_mass.tolist())
            entities.append(row)
        assert len(entities)==35
        total=sum(v['volume_mm3'] for v in entities)
        # 统一体积权重没有使用填充率猜重量，设备和垃圾也不偷偷按零重验证。
        cg=sum(v['volume_mm3']*np.array(v['cg_mm']) for v in entities)/total
        assemblies[str(angle)]={'entities':entities,'volume_mm3':total,'uniform_volume_geometric_cg_mm':cg.tolist(),'actual_mass_kg':None}
        before_after[str(angle)]={'v6_geometric_cg_mm':previous['uniform_volume_geometric_cg_mm'],'v7_geometric_cg_mm':cg.tolist()}
    # 位于柱轴的雷达重力仍对四孔组中点有七毫米偏心。
    gravity=9.80665
    # 水平惯性力臂保持一百零五毫米，缩小重力偏心不会消除高位晃动。
    unit_load={'old_device_gravity_Nm_per_kg':gravity*.034,'v7_device_gravity_Nm_per_kg':gravity*.007,
               'group_midpoint_x_mm':108,'device_axis_x_mm':115,'fore_aft_rows_mm':[96,120],
               'fore_aft_pitch_mm':24,'transverse_pitch_mm':96,'height_mm':105,
               'horizontal_force_Nm_per_N':.105,'not_a_safe_acceleration_or_capacity_limit':True}
    # 原货物内力守恒定义和杆位未变，此处仅保留其原证据引用。
    report={'status':'actual_v7_mesh_sections_verified','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE),
            'script_sha256':sha(Path(__file__)),'mesh_records_sha256':sha(OUT/'mesh_check.json'),
            'world_bounds_mm':{'base':base.bounds.tolist(),'lidar_bracket':post.bounds.tolist()},
            'baseline_world_guard':{'base_bounds_mm':old.FIXED['base'].bounds.tolist(),'old_holes_x81_y22_empty':True,'rotation_about_bed_Z_deg':0},
            'four_bearing_witnesses':witnesses,'old_base_missing_new_ring_witnesses':old_failed,
            'bridge_solid_z':bridge,'tie_solid_z':tie,'camera_top_to_bridge_mm':6,'root_continuity_rays':root_paths,
            'old_critical_sections':guards,'rail_sections':rails,'post_horizontal_sections':post_sections,
            'bridge_vertical_sections':bridge_sections,'v6_post_comparison':old_post,'unit_device_load':unit_load,
            'local_separate_load_paths':local_members,
            'installed_geometric_weights':assemblies,'geometric_cg_change':before_after,
            'v6_cargo_statics_reference_sha256':sha(BASE/'exports/structural_check.json'),
            'not_proven':['PETG effective sliced stiffness/strength/creep','racking and joint preload','real lidar mass/retention',
                          'N20 loaded force/power-off holding','real chassis mass distribution/contact and 500g stability'],
            'section_interpretation':'loops may include holes or separated paths; pair I/S is nominal geometric data, not independently proven composite stiffness'}
    frozen_inputs();save(OUT/'structural_check.json',report)
    # 最终报告仍将真实载荷、PETG性能和预紧列为未知，几何通过只覆盖本轮计算。
    print('PASS world transforms /4 through holes /16 bearing rings /old scheme rejected /bridge+rails continuity /real sections /35 geometric entities')
    print(json.dumps({'volume_v7_mm3':assemblies['0']['volume_mm3'],'cg_v7':assemblies['0']['uniform_volume_geometric_cg_mm']},ensure_ascii=False))


if __name__=='__main__':main()
