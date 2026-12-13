"""只生成真实CAD配色展示、逐件耗材表及冻结字节证明。"""
# 制造目录从不写入，颜色展示副本有独立文件名和清楚风险标识。
# 配色不会修复雷达本体防脱或高支架根部，这两项始终标为待改。
# 颜色属于显示属性，STL和Bambu Studio耗材分配仍独立处理。
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,json,os,re,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'x2d_lightweight_v6'
OUT=ROOT/'previews'
# 用户已有耗材映射只定义显示RGB，不给材料强度赋值。
GRAY='#929498';ORANGE='#f28c28';BLACK='#202124';WHITE='#f1f1ec'
# 只匹配颜色字面量，诊断分支中的条件表达式保持原文。
COLOR=re.compile(r'\bcolor\(\s*("[^"\n]*"|\[[^\]\n]*\])\s*\)')
HEADER='// 自动生成的配色展示副本；原v6制造源与打印包冻结。\n// 雷达本体防脱与高支架根部仍待修改；配色不代表结构加固。\n'
MAIN={k:GRAY for k in ['"#468eb0"','"#b7a86e"','"#dac390"','"#c9b27b"','"#4d879e"','"#c8b476"','"#438eae"','"#54a3bd"','"#d7bd77"','"#cdb678"','"tan"']}
MAIN.update({'"#e99b40"':ORANGE,'"#c85455"':'#414144','"#80cde3"':'#58595b','"#63727f"':'#626467'})
# 标准件、电机和PCB参照色不替换，打印驱动外壳变为不透明黑。
# 原透明壳颜色替换成单一RGB黑色，透明度不再用于展示内部。
DRIVE={'"#4b95ad"':BLACK,'[.3,.62,.72,.65]':BLACK,'"#e3b952"':GRAY,'"#dc7c36"':BLACK,'"#8ac780"':BLACK,'"#b6b9be"':GRAY,'"#89bd78"':BLACK,'"#d59f4c"':BLACK}
REMAP_MAIN={'<fasteners.scad>':'<../x2d_lightweight_v6/fasteners.scad>','<drive_v6.scad>':'<palette_drive.scad>','<joints.scad>':'<../x2d_lightweight_v6/joints.scad>'}
REMAP_DRIVE={k:v for k,v in REMAP_MAIN.items() if k!='<drive_v6.scad>'}


def sha(path):
    # 原始字节而非文本归一化哈希用于冻结制造文件和ZIP。
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    # 同时核文件清单，防止只比较已有文件而漏掉新增或删除。
    # 图片和切片JSON同样受保护，不能只冻结主源或STL。
    data={p.relative_to(BASE).as_posix():sha(p) for p in sorted(BASE.rglob('*')) if p.is_file()}
    assert len(data)==86,len(data)
    assert data['lightweight_dump.scad']=='5d0cb6bb31ac03d94d0c0f5a3e1450d0b78b2aff6d3ca5b495a0e364e29a8c7a'
    return data


def normalized(text):
    # 去掉显示颜色后代码必须逐字相同，不能借配色改孔位或尺寸。
    return COLOR.sub('color("DISPLAY_ONLY")',text)


def display_copy(name,target,palette,remaps):
    # 真正复制到新文件，禁止硬链接回旧制造源再修改。
    # 读取原字节保留换行形式，新文件写字节可避免二次CRLF翻译。
    source=BASE/name;old=source.read_bytes().decode('utf-8');changes=[]
    def recolor(match):
        literal=match[1]
        # 未列入打印件映射的铜柱、标准五金及实际PCB颜色保持参照。
        if literal not in palette:return match[0]
        changes.append({'from':literal,'to':palette[literal]})
        return 'color('+json.dumps(palette[literal])+')'
    changed=COLOR.sub(recolor,old)
    for before,after in remaps.items():changed=changed.replace(before,after)
    path=ROOT/target
    if path.exists():assert not os.path.samefile(path,source)
    path.write_bytes((HEADER+changed).encode('utf-8'))
    # 引用只作路径重定向，逆替换后还原同一制造依赖。
    restored=path.read_bytes().decode('utf-8').removeprefix(HEADER)
    for before,after in remaps.items():restored=restored.replace(after,before)
    # 反向恢复引用后精确比较，不能仅比较模块名或包围盒。
    assert normalized(restored)==normalized(old),name
    assert os.stat(path).st_nlink==1
    return {'original':name,'display_copy':target,'original_sha256':sha(source),'display_sha256':sha(path),'noncolor_code_sha256':hashlib.sha256(normalized(old).encode()).hexdigest(),'only_color_and_resolved_reference_changes':True,'color_replacements':changes}


def dependencies():
    # 两目录同层，厂家车模相对引用必须仍指向原文件。
    paths=['fasteners.scad','joints.scad','../../../vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl']
    result={}
    for rel in paths:
        original=(BASE/rel).resolve()
        display=(ROOT/('../x2d_lightweight_v6/'+rel if rel.endswith('.scad') else rel)).resolve()
        assert original==display and original.is_file(),rel
        result[rel]={'same_resolved_file':True,'sha256':sha(original)}
    return result


