"""导出v7两改件并以当前字节清单继承三十件。"""
# 新网格必须保留归零前最小点，后续以此逆回装车坐标。
# 接触、图片和包作为后续阶段，parts-only不能宣称它们通过。
from pathlib import Path
import argparse,ast,hashlib,json,re,shutil,zipfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from common import ROOT,BASE,SOURCE,DRIVE,OUT,OPENSCAD,CHANGED,sha,save,load,parameters,reuse_proof,scad,print_to_world_matrix


def parts(exe):
    # 复用旧的网格测量定义，输入路径和新清单独立绑定。
    old=load('v7_mesh_math',BASE/'export.py')
    baseline=json.loads((BASE/'exports/mesh_check.json').read_text(encoding='utf-8'))['parts']
    records={}
    previous=json.loads((OUT/'mesh_check.json').read_text(encoding='utf-8')) if (OUT/'mesh_check.json').exists() else {}
    # 制造指纹只绑定源和五金，脚本说明调整不会无故重导已实切的STL。
    fingerprint=sha(SOURCE)+sha(ROOT/'fasteners.scad')
    # 先证明未改制造模块与参数，再复制对应的STL字节。
    proof=reuse_proof()
    for rel,record in baseline.items():
        target=OUT/rel;target.parent.mkdir(exist_ok=True,parents=True)
        # 所有交付路径沿原分类，打印数量表可以逐件找到文件。
        if rel not in CHANGED:
            shutil.copyfile(BASE/'exports'/rel,target)
            assert sha(target)==record['sha256']
            item=old.mesh_record(target)
            # 历史归零偏移来自历史清单，不能从已归零文件再推一次。
            item['native_print_min_mm']=record['native_print_min_mm']
            item['inherited_v6_byte_sha256']=record['sha256']
        else:
            prior=previous.get('parts',{}).get(rel,{})
            # 只在制造源/五金和实际字节同时匹配时复用本轮导出。
            if target.exists() and previous.get('changed_source_fingerprint')==fingerprint and sha(target)==prior.get('sha256'):
                item=old.mesh_record(target)
                item['native_print_min_mm']=prior['native_print_min_mm']
                # 即使复用本轮网格也重新做闭合体、连通和打印范围检查。
            else:
                raw=target.with_name(target.stem+'.raw.stl')
                scad(exe,raw,[f'part="{target.stem}"'])
                shutil.copyfile(raw,target);item=old.mesh_record(target,normalize=True)
                # 调试原网格不进入交付件清单，成功归零后只保正式文件。
                raw.unlink()
            item['print_to_assembly_matrix']=print_to_world_matrix(target.stem,item['native_print_min_mm']).tolist()
            item['native_rotation_about_bed_Z_deg']=90 if target.stem=='base' else 0
            # 装车逆矩阵与制造旋转一同记录，后续可脱离脚本独立验算。
        records[rel]=item
        print('PASS v7 mesh',rel,item['extents_mm'],flush=True)
    assert len(records)==32
    # 原mesh工具已核闭合体/单连通/正体积/Z0和双侧五毫米边。
    save(OUT/'mesh_check.json',{'source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE),
          'changed_source_fingerprint':fingerprint,'parts':records,'reuse_proof':proof,
          'scope':'2 v7 exported changes +30 v6 byte-inherited; no contacts or physical strength claim'})
    return records


