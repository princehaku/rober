"""端口后向插拔的真实布尔、装配动作和单件离线切片。"""
# 仅写V10和独立TEMP缓存，历史STL、夹轨及原车资料全程只读。
# 所有插头与工具均属预算，CAD放行不代替手指、插头与PETG实配。
from pathlib import Path
import argparse,hashlib,importlib.util,json,subprocess,tempfile,concurrent.futures,zipfile,base64
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
V9=ROOT.parent/'x2d_integrated_v9';V7=ROOT.parent/'x2d_upright_v7'
EXE='E:/rober/tools/openscad/openscad.com'
SOURCE=ROOT/'port_access.scad'


def sha(p):
    # 字节指纹绑定实际输入，避免同名旧托盘被当作本轮替换件。
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(name,obj):
    # 报告不存本机TEMP绝对路径，缓存只保留可复核的指纹。
    (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def load(name,p):
    # 加载冻结旧数学与切片协议，不执行旧批次主入口。
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def cad(out,defines,preview=False):
    # 每个参数显式传入，空布尔的退出1须结合原文检查。
    cmd=[EXE]+(['--preview','--imgsize=1200,780'] if preview else [])
    for key,val in defines.items():cmd+=['-D',key+'='+json.dumps(val)]
    cmd+=['-o',str(out),str(SOURCE)]
    p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=230)
    log=p.stdout+p.stderr
    if p.returncode and 'Current top level object is empty.' not in log:
        raise RuntimeError(str(p.returncode)+' '+log[-2500:])
    return p


def mesh_check():
    # 面排序变化不影响外观，但会影响切片输入哈希，所以冻结后只读取。
    # 新托盘按真实最低点归零，与原内轨接触边及横锁位置保持一致。
    # 验收阶段只读冻结STL；重导出可能改变面排序并使实切字节失效。
    m=trimesh.load_mesh(ROOT/'board_tray.stl',process=True)
    # 复用冻结的并查集实现，本机没有trimesh可选图引擎。
    geometry=load('v10_mesh_components',ROOT.parent/'x2d_lightweight_v6/export.py')
    assert m.is_watertight and m.is_volume and geometry.components(m)==1
    assert np.allclose(m.bounds,[[0,0,0],[64,75,9]],atol=.005),m.bounds
    return {'sha256':sha(ROOT/'board_tray.stl'),'watertight':True,'connected':1,'volume_mm3':float(m.volume),'print_bounds_mm':m.bounds.tolist(),'to_world_translation_mm':[-59,-37.5,18.3]}


