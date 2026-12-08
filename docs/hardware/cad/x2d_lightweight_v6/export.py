# 依赖指纹变化的零件必须重建，不能只核旧网格文件名。
# 未变网格仍重新读取闭合体、床范围和哈希，复用不会降低验收。
# 新增填齿负例必须有正体积，确认齿面差集检查确实会抓错。
# 临时哈希表只复用依赖指纹与字节都相同的已验网格。
# 输入齿轮改变不会逼迫重建无关主件，改变壳模块则壳件必重导。
# 本次只重做两件改形邻接，旧七十七接口保留原证据及依赖证明。
# 驱动及底座制造定义未变，以原字节和依赖证明复用。
# 三十类未改网格复用，只有斗与雷达架两件重新导出。
# 后轴同时查杆长两端和垫片两端，普通母不能由薄母替代。
# 滑块以填实外形检查新壳，避免借牙形空洞掩盖壳体穿透。
# 夹盖与下壳的全圈空间使用保守扫掠包络，另核头母接触。
# 零体积接触必须限定具体平面，打印接口整体不被豁免。
# 夹轴下移后的局部底座避让只作用于非耳根前角。
# 真实工具井与母窝均有外部开口，装配图不画封闭捕获腔。
# 采购图读取同一BOM，备用数量不会混入装车实体数量。
# 驱动爆炸图采用完整视野，不能截掉上下端再称完整展示。
# 夹轴特写显示独立压盖和同款螺钉，无法以过盈声明替代结构。
# 打印止推片与金属M3平垫不同，包内名称和采购说明分开。
# 全部交付件归零后再读取床范围，禁止缩放来满足机器行程。
# 没有实际PETG和电机测试时，ZIP只作为试装输入，不提升载荷保证。
"""导出X2D整件模型、复用驱动和绑定验证证据。"""
# 只有新整件需要重新生成，旧N20内部件按原文件字节复用。
# 各件使用实际三角网格尺寸，不能只看参数估计能否上床。
# 统一将打印朝向的网格归零，避免隐藏的负坐标导致误摆放。
# 主喷嘴和双喷嘴交集分别验算，并给五毫米裙边预算。
# 实际后轴耳不是理想杆线，必须检查三维布尔。
# 面接触限定本版套端和普通母承压面，不豁免实体穿透。
# 源文件在导出前冻结，任何字节变化都使当前批次失效。
# 切片由独立脚本消费同一STL，支撑估计不当作实际可拆认证。
# 图片只表达装配关系，不能代替公差和强度实测。
# 全部输出打包时按清单校验，禁止混入历史安装座和调试网格。
# 旧文件复制前核哈希，材料变更不会自动改变导出的名义几何。
# 小试片与功能件在清单中分名，数量另由README给出。
# 垫片需要两片，ZIP只保存一份模型避免文件名混淆。
# 内外耳的接触面限定在对应横向端面，不接受任意零体积网格。
# 三维相交负值也属于错误，使用绝对体积避免法向掩盖穿透。
# 允许打印床面旋转九十度，不允许缩放零件来满足范围。
# 五毫米裙边属于设计余量，实际切片还要确认支撑底座。
# 每个新的功能零件必须为单一连通体，不能靠一起摆放冒充一体。
# 相机与雷达外形只在装配显示，不进入打印件文件。
# 厂家车体只作参照，也不会打包成需要打印的大模型。
# 文件压缩只是交付便利，解压后的STL仍按毫米导入。
# 不在本脚本使用厂商账号或远程打印接口。
# 源与依赖在导出前核验，后续再次检查源未变。
# 输出网格归零后重新读取，尺寸检查针对交付文件本身。
# 正常标准件端面接触只在窄平面判断，不直接忽略后轴区。
# 动画去回使用相同几何状态，避免轴杆脱开后仍假装运动。
# 打印件摆放图只供识别，不代表这些零件同盘切片通过。
# 材料参数由实际PETG预设控制，模型不会猜最佳喷嘴温度。
# 原版与新版采用同一几何坐标系和相机距离。
# 对比图的尺寸标签不使用透视图像像素测量。
# 一体斗归零后需要逆旋转，不能将打印Z质心当装车高度。
# 底座的Y归零偏移随后轴内收而变化，必须从实际网格读取。
# 雷达架支承增厚可能增加体积，按结果如实比较。
# 备选衬片与试片虽然在ZIP里，也不当装车重量计算。
# 两止推片分别位于固定轴肩两侧，不漏算第二片。
# 驱动电机是外购标准件，不混入打印体积统计。
# 夹盖坐标以参考正侧柱为中心，装配时按两侧两侧实例统计。
# 衬片的端肩和定位键都属于真实网格体积。
# 保留全部数字和模型哈希，使对比图可回查来源。
from pathlib import Path
import argparse
import inspect
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
import numpy as np
import trimesh
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'lightweight_dump.scad'
DRIVE_SOURCE=ROOT/'drive_v6.scad'
OUT=ROOT/'exports'
BASELINE=ROOT.parent/'x2d_structural_v5'
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon','side_frame_right','side_frame_left','carrier_right','carrier_left','board_tray','board_clip','brace_coupon']+[f'liner_d{i}' for i in range(4,9)]+['rear_barrel','rear_nut_cap','lower_sleeve','upper_sleeve']
PARAMS={}
DRIVE_NEW=['lower_shell','upper_shell','slider','input_gear','shaft_cap','shaft_coupon']
DRIVE=['screw','washer','thread_coupon','male_coupon']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(exe,path,defs=(),allow_empty=False,source=SOURCE):
    # 参数列表直接交给进程，避免shell重新解释模型表达式。
    args=[exe,'-o',str(path),'--imgsize=1200,900','--colorscheme=Tomorrow']
    for d in defs:args+=['-D',d]
    r=subprocess.run(args+[str(source)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    log=r.stdout+r.stderr
    if allow_empty and 'Current top level object is empty' in log:return None
    assert r.returncode==0 and 'ERROR:' not in log,log
    assert path.exists() and path.stat().st_size>0
    return path


def components(mesh):
    # 本地未安装可选图依赖，用面邻接并查集合并功能体。
    parent=list(range(len(mesh.faces)))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b in mesh.face_adjacency:
        x,y=find(int(a)),find(int(b))
        if x!=y:parent[y]=x
    return len({find(i) for i in range(len(parent))})


def mesh_record(path,normalize=False):
    # 网格归零是刚性平移，不改变孔径、螺距或零件尺寸。
    mesh=trimesh.load_mesh(path,process=True)
    original_min=mesh.bounds[0].copy()
    assert mesh.is_watertight and mesh.is_volume and mesh.volume>0,path.name
    assert components(mesh)==1,(path.name,'存在断开实体')
    if normalize:
        mesh.apply_translation(-mesh.bounds[0]);mesh.export(path)
        mesh=trimesh.load_mesh(path,process=True)
    assert abs(mesh.bounds[0,2])<.003,path.name
    e=mesh.extents
    assert e[0]+10<=256 and e[1]+10<=256 and e[2]<=260,(path.name,e)
    # 允许绕床面转九十度后适应更窄的双喷嘴交集。
    dual=(min(e[0],e[1])+10<=235.5 and max(e[0],e[1])+10<=256 and e[2]<=256)
    transform=None
    return {'native_print_min_mm':original_min.tolist(),'print_to_assembly_matrix':None if transform is None else transform.tolist(),'center_mass_print_mm':mesh.center_mass.tolist(),'center_mass_world_mm':None if transform is None else (transform[:3,:3]@mesh.center_mass+transform[:3,3]).tolist(),'sha256':sha(path),'extents_mm':e.tolist(),'bounds_mm':mesh.bounds.tolist(),
            'volume_mm3':float(mesh.volume),'watertight':True,'connected_components':1,
            'main_nozzle_brim5_fits':True,'dual_intersection_brim5_fits_rotatable':bool(dual)}




def contact_record(path,kind,angle=0,gap=13):
    # 零体积面必须落在该接口的窄承压面，不给予整块耳座豁免。
    if path is None:return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False)
    if len(m.vertices)==0:return {'empty':True,'volume_mm3':0}
    assert abs(m.volume)<1e-5,(kind,'实体穿透',m.volume,m.bounds.tolist())
    v=m.vertices;ys=abs(v[:,1]);planes=None
    if kind=='motion_intersection':
        if angle==0:
            assert np.all(abs(v[:,2]-87)<.002) and v[:,0].min()>=29.999 and v[:,0].max()<=42.001
            assert np.all((ys>=58.999)&(ys<=71.001))
        else:
            z=87-14*np.sin(np.radians(40))-10*np.cos(np.radians(40))
            assert angle==40 and np.all(abs(v[:,2]-z)<.002) and np.all((ys>=78.999)&(ys<=85.001))
        return {'empty':False,'volume_mm3':float(m.volume),'bounds':m.bounds.tolist(),'contact':'specific front rests or max-angle stop'}
    table={'rear_pair_intersection':[78.75],'rear_fixed_intersection':[-94,-88,88,94],
      'hinge_sleeve_fork_intersection':[-gap/2,gap/2],
      'lower_fixed_hardware_intersection':[-10.5,-6.5,6.5,10.5],
      'upper_fixed_hardware_intersection':[-11.5,-7.5,7.5,11.5],
      'rear_cap_washer_insertion':[74.45],'rear_cap_nut_insertion':[73.9],
      'hinge_washer_insertion':[gap/2+4],
      'shell_nut_insertion':[-5.5],'shell_fastener_intersection':[-5.5,5.5],
      'clamp_fastener_intersection':[-3.1,6.3]}
    if kind in table:
        planes=table[kind];assert np.all(np.min(abs(v[:,1,None]-np.array(planes)[None,:]),axis=1)<.002),(kind,m.bounds.tolist())
        return {'empty':False,'volume_mm3':float(m.volume),'contact_y_mm':planes,'bounds':m.bounds.tolist()}
    if kind=='board_bottom_intersection':
        assert np.all(abs(ys-23.5)<.002);planes=['absY23.5']
    elif kind=='carrier_liner_intersection':
        assert np.all(np.minimum(abs(v[:,2]-22),abs(v[:,2]-32))<.002);planes=['Z22/32']
    elif kind=='board_fastener_intersection':
        assert np.all(np.minimum(abs(v[:,2]-33),abs(v[:,2]-21.1))<.002);planes=['Z21.1/33']
    elif kind in ['board_support_intersection','clip_pcb_intersection']:
        z=PARAMS['pcb_bottom']+(PARAMS['pcb_thickness'] if kind=='clip_pcb_intersection' else 0)
        assert np.all(abs(v[:,2]-z)<.002);planes=[z]
    elif kind=='lock_interface_intersection':
        assert np.all(np.minimum(abs(ys-44.5),abs(ys-33.9))<.002);planes=['absY33.9/44.5']
    elif kind=='bucket_vertical_insertion':
        assert np.all(abs(v[:,2]-87)<.002);planes=['front rest Z87']
    else:raise AssertionError((kind,'预期Empty却有非指定面',m.bounds.tolist()))
    return {'empty':False,'volume_mm3':float(m.volume),'contact_planes':planes,'bounds':m.bounds.tolist()}


def actual_checks(exe):
    # 只重做改形邻接，旧套帽/驱动内部等由原证据与逐模块字节证明保留。
    records=[];checkpoint=OUT/'contact_check.json'
    previous=json.loads(checkpoint.read_text(encoding='utf-8')).get('records',[]) if checkpoint.exists() else []
    cached={x['evidence_key']:x for x in previous}
    with tempfile.TemporaryDirectory(prefix='v6-contact-') as tmp:
        def check(kind,angle=0,tool=False,positive=False,defs=()):
            src=ROOT/'tool_probe.scad' if tool else SOURCE
            key=hashlib.sha256((sha(SOURCE)+sha(DRIVE_SOURCE)+sha(ROOT/'joints.scad')+sha(src)+str([kind,angle,positive,list(defs)])+inspect.getsource(contact_record)).encode()).hexdigest()
            if key in cached:
                records.append(cached[key]);print('REUSE v6 actual contact',kind,angle,flush=True);return
            entry=['part="none"',f'probe="{kind}"'] if tool else [f'part="{kind}"']
            path=run(exe,Path(tmp)/(str(len(records))+'.stl'),[*entry,f'dump_angle={angle}',*defs],True,src)
            if positive:
                assert path is not None,kind
                mesh=trimesh.load_mesh(path,process=True);assert mesh.volume>.01
                result={'expected_positive_control_mm3':float(mesh.volume),'bounds':mesh.bounds.tolist()}
            else:result=contact_record(path,kind,angle)
            records.append({'kind':kind,'angle':angle,'definitions':list(defs),'evidence_key':key,'evidence_origin':'actual_v6_CGAL',**result})
            # 任一失败只留下进行中记录，不能把部分成功标成完整通过。
            checkpoint.write_text(json.dumps({'status':'in_progress','records':records},ensure_ascii=False,indent=2),encoding='utf-8')
            print('PASS v6 CGAL',kind,angle,result.get('volume_mm3',result.get('expected_positive_control_mm3')),flush=True)
        for angle in [0,20,40]:
            check('motion_intersection',angle)
            check('rear_hardware_intersection',angle)
            check('lidar_intersection',angle)
            check('upper_fixed_hardware_intersection',angle)
            check('all_drive_external',angle,tool=True)
            # 虚拟零点五毫米下方空片检验帽翼到驱动的制造余量，不只查无相交。
            check('cap_clearance',angle,tool=True)
        check('bucket_vertical_insertion',tool=True)
        # 两个修前控制必须抓到穿插/制造余量不足，保护岛不能掩盖旧错。
        check('unsafe_floor_rib_intersection',tool=True,positive=True)
        check('unsafe_cap_clearance',tool=True,positive=True)
        check('unsafe_central_hat_intersection',tool=True,positive=True)
    report={'status':'complete','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE_SOURCE),
      'tool_probe_sha256':sha(ROOT/'tool_probe.scad'),'joints_sha256':sha(ROOT/'joints.scad'),'records':records,
      'unchanged_interfaces_baseline_report_sha256':sha(BASELINE/'exports/contact_check.json'),
      'scope':'changed bucket/lidar and neighbours; original 77 interface records remain v5 evidence, not relabelled as v6 reruns'}
    checkpoint.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');return records


def images(exe):
    # 三个姿态保持同相机，新增导流沿和轴尾都须留在画面内。
    for angle,name in [(0,'transport'),(20,'mid'),(40,'dump')]:
        run(exe,OUT/(name+'.png'),[f'dump_angle={angle}','$vpt=[-15,0,60]','$vpd=1050'])
    for scene,name in [('structure','structure_detail'),('rear','rear_detail'),('joint','hinge_exploded'),('bucket_under','material_detail')]:
        view={'structure':['$vpt=[-15,0,54]','$vpd=850'],'rear':['$vpt=[-103,80,72]','$vpd=250'],'joint':['$vpt=[5,-5,10]','$vpd=300'],'bucket_under':['$vpt=[80,0,-20]','$vpd=660','$vpr=[62,0,40]']}[scene]
        run(exe,OUT/(name+'.png'),['part="none"',f'scene="{scene}"',*view],source=ROOT/'views.scad')
    run(exe,OUT/'board_detail.png',['part="board_detail"','show_wires=false'])
    run(exe,OUT/'parts.png',['part="parts_layout"','$vpt=[300,170,70]','$vpd=1900','$vpr=[50,0,30]'])
    run(exe,OUT/'drive_exploded.png',['exploded=true','$vpt=[8,0,52]','$vpd=460'],source=DRIVE_SOURCE)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',31)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
    note=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
    # 留白审计针对未加字原图，标题不能掩盖模型边缘被裁。
    image_audit={}
    for name in ['transport','mid','dump','structure_detail','rear_detail','hinge_exploded','board_detail','parts','drive_exploded','material_detail']:
        f=OUT/(name+'.png');im=Image.open(f).convert('RGB');pixels=np.array(im)
        mask=np.max(abs(pixels.astype(int)-pixels[0,0].astype(int)),axis=2)>25
        yy,xx=np.where(mask);assert len(xx)>100
        bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
        assert min(bounds[0],bounds[1],im.width-1-bounds[2],im.height-1-bounds[3])>=8,(name,bounds)
        image_audit[name]={'model_bounds_px':bounds,'not_clipped_by_canvas':True}
    # 中文图注标明分解/局部展示与真实装配次序，免误把位置当工作状态。
    titles={
      'material_detail':('斗外肋 / 连续宽翼横筋 / 连续顶沿','装载面保持原Z3，结构比较分竖向和横向；PETG实际强度待实物。'),
      'structure_detail':('真实YZ三角肋 / 18mm宽根 / 8.6mm短牙工具井','套筒预算Ø8×20；台厚1.6保持，铜柱及打印预紧仍需实配。'),
      'rear_detail':('后轴开顶键座 / Ø8定距筒＋可拆键合帽','先装套与帽、整斗上装，再穿M3×30与双普通母；活动耳轴向各留0.25。'),
      'hinge_exploded':('上下铰定距套 / 同M3×30＋双普通母','图为沿轴分解；套先穿动眼后同入固定叉，拧紧绕过活动眼。'),
      'board_detail':('Orange Pi Zero 3 仍为50×55mm小板','主托主体60×72、含耳64×75；原接口和底部SD通道保持，外形为预算。'),
      'drive_exploded':('N20打印执行器 / 加宽叉根及合壳螺柱','有效母牙14mm、行程29.365mm；3V60RPM持续扭矩和保持能力仍未知。'),
      'parts':('X2D PETG 一体主件 / 套与帽另见轴套分解图','完整32类STL与装机数量见README；此图仅识别主件，未代表同盘切片。')}
    for name,(title,text) in titles.items():
        raw=Image.open(OUT/(name+'.png')).convert('RGB');canvas=Image.new('RGB',(1200,985),'#fafafa');canvas.paste(raw,(0,85))
        d=ImageDraw.Draw(canvas);d.text((18,8),title,font=small,fill='#263c48');d.text((18,45),text,font=note,fill='#3c5868');canvas.save(OUT/(name+'.png'))
    canvas=Image.new('RGB',(1800,880),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((24,15),'v6 用料重分配 · 连续薄皮 / 宽翼横肋 / 雷达骨架',font=font,fill='#263c48')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,85))
    d.text((24,770),'斗内空间、A/B/P与29.365mm行程保持；完整底座与关键节点按v5原样保留。',font=small,fill='#3c5868')
    d.text((24,817),'PETG强度 / 实车防翻 / N20带载及断电保持未知；导流端滞留的后倾代价单列。',font=small,fill='#b2422d');canvas.save(OUT/'overview.png')
    # 与v5使用同一相机和缩放，容量保持，展示外肋及骨架变化。
    with tempfile.TemporaryDirectory(prefix='v5-images-') as tmp:
        f=Path(tmp)/'v5.png';run(exe,f,['$vpt=[-15,0,60]','$vpd=1050'],source=BASELINE/'structural_dump.scad')
        comp=Image.new('RGB',(1800,840),'#fafafa');dr=ImageDraw.Draw(comp)
        dr.text((22,10),'v5 → v6：装载空间不变，减料与关键竖向截面共同验收',font=font,fill='#263c48')
        for x,path in [(0,f),(900,OUT/'transport.png')]:
            im=Image.open(path).convert('RGB');im.thumbnail((900,675));comp.paste(im,(x,70))
        dr.text((22,754),'v5：完整框 / 3mm原壁 / 实雷达板',font=small,fill='#3c5868')
        dr.text((922,754),'v6：2mm连续皮 / 横筋与顶沿 / 骨架台',font=small,fill='#3c5868');comp.save(OUT/'comparison.png')
        frames=[]
        for a in [0,10,20,30,40]:
            path=Path(tmp)/(str(a)+'.png');run(exe,path,[f'dump_angle={a}','$vpt=[-15,0,60]','$vpd=1050']);frames.append(Image.open(path).convert('RGB'))
        seq=frames+frames[-2:0:-1];seq[0].save(OUT/'motion.gif',save_all=True,append_images=seq[1:],duration=450,loop=0)
    # 采购表读取同一BOM和实体回声结果，不再硬编码旧27/2/29/30。
    b=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'));v=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))['fasteners']
    im=Image.new('RGB',(1400,870),'#fafafa');d=ImageDraw.Draw(im)
    d.text((24,18),'仍只采购四种：M3×16 / M3×30 / 普通M3母 / 0.5平垫',font=font,fill='#263c48')
    for i,g in enumerate(b['groups']):
        y=90+i*48;d.rectangle([18,y-2,1380,y+40],fill='#eaf1f4' if i%2==0 else '#fafafa')
        d.text((28,y),g['id'],font=small,fill='#263c48');d.text((430,y),g['bolt_sku'],font=small,fill='#263c48')
        d.text((750,y),f"{g['bolts']}螺钉 / {g['nuts']}普通母 / {g['washers']}平垫",font=small,fill='#263c48')
    d.text((24,620),'装机25颗16 + 4颗30 / 33普通母 / 32平垫；原M2.5母垫各4沿用。',font=small,fill='#3c5868')
    d.text((24,672),'建议最低备齐：'+str(v['suggested_purchase']),font=note,fill='#3c5868')
    d.text((24,724),'标准30半牙可用；先试套、帽、螺纹及夹柱，不先把大斗打完。',font=small,fill='#b2422d');im.save(OUT/'fasteners.png')
    (OUT/'image_check.json').write_text(json.dumps(image_audit,ensure_ascii=False,indent=2),encoding='utf-8')


