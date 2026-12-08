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
# 侧框、夹盖和八片选中衬片全部纳入打印组件总和。
# 备选衬片与试片虽然在ZIP里，也不当装车重量计算。
# 旧驱动的七个实体保持同一装配姿态，两版都计入。
# 两止推片分别位于固定轴肩两侧，不漏算第二片。
# 驱动电机是外购标准件，不混入打印体积统计。
# 夹盖坐标以参考正侧柱为中心，装配时按两侧四个实例统计。
# 衬片的端肩和定位键都属于真实网格体积。
# 新旧全部STL的实际三角网格都读取水密体积，不用外盒当材料量。
# 输出参考密度时同时保留几何原值，便于换实际材料再估。
# 保留全部数字和模型哈希，使对比图可回查来源。
# 不把打印件几何质心称为整车真实重心。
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
SOURCE=ROOT/'stable_dump.scad'
OUT=ROOT/'exports'
OLD=ROOT.parent/'n20_printed_drive_v0'
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon','side_frame_right','side_frame_left','clamp_cap','brace_coupon']+[f'liner_d{i}' for i in range(4,9)]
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


def printed_comparison(records):
    # 固定PETG参考密度只换算实心等效，不等于实际填充重量。
    before_root=ROOT.parent/'x2d_dump_v1'
    old=json.loads((before_root/'exports/export_check.json').read_text(encoding='utf-8'))['parts']
    old_specs={'base':(np.eye(3),[-115,-117,60]),
               'bucket':(np.array([[0,0,-1],[0,1,0],[1,0,0]]),[75,-110,80]),
               'lidar_bracket':(np.eye(3),[74,-35,70]),'camera_bracket':(np.eye(3),None)}
    before=[];after=[];individual={}
    for name,(r,t) in old_specs.items():
        old_path=before_root/'exports/new_parts'/(name+'.stl')
        mesh=trimesh.load_mesh(old_path,process=True);v=float(mesh.volume)
        if t is None:
            # 相机两版同字节几何/朝向，使用本轮精确逆变换避免猜小数。
            t=np.array(records['new_parts/camera_bracket.stl']['print_to_assembly_matrix'])[:3,3]
        center=r@mesh.center_mass+np.array(t)
        before.append((v,center))
        new_record=records['new_parts/'+name+'.stl'];nv=new_record['volume_mm3'];nc=np.array(new_record['center_mass_world_mm'])
        after.append((nv,nc));individual[name]={'before_volume_mm3':v,'after_volume_mm3':nv,
                'volume_change_pct':100*(nv/v-1),'before_world_cg_mm':center.tolist(),'after_world_cg_mm':nc.tolist()}
    # 新增两侧框、四夹盖和所选八片衬片全部计入，试片不装车。
    for name in ['side_frame_right','side_frame_left']:
        z=records['new_parts/'+name+'.stl'];after.append((z['volume_mm3'],np.array(z['center_mass_world_mm'])))
    cap=records['new_parts/clamp_cap.stl'];after.append((4*cap['volume_mm3'],np.array([0,0,cap['center_mass_world_mm'][2]])))
    liner=records['new_parts/liner_d'+str(int(PARAMS['insert_size']))+'.stl']
    after.append((8*liner['volume_mm3'],np.array([0,0,liner['center_mass_world_mm'][2]])))
    # 七个驱动打印实体两版完全相同，但仍计入整套打印件的体积和质心。
    ax,az=-40,83;u=np.array([80,0,2])/np.linalg.norm([80,0,2]);d=np.array([[0,-u[2],u[0]],[1,0,0],[0,u[0],u[2]]])
    rot=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    functional=['lower_shell','upper_shell','screw','slider','input_gear','washer']
    driver_volume=0
    for name in functional:
        mesh=trimesh.load_mesh(OUT/'drive_reused'/(name+'.stl'),process=True);v=float(mesh.volume);c=mesh.center_mass
        if name=='lower_shell':local=np.array([c[0],-c[2],c[1]])
        elif name=='upper_shell':local=np.array([c[0],c[2],-c[1]])
        elif name=='screw':local=c+[0,0,6]
        elif name=='slider':local=c+[0,0,23]
        elif name=='input_gear':local=rot(np.radians(9))@(c+[0,0,8])+[20,0,0]
        else:
            for z in [7.4,11.1]:
                world=d@(c+[0,0,z])+[ax,0,az];before.append((v,world));after.append((v,world));driver_volume+=v
            continue
        world=d@local+[ax,0,az];before.append((v,world));after.append((v,world));driver_volume+=v
    def total(entries):
        volume=sum(v for v,c in entries);center=sum(v*c for v,c in entries)/volume
        return {'volume_mm3':volume,'world_cg_mm':center.tolist(),'solid_equivalent_g_at_reference_density_1_28':volume*.00128}
    a,b=total(before),total(after)
    return {'individual_main_parts':individual,'all_installed_printed_parts_before':a,'all_installed_printed_parts_after':b,
            'all_printed_volume_change_pct':100*(b['volume_mm3']/a['volume_mm3']-1),
            'all_printed_world_cg_z_change_mm':b['world_cg_mm'][2]-a['world_cg_mm'][2],
            'common_driver_volume_mm3':driver_volume,'selected_liner_nominal_envelope_d_mm':PARAMS['insert_size'],
            'new_counts':'2侧框+4夹盖+8选定档位衬片；不计备选档/试片/标准件/电子/原车',
            'density_scope':'1.28仅Bambu PETG HF官方参考密度；并非用户未知PETG或实际切片重量',
            'boundary':'仅打印实体几何质心，未包含真实整车，不能计算已认证的整车防翻阈值'}


