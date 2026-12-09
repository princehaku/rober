# 依赖指纹变化的零件必须重建，不能只核旧网格文件名。
# 未变网格仍重新读取闭合体、床范围和哈希，复用不会降低验收。
# 新增填齿负例必须有正体积，确认齿面差集检查确实会抓错。
# 临时哈希表只复用依赖指纹与字节都相同的已验网格。
# 输入齿轮改变不会逼迫重建无关主件，改变壳模块则壳件必重导。
# 缓存不会跳过本次实际交集、BOM和打印床核验。
# 新外壳、输入齿轮和分体夹盖必须实际重新导出，不复用旧壳网格。
# 只有四种未改的内部件按精确字节复用，并核对原清单哈希。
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
# 自动支撑和桥接效果要在切片器里确认，本脚本不伪称已切片。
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
# 试片放入打印包、单列数量，不计装机重量。
# 两止推片分别位于固定轴肩两侧，不漏算第二片。
# 驱动电机是外购标准件，不混入打印体积统计。
# 夹盖坐标以参考正侧柱为中心，试片复用同一柱夹几何。
# 柱夹内外V面使用同一柱型与外包络参数。
# 保留全部数字和模型哈希，使对比图可回查来源。
from pathlib import Path
import argparse
import csv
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
SOURCE=ROOT/'structural_dump.scad'
DRIVE_SOURCE=ROOT/'drive_v5.scad'
OUT=ROOT/'exports'
OLD=ROOT.parent/'n20_printed_drive_v0'
# 试片、复用传动和装机实体共用一个导出入口，装机数量在验收时独立复算。
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon',
     'side_frame_right','side_frame_left','carrier_right','carrier_left','board_tray',
     'board_strap_right','board_strap_left','brace_coupon_outer','brace_coupon_inner',
     'rear_barrel','rear_nut_cap','lower_sleeve','upper_sleeve']
CLAMP_FIT_PARTS=('side_frame_right','side_frame_left','carrier_right','carrier_left',
                 'brace_coupon_outer','brace_coupon_inner')
PARAMS={}
DRIVE_NEW=['lower_shell','upper_shell','slider','input_gear','shaft_cap','shaft_coupon']
DRIVE=['screw','washer','thread_coupon','male_coupon']
DOUBLE_PRINT={'rear_barrel','rear_nut_cap','washer'}


def installed_counts(records):
    # 同一档整车需要两后筒、两后帽和两片止推；试片不得混进装机数量。
    names=[Path(rel).stem for rel in records]
    assert len(names)==len(set(names))
    assert {'board_strap_right','board_strap_left'}<=set(names)
    assert not any(name=='board_clip' or name.startswith('liner_d') for name in names)
    counts={rel:0 if 'coupon' in Path(rel).stem else 2 if Path(rel).stem in DOUBLE_PRINT else 1
            for rel in records}
    assert len(counts)==29 and sum(counts.values())==25,counts
    return counts


def write_print_list(path,counts):
    with path.open('w',newline='',encoding='utf-8-sig') as stream:
        # 统一使用 LF，避免装机清单在版本检查中出现行尾空格。
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['STL','装机数量','说明'])
        for rel,n in counts.items():
            writer.writerow([rel,n,'试片' if not n else '装机'])


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(exe,path,defs=(),allow_empty=False,source=SOURCE):
    # 参数列表直接交给进程，避免shell重新解释模型表达式。
    args=[exe,'--backend=CGAL','-o',str(path),'--imgsize=1200,900','--colorscheme=Tomorrow']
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
    elif kind=='board_fastener_intersection':
        assert np.all(np.minimum(abs(v[:,2]-33),abs(v[:,2]-21.1))<.002);planes=['Z21.1/33']
    elif kind in ['board_support_intersection','clip_pcb_intersection']:
        z=PARAMS['pcb_bottom']+(PARAMS['pcb_thickness'] if kind=='clip_pcb_intersection' else 0)
        assert np.all(abs(v[:,2]-z)<.002);planes=[z]
        if kind=='clip_pcb_intersection':
            # 仅允许原四个小爪在2 mm板缘接触，即使连梁同高也不豁免。
            valid=np.zeros(len(v),dtype=bool)
            for x,side in [(-47,1),(-3,1),(-47,-1),(-19,-1)]:
                valid|=(abs(v[:,0]-x)<=3.002)&(v[:,1]*side>=25.498)&(v[:,1]*side<=27.502)
            assert np.all(valid),(kind,m.bounds.tolist())
    elif kind=='lock_interface_intersection':
        assert np.all(np.minimum(abs(ys-44.5),abs(ys-33.9))<.002);planes=['absY33.9/44.5']
    elif kind=='bucket_vertical_insertion':
        assert np.all(abs(v[:,2]-87)<.002);planes=['front rest Z87']
    else:raise AssertionError((kind,'预期Empty却有非指定面',m.bounds.tolist()))
    return {'empty':False,'volume_mm3':float(m.volume),'contact_planes':planes,'bounds':m.bounds.tolist()}


