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
# 面接触只允许后轴薄螺母的对应端面，不豁免实体穿透。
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
# 备选衬片与试片虽然在ZIP里，也不当装车重量计算。
# 两止推片分别位于固定轴肩两侧，不漏算第二片。
# 驱动电机是外购标准件，不混入打印体积统计。
# 夹盖坐标以参考正侧柱为中心，装配时按两侧两侧实例统计。
# 衬片的端肩和定位键都属于真实网格体积。
# 保留全部数字和模型哈希，使对比图可回查来源。
from pathlib import Path
import argparse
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
SOURCE=ROOT/'simple_dump.scad'
DRIVE_SOURCE=ROOT/'drive_v4.scad'
OUT=ROOT/'exports'
OLD=ROOT.parent/'n20_printed_drive_v0'
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon','side_frame_right','side_frame_left','carrier_right','carrier_left','board_tray','board_clip','brace_coupon']+[f'liner_d{i}' for i in range(4,9)]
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
    return {'print_to_assembly_matrix':None if transform is None else transform.tolist(),'center_mass_print_mm':mesh.center_mass.tolist(),'center_mass_world_mm':None if transform is None else (transform[:3,:3]@mesh.center_mass+transform[:3,3]).tolist(),'sha256':sha(path),'extents_mm':e.tolist(),'bounds_mm':mesh.bounds.tolist(),
            'volume_mm3':float(mesh.volume),'watertight':True,'connected_components':1,
            'main_nozzle_brim5_fits':True,'dual_intersection_brim5_fits_rotatable':bool(dual)}




def contact_record(path,kind,angle):
    # 正常相邻端面可以生成零体积面网格，必须限定到已设计接触平面。
    if path is None:return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False)
    if len(m.vertices)==0:return {'empty':True,'volume_mm3':0,'empty_mesh_vertices':0}
    assert abs(m.volume)<1e-6,(kind,'实体穿透',m.volume)
    if len(m.vertices) and kind=='rear_hardware_intersection':
        assert np.all(abs(abs(m.vertices[:,1])-(PARAMS['bucket_width']/2+4.3))<.002),m.bounds
        plane={'contact_plane_abs_y_mm':PARAMS['bucket_width']/2+4.3}
    elif kind=='board_bottom_intersection':
        v=m.vertices;assert np.all(abs(abs(v[:,1])-23.5)<.002) and v[:,0].min()>=-49.001 and v[:,0].max()<=-45.999,m.bounds
        plane={'TF_window_support_edge_abs_y_mm':23.5}
    elif kind=='carrier_liner_intersection':
        z=m.vertices[:,2];assert np.all((abs(z-22)<.002)|(abs(z-32)<.002)),m.bounds
        plane={'liner_shoulders_z_mm':[22,32]}
    elif kind=='board_fastener_intersection':
        z=m.vertices[:,2];assert np.all((abs(z-33)<.002)|(abs(z-21.1)<.002)),m.bounds
        plane={'clip_fastener_contact_z_mm':[21.1,33]}
    elif kind=='shell_fastener_intersection':
        assert np.all(abs(abs(m.vertices[:,1])-5.5)<.002),m.bounds
        plane={'shell_contact_abs_y_mm':5.5}
    elif kind=='clamp_fastener_intersection':
        y=m.vertices[:,1];assert np.all((abs(y-6.3)<.002)|(abs(y+3.1)<.002)),m.bounds
        plane={'clamp_contact_y_mm':[-3.1,6.3]}
    elif kind=='clamp_swept_intersection':
        assert np.all(abs(m.vertices[:,2]-14.2)<.002),m.bounds
        plane={'sweep_end_contact_z_mm':14.2}
    elif kind=='board_support_intersection':
        assert np.all(abs(m.vertices[:,2]-PARAMS['pcb_bottom'])<.002),m.bounds
        plane={'PCB_support_contact_z_mm':PARAMS['pcb_bottom']}
    elif kind=='clip_pcb_intersection':
        assert np.all(abs(m.vertices[:,2]-(PARAMS['pcb_bottom']+PARAMS['pcb_thickness']))<.002),m.bounds
        plane={'PCB_clip_contact_z_mm':PARAMS['pcb_bottom']+PARAMS['pcb_thickness']}
    elif kind=='lock_interface_intersection':
        y=abs(m.vertices[:,1]);assert np.all((abs(y-44.5)<.002)|(abs(y-33.9)<.002)),m.bounds
        plane={'lock_contact_abs_y_mm':[33.9,44.5]}
    else:
        # 放平时两只前承托与斗底端面相接，只豁免这两个窄矩形。
        assert angle==0 and kind=='motion_intersection'
        v=m.vertices
        assert np.all(abs(v[:,2]-(PARAMS['pillar_height']+PARAMS['deck_thickness']+PARAMS['pivot_above_deck']))<.002) and v[:,0].min()>=29.999 and v[:,0].max()<=42.001
        assert np.all((abs(v[:,1])>=58.999)&(abs(v[:,1])<=71.001)),m.bounds
        plane={'front_rest_contact_z_mm':PARAMS['pillar_height']+PARAMS['deck_thickness']+PARAMS['pivot_above_deck']}
    return {'empty':False,'volume_mm3':float(m.volume),**plane}


