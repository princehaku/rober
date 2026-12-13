"""v7真实制造文件的路径、只读复用和刚体坐标公共入口。"""
# 所有旧目录仅作输入，当前报告和网格只能写到v7目录。
# 文件字节哈希用于冻结证据，不能用文件名推定网格相同。
from pathlib import Path
import hashlib,importlib.util,json,re,subprocess
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
# 根路径从实际脚本定位，调用工作目录不会改变派生输出目标。
REPO=ROOT.parents[3]
BASE=ROOT.parent/'x2d_lightweight_v6'
SOURCE=ROOT/'upright_dump.scad'
DRIVE=ROOT/'drive_v7.scad'
OUT=ROOT/'exports'
OPENSCAD='E:/rober/tools/openscad/openscad.com'
# 只有这两个网格允许变化，其余制造件必须保持历史字节。
CHANGED={'new_parts/base.stl','new_parts/lidar_bracket.stl'}
# 颜色归一化只用于几何源比较，不会改写制造文件。
COLOR=re.compile(r'\bcolor\(\s*("[^"\n]*"|\[[^\]\n]*\])\s*\)')


def sha(path):
    # 换行也纳入字节证据，Git局部属性另保护checkout。
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,data):
    # 派生数字统一以JSON落档，未知值保持null而非猜零。
    Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')


def load(name,path):
    # 只读加载旧数学定义，模块全局只在本进程内使用。
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def parameters():
    # 显式标量可同时用于SCAD护栏和Python独立核算。
    text=SOURCE.read_text(encoding='utf-8')
    values={m[1]:float(m[2]) for m in re.finditer(r'^([a-z_]+)=(-?[\d.]+);',text,re.M)}
    for key in ['tray_locked','tray_supported']:
        # 布尔参数单独读取，防止数字解析器默默漏掉运输锁止条件。
        values[key]=bool(re.search(r'^'+key+r'=true;',text,re.M))
    return values


def module_text(text,name):
    # 解析真实模块体，避免只比较同名函数或注释标题。
    start=text.index('module '+name+'(');begin=text.index('{',start)
    depth=1;i=begin+1
    while depth:
        # 大括号逐层配对，内层for和difference不会使模块过早结束。
        depth+=(text[i]=='{')-(text[i]=='}');i+=1
    return text[start:i]


def normalized(text):
    # 字面显示颜色不影响实体，其他表达式保持逐字比较。
    return COLOR.sub('color("DISPLAY_ONLY")',text)


