"""V11最小导出与固定配置离线切片入口。"""
# 旧版只读引用；导出冻结后不在验证或打包阶段重导，避免面排序改变哈希。
# 不连接打印机，所有耗材与时间均为官方切片器的离线估计。
from pathlib import Path
import argparse,hashlib,importlib.util,json,subprocess,sys,tempfile,concurrent.futures
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
V7=ROOT.parent/'x2d_upright_v7'
SOURCE=ROOT/'m3_posts.scad'
EXE='E:/rober/tools/openscad/openscad.com'
PARTS={'integrated_base':('base',None),'camera_bracket':('camera',None),'mount_coupon':('mount_coupon',None),
       'single_coupon':('single_coupon',None),'clamp_outer':('clamp_outer',None),'clamp_inner':('clamp_inner',None),
       'liner_m3_d5p1':('liner',5.1),'liner_m3_d5p2':('liner',5.2),'liner_m3_d5p3':('liner',5.3)}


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


def export_parts():
    # 样片和正式件共用孔形定义；只允许刚性归零，禁止缩放补偿规格差异。
    previous=json.loads((ROOT/'exports.json').read_text()) if (ROOT/'exports.json').exists() else {}
    math=load('v11_mesh_math',ROOT.parent/'x2d_lightweight_v6/export.py');result={}
    for name,(view,size) in PARTS.items():
        file=ROOT/(name+'.stl')
        # 已冻结件不重导；如需改型，明确删除目标再重导并重新实切。
        fresh=not file.exists()
        if fresh:cad(file,[f'v11_view="{view}"']+([f'sample_d={size}'] if size else []))
        m=trimesh.load_mesh(file,process=True);minimum=m.bounds[0].copy()
        # 肩、键和开槽必须属于同一功能体，孤立碎片不可作为可打印件交付。
        # 某些试衬原入口含侧向偏移，整体平移归零不改变V形截面。
        if name in previous and not fresh:
            assert previous[name]['sha256']==sha(file),name
            minimum=np.array(previous[name]['native_min_mm'])
        elif abs(minimum).max()>.00001:
            m.apply_translation(-minimum);m.export(file)
            m=trimesh.load_mesh(file,process=True)
        assert m.is_watertight and m.is_volume and math.components(m)==1,name
        assert abs(m.bounds[0]).max()<.00001,name
        result[name]={'sha256':sha(file),'native_min_mm':minimum.tolist(),'bounds_mm':m.bounds.tolist(),'volume_mm3':float(m.volume),'watertight':True,'connected_components':1}
        print('PASS STL',name,flush=True)
    save('exports.json',result)


def slice_parts(names):
    # 每种试配档只统计单件，选择后的八片装机数量另由数量表计算。
    # 固定官方完整JSON、工具EXE/DLL和原计量脚本，未降低墙数、支撑或附着。
    s=load('v11_slice_protocol',V7/'slice_compare.py');profiles=V7/'slicing_profiles'
    provenance=json.loads((profiles/'provenance.json').read_text(encoding='utf8'))
    exe=Path('E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe')
    assert sha(exe)==provenance['exe_sha256'] and sha(exe.with_name('BambuStudio.dll'))==provenance['dll_sha256']
    inputs={'contract':s.CONTRACT,'tool_exe_sha256':provenance['exe_sha256'],'tool_dll_sha256':provenance['dll_sha256'],
        'profiles_sha256':{n:sha(profiles/n) for n in ['machine.json','process.json','filament.json']},'orientation':'exported STL, translation only','bed':'Textured PEI Plate'}
    assert inputs['profiles_sha256']==provenance['profiles_sha256']
    report=json.loads((ROOT/'slicing.json').read_text()) if (ROOT/'slicing.json').exists() else {'parts':{}}
    # 逐件保存已完成结果，避免主件耗时使小样不能先交付。
    for name in names:
        # 从冻结STL取新缓存键，绝不沿用旧D7或旧小孔实切重量。
        assert name in PARTS
        record,reused,folder=s.slice_one(exe,ROOT/(name+'.stl'),Path(tempfile.gettempdir())/'rober-x2d-v6-slice-cache',inputs,sha(V7/'slice_compare.py'))
        report['parts'][name]={'record':record,'cache_reused':reused}
        # 支撑与模型分开保留，底座抬高和拆撑材料都不能充当机器配重。
        report.update(status='actual_fixed_profile_slices',inputs=inputs,scope='offline estimate; no printer submission')
        save('slicing.json',report)
        print('PASS SLICE',name,round(record['mass']['total_g'],6),'g',flush=True)


if __name__=='__main__':
    # 导出、切片独立运行，验收及包装不触碰冻结STL字节。
    p=argparse.ArgumentParser();p.add_argument('--export',action='store_true');p.add_argument('--slice',nargs='+',choices=list(PARTS));a=p.parse_args()
    if a.export:export_parts()
    if a.slice:slice_parts(a.slice)