def images(exe):
    # 主装配保持完整四壁；局部图拆掉斗和上框，便于看清小板固定。
    for angle,name in [(0,'transport'),(20,'mid'),(40,'dump')]:
        view=[] if angle==0 else ['$vpr=[67,0,220]']
        run(exe,OUT/(name+'.png'),[f'dump_angle={angle}',*view])
    run(exe,OUT/'board_detail.png',['part="board_detail"','show_wires=false'])
    run(exe,OUT/'drawer.png',['part="board_drawer"','tray_slide=-80','tray_locked=false','show_wires=false'])
    run(exe,OUT/'services.png',['part="board_detail"','show_services=true','show_wires=false'])
    run(exe,OUT/'parts.png',['part="parts_layout"','$vpt=[300,170,70]','$vpd=1900','$vpr=[50,0,30]'])
    run(exe,OUT/'drive_exploded.png',['exploded=true','$vpt=[8,0,52]','$vpd=420'],source=DRIVE_SOURCE)
    run(exe,OUT/'shaft_clamp.png',['part="clamp_detail"','$vpt=[2,3,10]','$vpd=115','$vpr=[65,0,45]'],source=DRIVE_SOURCE)
    frames=[]
    with tempfile.TemporaryDirectory(prefix='board-motion-') as tmp:
        for a in [0,10,20,30,40]:
            f=Path(tmp)/(str(a)+'.png');run(exe,f,[f'dump_angle={a}','$vpr=[67,0,220]']);frames.append(Image.open(f).convert('RGB'))
        seq=frames+frames[-2:0:-1];seq[0].save(OUT/'motion.gif',save_all=True,append_images=seq[1:],duration=450,loop=0)
    # 中文图注明确厂家尺寸与设计预算的边界，避免接口盒看成精确机械模型。
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',31);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
    for filename,title,note in [
        ('board_detail.png','Orange Pi Zero 3 · 50×55 mm PCB / 可后抽小板托','拆斗和上框查看；四可调边压片，不依赖未知孔距；元件/接口/热沉外形为设计预算。'),
        ('drawer.png','先断电拔线 → 取下两颗M3×16横锁 → 向车尾抽出','两承轨并入柱夹盖；母窝朝内侧开口，先在车外装母；SD及底面在抽出后检查。'),
        ('services.png','独立接口服务区 / 顶部散热排线预算','默认仅供电与单USB-A直插；HDMI/RJ45线框为可选服务区，实际相邻插头仍需试。'),
        ('drive_exploded.png','同款M3×16合壳 / 扩大螺柱和开放工具井','全壳、滑块和夹盖拆开显示；上下铰统一M3×30；螺纹齿数导程保持。'),
        ('shaft_clamp.png','N20 D轴分体夹套 / 普通M3捕获母','夹盖用同款M3×16，装好后合壳；下轴颈延长，夹紧力与扭矩仍须实测。'),
        ('parts.png','X2D · PETG 新整件与板托承轨','主件各自打印；四压片、两承轨、八片选档衬片，数量见README；未实际切片。')]:
        raw=Image.open(OUT/filename).convert('RGB');im=Image.new('RGB',(1200,990),'#fafafa');im.paste(raw,(0,90));d=ImageDraw.Draw(im);d.text((15,8),title,font=small,fill='#263c48');d.text((15,47),note,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17),fill='#3c5868');im.save(OUT/filename)
    canvas=Image.new('RGB',(1800,900),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((24,15),'四SKU统一版 · M3×16 / M3×30 / 普通母 / 平垫',font=font,fill='#263c48')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,100))
    d.text((24,800),'PCB 50×55；托主体60×72、含耳64×75；本轮平台50不变，顶部预算44 mm。',font=small,fill='#3c5868')
    d.text((24,842),'0.5 kg仍是试验目标；未实测PETG配合、散热、线长、扭矩和整车防翻。',font=small,fill='#b2422d');canvas.save(OUT/'overview.png')
    # 五金分布表直接读取同一BOM，数量与真实CSG回声一致。
    b=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'));verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))['fasteners']
    im=Image.new('RGB',(1400,900),'#fafafa');d=ImageDraw.Draw(im)
    d.text((25,20),'新增采购只用4种：M3×16 / M3×30 / 普通M3母 / 0.5平垫',font=font,fill='#263c48')
    labels={'board_clips':'PCB边压片','tray_locks':'托盘横锁','post_clamps':'四柱夹合','brace_top':'侧框上连接','lidar_feet':'雷达脚','rear_axles':'后翻斗短轴','drive_shell':'驱动合壳','drive_clamp':'D轴分体夹套','lower_hinge':'下铰轴','upper_hinge':'上铰轴'}
    d.text((25,85),'位置                         螺钉              装机螺钉 / 普通母 / 平垫',font=small,fill='#3c5868')
    for i,g in enumerate(b['groups']):
        y=135+i*49;d.rectangle([20,y-3,1380,y+42],fill='#eaf1f4' if i%2==0 else '#fafafa')
        d.text((30,y),labels[g['id']],font=small,fill='#263c48');d.text((400,y),g['bolt_sku'],font=small,fill='#263c48')
        d.text((720,y),f"{g['bolts']} / {g['nuts']} / {g['washers']}",font=small,fill='#263c48')
    d.text((25,660),f"装机：{verified['installed']['M3x16']}颗16 + {verified['installed']['M3x30']}颗30 / {verified['installed']['M3_nut']}普通母 / {verified['installed']['M3_washer']}平垫；建议备齐30 / 5 / 35 / 40。",font=small,fill='#3c5868')
    d.text((25,715),'原四柱M2.5母/垫各4沿用；不再新增M2、沉头、紧定螺钉或薄母。',font=small,fill='#3c5868')
    d.text((25,770),'N20仅拟合/空载样机；先试片和传动，再决定大件。防松与500g带载未验证。',font=small,fill='#b2422d')
    im.save(OUT/'fasteners.png')