def contact_record(path,kind,angle):
    # 正常相邻端面可以生成零体积面网格，必须限定到已设计接触平面。
    if path is None:return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False)
    assert abs(m.volume)<1e-6,(kind,'实体穿透',m.volume)
    if len(m.vertices) and kind=='rear_hardware_intersection':
        assert np.all(abs(abs(m.vertices[:,1])-(PARAMS['bucket_width']/2+4))<.002),m.bounds
        plane={'contact_plane_abs_y_mm':PARAMS['bucket_width']/2+4}
    else:
        # 放平时两只前承托与斗底端面相接，只豁免这两个窄矩形。
        assert angle==0 and kind=='motion_intersection'
        v=m.vertices
        assert np.all(abs(v[:,2]-97)<.002) and v[:,0].min()>=29.999 and v[:,0].max()<=42.001
        assert np.all((abs(v[:,1])>=58.999)&(abs(v[:,1])<=71.001)),m.bounds
        plane={'front_rest_contact_z_mm':97}
    return {'empty':False,'volume_mm3':float(m.volume),**plane}


def images(exe):
    # 整车0/20/40截图和动画来自同一装配源，不用二维插值伪造机构运动。
    for angle,name in [(0,'transport'),(20,'mid'),(40,'dump')]:
        view=[] if angle==0 else ['$vpr=[67,0,220]']
        run(exe,OUT/(name+'.png'),[f'dump_angle={angle}',*view])
    run(exe,OUT/'parts.png',['part="parts_layout"','$vpt=[270,180,75]','$vpd=1700','$vpr=[50,0,30]'])
    # 仅标识四件新结构，摆放图并不声称它们可以同盘打印。
    parts=Image.open(OUT/'parts.png').convert('RGB');pd=ImageDraw.Draw(parts)
    label=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',29)
    pd.text((22,18),'稳定版主件：窄低斗 / 短后翼 / 双筋雷达 / 三角侧框 / 可换夹片',font=label,fill='#263c48')
    pd.text((22,850),'打印朝向展示；大件各自一盘，实际支撑与附着边需切片确认。',font=label,fill='#3c5868')
    parts.save(OUT/'parts.png')
    frames=[]
    with tempfile.TemporaryDirectory(prefix='x2d-motion-') as tmp:
        for a in [0,10,20,30,40]:
            f=Path(tmp)/(str(a)+'.png');run(exe,f,[f'dump_angle={a}','$vpr=[67,0,220]']);frames.append(Image.open(f).convert('RGB'))
        seq=frames+frames[-2:0:-1]
        seq[0].save(OUT/'motion.gif',save_all=True,append_images=seq[1:],duration=450,loop=0)
    # 标题说明材料与一体主件，照片式整车视角保持无裁切。
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',31)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
    canvas=Image.new('RGB',(1800,900),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((24,15),'X2D · PETG 稳定优化版 / 窄低斗与三角支撑',font=font,fill='#263c48')
    d.text((24,60),'180×170×55 mm 小斗 · 后轴悬臂39→24 mm · 雷达降低15 mm',font=small,fill='#3c5868')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,110))
    d.text((24,800),'四柱短螺杆穿1.6 mm下沉台；0.5 kg为试验目标，实物扭矩、强度与防翻待测。',font=small,fill='#b2422d')
    d.text((24,841),'三角侧撑通过独立夹盖固定；V衬片试夹选档，主侧框无需按铜柱尺寸重打。',font=small,fill='#3c5868')
    canvas.save(OUT/'overview.png')
    # 两版使用相同相机和比例，避免缩放视角制造假改善。
    compare=Image.new('RGB',(1800,900),'#fafafa');cd=ImageDraw.Draw(compare)
    cd.text((24,15),'原版 → 稳定优化版（同视角 / 同比例）',font=font,fill='#263c48')
    for x,path,title in [(0,ROOT.parent/'x2d_dump_v1/exports/transport.png','原版：宽200 / 高70 / 后翼39 mm'),
                         (900,OUT/'transport.png','优化：宽170 / 高55 / 后翼24 mm')]:
        im=Image.open(path).convert('RGB');im.thumbnail((900,675));compare.paste(im,(x,110));cd.text((x+24,70),title,font=small,fill='#3c5868')
    cd.text((24,800),'雷达降低15 mm并双三角支承；四柱加可拆三角侧框，电子空间与柱高保持。',font=small,fill='#3c5868')
    cd.text((24,843),'结构及合法载荷包络改善；0.5 kg为目标，真实整车重心、防翻、PETG夹持仍需实测。',font=small,fill='#b2422d')
    compare.save(OUT/'comparison.png')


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
    # 侧框固定在底部，只需一次实际灰盒/相机检查，不重复未变N20内部。
    with tempfile.TemporaryDirectory(prefix='brace-fit-') as tmp:
        path=run(args.openscad,Path(tmp)/'brace.stl',['part="brace_intersection"'],True)
        assert path is None,'侧框或夹盖/衬片/硬件碰电子或相机'
    comparison_data=printed_comparison(records)
    (OUT/'printed_comparison.json').write_text(json.dumps(comparison_data,ensure_ascii=False,indent=2),encoding='utf-8')
    images(args.openscad)
    assert sha(SOURCE)==initial and sha(OLD/'drive.scad')==drive_hash,'导出期间源改变'
    # 按精确清单写ZIP，不把整车参照或旧安装座混成打印件。
    archive=OUT/'x2d-petg-stable-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)
        for rel,record in records.items():assert hashlib.sha256(z.read(rel)).hexdigest()==record['sha256']
    report={'source_sha256':initial,'drive_source_sha256':drive_hash,'material':'PETG','parts':records,
            'new_part_files':len(NEW),'reused_drive_files':len(DRIVE),'actual_mesh_contacts':contacts,
            'printed_comparison':comparison_data,'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records),'crc_pass':True},
            'images_sha256':{n:sha(OUT/n) for n in ['transport.png','mid.png','dump.png','parts.png','overview.png','comparison.png','motion.gif']},
            'slicer_status':'未运行Bambu Studio实际切片，打印床仅网格与裙边包络核验',
            'boundary':'PETG试装文件，未证明承载、实际配合、运动限位或防翻'}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS stable X2D new 15 + reused 9 STL; actual fit; full printed assembly comparison; views; ZIP',flush=True)


if __name__=='__main__':main()