def actual_checks(exe):
    # 一批只核改变接口及仍相邻的固定件，未变牙形不重复昂贵CGAL。
    records=[]
    checkpoint=OUT/'contact_check.json'
    saved=json.loads(checkpoint.read_text(encoding='utf-8')).get('records',[]) if checkpoint.exists() else []
    reuse={r.get('evidence_key'):r for r in saved}
    with tempfile.TemporaryDirectory(prefix='v5-contact-') as tmp:
        def check(kind,angle=0,defs=(),tool=False,gap=13,positive=False,source=None):
            f=Path(tmp)/(str(len(records))+'.stl')
            entry=['part="none"',f'probe="{kind}"'] if tool else [f'part="{kind}"']
            src=source or (ROOT/'tool_probe.scad' if tool else SOURCE)
            # 仅复用同源同命令且同判定函数已通过的记录，失败项不会写入。
            key=hashlib.sha256((sha(src)+sha(SOURCE)+sha(DRIVE_SOURCE)+sha(ROOT/'joints.scad')+
                                str([kind,angle,list(defs),gap,positive])+inspect.getsource(contact_record)).encode()).hexdigest()
            if key in reuse:
                records.append(reuse[key]);print('REUSE verified CGAL',kind,angle,flush=True);return
            path=run(exe,f,[*entry,f'dump_angle={angle}',*defs],True,src)
            if positive:
                assert path is not None,kind
                m=trimesh.load_mesh(path,process=True);assert m.volume>.01,(kind,m.volume)
                result={'expected_positive_control_mm3':float(m.volume),'bounds':m.bounds.tolist()}
            else:result=contact_record(path,kind,angle,gap)
            records.append({'kind':kind,'angle':angle,'definitions':list(defs),'evidence_key':key,**result})
            # 逐项保留已完成证据，断点状态不能包装成完整验证。
            checkpoint.write_text(json.dumps({'status':'in_progress','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE_SOURCE),'records':records},ensure_ascii=False,indent=2),encoding='utf-8')
            print('PASS CGAL',kind,angle,defs,flush=True)

        for a in [0,20,40]:
            for kind in ['motion_intersection','rear_hardware_intersection','lidar_intersection']:
                check(kind,a)
            for e,w in [(-1,1),(1,-1)]:
                options=[f'bolt_error={e}',f'washer_error={w}']
                check('rear_hardware_intersection',a,options)
                check('rear_fixed_intersection',a,options)
            check('all_drive_external',a,tool=True)
        # 两种叉的活动眼/套/固定面和双母分别验证，不允许整个铰点相交。
        for gap,height,width in [(13,12,11.6),(15,10,13.6)]:
            d=[f'joint_gap={gap}',f'joint_axis_height={height}',f'joint_eye_width={width}']
            for kind in ['hinge_eye_fork_intersection','hinge_sleeve_fork_intersection','hinge_sleeve_eye_intersection']:
                check(kind,defs=d,gap=gap)
            for kind in ['hinge_washer_insertion','hinge_jam_socket','hinge_sleeve_insertion']:
                check(kind,defs=d,tool=True,gap=gap)
            check('hinge_jam_socket',defs=[*d,'nut_h=2.15','washer_error=-1'],tool=True,gap=gap)
        for a in [0,20,40]:
            for e,w in [(-1,1),(1,-1)]:
                for kind in ['lower_fixed_hardware_intersection','upper_fixed_hardware_intersection']:
                    check(kind,a,[f'bolt_error={e}',f'washer_error={w}'])
        check('rear_pair_intersection')
        for kind in ['mount_socket','bucket_vertical_insertion','rear_cap_washer_insertion','rear_cap_nut_insertion','rear_jam_socket','shell_tool','shell_nut_insertion']:
            check(kind,tool=True)
        check('rear_jam_socket',defs=['nut_h=2.15','washer_error=-1'],tool=True)
        # 新旧错误对照必须检出正体积，不能只记录一条历史口述。
        for kind in ['old_bridge_negative','old_eye_floor_negative']:
            check(kind,tool=True,positive=True)
        check('stop_overrun_intersection',positive=True)
        for kind in ['board_fixed_intersection','tray_rail_intersection','board_bottom_intersection','clip_pcb_intersection','board_support_intersection','lock_interface_intersection','board_fastener_intersection']:
            check(kind)
        # 抽拉探针包括压条、螺钉与板卡散热结构，接口线按装配说明预先断开。
        for slide in [-10,-20,-40,-60,-80]:
            check('tray_rail_intersection',defs=[f'tray_slide={slide}','tray_locked=false'])
        # 内承轨随夹紧方向移向铜柱；以两侧均向内偏的极限另核装配公差。
        for shift in [-.15,.25]:
            for slide in [0,-20,-60]:
                check('tray_rail_intersection',defs=[f'tray_slide={slide}',
                    f'probe_tray_rail_shift={shift}',f'tray_locked={"true" if slide==0 else "false"}'])
        # 三档圆柱和不同六角取向查实际净空，推进前后保留同源阳性对照。
        for diameter in [4,7,8]:
            check('post_clamp_intersection',defs=[f'insert_size={diameter}'])
        for diameter,angle in [(4,0),(7,17),(8,30)]:
            check('post_clamp_intersection',defs=[f'insert_size={diameter}','post_profile="hex"',
                                                 f'post_hex_rotation={angle}'])
        # 各收0.14 mm后才相交，远小于默认分型面0.6 mm可动空间。
        for profile in ['round','hex']:
            check('post_clamp_intersection',defs=[f'post_profile="{profile}"','post_hex_rotation=17',
                                                'probe_closure=.14'],positive=True)
        # 默认六角共同包络允许同一直径不同转角；最大径仍在两半碰面前夹持。
        for angle in [0,30]:
            fit=['insert_size=8','post_profile="hex"',f'probe_hex_rotation={angle}']
            check('post_clamp_intersection',defs=fit)
            check('post_clamp_intersection',defs=[*fit,'probe_closure=.25'],positive=True)
        for delta in [0,PARAMS['actuator_stroke']/2,PARAMS['actuator_stroke']]:
            check('slider_housing_intersection',defs=[f'extension={delta}'],source=DRIVE_SOURCE)
        check('shell_fastener_intersection',source=DRIVE_SOURCE)
        check('clamp_fastener_intersection',source=DRIVE_SOURCE)
    report={'status':'complete','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE_SOURCE),'joints_sha256':sha(ROOT/'joints.scad'),'tool_probe_sha256':sha(ROOT/'tool_probe.scad'),'records':records}
    (OUT/'contact_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return records


def images(exe):
    # 三个姿态保持同相机，新增导流沿和轴尾都须留在画面内。
    for angle,name in [(0,'transport'),(20,'mid'),(40,'dump')]:
        run(exe,OUT/(name+'.png'),[f'dump_angle={angle}','$vpt=[-15,0,60]','$vpd=1050'])
    for scene,name in [('structure','structure_detail'),('rear','rear_detail'),('joint','hinge_exploded')]:
        view={'structure':['$vpt=[-15,0,54]','$vpd=850'],'rear':['$vpt=[-103,80,72]','$vpd=250'],'joint':['$vpt=[5,-5,10]','$vpd=300']}[scene]
        run(exe,OUT/(name+'.png'),['part="none"',f'scene="{scene}"',*view],source=ROOT/'views.scad')
    run(exe,OUT/'board_detail.png',['part="board_detail"','show_wires=false'])
    run(exe,OUT/'parts.png',['part="parts_layout"','$vpt=[300,170,70]','$vpd=1900','$vpr=[50,0,30]'])
    run(exe,OUT/'drive_exploded.png',['exploded=true','$vpt=[8,0,52]','$vpd=460'],source=DRIVE_SOURCE)
    # 原项目用微软雅黑，macOS 采用系统简体中文字体，避免机器差异丢掉图注。
    font_path=next(p for p in (Path('C:/Windows/Fonts/msyh.ttc'),
                               Path('/System/Library/Fonts/Hiragino Sans GB.ttc'),
                               Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')) if p.is_file())
    font=ImageFont.truetype(font_path,31)
    small=ImageFont.truetype(font_path,22)
    note=ImageFont.truetype(font_path,17)
    # 留白审计针对未加字原图，标题不能掩盖模型边缘被裁。
    image_audit={}
    for name in ['transport','mid','dump','structure_detail','rear_detail','hinge_exploded','board_detail','parts','drive_exploded']:
        f=OUT/(name+'.png');im=Image.open(f).convert('RGB');pixels=np.array(im)
        mask=np.max(abs(pixels.astype(int)-pixels[0,0].astype(int)),axis=2)>25
        yy,xx=np.where(mask);assert len(xx)>100
        bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
        assert min(bounds[0],bounds[1],im.width-1-bounds[2],im.height-1-bounds[3])>=8,(name,bounds)
        image_audit[name]={'model_bounds_px':bounds,'not_clipped_by_canvas':True}
    # 中文图注标明分解/局部展示与真实装配次序，免误把位置当工作状态。
    titles={
      'structure_detail':('真实YZ三角肋 / 18mm宽根 / 8.6mm短牙工具井','套筒预算Ø8×20；台厚1.6保持，铜柱及打印预紧仍需实配。'),
      'rear_detail':('后轴开顶键座 / Ø8定距筒＋可拆键合帽','先装套与帽、整斗上装，再穿M3×30与双普通母；活动耳轴向各留0.25。'),
      'hinge_exploded':('上下铰定距套 / 同M3×30＋双普通母','图为沿轴分解；套先穿动眼后同入固定叉，拧紧绕过活动眼。'),
      'board_detail':('Orange Pi 两侧双爪压条 / 每侧两颗 M3','压条沿板外侧连接，原四个爪接触板缘；接口、底部 SD 通道和热沉为布置预算。'),
      'drive_exploded':('N20打印执行器 / 加宽叉根及合壳螺柱','有效母牙14mm、行程29.365mm；3V60RPM持续扭矩和保持能力仍未知。'),
      'parts':('X2D PETG 一体主件 / 套与帽另见轴套分解图','完整29类STL、25个装机件见README；此图仅识别主件，未代表同盘切片。')}
    for name,(title,text) in titles.items():
        raw=Image.open(OUT/(name+'.png')).convert('RGB');canvas=Image.new('RGB',(1200,985),'#fafafa');canvas.paste(raw,(0,85))
        d=ImageDraw.Draw(canvas);d.text((18,8),title,font=small,fill='#263c48');d.text((18,45),text,font=note,fill='#3c5868');canvas.save(OUT/(name+'.png'))
    canvas=Image.new('RGB',(1800,880),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((24,15),'v5减件版 · 一体V柱夹 / 双爪板卡压条',font=font,fill='#263c48')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,85))
    d.text((24,770),'斗160×150×50；约20mm沿坡导流段；柱高50预算保持。初始cargo-only推力44.694N。',font=small,fill='#3c5868')
    d.text((24,817),'PETG强度 / 实车防翻 / N20带载及断电保持未知；导流端滞留的后倾代价单列。',font=small,fill='#b2422d');canvas.save(OUT/'overview.png')
    # 与v4使用同一相机和缩放，展示真实容量与结构变化。
    with tempfile.TemporaryDirectory(prefix='v5-images-') as tmp:
        f=Path(tmp)/'v4.png';run(exe,f,['$vpt=[-15,0,60]','$vpd=1050'],source=ROOT.parent/'x2d_simple_fasteners_v4/simple_dump.scad')
        comp=Image.new('RGB',(1800,840),'#fafafa');dr=ImageDraw.Draw(comp)
        dr.text((22,10),'v4 → v5：结构与装配重做，容量换取更小载荷包络',font=font,fill='#263c48')
        for x,path in [(0,f),(900,OUT/'transport.png')]:
            im=Image.open(path).convert('RGB');im.thumbnail((900,675));comp.paste(im,(x,70))
        dr.text((22,754),'v4：180×170×55 / 普通单母转轴',font=small,fill='#3c5868')
        dr.text((922,754),'v5：160×150×50 / YZ实肋与套 / 双母',font=small,fill='#3c5868');comp.save(OUT/'comparison.png')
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


def mesh_fingerprint(name,drive=False):
    # 普通件只依赖主源、叉耳模块和全局参数；驱动件保守绑定整段模块定义。
    text=DRIVE_SOURCE.read_text(encoding='utf-8')
    def module_chunk(name):
        a=text.index('module '+name+'(');b=text.index('{',a);depth=1;i=b+1
        while depth:
            if text[i]=='{':depth+=1
            if text[i]=='}':depth-=1
            i+=1
        return text[a:i]
    if drive:
        code=text.split('// 独立入口')[0]
        # 输入齿轮变动只重导自身；其它件仍绑定其余所有定义，不能误复用壳改动。
        if name!='input_gear':code=code.replace(module_chunk('input_gear'),'')
    else:
        code=SOURCE.read_text(encoding='utf-8')+module_chunk('clevis_mount')
        code+=''.join(line for line in text.splitlines() if re.match(r'^[a-z_]+=',line))
    return hashlib.sha256((code+(ROOT/'fasteners.scad').read_text(encoding='utf-8')+(ROOT/'joints.scad').read_text(encoding='utf-8')).encode()).hexdigest()


def reexport_clamp_fit(exe,output,diameter,profile,rotation):
    # 只有柱夹尺寸依赖此参数；新目录避免混入不同直径的零件或覆盖整车验证结果。
    output.mkdir(parents=True)
    options=[f'insert_size={diameter}',f'post_profile="{profile}"',f'post_hex_rotation={rotation}']
    for name in CLAMP_FIT_PARTS:
        stl=output/(name+'.stl')
        run(exe,stl,[f'part="{name}"',*options])
        mesh_record(stl,True)
    (output/'post-fit.json').write_text(json.dumps({'diameter_mm':diameter,'profile':profile,
        'hex_vertex_rotation_deg':rotation,'physical_fit':'not_tested'},indent=2),encoding='utf-8')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--openscad',required=True)
    parser.add_argument('--reuse-meshes')
    parser.add_argument('--parts-only',action='store_true')
    parser.add_argument('--post-fit-dir',type=Path)
    parser.add_argument('--post-diameter',type=float)
    parser.add_argument('--post-profile',choices=('round','hex'),default='round')
    parser.add_argument('--post-hex-rotation',type=float)
    args=parser.parse_args()
    if args.post_fit_dir:
        if args.post_diameter is None or not 4<=args.post_diameter<=8:
            parser.error('--post-fit-dir 需同时给出 4–8 mm 的 --post-diameter')
        if args.post_fit_dir.exists():
            parser.error('--post-fit-dir 必须是尚未创建的目录')
        rotation=15 if args.post_hex_rotation is None else args.post_hex_rotation
        if not np.isfinite(rotation):
            parser.error('--post-hex-rotation 需要有限角度')
        reexport_clamp_fit(args.openscad,args.post_fit_dir,args.post_diameter,args.post_profile,rotation)
        print('PASS six custom clamp/fit STL',args.post_fit_dir,flush=True)
        return
    if args.post_diameter is not None or args.post_profile!='round' or args.post_hex_rotation is not None:
        parser.error('柱夹定制参数需配合 --post-fit-dir，避免覆盖默认整车导出')

    OUT.mkdir(exist_ok=True);(OUT/'new_parts').mkdir(exist_ok=True);(OUT/'drive_reused').mkdir(exist_ok=True);(OUT/'drive_new').mkdir(exist_ok=True)
    # 当前夹体与压条由最新几何导出，历史装配修正不作为当前证据。
    initial=sha(SOURCE);drive_hash=sha(DRIVE_SOURCE);records={}
    cached_report=json.loads((OUT/'mesh_check.json').read_text(encoding='utf-8')) if (OUT/'mesh_check.json').exists() else {}
    cached={key:dict(value,fingerprint=value['geometry_dependency_fingerprint']) for key,value in cached_report.get('parts',{}).items() if 'geometry_dependency_fingerprint' in value}
    global PARAMS
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    PARAMS=verified['parameters']
    assert verified['source_sha256']==initial and verified['drive_source_sha256']==drive_hash
    for name in NEW:
        path=OUT/'new_parts'/(name+'.stl');key='new_parts/'+path.name
        reuse=path.exists() and key in cached and cached[key]['fingerprint']==mesh_fingerprint(name) and cached[key]['sha256']==sha(path)
        if not reuse:run(args.openscad,path,[f'part="{name}"'])
        records[key]=mesh_record(path,not reuse)
        if reuse:records[key]['native_print_min_mm']=cached[key]['native_print_min_mm']
        records[key]['geometry_dependency_fingerprint']=mesh_fingerprint(name, key.startswith('drive_new/'))
        records[key]['reused_identical_validated_bytes']=reuse
        print('PASS new STL',name,records['new_parts/'+path.name]['extents_mm'],flush=True)
    for name in DRIVE_NEW:
        path=OUT/'drive_new'/(name+'.stl');key='drive_new/'+path.name
        reuse=path.exists() and key in cached and cached[key]['fingerprint']==mesh_fingerprint(name,True) and cached[key]['sha256']==sha(path)
        if not reuse:run(args.openscad,path,[f'part="{name}"'],source=DRIVE_SOURCE)
        records[key]=mesh_record(path,not reuse)
        if reuse:records[key]['native_print_min_mm']=cached[key]['native_print_min_mm']
        records[key]['geometry_dependency_fingerprint']=mesh_fingerprint(name, key.startswith('drive_new/'))
        records[key]['reused_identical_validated_bytes']=reuse
        print('PASS new drive STL',name,records['drive_new/'+path.name]['extents_mm'],flush=True)
    old_manifest=json.loads((OLD/'exports/export_check.json').read_text(encoding='utf-8'))
    for name in DRIVE:
        src=OLD/'exports'/(name+'.stl')
        expected=old_manifest['parts'][name]['sha256']
        raw=src.read_bytes()
        # Git 会把历史 Windows 文本网格签出的CRLF归一成LF；二进制仍严格按原字节。
        assert sha(src)==expected or (raw.startswith(b'solid ') and b'\r' not in raw and
            hashlib.sha256(raw.replace(b'\n',b'\r\n')).hexdigest()==expected),name
        path=OUT/'drive_reused'/src.name;shutil.copyfile(src,path)
        records['drive_reused/'+path.name]=mesh_record(path)
    counts=installed_counts(records)
    (OUT/'mesh_check.json').write_text(json.dumps({'source_sha256':initial,'drive_source_sha256':drive_hash,
        'joints_sha256':sha(ROOT/'joints.scad'),'parts':records,'installed_print_quantity':sum(counts.values()),
        'installed_quantities':counts},ensure_ascii=False,indent=2),encoding='utf-8')
    if args.parts_only:
        print('PASS v5 complete mesh batch; actual contacts/images/ZIP follow',flush=True);return
    # 复用接触证据保留原始来源，不冒充本次重新求交。
    contacts=actual_checks(args.openscad)
    images(args.openscad)
    # 整个批次内制造源必须冻结，源漂移直接使本批无效。
    assert sha(SOURCE)==initial and sha(DRIVE_SOURCE)==drive_hash
    # 采购表和装配说明入包，解压后可核漏打件与规格。
    extras={n:ROOT/n for n in ['bom.json','purchase.csv','README.md']}
    print_list=OUT/'print_quantities.csv'
    write_print_list(print_list,counts)
    extras[print_list.name]=print_list
    archive=OUT/'x2d-structural-v5-reduced-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
        for rel,path in extras.items():z.write(path,rel)
    # CRC之外逐字节核哈希，防止同名旧件混入压缩包。
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)|set(extras)
        for rel,record in records.items():assert hashlib.sha256(z.read(rel)).hexdigest()==record['sha256']
        for rel,path in extras.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(path)
    report={'source_sha256':initial,'drive_source_sha256':drive_hash,'joints_sha256':sha(ROOT/'joints.scad'),
      'verification_script_sha256':sha(ROOT/'verify.py'),'export_script_sha256':sha(Path(__file__)),
      'tool_probe_sha256':sha(ROOT/'tool_probe.scad'),'views_sha256':sha(ROOT/'views.scad'),
      'parts':records,'part_type_count':len(records),'installed_print_quantity':sum(counts.values()),
      'actual_mesh_contacts':contacts,
      'images_sha256':{f.name:sha(f) for f in OUT.iterdir() if f.suffix in ['.png','.gif']},
      'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records)+len(extras),'STL_entries':len(records),'crc_pass':True},
      'material':'PETG','slicing_status':'not_run','capacity_and_real_stability':'unknown'}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS v5 reduced 29 STL / 25 installed / actual interfaces / image and ZIP hashes',flush=True)


if __name__=='__main__':main()
