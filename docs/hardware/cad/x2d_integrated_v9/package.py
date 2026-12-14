"""生成排除旧件的V9精简打印清单和逐字节核验ZIP。"""
# 本入口只处理已验证文件，禁止向旧目录写回导出或切片结果。
from pathlib import Path
import hashlib,json,zipfile
from verify import ROOT,V7,V8,freeze
from common import sha,save


def main():
    freeze()
    # 只有实际CAD与实切同源才允许发布，不能在包装时悄悄换姿态。
    verification=json.loads((ROOT/'verification.json').read_text(encoding='utf8'))
    sliced=json.loads((ROOT/'final_slicing.json').read_text(encoding='utf8'))
    assert verification['source_sha256']==sliced['source_sha256']==sha(ROOT/'integrated_base.scad')
    # 本轮三文件以正式实切字节为准，不能打包早期侧放网格。
    names=['integrated_base','carrier_right','carrier_left']
    # 每个正式网格逐字节绑定切片输入，防止打包到旧临时导出。
    for name in names:assert sliced['parts'][name]['record']['stl_sha256']==sha(ROOT/(name+'.stl'))
    meshes=json.loads((V7/'exports/mesh_check.json').read_text(encoding='utf8'))['parts']
    qty=json.loads((V7/'printed_bom.json').read_text(encoding='utf8'))['parts']
    # 以完整路径作键，避免打印止推片与采购平垫名称相近时误计。
    quantities={row['path']:row['quantity'] for row in qty}
    # 固定数量表仍以D7八片作演示，实际选档不改变每柱两片的数量。
    # 四个旧主件和两旧内轨均排除，再明确放入三件V9替代件。
    removed={'base','lidar_bracket','side_frame_right','side_frame_left','carrier_right','carrier_left'}
    files={rel:V7/'exports'/rel for rel in meshes if Path(rel).stem not in removed}
    for name in names:files['new_parts/'+name+'.stl']=ROOT/(name+'.stl')
    # 同名内轨在字典中只出现一次，用户不用人工在两个包里挑版本。
    rows=[]
    for rel,path in files.items():
        # 替换件从V9读，继承件从V7读，禁止同名旧内轨混入。
        name=Path(rel).stem;n=1 if name in names else quantities.get(rel,0)
        # 试片和备用衬片不会被默认为装机一件，避免用户整包一份误打。
        kind='装机' if n else ('试片' if 'coupon' in name else '备用衬片')
        color='橙色' if name=='bucket' else ('黑色' if name in ['lower_shell','upper_shell','slider','input_gear','shaft_cap'] else '灰色')
        if 'coupon' in name:color='白色'
        rows.append({'id':name,'path':rel,'quantity':n,'kind':kind,'PETG_color':color,'sha256':sha(path)})
    assert len(rows)==29 and sum(r['quantity'] for r in rows)==32
    # 类型数和实体数独立核验，四压片与八衬片不能被一类一件替代。
    assert sum(r['quantity']>0 for r in rows)==19
    save(ROOT/'print_quantities.json',{'total_entities':32,'distinct_installed_types':19,'STL_types':29,'parts':rows})
    save(ROOT/'hardware_quantities.json',verification['inventory'])
    # 金属数来自实体调用回声，四柱M2.5沿用接口单独列出。
    # 数值只汇总模型、支撑和附着，不把支撑质量计入机器配重。
    v7slice=json.loads((V7/'exports/slicing_comparison.json').read_text(encoding='utf8'))
    v8slice=json.loads((V8/'slicing.json').read_text(encoding='utf8'))
    old={row['id']:row['candidate']['mass'] for row in v7slice['parts']}
    # 比较包括两条入口修正内轨，不能只比较融合主件忽略配套改件。
    original_three=v8slice['record']['mass']['total_g']+sum(old[n]['total_g'] for n in ['side_frame_right','side_frame_left'])
    original_five=original_three+sum(old[n]['total_g'] for n in ['carrier_right','carrier_left'])
    current_three=sum(sliced['parts'][n]['record']['mass']['total_g'] for n in names)
    # 五旧件和三新件均按相同材料角色拆分，支撑不会留作机上质量。
    keys=['model_g','support_g','adhesion_g','total_g']
    before_parts=[v8slice['record']['mass']]+[old[n] for n in ['side_frame_right','side_frame_left','carrier_right','carrier_left']]
    before={k:sum(m[k] for m in before_parts) for k in keys}
    after={k:sum(sliced['parts'][n]['record']['mass'][k] for n in names) for k in keys}
    whole=v8slice['v8_whole_34_entities_estimate_g']-original_five+current_three
    # 未改变零件数量和字节按原实切继承，本轮没有重新切整套二十九类。
    save(ROOT/'material_comparison.json',{'v8_base_plus_two_side_frames_g':original_three,
         'v8_replaced_five_parts_g':original_five,'v9_current_three_parts_g':current_three,
         'v8_whole_34_entities_g':v8slice['v8_whole_34_entities_estimate_g'],
         'v9_whole_32_entities_estimate_g':whole,'delta_whole_g':whole-v8slice['v8_whole_34_entities_estimate_g'],
         'replaced_parts_before_g':before,'new_parts_after_g':after,
         'actual_mass_after_support_removal':'requires weighing','source':'current final_slicing and frozen V8/V7 actual fixed-profile records'})
    # 机器范围和工艺摘要便于实机复核，未生成或发送可执行G-code。
    settings={'material':'PETG','printer':'X2D 0.4 nozzle','pose':'flat as exported; no auto-rotation',
        'integrated_bounds_mm':[188,244,123],'brim_budget_each_side_mm':5,
        'process':{'layer_height':.2,'wall_loops':6,'top_shell_layers':6,'bottom_shell_layers':6,
                   'infill':'15% gyroid','support':'normal(auto), build plate only','brim':'outer_only 5mm'},
        'support_local_bridge':'12mm near world X +/-6,Y75,Z50; PETG trial required',
        'flat_main_actual_adhesion_g':sliced['parts']['integrated_base']['record']['mass']['adhesion_g'],
        'actual_plate_material_and_first_layer':'must check on actual printer; offline comparison only'}
    save(ROOT/'recommended_settings.json',settings)
    # 本摘要给人工导入核对，实际料品牌和打印板仍按用户实物选择。
    # 打印包说明不链接包外图片或源码，解压后独立可读。
    guide='V9 PETG打印包：29类STL，装机19类/32个。按print_quantities.json数量打印；quantity=0为试片或备用衬片。\n'
    guide+='跳过V8底座、旧左右side_frame和旧左右carrier；本包已自动替换，无须另从旧包加件。\n'
    guide+='新integrated_base平放188×244×123，四外夹底接床，主框离床28；使用recommended_settings.json原同配置。\n'
    guide+='主件支撑约166.451g，有局部12mm桥，先试桥接、夹持与支撑拆除；不得缩放或自动旋转。\n'
    guide+='先入外衬，车外内轨装母/内衬并从中间推入，8套M3松装；裸柱去顶部母垫后整体从上落柱，最后紧夹/锁M2.5。线束和板托后装。\n'
    guide+='M3x16=19、M3x30=4、普通M3母27、0.5平垫26；原M2.5母/垫各4沿用。\n'
    guide+='D7仅为模型演示：先用试片选实际铜柱适配档；选定另一档仍按8片装机，不要把所有备用档一起装上。\n'
    guide+='真实铜柱公差、PETG层间/蠕变、雷达防脱、N20带载和整车防翻未验证。一体损坏需整件重打。\n'
    (ROOT/'PRINT_GUIDE.txt').write_text(guide,encoding='utf8')
    # 配置为人工切片摘要，D7仅演示；试片选定其它档仍装八片。
    archive=ROOT/'v9-petg-print-set.zip';extras=['print_quantities.json','hardware_quantities.json','recommended_settings.json','PRINT_GUIDE.txt']
    # 原零件按源字节直接压缩，校验包含三新件与二十六个继承件。
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        # 压缩容器不改变内部STL，也不装入历史ZIP造成重复套件。
        for rel,path in files.items():z.write(path,rel)
        for rel in extras:z.write(ROOT/rel,rel)
    with zipfile.ZipFile(archive) as z:
        # 解压读回而非信任写入列表，可抓旧件混入和二次压缩误选。
        assert z.testzip() is None and len(z.namelist())==33
        for rel,path in files.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(path)
        for rel in extras:assert z.read(rel)==(ROOT/rel).read_bytes()
    save(ROOT/'package_check.json',{'file':archive.name,'sha256':sha(archive),'entries':33,'STL_types':29,
         'packaging_script_sha256':sha(Path(__file__)),
         'entities':32,'CRC_and_all_bytes_match':True,'print_sources':{k:sha(p) for k,p in files.items()}})
    print('PASS 29 STL /19 installed types /32 quantities /33 ZIP entries /CRC/all bytes')
    print(json.dumps({'three_parts_g':current_three,'whole_g':whole,'delta_g':whole-v8slice['v8_whole_34_entities_estimate_g']}))


if __name__=='__main__':main()