def images(exe):
    # 整车相机保持已审姿态，局部另补俯视，让四个固定点可直接数出。
    checkpoint=OUT/'image_check.json'
    if checkpoint.exists():
        previous=json.loads(checkpoint.read_text(encoding='utf-8'))
        expected=sha(SOURCE)+sha(ROOT/'views.scad')+sha(Path(__file__))
        # 只有源、镜头生成代码和全部图像字节相同，才复用已审画面。
        hashes={**{n+'.png':r['sha256'] for n,r in previous.get('raw',{}).items()},**previous.get('composites',{})}
        if previous.get('input_fingerprint')==expected and all((OUT/n).exists() and sha(OUT/n)==h for n,h in hashes.items()):
            print('REUSE final images with current source/view/export hash',flush=True);return
    old=load('v7_image_command',BASE/'export.py');audit={}
    for name,defs,src in [
        # 两姿态均渲染正式装配，未用缩放或修改斗体制造视觉让位。
        ('transport_raw',['dump_angle=0','$vpt=[-15,0,60]','$vpd=1050'],SOURCE),
        ('dump_raw',['dump_angle=40','$vpt=[-15,0,60]','$vpd=1050'],SOURCE),
        ('foot_raw',['part="none"','scene="foot"'],ROOT/'views.scad'),
        ('foot_plan_raw',['part="none"','scene="foot_plan"','$vpr=[0,0,0]','$vpt=[104,0,62]','$vpd=390'],ROOT/'views.scad')]:
        old.run(exe,OUT/(name+'.png'),defs,source=src)
        im=Image.open(OUT/(name+'.png')).convert('RGB');a=np.array(im,dtype=int)
        mask=np.max(abs(a-a[0,0]),axis=2)>25;y,x=np.where(mask)
        # 背景差分取模型最外边，标题和说明尚未加进原图。
        assert len(x)>100,name
        bounds=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
        assert min(bounds[0],bounds[1],im.width-1-bounds[2],im.height-1-bounds[3])>=8,(name,bounds)
        audit[name]={'model_bounds_px':bounds,'not_clipped':True,'sha256':sha(OUT/(name+'.png'))}
    # 文字放在原图之外，画布边缘检查不受标题影响。
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',30)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
    tiny=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
    canvas=Image.new('RGB',(1800,835),'#fafafa');d=ImageDraw.Draw(canvas)
    # 图注区固定留白，文字不会覆盖模型关键承托位置。
    d.text((22,12),'v7 延长底座 / 四点固定 / 直立空心雷达支架',font=font,fill='#253947')
    for x,name in [(0,'transport_raw'),(900,'dump_raw')]:
        # 等比例缩图只用于并排展示，打印网格尺寸不受影响。
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,65))
    d.text((22,746),'收斗 0°                                              卸料 40° · 斗和执行器位置保持',font=small,fill='#364d59')
    d.text((22,786),'CAD/工具/切片已核；黑色雷达为占位，本体锁固、PETG实物承载和整车防翻待验。',font=small,fill='#a33f2b')
    canvas.save(OUT/'overview.png')
    # 根部裁图明确标注切面，不能误读为支架真实缺了一部分。
    # 两面板共同展示下桥间隙和前后双排螺钉，局部采用剖切窗口。
    canvas=Image.new('RGB',(1800,850),'#fafafa');d=ImageDraw.Draw(canvas)
    d.text((22,12),'正式实体局部裁图：前后两排四颗M3，各由延长轨真实承托',font=font,fill='#253947')
    for x,name in [(0,'foot_raw'),(900,'foot_plan_raw')]:
        # 正上方视角排除相机透视遮挡，两排螺头均在柱体之外。
        im=Image.open(OUT/(name+'.png')).convert('RGB');im.thumbnail((900,675));canvas.paste(im,(x,68))
    d.text((22,746),'侧视：桥下名义6mm；螺头工具沿两侧进入。',font=small,fill='#364d59')
    d.text((922,746),'俯视：X96/120 · Y±48；灰色切面用于看清四脚。',font=small,fill='#364d59')
    d.text((22,794),'先压入底座螺母 → 上装直柱 → 锁四颗M3×16 → 最后装雷达；实际预紧与防脱仍需实配。',font=tiny,fill='#a33f2b')
    canvas.save(OUT/'foot_detail.png')
    save(OUT/'image_check.json',{'source_sha256':sha(SOURCE),'views_sha256':sha(ROOT/'views.scad'),'raw':audit,
          'input_fingerprint':sha(SOURCE)+sha(ROOT/'views.scad')+sha(Path(__file__)),
          'composites':{n:sha(OUT/n) for n in ['overview.png','foot_detail.png']}})
    print('PASS 0/40 whole vehicle + side/top four-anchor details / image edge audit',flush=True)


