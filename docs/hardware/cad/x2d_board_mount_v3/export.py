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
import shutil
import subprocess
import tempfile
import zipfile
import numpy as np
import trimesh
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'board_mount.scad'
OUT=ROOT/'exports'
OLD=ROOT.parent/'n20_printed_drive_v0'
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon','side_frame_right','side_frame_left','carrier_right','carrier_left','board_tray','board_clip','brace_coupon']+[f'liner_d{i}' for i in range(4,9)]
PARAMS={}
DRIVE=['lower_shell','upper_shell','screw','slider','input_gear','washer','thread_coupon','male_coupon','shaft_coupon']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(exe,path,defs=(),allow_empty=False):
    # 参数列表直接交给进程，避免shell重新解释模型表达式。
    args=[exe,'-o',str(path),'--imgsize=1200,900','--colorscheme=Tomorrow']
    for d in defs:args+=['-D',d]
    r=subprocess.run(args+[str(SOURCE)],capture_output=True,text=True,encoding='utf-8',errors='replace')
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
    transform=world_transform(path.stem,original_min) if normalize else None
    return {'print_to_assembly_matrix':None if transform is None else transform.tolist(),'center_mass_print_mm':mesh.center_mass.tolist(),'center_mass_world_mm':None if transform is None else (transform[:3,:3]@mesh.center_mass+transform[:3,3]).tolist(),'sha256':sha(path),'extents_mm':e.tolist(),'bounds_mm':mesh.bounds.tolist(),
            'volume_mm3':float(mesh.volume),'watertight':True,'connected_components':1,
            'main_nozzle_brim5_fits':True,'dual_intersection_brim5_fits_rotatable':bool(dual)}


