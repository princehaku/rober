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
SOURCE=ROOT/'x2d_dump.scad'
OUT=ROOT/'exports'
OLD=ROOT.parent/'n20_printed_drive_v0'
NEW=['base','bucket','lidar_bracket','camera_bracket','mount_coupon','hinge_coupon']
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
    return {'sha256':sha(path),'extents_mm':e.tolist(),'bounds_mm':mesh.bounds.tolist(),
            'volume_mm3':float(mesh.volume),'watertight':True,'connected_components':1,
            'main_nozzle_brim5_fits':True,'dual_intersection_brim5_fits_rotatable':bool(dual)}


def contact_record(path,kind,angle):
    # 正常相邻端面可以生成零体积面网格，必须限定到已设计接触平面。
    if path is None:return {'empty':True,'volume_mm3':0}
    m=trimesh.load_mesh(path,process=False)
    assert abs(m.volume)<1e-6,(kind,'实体穿透',m.volume)
    if len(m.vertices) and kind=='rear_hardware_intersection':
        assert np.all(abs(abs(m.vertices[:,1])-104)<.002),m.bounds
        plane={'contact_plane_abs_y_mm':104}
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
    run(exe,OUT/'parts.png',['part="parts_layout"','$vpt=[240,180,75]','$vpd=1500','$vpr=[50,0,30]'])
    # 仅标识四件新结构，摆放图并不声称它们可以同盘打印。
    parts=Image.open(OUT/'parts.png').convert('RGB');pd=ImageDraw.Draw(parts)
    label=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',29)
    pd.text((22,18),'X2D新主件：一体底座 / 一体斗 / 雷达架 / 相机架',font=label,fill='#263c48')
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
    d.text((24,15),'X2D · PETG 一体斗 / 一体承力底座',font=font,fill='#263c48')
    d.text((24,60),'180×200×70 mm 小斗 · N20 3V / 60RPM · 二层雷达 / 一层相机',font=small,fill='#3c5868')
    for x,name in [(0,'transport'),(900,'dump')]:
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,110))
    d.text((24,800),'四柱短螺杆穿1.6 mm下沉台；0.5 kg为试验目标，实物扭矩、强度与防翻待测。',font=small,fill='#b2422d')
    d.text((24,841),'新大件可整件打印；后轴、驱动壳和设备固定仍可拆。先试孔位、D轴和螺纹试片。',font=small,fill='#3c5868')
    canvas.save(OUT/'overview.png')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',required=True);args=parser.parse_args()
    OUT.mkdir(exist_ok=True);(OUT/'new_parts').mkdir(exist_ok=True);(OUT/'drive_reused').mkdir(exist_ok=True)
    initial=sha(SOURCE);drive_hash=sha(OLD/'drive.scad');records={}
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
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
            for kind in ['motion_intersection','rear_hardware_intersection']:
                path=run(args.openscad,Path(tmp)/(kind+str(a)+'.stl'),[f'part="{kind}"',f'dump_angle={a}'],True)
                contacts.append({'angle':a,'kind':kind,**contact_record(path,kind,a)})
                print('PASS actual mesh fit',a,kind,flush=True)
    images(args.openscad)
    assert sha(SOURCE)==initial and sha(OLD/'drive.scad')==drive_hash,'导出期间源改变'
    # 按精确清单写ZIP，不把整车参照或旧安装座混成打印件。
    archive=OUT/'x2d-petg-print-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for rel in records:z.write(OUT/rel,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(records)
        for rel,record in records.items():assert hashlib.sha256(z.read(rel)).hexdigest()==record['sha256']
    report={'source_sha256':initial,'drive_source_sha256':drive_hash,'material':'PETG','parts':records,
            'new_part_files':len(NEW),'reused_drive_files':len(DRIVE),'actual_mesh_contacts':contacts,
            'archive':{'file':archive.name,'sha256':sha(archive),'entries':len(records),'crc_pass':True},
            'images_sha256':{n:sha(OUT/n) for n in ['transport.png','mid.png','dump.png','parts.png','overview.png','motion.gif']},
            'slicer_status':'未运行Bambu Studio实际切片，打印床仅网格与裙边包络核验',
            'boundary':'PETG试装文件，未证明承载、实际配合、运动限位或防翻'}
    (OUT/'export_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS X2D new 6 + reused 9 STL; actual fit; views; ZIP',flush=True)


if __name__=='__main__':main()
