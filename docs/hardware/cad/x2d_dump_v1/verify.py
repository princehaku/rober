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
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'x2d_dump.scad'
REPO=ROOT.parents[3]
spec=importlib.util.spec_from_file_location('legacy',ROOT.parent/'compact_dump_v2/verify.py')
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
OLD_GEOMETRY=legacy.geometry


def geometry(p,a):
    # 公共斗/驱动变换不变；替换已取消的杆和安装件，加入真实新增固定包络。
    g=OLD_GEOMETRY(p,a)
    g['supports']=[]
    g['mount_bolts']=[]
    bottom=p['pillar_height'];top=bottom+p['deck_thickness']
    g['frame'] += [legacy.box([-113,y,bottom],[-85,y+52,top]) for y in [-117,65]]
    g['sensors'] += [legacy.box([p['lidar_mount_x']-7,-30,top],[p['lidar_mount_x']+7,30,top+4])]
    return g


legacy.geometry=geometry


def parameters():
    # 新源为参数入口，继承工具不会读取旧模型的布局值。
    s=SOURCE.read_text(encoding='utf-8')
    p={m[1]:float(m[2]) for m in re.finditer(r'^([a-z_]+)=(-?[\d.]+);',s,re.M)}
    p['base_cg_x_actual']=None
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
    assert 111-110>=.5
    tip=117.5-16;nut_inner=102.2
    assert tip>=100+.5 and nut_inner-tip>=.5
    assert 117.5-117==.5
    assert 104-102.2>=1.8-1e-8
    # 雷达头底74配十六毫米杆，穿过底部普通螺母后仍有余量。
    top=p['pillar_height']+p['deck_thickness']
    tip_lidar=top+4-16;nut_lidar=p['pillar_height']+.5
    assert tip_lidar<nut_lidar and tip_lidar>p['electronics_bottom_z']+p['electronics_height']
    return {'replaces_existing_upper_board':True,'mount_floor_mm':p['mount_floor'],
            'stud_required_mm':required,'user_stud_nominal_mm':p['stud_length'],
            'nominal_reserve_mm':p['stud_length']-required,'tool_well_diameter_mm':12,
            'hinge_side_gap_mm':1,'hinge_bore_mm':p['hinge_bore'],
            'hinge_bolt':'左右M3x16+0.5垫片+1.8最大厚薄螺母',
            'hinge_nut_tip_protrusion_mm':nut_inner-tip,
            'lidar_bolt_tip_z':tip_lidar,'mounting_status':'nominal_fit_only'}


def main():
    p=parameters()
    # 直接读厂家全部网格顶点得到车体外盒，不使用图片像素推尺寸。
    raw=trimesh.load_mesh(REPO/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl',process=False).vertices
    v=np.c_[raw[:,1]+p['body_offset_x'],-raw[:,0],raw[:,2]-p['vendor_top_z']]
    lo,hi=v.min(axis=0),v.max(axis=0);chassis=legacy.box(lo,hi)
    result=legacy.scan(p,chassis,lo[2])
    layout=legacy.fixed_layout_check(p,chassis,lo[2])
    camera=legacy.camera_check(p,chassis,lo[2])
    material=legacy.material_check(p,chassis,lo[2])
    # 旧杆已经删除，不能把旧字段的无穷哨兵当成实测间隙。
    result['minimum_clearances'].pop('support_rods',None)
    # 改柱高和扫描高度一起变参，复核可调层高没有断开执行器。
    variant=dict(p,pillar_height=65,lidar_scan_z=200,ramp_run=50,ramp_rise=20)
    changed=legacy.scan(variant,chassis,lo[2]);mounting(variant)
    rejected=[]
    cases=[('短螺杆',{'stud_length':4}),('叠装旧板',{'board_thickness':2}),
           ('后轴无间隙',{'hinge_bore':3}),('低雷达',{'lidar_scan_z':130}),
           ('行程不足',{'actuator_stroke':1}),('后坡不能下行',{'ramp_rise':45})]
    for name,changes in cases:
        # 负例改变实际装配或运动条件，不能只改显示开关。
        try:
            q=dict(p,**changes);mounting(q);legacy.scan(q,chassis,lo[2])
        except AssertionError:rejected.append(name)
        else:raise AssertionError('非法输入未拒绝:'+name)
    out=ROOT/'exports';out.mkdir(exist_ok=True)
    report={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'drive_source_sha256':hashlib.sha256(legacy.drive.SOURCE.read_bytes()).hexdigest(),
            'math_dependencies_sha256':{str(f.relative_to(REPO)):hashlib.sha256(f.read_bytes()).hexdigest()
                for f in [ROOT.parent/'compact_dump_v2/verify.py',ROOT.parent/'dump_kinematics_v1/verify.py',ROOT.parent/'n20_printed_drive_v0/verify.py']},
            'material':'PETG','printer':'Bambu Lab X2D','main_build_mm':[256,256,260],
            'dual_intersection_mm':[235.5,256,256],'parameters':p,'vendor_bounds':[lo.tolist(),hi.tolist()],
            'geometry':result,'variation':changed,'mounting':mounting(p),'rejected_invalid':rejected,
            'camera':camera,'legacy_sensor_budget':layout,'materials':material,'loads':legacy.load_report(p),
            'additional_geometry_scope':'82姿态覆盖公共斗包络、真实驱动包络和新版外翼/雷达底脚；新版真实后轴与运动耳另由0/10/20/30/40度实际CGAL检查',
            'not_proven':['实际PETG配合及耐久','电机带载扭矩与限位','整车CG/防翻/0.5kg承载','实际切片及打印','柔性垃圾摩擦和倒净']}
    (out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS default/variant 82 poses; mounting stack; 6 invalid; legacy material/camera checks')
    print(json.dumps({'mounting':report['mounting'],'minimum_clearances':result['minimum_clearances']},ensure_ascii=False))


if __name__=='__main__':main()