def color_rows():
    # 数量直接消费冻结清单，试片和备用档不算装车实体。
    parts=json.loads((BASE/'exports/mesh_check.json').read_text('utf-8'))['parts']
    # 固定使用原装机数量，四档备用衬片和六类试片分开列。
    installed=json.loads((BASE/'printed_bom.json').read_text('utf-8'))['parts']
    quantities={p['path']:p['quantity'] for p in installed};rows=[]
    coupons={'mount_coupon','hinge_coupon','brace_coupon','shaft_coupon','thread_coupon','male_coupon'}
    black={'lower_shell','upper_shell','slider','input_gear','shaft_cap'}
    for rel in parts:
        name=Path(rel).stem;quantity=quantities.get(rel,0)
        role='装机' if quantity else ('试片' if name in coupons else '备用衬片')
        # 未安装但又不属于已知试片/备用的项必须拦截，避免漏件。
        assert quantity or name in coupons or name.startswith('liner_d')
        label='白' if role=='试片' else ('橙' if name=='bucket' else ('黑' if name in black else '灰'))
        rows.append({'part':name,'STL':'../x2d_lightweight_v6/exports/'+rel,'color':label,'installed_quantity':quantity,'role':role})
    # 类别数、装机类别与实体数分别校验，防止数量表虚增。
    assert len(rows)==32 and sum(r['installed_quantity'] for r in rows)==35
    assert sum(r['role']=='装机' for r in rows)==22
    # CSV使用UTF8，Studio逐件选料或按颜色分批，不假设AMS。
    with (ROOT/'filament_colors.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (ROOT/'filament_colors.json').write_text(json.dumps({'STL_types':32,'installed_entities':35,'parts':rows},ensure_ascii=False,indent=2),encoding='utf-8')
    return rows


def render(exe,angle,name):
    # 只传视角和工作角，沿用原装配实体，绝不重新导出STL。
    raw=OUT/('raw_'+name+'.png')
    args=[exe,'-o',str(raw),'--imgsize=1200,900','--colorscheme=Tomorrow','-D',f'dump_angle={angle}','-D','$vpt=[-15,0,60]','-D','$vpd=1050',str(ROOT/'palette_preview.scad')]
    # 参数直接交给进程，不经shell解释文件路径和颜色字符串。
    result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace')
    assert result.returncode==0 and 'ERROR:' not in result.stderr,result.stderr
    image=Image.open(raw).convert('RGB');pix=np.array(image)
    # 先审计未加图注的真实CAD图，图注不能掩盖轮胎裁切。
    mask=np.max(abs(pix.astype(int)-pix[0,0].astype(int)),axis=2)>25
    yy,xx=np.where(mask);bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
    assert min(bounds[0],bounds[1],1199-bounds[2],899-bounds[3])>=8,bounds
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
    # 仅增加画布图注和色标，不对CAD像素重新染色。
    # 同相机的原CAD像素原尺寸粘贴，只扩展图注边界。
    canvas=Image.new('RGB',(1200,1030),'#fafafa');canvas.paste(image,(0,80));draw=ImageDraw.Draw(canvas)
    draw.text((18,8),'v6 配色展示｜'+('收斗' if angle==0 else '40°翻斗')+'｜灰框 / 橙斗 / 黑传动',font=font,fill='#252525')
    draw.text((18,45),'雷达本体防脱与高支架根部仍待修改；当前圆柱为占位。',font=small,fill='#b63f30')
    for x,(label,color) in zip([18,205,400,600],[('承重件 灰',GRAY),('斗 橙',ORANGE),('传动壳 黑',BLACK),('试片 白',WHITE)]):
        draw.rectangle([x,995,x+22,1017],fill=color,outline='#555');draw.text((x+31,992),label,font=small,fill='#333')
    draw.text((805,992),'金属/PCB为参照色',font=small,fill='#555');canvas.save(OUT/(name+'.png'))
    return {'angle_deg':angle,'OpenSCAD_exit':result.returncode,'raw_sha256':sha(raw),'preview_sha256':sha(OUT/(name+'.png')),'model_bounds_px':bounds,'not_clipped':True,'legend_added_without_recoloring_CAD_pixels':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--openscad',required=True);args=parser.parse_args()
    OUT.mkdir(exist_ok=True);before=snapshot();freeze=ROOT/'baseline_sha256.json'
    if freeze.exists():assert json.loads(freeze.read_text('utf-8'))==before
    else:freeze.write_text(json.dumps(before,indent=2),encoding='utf-8')
    # 展示副本可直接打开；主源和原依赖的路径关系另有逐项证明。
    copies=[display_copy('lightweight_dump.scad','palette_preview.scad',MAIN,REMAP_MAIN),display_copy('drive_v6.scad','palette_drive.scad',DRIVE,REMAP_DRIVE)]
    deps=dependencies();rows=color_rows()
    # 收斗和满倾都标雷达待修改，不能让黑灰配色掩盖结构问题。
    images=[render(args.openscad,0,'transport'),render(args.openscad,40,'dump')]
    # 所有展示完成后再核一次旧目录，不容许中间步骤改了制造输入。
    assert snapshot()==before
    # 全目录保护含源码、JSON、旧图片及两个工程/打印ZIP共八十六文件。
    report={'status':'display_only_complete','renderer_sha256':sha(Path(__file__)),'baseline_files_unchanged':86,'baseline_manifest_sha256':sha(freeze),'display_copies':copies,'reference_dependencies':deps,'images':images,'STL_types':len(rows),'installed_entities':sum(x['installed_quantity'] for x in rows),'roles':dict(Counter(x['role'] for x in rows)),'scope':'colors only; lidar retention and tall bracket root remain unresolved; no structural validation claimed'}
    (OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS 86 frozen files / color-only code equality / same dependency bytes / 2 OpenSCAD poses / 32 types / 35 installed / image bounds')


if __name__=='__main__':main()