def package(records):
    # 打印小包不放厂家车模；三十二种与三十五装机实体不能混数。
    extras={n:ROOT/n for n in ['bom.json','purchase.csv','printed_bom.json','PRINT_README.md']}
    archive=OUT/'x2d-upright-v7-petg-parts.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        # 压缩仅改变容器字节，所有实际STL按原字节读入。
        for rel in records:z.write(OUT/rel,rel)
        for rel,path in extras.items():z.write(path,rel)
    with zipfile.ZipFile(archive) as z:
        # CRC之外再逐文件比较，避免漏包、同名覆盖和旧文件混入。
        assert z.testzip() is None and set(z.namelist())==set(records)|set(extras)
        for rel in records:assert hashlib.sha256(z.read(rel)).hexdigest()==records[rel]['sha256']
        for rel,path in extras.items():assert z.read(rel)==path.read_bytes()
    return {'file':archive.name,'sha256':sha(archive),'STL_entries':32,'entries':len(records)+len(extras),'CRC_and_all_bytes_match':True}


def static_audit():
    # 语法和注释比例覆盖本目录Python/SCAD；技术注释必须用中文说明理由。
    checks={}
    # 空行不属于代码行；注释比例按非空物理行统一计算并明确记录。
    for path in sorted([*ROOT.glob('*.py'),*ROOT.glob('*.scad')]):
        text=path.read_text(encoding='utf-8');lines=text.splitlines()
        if path.suffix=='.py':ast.parse(text)
        prefix='#' if path.suffix=='.py' else '//'
        # shebang是解释器声明，单独记录，不当作技术注释要求中文。
        comments=[l for l in lines if l.lstrip().startswith(prefix) and not l.startswith('#!')]
        nonempty=sum(bool(l.strip()) for l in lines)
        ratio=len(comments)/nonempty
        assert ratio>.2,(path.name,ratio,len(comments),len(lines))
        assert all(re.search('[\u4e00-\u9fff]',l) for l in comments),(path.name,'技术注释缺中文')
        checks[path.name]={'sha256':sha(path),'comment_lines':len(comments),'physical_lines':len(lines),'nonempty_lines':nonempty,'ratio':ratio}
    # 制造CAD的include/use和厂家车模引用必须可在原目录解析。
    links=[]
    for path in ROOT.glob('*.scad'):
        # use和include都是实际编译依赖，颜色包或主模型缺件均会在此失败。
        for rel in re.findall(r'(?:include|use)\s*<([^>]+)>',path.read_text(encoding='utf-8')):
            assert (path.parent/rel).is_file(),(path,rel);links.append([path.name,rel])
    # Markdown只查本地普通链接，锚点和互联网资料留给来源索引。
    for path in ROOT.glob('*.md'):
        # 锚点前路径是文件系统校验对象，不尝试把互联网URL当本地文件。
        for rel in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            if not re.match(r'https?://',rel):assert (path.parent/rel.split('#')[0]).exists(),(path.name,rel)
    report={'status':'passed','code':checks,'local_CAD_links':links}
    # 静态审计记录源码哈希，打包后读者可核对是否仍为受检脚本。
    save(OUT/'static_audit.json',report);return report


