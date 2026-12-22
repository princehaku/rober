"""现行 CAD 校验共用的模型读取与离线切片接口。"""
from pathlib import Path
import hashlib, importlib.util, json, os, subprocess, tempfile

ROOT = Path(__file__).resolve().parent
SHARED = ROOT
SOURCE = ROOT/'stack.scad'
# 允许隔离工作区通过环境变量使用相同安装，工具二进制另有指纹校验。
TOOLS = Path(os.environ.get('ROBER_TOOLS', ROOT.parents[3]/'tools'))
EXE = str(TOOLS/'openscad/openscad.com')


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


def sha(p):
    # 以磁盘真实字节绑定切片输入，几何相似不能替代同源证据。
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(name,value):
    # 公开报告不保存本机TEMP绝对路径，缓存只保留其内容键。
    (ROOT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(name,path):
    # 复用冻结的数学实现和切片协议，不运行旧批次主函数。
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def cad(out,defs=(),source=SOURCE,empty=False):
    # 表达式逐项传参，避免Shell解释或相对入口偏移。
    cmd=[EXE,'-o',str(out)]
    for value in defs:cmd+=['-D',value]
    p=subprocess.run(cmd+[str(source)],capture_output=True,text=True,encoding='utf8',errors='replace',timeout=240)
    log=p.stdout+p.stderr
    # OpenSCAD空交集可能写stdout；其它错误不得按空集合放行。
    if empty and 'Current top level object is empty.' in log:return None,log
    assert p.returncode==0 and 'ERROR:' not in log,(p.returncode,log[-1800:])
    return out,log


def slice_parts(names):
    # 每类零件只切一件，装机数量另由现行发布包的数量表计算。
    # 固定官方完整JSON、工具EXE/DLL和原计量脚本，未降低墙数、支撑或附着。
    s=load('v11_slice_protocol',SHARED/'slice_compare.py');profiles=SHARED/'slicing_profiles'
    provenance=json.loads((profiles/'provenance.json').read_text(encoding='utf8'))
    exe=(TOOLS/'bambu-studio/2.9.2.65/bambu-studio.exe')
    assert sha(exe)==provenance['exe_sha256'] and sha(exe.with_name('BambuStudio.dll'))==provenance['dll_sha256']
    inputs={'contract':s.CONTRACT,'tool_exe_sha256':provenance['exe_sha256'],'tool_dll_sha256':provenance['dll_sha256'],
        'profiles_sha256':{n:sha(profiles/n) for n in ['machine.json','process.json','filament.json']},'orientation':'exported STL, translation only','bed':'Textured PEI Plate'}
    assert inputs['profiles_sha256']==provenance['profiles_sha256']
    report=json.loads((ROOT/'slicing.json').read_text()) if (ROOT/'slicing.json').exists() else {'parts':{}}
    # 逐件保存已完成结果，避免主件耗时使小样不能先交付。
    for name in names:
        # 缓存键包含网格和配置指纹，脚本变化则按新逻辑重算已有刀路用料。
        assert name in PARTS
        record,reused,folder=s.slice_one(exe,ROOT/(name+'.stl'),Path(tempfile.gettempdir())/'rober-x2d-v6-slice-cache',inputs,sha(SHARED/'slice_compare.py'))
        report['parts'][name]={'record':record,'cache_reused':reused}
        # 支撑与模型分开保留，底座抬高和拆撑材料都不能充当机器配重。
        report.update(status='actual_fixed_profile_slices',inputs=inputs,scope='offline estimate; no printer submission')
        save('slicing.json',report)
        print('PASS SLICE',name,round(record['mass']['total_g'],6),'g',flush=True)