def tool_checks(exe):
    # 几何只读导入打印母体，工具和插母扫掠针对实际开放孔道检查。
    result=[]
    contacts={'shell_nut_insertion':(1,-5.5),'shaft_nut_insertion':(1,-3.1),'clip_nut_insertion':(2,21.1)}
    with tempfile.TemporaryDirectory(prefix='v4-tool-') as tmp:
        for kind in ['shell_tool_clearance','shell_nut_insertion','shaft_nut_insertion','clip_nut_insertion','clip_tool_clearance','tray_tool_clearance']:
            path=run(exe,Path(tmp)/(kind+'.stl'),[f'probe="{kind}"'],True,ROOT/'tool_probe.scad')
            item={'kind':kind,'empty':True,'volume_mm3':0}
            if path is not None:
                m=trimesh.load_mesh(path,process=False)
                if len(m.vertices):
                    assert kind in contacts and abs(m.volume)<1e-6,(kind,m.volume)
                    axis,plane=contacts[kind];assert np.all(abs(m.vertices[:,axis]-plane)<.002),(kind,m.bounds)
                    item={'kind':kind,'empty':False,'volume_mm3':float(m.volume),'contact_axis':axis,'contact_plane_mm':plane}
            result.append(item);print('PASS actual tool/service path',kind,flush=True)
    return result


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
    return hashlib.sha256((code+(ROOT/'fasteners.scad').read_text(encoding='utf-8')).encode()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',required=True);parser.add_argument('--reuse-meshes');args=parser.parse_args()
    OUT.mkdir(exist_ok=True);(OUT/'new_parts').mkdir(exist_ok=True);(OUT/'drive_reused').mkdir(exist_ok=True);(OUT/'drive_new').mkdir(exist_ok=True)
    initial=sha(SOURCE);drive_hash=sha(DRIVE_SOURCE);records={}
    cached=json.loads(Path(args.reuse_meshes).read_text(encoding='utf-8')) if args.reuse_meshes else {}
    global PARAMS
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    PARAMS=verified['parameters']
    assert verified['source_sha256']==initial and verified['drive_source_sha256']==drive_hash
    for name in NEW:
        path=OUT/'new_parts'/(name+'.stl');key='new_parts/'+path.name
        reuse=key in cached and cached[key]['fingerprint']==mesh_fingerprint(name) and cached[key]['sha256']==sha(path)
        if not reuse:run(args.openscad,path,[f'part="{name}"'])
        records[key]=mesh_record(path,not reuse)
        records[key]['geometry_dependency_fingerprint']=mesh_fingerprint(name, key.startswith('drive_new/'))
        records[key]['reused_identical_validated_bytes']=reuse
        print('PASS new STL',name,records['new_parts/'+path.name]['extents_mm'],flush=True)
    for name in DRIVE_NEW:
        path=OUT/'drive_new'/(name+'.stl');key='drive_new/'+path.name
        reuse=key in cached and cached[key]['fingerprint']==mesh_fingerprint(name,True) and cached[key]['sha256']==sha(path)
        if not reuse:run(args.openscad,path,[f'part="{name}"'],source=DRIVE_SOURCE)
        records[key]=mesh_record(path,not reuse)
        records[key]['geometry_dependency_fingerprint']=mesh_fingerprint(name, key.startswith('drive_new/'))
        records[key]['reused_identical_validated_bytes']=reuse
        print('PASS new drive STL',name,records['drive_new/'+path.name]['extents_mm'],flush=True)
    old_manifest=json.loads((OLD/'exports/export_check.json').read_text(encoding='utf-8'))
    for name in DRIVE:
        src=OLD/'exports'/(name+'.stl');assert sha(src)==old_manifest['parts'][name]['sha256']
        path=OUT/'drive_reused'/src.name;shutil.copyfile(src,path)
        records['drive_reused/'+path.name]=mesh_record(path)
    # 五个姿态中的0/20/40在此跑，10/30由独立复核补充。
    contacts=[]
    with tempfile.TemporaryDirectory(prefix='x2d-fit-') as tmp:
        for a in [0,20,40]:
            for kind in ['motion_intersection','rear_hardware_intersection','lidar_intersection']:
                path=run(args.openscad,Path(tmp)/(kind+str(a)+'.stl'),[f'part="{kind}"',f'dump_angle={a}'],True)
                contacts.append({'angle':a,'kind':kind,**contact_record(path,kind,a)})
                print('PASS actual mesh fit',a,kind,flush=True)
    # 板托与固定架、压片、锁止逐项检查，孔内正常接触按窄面判断。
    with tempfile.TemporaryDirectory(prefix='board-fit-') as tmp:
        for kind in ['board_fixed_intersection','tray_rail_intersection','board_bottom_intersection','clip_pcb_intersection','board_support_intersection','lock_interface_intersection','carrier_liner_intersection','board_fastener_intersection']:
            path=run(args.openscad,Path(tmp)/(kind+'.stl'),[f'part="{kind}"'],True)
            if kind in ['board_fixed_intersection','tray_rail_intersection']:
                assert path is None,kind
                contacts.append({'kind':kind,'empty':True,'volume_mm3':0})
            else:contacts.append({'kind':kind,**contact_record(path,kind,0)})
            print('PASS actual board fit',kind,flush=True)
        for slide in [-20,-80]:
            path=run(args.openscad,Path(tmp)/('slide'+str(slide)+'.stl'),['part="tray_rail_intersection"',f'tray_slide={slide}','tray_locked=false'],True)
            assert path is None,('drawer',slide)
            contacts.append({'kind':'drawer_rail','slide_x_mm':slide,'empty':True})
    with tempfile.TemporaryDirectory(prefix='v4-actual-') as tmp:
        for angle in [0,20,40]:
            for error,washer in [(-1,1),(1,-1)]:
                kind='rear_hardware_intersection'
                path=run(args.openscad,Path(tmp)/f'rear{angle}_{error}.stl',[f'part="{kind}"',f'dump_angle={angle}',f'bolt_error={error}',f'washer_error={washer}'],True)
                contacts.append({'kind':kind,'angle':angle,'bolt_error':error,'washer_error':washer,**contact_record(path,kind,angle)})
            path=run(args.openscad,Path(tmp)/f'external{angle}.stl',['part="drive_external_intersection"',f'dump_angle={angle}'],True)
            assert path is None,('新壳/夹套碰底座或斗',angle)
            contacts.append({'kind':'new_drive_external','angle':angle,'empty':True})
        for kind in ['clamp_swept_intersection','clamp_pair_intersection','shell_fastener_intersection','clamp_fastener_intersection','motor_clamp_intersection']:
            path=run(args.openscad,Path(tmp)/(kind+'.stl'),[f'part="{kind}"'],True,DRIVE_SOURCE)
            contacts.append({'kind':kind,**contact_record(path,kind,0)})
            print('PASS new driver interface',kind,flush=True)
        # 新夹体必须完整避开齿面，并用实际两轮相位再核，而不只比较旧模块名。
        path=run(args.openscad,Path(tmp)/'gear_difference.stl',['part="gear_envelope_difference"'],True,DRIVE_SOURCE)
        assert path is None,'新增夹体填入齿轮齿隙'
        contacts.append({'kind':'unchanged_actual_tooth_envelope','empty':True})
        path=run(args.openscad,Path(tmp)/'gear_negative.stl',['part="gear_extra_negative_control"'],False,DRIVE_SOURCE)
        negative=trimesh.load_mesh(path,process=True);assert negative.volume>.1
        contacts.append({'kind':'filled_tooth_gap_negative_control','positive_volume_mm3':float(negative.volume)})
        for phase in [0,4.5,9]:
            path=run(args.openscad,Path(tmp)/('gears'+str(phase)+'.stl'),['part="gear_pair_intersection"',f'phase_error={phase}'],True,DRIVE_SOURCE)
            assert path is None,('实际两轮齿面穿透',phase)
            contacts.append({'kind':'actual_two_gears','phase_deg':phase,'empty':True})
        for delta in [0,15.88839715674,31.77679431348]:
            path=run(args.openscad,Path(tmp)/(str(delta)+'.stl'),['part="slider_housing_intersection"',f'extension={delta}'],True,DRIVE_SOURCE)
            assert path is None,('新壳碰实心滑块包络',delta)
            contacts.append({'kind':'new_shell_slider_envelope','extension':delta,'empty':True})
    contacts.extend(tool_checks(args.openscad))
    images(args.openscad)
    assert sha(SOURCE)==initial and sha(DRIVE_SOURCE)==drive_hash,'导出期间源改变'
    # 按精确清单写ZIP，采购表和装配说明随STL一起交付。
    extras={n:ROOT/n for n in ['bom.json','purchase.csv']}
    archive=OUT/'x2d-four-sku-petg-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
        for rel,path in extras.items():z.write(path,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)|set(extras)
        for rel,record in records.items():assert hashlib.sha256(z.read(rel)).hexdigest()==record['sha256']
        for rel,path in extras.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(path)
    report={'source_sha256':initial,'drive_source_sha256':drive_hash,'fork_source_sha256':sha(DRIVE_SOURCE),'tool_probe_sha256':sha(ROOT/'tool_probe.scad'),'bom_sha256':sha(ROOT/'bom.json'),'export_script_sha256':sha(Path(__file__)),'verification_script_sha256':sha(ROOT/'verify.py'),'material':'PETG','parts':records,
            'new_part_files':len(NEW)+len(DRIVE_NEW),'reused_drive_files':len(DRIVE),'actual_mesh_contacts':contacts,
            'installation_comparison':verified['compact_installation_comparison'],'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records)+len(extras),'STL_entries':len(records),'extra_files_sha256':{n:sha(p) for n,p in extras.items()},'crc_pass':True},
            'images_sha256':{n:sha(OUT/n) for n in ['transport.png','mid.png','dump.png','parts.png','overview.png','fasteners.png','motion.gif','board_detail.png','drawer.png','services.png','drive_exploded.png','shaft_clamp.png']},
            'vendor_references_sha256':{str(f.relative_to(ROOT.parents[3])):sha(f) for f in [ROOT.parents[3]/'docs/vendor/bambu_x2d/FASTENER_REFERENCE.md',ROOT.parents[3]/'docs/vendor/bambu_x2d/PRINT_REFERENCE.md',ROOT.parents[3]/'docs/vendor/n20_reference/REFERENCE.md',ROOT.parents[3]/'docs/vendor/orangepizero3/MECHANICAL_REFERENCE.md']},
            'slicer_status':'未运行Bambu Studio实际切片，打印床仅网格与裙边包络核验',
            'boundary':'PETG试装文件，未证明承载、实际配合、运动限位或防翻'}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS four SKU: 24 new +4 exact reuse STL; full new interfaces; tolerance extremes; ZIP',flush=True)


if __name__=='__main__':main()