def world_transform(name,minimum):
    # 记录刚性逆变换，归零后的网格质心才能回到装车坐标。
    m=np.eye(4);top=PARAMS['pillar_height']+PARAMS['deck_thickness']
    if name=='base':m[:3,3]=[PARAMS['frame_rear'],-PARAMS['frame_half_width'],PARAMS['pillar_height']]
    elif name=='bucket':
        m[:3,:3]=[[0,0,-1],[0,1,0],[1,0,0]]
        m[:3,3]=[75,-PARAMS['bucket_width']/2,top+PARAMS['pivot_above_deck']-70]
    elif name=='lidar_bracket':m[:3,3]=[PARAMS['lidar_mount_x']-7,-30,top]
    elif name=='camera_bracket':m[:3,3]=[22,-50,0]
    elif name=='side_frame_right':m[:3,3]=[-43,43,PARAMS['brace_bottom']]
    elif name=='side_frame_left':m[:3,3]=[-43,-76,PARAMS['brace_bottom']]
    elif name=='clamp_cap':
        m[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
        m[:3,3]=[-14,43-PARAMS['clamp_gap']/2,-30]
    elif name.startswith('liner_d'):m[:3,3]=[-6,37,PARAMS['brace_bottom']-.5]
    else:return None
    m[:3,3]+=m[:3,:3]@minimum
    return m



def contact_record(path,kind,angle):
    # 正常相邻端面可以生成零体积面网格，必须限定到已设计接触平面。
    if path is None:return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False)
    assert abs(m.volume)<1e-6,(kind,'实体穿透',m.volume)
    if len(m.vertices) and kind=='rear_hardware_intersection':
        assert np.all(abs(abs(m.vertices[:,1])-(PARAMS['bucket_width']/2+4))<.002),m.bounds
        plane={'contact_plane_abs_y_mm':PARAMS['bucket_width']/2+4}
    elif kind=='board_bottom_intersection':
        v=m.vertices;assert np.all(abs(abs(v[:,1])-23.5)<.002) and v[:,0].min()>=-49.001 and v[:,0].max()<=-45.999,m.bounds
        plane={'TF_window_support_edge_abs_y_mm':23.5}
    elif kind=='board_support_intersection':
        assert np.all(abs(m.vertices[:,2]-PARAMS['pcb_bottom'])<.002),m.bounds
        plane={'PCB_support_contact_z_mm':PARAMS['pcb_bottom']}
    elif kind=='clip_pcb_intersection':
        assert np.all(abs(m.vertices[:,2]-(PARAMS['pcb_bottom']+PARAMS['pcb_thickness']))<.002),m.bounds
        plane={'PCB_clip_contact_z_mm':PARAMS['pcb_bottom']+PARAMS['pcb_thickness']}
    elif kind=='lock_interface_intersection':
        y=abs(m.vertices[:,1]);assert np.all((abs(y-41)<.002)|(abs(y-31.9)<.002)),m.bounds
        plane={'lock_contact_abs_y_mm':[31.9,41]}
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
    frames=[]
    with tempfile.TemporaryDirectory(prefix='board-motion-') as tmp:
        for a in [0,10,20,30,40]:
            f=Path(tmp)/(str(a)+'.png');run(exe,f,[f'dump_angle={a}','$vpr=[67,0,220]']);frames.append(Image.open(f).convert('RGB'))
        seq=frames+frames[-2:0:-1];seq[0].save(OUT/'motion.gif',save_all=True,append_images=seq[1:],duration=450,loop=0)
    # 中文图注明确厂家尺寸与设计预算的边界，避免接口盒看成精确机械模型。
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',31);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
    for filename,title,note in [
        ('board_detail.png','Orange Pi Zero 3 · 50×55 mm PCB / 可后抽小板托','拆斗和上框查看；四可调边压片，不依赖未知孔距；元件/接口/热沉外形为设计预算。'),
        ('drawer.png','先断电拔线 → 取下两颗M3横锁 → 向车尾抽出','两承轨并入柱夹盖；母窝朝内侧开口，先在车外装母；SD及底面在抽出后检查。'),
        ('services.png','独立接口服务区 / 顶部散热排线预算','默认仅供电与单USB-A直插；HDMI/RJ45线框为可选服务区，实际相邻插头仍需试。'),
        ('parts.png','X2D · PETG 新整件与板托承轨','主件各自打印；四压片、两承轨、八片选档衬片，数量见README；未实际切片。')]:
        raw=Image.open(OUT/filename).convert('RGB');im=Image.new('RGB',(1200,990),'#fafafa');im.paste(raw,(0,90));d=ImageDraw.Draw(im);d.text((15,8),title,font=small,fill='#263c48');d.text((15,47),note,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17),fill='#3c5868');im.save(OUT/filename)
    canvas=Image.new('RGB',(1800,900),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((24,15),'紧凑Orange Pi板托 · 平台降低10 mm / 180×170×55小斗',font=font,fill='#263c48')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,100))
    d.text((24,800),'PCB 50×55；托盘主体60×65；独立插头前向0–35、热沉排线顶40 mm均为设计预算。',font=small,fill='#3c5868')
    d.text((24,842),'0.5 kg仍是试验目标；未实测PETG配合、散热、线长、扭矩和整车防翻。',font=small,fill='#b2422d');canvas.save(OUT/'overview.png')
    # 此图使用相同毫米比例的正投影平面框，不用透视像素伪造缩小比例。
    compare=Image.new('RGB',(1400,650),'#fafafa');cd=ImageDraw.Draw(compare)
    cd.text((25,18),'原合并预算 → 实际PCB / 小托 / 独立接口服务（同毫米比例）',font=font,fill='#263c48')
    scale=4
    for cx,cy,w,h,fill,label in [(270,315,100,72,'#949ca6','旧100×72统一盒'),(950,315,60,65,'#54a3bd','托盘主体60×65'),(950,315,50,55,'#31834b','PCB50×55')]:
        cd.rectangle([cx-w*scale/2,cy-h*scale/2,cx+w*scale/2,cy+h*scale/2],fill=fill,outline='#263c48',width=2)
        cd.text((cx-w*scale/2,cy+h*scale/2+8),label,font=small,fill='#263c48')
    cd.rectangle([1070,205,1210,425],outline='#d1769c',width=3);cd.text((1040,455),'前向接口服务35',font=small,fill='#9a4771')
    cd.text((25,550),'旧盒还包含线束；新托主体占地少45.8%，线材转至侧边绑带路径，并未消失。',font=small,fill='#3c5868')
    cd.text((25,595),'柱60→50 / 框70→60 / 轴97→87 / 雷达175→165；实际安装及温升待验。',font=small,fill='#b2422d');compare.save(OUT/'comparison.png')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',required=True);args=parser.parse_args()
    OUT.mkdir(exist_ok=True);(OUT/'new_parts').mkdir(exist_ok=True);(OUT/'drive_reused').mkdir(exist_ok=True)
    initial=sha(SOURCE);drive_hash=sha(OLD/'drive.scad');records={}
    global PARAMS
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    PARAMS=verified['parameters']
    assert verified['source_sha256']==initial and verified['drive_source_sha256']==drive_hash
    for name in NEW:
        path=OUT/'new_parts'/(name+'.stl');run(args.openscad,path,[f'part="{name}"'])
        records['new_parts/'+path.name]=mesh_record(path,True)
        print('PASS new STL',name,records['new_parts/'+path.name]['extents_mm'],flush=True)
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
        for kind in ['board_fixed_intersection','tray_rail_intersection','board_bottom_intersection','clip_pcb_intersection','board_support_intersection','lock_interface_intersection']:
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
    images(args.openscad)
    assert sha(SOURCE)==initial and sha(OLD/'drive.scad')==drive_hash,'导出期间源改变'
    # 按精确清单写ZIP，不把整车参照或旧安装座混成打印件。
    archive=OUT/'x2d-petg-board-mount-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)
        for rel,record in records.items():assert hashlib.sha256(z.read(rel)).hexdigest()==record['sha256']
    report={'source_sha256':initial,'drive_source_sha256':drive_hash,'export_script_sha256':sha(Path(__file__)),'verification_script_sha256':sha(ROOT/'verify.py'),'material':'PETG','parts':records,
            'new_part_files':len(NEW),'reused_drive_files':len(DRIVE),'actual_mesh_contacts':contacts,
            'installation_comparison':verified['compact_installation_comparison'],'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records),'crc_pass':True},
            'images_sha256':{n:sha(OUT/n) for n in ['transport.png','mid.png','dump.png','parts.png','overview.png','comparison.png','motion.gif','board_detail.png','drawer.png','services.png']},
            'slicer_status':'未运行Bambu Studio实际切片，打印床仅网格与裙边包络核验',
            'boundary':'PETG试装文件，未证明承载、实际配合、运动限位或防翻'}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS compact board X2D new 18 + reused 9 STL; real board/rail/lock fits; views; ZIP',flush=True)


if __name__=='__main__':main()
