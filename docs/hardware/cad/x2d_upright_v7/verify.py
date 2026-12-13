"""v7四点承托、不可变接口与实体五金的前置核验。"""
# 旧运动数学只作为定义复用，本轮不冒称重新运行旧整套验证。
# 实际STL承压、相交和工具通道由后续导出/结构检查完成。
from collections import Counter
import argparse,csv,json,re,tempfile
from pathlib import Path
import numpy as np
from common import ROOT,BASE,SOURCE,DRIVE,OUT,OPENSCAD,sha,save,load,parameters,reuse_proof,scad


def require(p):
    # 既有斗、柱、执行器和PCB参数必须仍满足已审接口。
    old=load('v7_invariant_rules',BASE/'verify.py');old.require(p)
    # 后框仍为原坐标，新增鼻轨不会移动斗轴或相机的参考原点。
    assert p['frame_front']==87 and p['frame_rear']==-115
    # 原打印最小X为负一百一十六，外延上限由主床加双边余量决定。
    assert 120<=p['nose_front']<=130 and p['nose_front']+116+10<=256
    assert p['nose_root_x']<=75 and 87-p['nose_root_x']>=12
    assert p['nose_rail_width']>=16
    # 最短交叠和轨宽由几何守护承担，承载量仍需实际材料验证。
    # 两轨内缘与相机预算留实体间距，不能靠隐藏相机通过。
    inner=p['nose_half_span']-p['nose_rail_width']/2
    assert inner>=p['camera_width']/2+6
    assert p['nose_tie_bottom']>=55 and p['nose_tie_start']>=122
    assert p['lidar_foot_front_x']-p['lidar_foot_rear_x']>=20
    assert p['lidar_foot_rear_x']<p['lidar_center_x']<p['lidar_foot_front_x']
    assert p['lidar_foot_half_span']==p['nose_half_span']
    # 支架孔必须落在实轨中心，参数分离容易形成看似靠近却没有承托的脚。
    # 四毫米夹紧底板不改成十毫米厚脚，否则原十六毫米杆不足。
    assert p['lidar_foot_floor']==4
    assert p['lidar_bridge_bottom']>=p['camera_z']+p['camera_height']/2+6
    assert p['lidar_bridge_thickness']>=6 and p['lidar_post_wall']>=3
    assert p['lidar_post_x']==26 and p['lidar_post_y']==32
    # 工具从台边外侧垂直进入，矩形立边也不能侵入八毫米圆柱。
    assert p['lidar_foot_half_span']-4-43>=1
    assert p['lidar_foot_half_span']-4-35>=9
    return True