def mesh_fingerprint(name):
    # 只给两个改形件保守绑定制造定义，三十未改件由独立逐模块证明复用。
    text=SOURCE.read_text(encoding='utf-8')
    module=load_verify().module_text
    names=['bucket_body','bucket_body_v5','floor_protected','bucket_skin_cuts','bucket_outer_ribs','rounded_xy'] if name=='bucket' else ['lidar_bracket','slot']
    params='\n'.join(line for line in text.splitlines() if re.match(r'^(?:\$)?[A-Za-z_]+=',line))
    code=params+''.join(module(text,n) for n in names)
    return hashlib.sha256((code+sha(DRIVE_SOURCE)+sha(ROOT/'joints.scad')).encode()).hexdigest()


def load_verify():
    spec=importlib.util.spec_from_file_location('v6_export_verify',ROOT/'verify.py')
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj


def export_meshes(exe):
    # 固定三十二类清单，只对斗和雷达重新生成，其余文件逐字节复制。
    baseline=json.loads((BASELINE/'exports/mesh_check.json').read_text(encoding='utf-8'))['parts']
    old=json.loads((OUT/'mesh_check.json').read_text(encoding='utf-8')).get('parts',{}) if (OUT/'mesh_check.json').exists() else {}
    records={};changed={'new_parts/bucket.stl','new_parts/lidar_bracket.stl'}
    for rel,record in baseline.items():
        path=OUT/rel;path.parent.mkdir(parents=True,exist_ok=True)
        if rel not in changed:
            shutil.copyfile(BASELINE/'exports'/rel,path);assert sha(path)==record['sha256']
            item=mesh_record(path);item['native_print_min_mm']=record['native_print_min_mm']
            item['reused_baseline_byte_sha256']=record['sha256']
        else:
            name=path.stem;fingerprint=mesh_fingerprint(name)
            reuse=path.exists() and rel in old and old[rel].get('geometry_dependency_fingerprint')==fingerprint and old[rel]['sha256']==sha(path)
            if not reuse:run(exe,path,[f'part="{name}"'])
            item=mesh_record(path,not reuse)
            if reuse:item['native_print_min_mm']=old[rel]['native_print_min_mm']
            item['geometry_dependency_fingerprint']=fingerprint
        records[rel]=item;print('PASS v6 mesh',rel,item['volume_mm3'],flush=True)
    assert len(records)==32
    proof=load_verify().manufacturing_reuse_proof()
    (OUT/'reuse_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
    report={'source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE_SOURCE),'parts':records,'reuse_proof_sha256':sha(OUT/'reuse_proof.json')}
    (OUT/'mesh_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return records



def project_package():
    # 工程包保留仓库相对路径，厂家车模引用仍能按原路径打开。
    # 打印小包另外存在，不重复嵌套它以免把同套STL算成两套。
    repo=ROOT.parents[3];archive=OUT/'x2d-lightweight-v6-complete-project.zip'
    exclude={'export_check.json','static_audit.json','project_package_check.json','first_mesh.json','rib_fix_evidence.json','first.png'}
    paths=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix not in ['.zip','.pyc'] and '__pycache__' not in p.parts and p.name not in exclude]
    vendor=repo/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl'
    paths.append(vendor)
    # 当前源、实际STL、比较、切片与装配说明必须同时进入包。
    required=[ROOT/n for n in ['lightweight_dump.scad','drive_v6.scad','joints.scad','README.md','STRUCTURAL_REPORT.md','printed_bom.json','exports/slicing_comparison.json','exports/structural_check.json']]
    assert all(p in paths for p in required)
    records={p.relative_to(repo).as_posix():sha(p) for p in paths}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in paths:z.write(p,p.relative_to(repo).as_posix())
    # 逐文件字节校验，不把压缩成功当作清单完整。
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==len(records)
        for n,h in records.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
    assert sum(n.endswith('.stl') for n in records)==33
    # 第三十三个STL是厂家参照车模，三十二个为用户打印件。
    report={'file':archive.name,'sha256':sha(archive),'entries':len(records),'files_sha256':records,
      'print_STL_count':32,'vendor_reference_STL_count':1,'CRC_and_all_bytes_match':True,
      'numeric_reproduction':'requires full repository historical math dependencies; editable CAD and chassis reference included'}
    (OUT/'project_package_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS complete project package',len(records),'entries; source/STL/slice/README bytes match',flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',required=True);parser.add_argument('--parts-only',action='store_true');args=parser.parse_args()
    OUT.mkdir(exist_ok=True);initial=sha(SOURCE);drive_initial=sha(DRIVE_SOURCE)
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    assert verified['source_sha256']==initial and verified['drive_source_sha256']==drive_initial
    global PARAMS
    PARAMS=verified['parameters'];records=export_meshes(args.openscad)
    if args.parts_only:
        print('PASS 2 modified +30 exact reused meshes; no contact/image/package claim yet');return
    contacts=actual_checks(args.openscad);images(args.openscad)
    assert sha(SOURCE)==initial and sha(DRIVE_SOURCE)==drive_initial
    extras={n:ROOT/n for n in ['bom.json','purchase.csv','printed_bom.json','PRINT_README.md']}
    archive=OUT/'x2d-lightweight-v6-petg-parts.zip'
    # 打印包与完整工程文档分开，包内使用根目录下的实际STL路径。
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
        for rel,path in extras.items():z.write(path,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)|set(extras)
        for rel in records:assert hashlib.sha256(z.read(rel)).hexdigest()==records[rel]['sha256']
        for rel,path in extras.items():assert z.read(rel)==path.read_bytes()
    report={'source_sha256':initial,'drive_source_sha256':drive_initial,'joints_sha256':sha(ROOT/'joints.scad'),
      'verification_script_sha256':sha(ROOT/'verify.py'),'export_script_sha256':sha(Path(__file__)),
      'tool_probe_sha256':sha(ROOT/'tool_probe.scad'),'views_sha256':sha(ROOT/'views.scad'),
      'printed_bom_sha256':sha(ROOT/'printed_bom.json'),'parts':records,'actual_mesh_contacts':contacts,
      'images_sha256':{p.name:sha(p) for p in OUT.iterdir() if p.suffix in ['.png','.gif']},
      'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records)+len(extras),'STL_entries':len(records),'crc_pass':True},
      'material':'PETG','physical_strength_and_stability':'unknown','slicing_report':'slicing_comparison.json',
      'structural_script_sha256':sha(ROOT/'structural_check.py'),'structural_report_sha256':sha(OUT/'structural_check.json'),
      'slice_script_sha256':sha(ROOT/'slice_compare.py'),'slice_report_sha256':sha(OUT/'slicing_comparison.json')}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    project_package()
    print('PASS v6 32 STL / changed contacts / 35 quantities / images / ZIP',flush=True)


if __name__=='__main__':main()