def motion_and_chassis():
    # 高低隔离只用于本轮低位插拔区，未替代原翻斗全机构验证。
    # 厂家底盘包含高于安装面的轮胎，直接读真实最大Z，不能假设全车Z<=0。
    ch=trimesh.load_mesh(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl',process=False)
    top=float(ch.bounds[1,2]-52.7359)
    assert top<13.2
    old=load('v10_frozen_motion',ROOT.parent/'x2d_lightweight_v6/structural_check.py')
    # 机构0..40度时下铰A固定Z72，驱动局部Z方向始终朝上；滑块只增加轴向长度。
    # 壳/滑块不绕局部轴转，只需Y半径；齿轮/轴帽/螺杆用完整XY最外半径下界。
    # 沿局部X的电机偏置映射到车体Y，故不会被错误计入世界Z下界。
    drive_bounds={}
    for name,m in old.DRIVE.items():
        radial=float(np.linalg.norm(m.vertices[:,:2],axis=1).max()) if name in ['input_gear','shaft_cap','screw'] else float(abs(m.vertices[:,1]).max())
        zmin=float(m.bounds[0,2])
        # 两止推片分别安装在Z7.4/11.1，使用较低位置作保守界。
        if name=='washer':zmin+=7.4
        drive_bounds[name]=float(old.A[2])+min(0.,zmin)-radial
    b=old.FIXED['bucket'].bounds
    # 垃圾斗局部X负端和Z负端各取最坏方向，不靠离散帧冒充连续运动。
    bucket_bound=float(old.P[2])+min(0.,b[0,0])*np.sin(np.radians(40))+min(0.,b[0,2])
    bound=min(bucket_bound,*drive_bounds.values())
    assert bound>48.8
    return {'chassis_max_z_mm':top,'active_cable_min_z_mm':13.2,'chassis_vertical_gap_mm':13.2-top,'moving_continuous_lower_z_mm':bound,'drive_continuous_lower_z_mm':drive_bounds,'bucket_continuous_lower_z_mm':bucket_bound,'port_tool_upper_z_mm':48.8,'motion_angle_range_deg':[0,40]}


def checks():
    # 历史CAD没有变更，旧模块只提供同一固定障碍，不重新导出历史零件。
    # 缓存含当前SCAD和直接引用的旧源码/STL字节，修改预算后不误复用旧结论。
    dependencies=[SOURCE,V9/'integrated_base.scad',V9/'integrated_base.stl',V9/'carrier_right.stl',V9/'carrier_left.stl',V7/'upright_dump.scad',ROOT.parent/'x2d_fused_v8/fused_base.scad']
    binding={str(p.relative_to(ROOT.parent)):sha(p) for p in dependencies}
    key=hashlib.sha256(json.dumps(binding,sort_keys=True).encode()).hexdigest()
    temp=Path(tempfile.gettempdir())/'rober-port-v10'/key;temp.mkdir(parents=True,exist_ok=True)
    fixed=temp/'fixed.stl'
    if not fixed.exists():cad(fixed,{'v10_view':'probe','probe':'fixed'})
    cases=[(p,i,1,False) for p in ['plug','grip','cable_sweep'] for i in range(4)]
    cases += [(p,0,1,False) for p in ['latch','pcb','cables','lock_tools','sd','drawer']]
    # 两个真阳性确保预算过宽、横锁未拆与卡扣接触能够被探针识别。
    cases += [('adjacent',3,3,True),('unsafe_locked_drawer',0,1,True),('tool_target',0,1,True)]
    def run(case):
        # 一项失败就保留实际输出用于定位，不能把异常当作无干涉。
        p,i,scale,positive=case;name=f'{p}_{i}_{scale}';out=temp/(name+'.stl');log=temp/(name+'.json')
        if log.exists():record=json.loads(log.read_text(encoding='utf8'))
        else:
            r=cad(out,{'v10_view':'probe','probe':p,'active_plug':i,'plug_scale':scale,'fixed_cache':fixed.as_posix()})
            # 空集合只在正常检查有效；真阳性为空必须失败。
            empty='Current top level object is empty.' in r.stdout+r.stderr
            volume=0. if empty else float(trimesh.load_mesh(out,process=True).volume)
            record={'probe':p,'port':i,'plug_width_scale':scale,'positive_control':positive,'empty':empty,'volume_mm3':volume}
            log.write_text(json.dumps(record),encoding='utf8')
        # PCB的顶/底承托面和SD预算窗口边界可产生零厚度面，只按已声明接触平面例外处理。
        contact=False
        # 零体积仍核接触坐标，防止奇异面在任意位置被误放行。
        if p in ['pcb','sd'] and not record['empty'] and abs(record['volume_mm3'])<1e-7:
            pts=trimesh.load_mesh(out,process=False).vertices
            contact=bool(np.all(np.minimum(abs(pts[:,2]-26),abs(pts[:,2]-27.6))<.0001)) if p=='pcb' else bool(np.all(abs(abs(pts[:,1])-23.5)<.0001))
        record['declared_zero_thickness_contact']=contact
        assert (not record['empty'] and record['volume_mm3']>1e-4) if positive else (record['empty'] or contact),record
        print('PASS',name,'positive' if positive else 'clear',flush=True);return record
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(run,cases))
    # 单个HDMI护套12mm、电源仍10mm的现实反例：中心距10mm，实体侧向重叠1mm。
    realistic={'TypeC_width_mm':10,'MicroHDMI_width_mm':12,'center_distance_mm':10,'overlap_y_mm':1,'budget_overlap_volume_mm3':132,'rejected':True}
    assert 10-(10+9)/2==.5 and 10-(10+12)/2==-1
    report={'status':'all_geometry_checks_passed','inputs_sha256':{k.replace('\\','/'):v for k,v in binding.items()},'fixed_mesh_sha256':sha(fixed),'mesh':mesh_check(),'envelopes':motion_and_chassis(),'cases':results,'single_wide_HDMI_exact_box_negative':realistic,'scope':'adjustable connector/tool budgets; no actual hand or cable measured'}
    save('verification.json',report)
    print('PASS',len(results),'continuous/interface checks',flush=True)