def frozen_inputs():
    # 同时检查文件清单，新增/删除同样会使旧证据失效。
    frozen=json.loads((OUT/'frozen_inputs.json').read_text(encoding='utf-8'))
    for folder,files in frozen.items():
        # 冻结范围包括旧图片、压缩包和派生记录，避免旁路写入。
        root=REPO/folder
        actual={p.relative_to(root).as_posix():sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
        assert actual==files,folder
    return {name:len(files) for name,files in frozen.items()}


def reuse_proof():
    # 只有底座、雷达支架和四脚显示属于本轮改变。
    old=(BASE/'lightweight_dump.scad').read_text(encoding='utf-8')
    new=SOURCE.read_text(encoding='utf-8');matched={}
    for name in re.findall(r'module\s+(\w+)\s*\(',old):
        if name in ['base_body','lidar_bracket','sensors']:continue
        a,b=module_text(old,name),module_text(new,name)
        # 底座床面内九十度是唯一打印姿态变更，其他三十件的入口逐字不变。
        if name=='print_part':b=b.replace('if(name=="base") rotate([0,0,90]) translate(', 'if(name=="base") translate(',1)
        assert normalized(a)==normalized(b),name
        matched[name]=hashlib.sha256(normalized(b).encode()).hexdigest()
    # 老参数保持原值，新尺寸另命名，不能悄悄移动相机或执行器。
    baseline=load('v7_baseline_parameters',BASE/'verify.py').parameters()
    current=parameters()
    assert all(current[k]==v for k,v in baseline.items())
    # 物理接口不变量与模块文本同时核验，防止只改全局参数绕过复用。
    # 驱动仅换显示色，螺纹、齿轮、壳和打印姿态均不改。
    a=(BASE/'drive_v6.scad').read_text(encoding='utf-8')
    b=DRIVE.read_text(encoding='utf-8')
    assert normalized(a)==normalized(b)
    # 五金只有雷达脚数量变化，其余组和全部尺寸规格保持。
    before=json.loads((BASE/'bom.json').read_text(encoding='utf-8'))
    after=json.loads((ROOT/'bom.json').read_text(encoding='utf-8'))
    assert before['sku']==after['sku']
    aa={r['id']:r for r in before['groups']};bb={r['id']:r for r in after['groups']}
    assert all(bb[k]==v for k,v in aa.items() if k!='lidar_feet')
    # 三十件清单以最终v6字节为输入，改变件不会继承旧网格。
    manifest=json.loads((BASE/'exports/mesh_check.json').read_text(encoding='utf-8'))['parts']
    reused={rel:record['sha256'] for rel,record in manifest.items() if rel not in CHANGED}
    assert len(reused)==30
    # 返回基线和当前源摘要，让上级清单明确引用哪一版制造定义。
    return {'baseline_source_sha256':sha(BASE/'lightweight_dump.scad'),'current_source_sha256':sha(SOURCE),
            'old_numeric_parameters_unchanged':baseline,'unchanged_modules_except_color':matched,
            'driver_geometry_equal_except_color':True,'reused_STL_sha256':reused,
            'changed_STL':sorted(CHANGED),'frozen_directories':frozen_inputs()}


def scad(exe,path,definitions=(),source=SOURCE,allow_empty=False):
    # 进程参数独立传递，表达式不会被shell重新展开。
    command=[str(exe),'-o',str(path)]
    for definition in definitions:command+=['-D',definition]
    result=subprocess.run(command+[str(source)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    log=result.stdout+result.stderr
    # 空交集是预期结果，不能把其他编译失败当作Empty。
    if allow_empty and 'Current top level object is empty' in log:return None,log
    assert result.returncode==0 and 'ERROR:' not in log,log
    assert Path(path).is_file() and Path(path).stat().st_size>0,path
    return Path(path),log


def print_to_world_matrix(name,native_min):
    # 正式底座在CAD中先平移再床内转九十度，逆序不能颠倒。
    p=parameters();rotation=np.eye(3)
    translation={'base':[-p['frame_rear'],p['frame_half_width'],-p['pillar_height']],
                 'lidar_bracket':[-p['lidar_mount_x']+7,30,-p['pillar_height']-p['deck_thickness']]}[name]
    if name=='base':rotation=np.array([[0,-1,0],[1,0,0],[0,0,1]],dtype=float)
    result=np.eye(4);result[:3,:3]=rotation.T
    result[:3,3]=rotation.T@np.array(native_min)-translation
    return result


def world_mesh(name,records=None):
    # 最小点是在归零前实测的，不能继续用旧三角脚的Y最小点。
    records=records or json.loads((OUT/'mesh_check.json').read_text(encoding='utf-8'))['parts']
    rel='new_parts/'+name+'.stl';data=records[rel]
    assert sha(OUT/rel)==data['sha256']
    mesh=trimesh.load_mesh(OUT/rel,process=True)
    # 归零和平移都来自本轮数据，显式矩阵同时写到交付清单供交叉核对。
    transform=print_to_world_matrix(name,data['native_print_min_mm'])
    # 刚体矩阵比较同时保护平移、轴方向和旋转次序。
    assert np.allclose(data['print_to_assembly_matrix'],transform)
    mesh.apply_transform(transform)
    return mesh


def vertical_intervals(mesh,x,y,zlo=0,zhi=200):
    # 只读射线返回真实实体区间，孔中心为空而孔周必须有承压材料。
    triangles=mesh.triangles
    # 使用独立三角面射线算法，检查不依赖缺失的可选空间索引库。
    point=np.array([x,y,zlo]);direction=np.array([0.,0.,1.])
    edge1=triangles[:,1]-triangles[:,0];edge2=triangles[:,2]-triangles[:,0]
    h=np.cross(np.broadcast_to(direction,edge2.shape),edge2);a=np.einsum('ij,ij->i',edge1,h)
    good=abs(a)>1e-9;f=np.zeros_like(a);f[good]=1/a[good]
    s=point-triangles[:,0];u=f*np.einsum('ij,ij->i',s,h)
    q=np.cross(s,edge1);v=f*q[:,2];t=f*np.einsum('ij,ij->i',edge2,q)
    hits=sorted(set(np.round(t[good&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>=0)]+zlo,5)))
    # 几何端面可能有重合三角片，合并后再配对内外表面。
    assert len(hits)%2==0,(x,y,hits)
    return [[max(a,zlo),min(b,zhi)] for a,b in zip(hits[::2],hits[1::2]) if b>zlo and a<zhi]