def project_package():
    # 源包保留仓库相对目录，厂家参照路径可直接解析；不嵌套其它ZIP。
    repo=ROOT.parents[3];archive=OUT/'x2d-upright-v7-complete-project.zip'
    excluded={'project_package_check.json','export_check.json','frozen_inputs.json'}
    # 自身包清单不能递归包含自身哈希，旧冻结输入也只在完整仓库保存。
    paths=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix not in ['.zip','.pyc'] and '__pycache__' not in p.parts and p.name not in excluded]
    vendor=repo/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl';paths.append(vendor)
    # 厂家车模只作视觉参考，包内单独计一类，不增加打印件数量。
    # 编辑主源、全部制造网格和本轮风险说明同时交付，脚本复算需完整仓库依赖。
    for name in ['upright_dump.scad','drive_v7.scad','joints.scad','README.md','STRUCTURAL_REPORT.md','PRINT_README.md','exports/slicing_comparison.json']:
        assert ROOT/name in paths,name
    records={p.relative_to(repo).as_posix():sha(p) for p in paths}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in paths:z.write(p,p.relative_to(repo).as_posix())
    with zipfile.ZipFile(archive) as z:
        # 对工程源、图、报告与网格逐项复核，不能以压缩成功替代交付完整。
        assert z.testzip() is None and len(z.namelist())==len(records)
        for n,h in records.items():assert hashlib.sha256(z.read(n)).hexdigest()==h,n
    assert sum(n.endswith('.stl') for n in records)==33
    save(OUT/'project_package_check.json',{'file':archive.name,'sha256':sha(archive),'entries':len(records),'files_sha256':records,
         'print_STL_count':32,'vendor_reference_STL_count':1,'CRC_and_all_bytes_match':True,
         'editable_CAD':'self-contained local source + vendor chassis STL',
         'numeric_reproduction':'Python verification imports frozen historical definitions from full repository'})
    print('PASS complete editable CAD package /32 print +1 reference STL /CRC/all bytes',flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--openscad',default=OPENSCAD);parser.add_argument('--parts-only',action='store_true');args=parser.parse_args()
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    # 先要求参数/BOM证据有效，再进入耗时网格或包装阶段。
    assert verified['source_sha256']==sha(SOURCE) and verified['drive_source_sha256']==sha(DRIVE)
    records=parts(args.openscad)
    if args.parts_only:
        print('PASS v7 32 meshes /2 changed /30 exact inherited; contact and release stages pending')
        return
    # 接触与结构必须绑定当前STL字节，实切不能在包装中被重排或改写。
    contact=load('v7_contact_stage',ROOT/'contact_check.py').run(args.openscad)
    structural=json.loads((OUT/'structural_check.json').read_text(encoding='utf-8'))
    # 剖面与本次网格清单严格绑定，制造朝向变化后必须刷新坐标证据。
    assert structural['source_sha256']==sha(SOURCE) and structural['mesh_records_sha256']==sha(OUT/'mesh_check.json')
    sliced=json.loads((OUT/'slicing_comparison.json').read_text(encoding='utf-8'))
    # 数量与每个实切STL都检查，后续重新导出不能继续引用旧切片哈希。
    assert sliced['quantity_map_sha256']==sha(ROOT/'printed_bom.json')
    for row in sliced['parts']:assert row['candidate']['stl_sha256']==records[row['path']]['sha256']
    # 先形成被README引用的两个包，再核本地链接，最后重包纳入最终审计。
    images(args.openscad);archive=package(records);project_package();audit=static_audit()
    report={'status':'CAD_offline_verified_physical_validation_pending','source_sha256':sha(SOURCE),'drive_source_sha256':sha(DRIVE),
            'script_sha256':sha(Path(__file__)),'archive':archive,'parts':records,
            'evidence_sha256':{n:sha(OUT/n) for n in ['verification.json','mesh_check.json','contact_check.json','structural_check.json','slicing_comparison.json','image_check.json','static_audit.json']},
            'printed_entities':35,'STL_classes':32,'metal_SKUs':4,'physical_strength_and_stability':'unknown'}
    save(OUT/'export_check.json',report);project_package()
    # 完整通过仍限定CAD与离线切片，打印任务和真实机器人动作均未发送。
    print('PASS v7 32 STL /35 entities /current changed contacts+sections+slice /images /two ZIPs',flush=True)


if __name__=='__main__':main()