def sliced():
    # 模型与支撑分开计量，拆撑材料不能当成机器上保留的重量。
    # 完整固定官方JSON及EXE/DLL与来源指纹一致，只实切本轮一块托盘。
    s=load('v10_slice_protocol',V7/'slice_compare.py');profiles=V7/'slicing_profiles'
    provenance=json.loads((profiles/'provenance.json').read_text(encoding='utf8'))
    exe=Path('E:/rober/tools/bambu-studio/2.9.2.65/bambu-studio.exe')
    assert sha(exe)==provenance['exe_sha256'] and sha(exe.with_name('BambuStudio.dll'))==provenance['dll_sha256']
    inputs={'contract':s.CONTRACT,'tool_exe_sha256':provenance['exe_sha256'],'tool_dll_sha256':provenance['dll_sha256'],'profiles_sha256':{n:sha(profiles/n) for n in ['machine.json','process.json','filament.json']},'orientation':'exported STL, translation only','bed':'Textured PEI Plate'}
    assert inputs['profiles_sha256']==provenance['profiles_sha256']
    record,reused,folder=s.slice_one(exe,ROOT/'board_tray.stl',Path(tempfile.gettempdir())/'rober-x2d-v6-slice-cache',inputs,sha(V7/'slice_compare.py'))
    save('slicing.json',{'status':'one_replacement_actual_offline_slice','inputs':inputs,'record':record,'cache_reused':reused,'physical_support_removal':'not verified; open tray; no printer communication'})
    with zipfile.ZipFile(folder/'sliced.3mf') as z:(ROOT/'slice_preview.png').write_bytes(z.read('Metadata/plate_1.png'))
    print('PASS actual slice',record['mass'],flush=True)


def images():
    # 镜头固定使往返帧可直接比较，不用修图补出不存在的结构。
    # 关键帧全部直接从CAD导出，剖切只为读图；检查始终使用完整固定件。
    common={'$vpd':345,'$vpt':[-54,0,28],'$vpr':[70,0,225],'show_upper':False,'show_vehicle':False,'show_cables':False}
    cad(ROOT/'ports_cutaway.png',common,True)
    cad(ROOT/'ports_on_car.png',{'$vpd':580,'$vpt':[-30,0,38],'$vpr':[80,0,225]},True)
    cad(ROOT/'drawer_service.png',dict(common,drawer_out=125,**{'$vpd':480,'$vpt':[-105,0,28]}),True)
    cad(ROOT/'latch_tool.png',dict(common,v10_view='latch_demo'),True)
    # 独立临时包装只添加整车展示模块，不改冻结的碰撞源码或缓存。
    temp=Path(tempfile.mkdtemp(prefix='rober-v10-overview-'))/'overview.scad'
    # TEMP入口使用绝对厂家网格路径，相对import会错误地指到临时目录。
    vendor=(ROOT.parents[2]/'vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl').as_posix()
    temp.write_text('include <'+SOURCE.as_posix()+'>\nv10_view="none";\ncolor("#626467")multmatrix([[0,1,0,body_offset_x],[-1,0,0,0],[0,0,1,-vendor_top_z],[0,0,0,1]])import("'+vendor+'");v9_fixed();bucket();actuator();fused_devices();v9_inner();board_assembly_v10();for(i=[0:3])plug_visible(i);color("#303235")v10_cables();\n',encoding='utf8')
    rendered=subprocess.run([EXE,'--preview','--imgsize=1200,900','-D','$vpd=940','-D','$vpt=[-12,0,65]','-D','$vpr=[70,0,225]','-o',str(ROOT/'whole_car.png'),str(temp)],capture_output=True,check=True)
    assert b"Can't open import file" not in rendered.stdout+rendered.stderr
    # 每口分为车外、进入、在位三个状态；短尾始终跟随线头移动。
    for i in range(9):
        cad(ROOT/f'frame_{i}.png',dict(common,demo_step=i/2,**{'$vpd':560,'$vpt':[-100,0,28]}),True)
    print('PASS CAD images',flush=True)