def inventory(exe,p):
    # BOM生成物和实体调用分别验证，避免只把同一表加两遍。
    data=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'))
    # 生成物与源BOM都检查，避免改表后忘记更新SCAD实际调用。
    tools=load('v7_bom_format',ROOT/'bom_tools.py')
    assert (ROOT/'fasteners.scad').read_text(encoding='utf-8')==tools.render_bom(data)
    assert len(data['sku'])==4
    records=[]
    with tempfile.TemporaryDirectory(prefix='v7-inventory-') as temporary:
        for error in [-1,0,1]:
            _,log=scad(exe,Path(temporary)/f'count_{error}.csg',['hardware_emit=true',f'bolt_error={error}'])
            counts=Counter(re.findall(r'BOM\|([^|]+)\|(bolts|nuts|washers)',log))
            # CSG保留全部模块调用回声，实体计数不依赖渲染遮挡。
            # 每个连接组均须和实际调用数量匹配，尤其雷达四脚。
            for group in data['groups']:
                for kind in ['bolts','nuts','washers']:
                    assert counts[(group['id'],kind)]==group[kind],(group['id'],kind,counts)
            positions={tuple(map(float,v)) for v in re.findall(r'LIDAR_POS\|([\d.]+)\|(-?[\d.]+)\|([\d.]+)',log)}
            # 坐标回声同时证明新增两颗没有叠在旧孔或同一排上。
            expected={(x,y,64.) for x in [96.,120.] for y in [-48.,48.]}
            assert positions==expected,positions
            # 组别的杆长按SCAD回声与公差表逐个核对。
            lengths={name:float(value) for name,value in re.findall(r'LENGTH\|([^|]+)\|([\d.]+)',log)}
            field='length_min' if error<0 else ('length_max' if error>0 else 'length')
            for group in data['groups']:
                assert abs(lengths[group['id']]-data['sku'][group['bolt_sku']][field])<1e-6
            records.append({'bolt_error':error,'foot_positions_mm':sorted(positions),'lengths_mm':lengths})
    totals={'M3x16':0,'M3x30':0,'M3_nut':0,'M3_washer':0}
    for group in data['groups']:
        # 采购种类从连接组求和，装机数量和推荐备件另外列出。
        totals[group['bolt_sku']]+=group['bolts']
        totals['M3_nut']+=group['nuts'];totals['M3_washer']+=group['washers']
    assert totals=={'M3x16':27,'M3x30':4,'M3_nut':35,'M3_washer':34}
    # 母顶固定在窝顶，薄母只改变底面，不能留夹紧空隙。
    extremes=[]
    for length in [15.65,16.35]:
        for washer in [.45,.55]:
            for nut in [2.15,2.4]:
                tip=64+washer-length;nut_top=52.9;nut_bottom=nut_top-nut
                extra=nut_bottom-tip
                # 露牙按完整螺母外端算，不能只穿过母顶就判为足牙。
                assert extra>=.5
                extremes.append({'length_mm':length,'washer_mm':washer,'nut_mm':nut,'nut_top_z':nut_top,'tip_z':tip,'beyond_full_nut_mm':extra})
    assert abs(min(x['beyond_full_nut_mm'] for x in extremes)-1.6)<1e-8
    # 推荐采购仅加原有备件数量，不新增头型或防松件种类。
    with (ROOT/'purchase.csv').open('w',encoding='utf-8',newline='') as output:
        writer=csv.writer(output);writer.writerow(['SKU','装机数量','建议采购数量'])
        for name,value in totals.items():writer.writerow([name,value,value+data['spares'][name]])
    return {'installed':totals,'new_SKUs':4,'model_counts_and_positions':records,'lidar_extremes':extremes,
            'M2p5_existing_nut_washer_each':4,'physical_preload_creep':'unknown'}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',default=OPENSCAD);args=parser.parse_args()
    start=sha(SOURCE);p=parameters();require(p)
    # 报告在本次实体回声前后保持同一源，防止并发编辑混入。
    # 旧两点布局必须被四点规则拒绝，不能靠BOM改数字冒充结构改变。
    old_points=[(81.,-22.),(81.,22.)]
    def four_points(points):
        assert len(set(points))==4
        assert len({v[0] for v in points})==2 and len({v[1] for v in points})==2
    try:four_points(old_points)
    except AssertionError:old_rejected=True
    else:raise AssertionError('旧两脚方案未被拒绝')
    four_points([(x,y) for x in [96.,120.] for y in [-48.,48.]])
    # 负例覆盖真实尺寸风险，旧全部运动矩阵保持继承证据边界。
    # 新失效输入围绕打印边界、短牙、相机和工具，不写镜像实现测试。
    rejected=[]
    for label,change in [('超主床',{'nose_front':132}),('单排脚',{'lidar_foot_front_x':96}),
                         ('桥压相机',{'lidar_bridge_bottom':60}),('轨压相机',{'nose_half_span':36}),
                         ('薄柱',{'lidar_post_wall':1.5}),('厚脚短杆',{'lidar_foot_floor':8})]:
        try:require(dict(p,**change))
        except AssertionError:rejected.append(label)
        else:raise AssertionError(label)
    proof=reuse_proof();stock=inventory(args.openscad,p)
    baseline=json.loads((BASE/'exports/verification.json').read_text(encoding='utf-8'))
    # 历史数学报告必须绑定历史源，不能只因旧JSON存在就信任。
    assert baseline['source_sha256']==proof['baseline_source_sha256']
    assert sha(SOURCE)==start
    # 源与依赖冻结后报告有效，后续改形必须重新运行受影响入口。
    report={'status':'parameter_and_BOM_verified','source_sha256':start,'drive_source_sha256':sha(DRIVE),
            'script_sha256':sha(Path(__file__)),'common_sha256':sha(ROOT/'common.py'),'parameters':p,
            'fasteners':stock,'manufacturing_reuse':proof,'old_two_points_rejected':old_rejected,
            'rejected_invalid':rejected,'inherited_kinematics_report_sha256':sha(BASE/'exports/verification.json'),
            'scope':'current parameters/BOM; inherited v6 motion mathematics unchanged; actual changed geometry is checked separately',
            'not_proven':['real lidar attachment/mass','PETG strength/preload/creep','N20 loaded operation','actual chassis CG/contact/500g stability']}
    save(OUT/'verification.json',report)
    # 前置通过只表示参数和BOM，实际网格与相交检查由后续命令独立给证据。
    print('PASS v7 parameters / actual 27x16+4x30+35 nuts+34 washers / 4 positions / 8 fastener extremes / 6 invalid / 30-part reuse definitions')


if __name__=='__main__':main()