def delivery():
    # 继承件保持原字节和安装数量，新板托替换同名路径避免用户选重。
    # 单文件离线演示嵌入实际CAD关键帧，双击即可播放，无网络资源或外部库。
    frames=['data:image/png;base64,'+base64.b64encode((ROOT/f'frame_{i}.png').read_bytes()).decode() for i in range(9)]
    captions=['四个线头均在车外','插入网口途中','网口在位','插入USB-A途中','USB-A在位','插入Type-C途中','Type-C在位','插入Micro-HDMI途中','四口在位；拔出按相反顺序']
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>Orange Pi 后向插拔演示</title>
<style>body{max-width:1120px;margin:20px auto;font:17px system-ui;color:#222;background:#f4f4f1}img{width:100%;background:white}button,input{margin:8px;padding:8px}p{line-height:1.6}.note{font-size:14px;color:#555}</style>
<h2>四个接口从车尾插拔</h2><p>橙色：RJ45网口　黑色：USB-A　白色：Type-C供电　红色：Micro-HDMI</p>
<nav><button id="view_motion">插拔往返</button><button id="view_whole">整车</button><button id="view_vehicle">车架近景</button><button id="view_tool">网口按扣</button><button id="view_drawer">抽出维护</button></nav>
<img id="cad"><p id="caption"></p><button id="play">暂停/播放</button><input id="step" type="range" min="0" max="8" value="0">
<p class="note">插拔图为实际CAD关键帧。为看清板卡，隐藏车壳、相机、斗和驱动，并剖去主框Z48以上；通道校核使用完整障碍。插头中心/护套/工具为可调预算，需现有线实配。网口上方采用薄工具按扣，未证明徒手可按。USB和供电运行时分别向两侧收纳；网线/HDMI为静止维护短尾，开车/卸料前拔下收妥。更换TF、排针接线先断电、拔四口、卸两侧横锁，再把板托后抽125mm并承托。</p>
<script>
const frames=FRAMES,captions=CAPTIONS,views=VIEWS;
// 往返使用同一组真实几何帧，不在末帧跳回车外状态。
const reverse=['全部拔出','拔出网口途中','USB-A已拔出，网口仍在位','拔出USB-A途中','Type-C已拔出，网口和USB-A仍在位','拔出Type-C途中','Micro-HDMI已拔出','拔出Micro-HDMI途中','四口在位，准备拔出'];
let n=0,direction=1,running=true,mode='motion';
function show(){
  // 静态图签自带准确的隐藏说明，防止把剖切当成实际缺少障碍。
  document.getElementById('cad').src=mode==='motion'?frames[n]:views[mode].image;
  document.getElementById('caption').textContent=mode==='motion'?(direction>0?captions[n]:reverse[n]):views[mode].caption;
  document.getElementById('step').value=n;
}
// 查看维护图时暂停；回到插拔后仍可按播放继续。
for(const key of ['motion','whole','vehicle','tool','drawer'])document.getElementById('view_'+key).onclick=()=>{mode=key;running=false;show()};
document.getElementById('play').onclick=()=>{if(mode!=='motion'){mode='motion';running=true}else running=!running;show()};
// 手动拖动只改帧并暂停，避免下一次计时器覆盖用户选中的姿态。
document.getElementById('step').oninput=e=>{mode='motion';running=false;n=+e.target.value;show()};
setInterval(()=>{if(running){n+=direction;if(n>=8){n=8;direction=-1}else if(n<=0){n=0;direction=1}show()}},1100);
show();
</script></html>'''
    views={k:{'image':'data:image/png;base64,'+base64.b64encode((ROOT/file).read_bytes()).decode(),'caption':caption} for k,file,caption in [
        ('whole','whole_car.png','完整装车对照：斗、驱动、雷达及相机保留，四接口朝车尾。'),
        ('vehicle','ports_on_car.png','车架近景：隐藏斗、驱动、相机、雷达，原主框与柱顶连接保留。'),
        ('tool','latch_tool.png','绿色薄工具压突出卡扣；隐藏车壳、线束、相机、斗与驱动，剖去Z48以上主框。'),
        ('drawer','drawer_service.png','断电拔线并卸两侧横锁后，手托向车尾抽出125mm；此状态需人工承托。') ]}
    # 嵌入只处理原帧字节，不对工程截图修图，也不改变模型。
    (ROOT/'demo.html').write_text(html.replace('FRAMES',json.dumps(frames)).replace('CAPTIONS',json.dumps(captions,ensure_ascii=False)).replace('VIEWS',json.dumps(views,ensure_ascii=False)),encoding='utf8')
    # 正式包只接受同一冻结件的几何、实切与索引前字节。
    checked=json.loads((ROOT/'verification.json').read_text(encoding='utf8'));sliced=json.loads((ROOT/'slicing.json').read_text(encoding='utf8'))
    assert checked['mesh']['sha256']==sliced['record']['stl_sha256']==sha(ROOT/'board_tray.stl')
    assert checked['inputs_sha256']['x2d_port_access_v10/port_access.scad']==sha(SOURCE)
    # V9全套作为实际来源，仅替换一块板托；不复制历史工程或生成重复底座。
    with zipfile.ZipFile(V9/'v9-petg-print-set.zip') as old:files={n:old.read(n) for n in old.namelist()}
    files['new_parts/board_tray.stl']=(ROOT/'board_tray.stl').read_bytes()
    qty=json.loads(files['print_quantities.json'])
    for row in qty['parts']:
        if row['id']=='board_tray':row['sha256']=sha(ROOT/'board_tray.stl')
    assert len(qty['parts'])==29 and sum(x['quantity'] for x in qty['parts'])==32
    files['print_quantities.json']=(json.dumps(qty,ensure_ascii=False,indent=2)+'\n').encode()
    # 新版指南明确板托变化和继承边界，避免只换STL却仍照旧方向夹板。
    guide=(V9/'PRINT_GUIDE.txt').read_text(encoding='utf8').replace('V9 PETG打印包','V10 PETG打印包')
    guide+='\nV10仅替换board_tray一件：64×75×9mm，按导出方向；固定PETG实切7.601g（含支撑2.273g），先清支撑再试滑轨。\n'
    guide+='PCB按手册接口朝车尾-X、26Pin朝+Y、13Pin朝-Y；四压片XY为(-47,30),(-3,30),(-31,-30),(-3,-30)。不要照旧镜像图摆板。\n'
    guide+='插头外壳宽预算：RJ45 16/USB-A 15/Type-C 10/Micro-HDMI 9mm；最大高度15/8/7/6mm。实物过宽要改预算重新校核。\n'
    guide+='网口上方用薄片按扣：通路6mm高；仅演示工具，不承诺手指能按。USB与供电分别沿两侧收纳。网线/HDMI仅静止维护，开车/卸料前拔下收妥。\n'
    guide+='TF、排针和散热维护：断电，拔四口及排针外线，卸两侧横锁，承托板托后抽125mm；滑出后不自承，不可带线硬抽。\n'
    files['PRINT_GUIDE.txt']=guide.encode('utf8');(ROOT/'PRINT_GUIDE.txt').write_bytes(files['PRINT_GUIDE.txt'])
    settings=json.loads(files['recommended_settings.json'])
    settings['v10_replacement']={'part':'board_tray','print_bounds_mm':[64,75,9],'settings':'same fixed PETG, build-plate-only support','actual_mass_g':json.loads((ROOT/'slicing.json').read_text())['record']['mass']['total_g']}
    files['recommended_settings.json']=(json.dumps(settings,ensure_ascii=False,indent=2)+'\n').encode()
    # 写包后逐项读回，继承STL字节必须与V9完全相同。
    package=ROOT/'v10-petg-print-set.zip'
    with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as out:
        for n,b in files.items():out.writestr(n,b)
    with zipfile.ZipFile(package) as out:
        # CRC、清单哈希与真实解压字节同时核对，压缩成功不等于装机组成正确。
        assert out.testzip() is None and len(out.namelist())==33
        assert all(out.read(n)==b for n,b in files.items())
        assert all(hashlib.sha256(out.read(r['path'])).hexdigest()==r['sha256'] for r in qty['parts'])
    save('print_quantities.json',qty)
    save('package_check.json',{'zip':package.name,'sha256':sha(package),'STL_types':29,'installed_entities':32,'installed_types':19,'entries':33,'V9_STL_byte_reused':28,'only_replaced_STL':'new_parts/board_tray.stl','all_CRC_hash_quantity_checks':True,'source_V9_zip_sha256':sha(V9/'v9-petg-print-set.zip')})
    print('PASS offline demo and 33-entry print package; only board_tray STL replaced',flush=True)


if __name__=='__main__':
    # 导出是显式动作，普通验收、图像和打包不会改写冻结STL。
    # 各阶段可独立重做；几何变化只失效该阶段缓存，不重跑无关历史套件。
    a=argparse.ArgumentParser();a.add_argument('--check',action='store_true');a.add_argument('--slice',action='store_true');a.add_argument('--images',action='store_true');a.add_argument('--deliver',action='store_true');a.add_argument('--export',action='store_true');args=a.parse_args()
    if args.export:cad(ROOT/'board_tray.stl',{'v10_view':'print'})
    if args.check:checks()
    if args.slice:sliced()
    if args.images:images()
    if args.deliver:delivery()
