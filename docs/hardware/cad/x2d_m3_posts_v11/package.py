"""替换M3相关件并生成无旧小孔/旧衬片的完整打印包。"""
# 数量以安装口径计，所有试片与备用档为零，衬片候选D5.2仍须实配。
# 历史ZIP仅按字节读取，保留板托、夹轨、运动件及后向插拔设计。
from pathlib import Path
import hashlib,json,zipfile
from build import ROOT,V7,sha,save


def main():
    # 所有正式与试配STL先完成同源网格、切片和接口检查。
    verified=json.loads((ROOT/'verification.json').read_text(encoding='utf8'));exported=json.loads((ROOT/'exports.json').read_text(encoding='utf8'));slices=json.loads((ROOT/'slicing.json').read_text(encoding='utf8'))['parts']
    assert verified['status']=='M3_design_geometry_verified_physical_pending'
    for name,row in exported.items():assert sha(ROOT/(name+'.stl'))==row['sha256']==slices[name]['record']['stl_sha256']
    oldroot=ROOT.parent/'x2d_port_access_v10'
    with zipfile.ZipFile(oldroot/'v10-petg-print-set.zip') as z:files={n:z.read(n) for n in z.namelist()}
    # 原包的说明与数量也一起更新，不能只换网格却继续指示旧规格。
    oldq=json.loads(files['print_quantities.json']);rows=[]
    # 删除全部旧D4..8和单半夹试片，防止用户把D7当成4.6对边的适配档。
    removed={r['path'] for r in oldq['parts'] if r['id'].startswith('liner_d') or r['id']=='brace_coupon'}
    for p in removed:files.pop(p)
    for r in oldq['parts']:
        if r['path'] not in removed:rows.append(r)
    # 三个同名件在原路径替换，原托盘和V9两内轨继续原字节使用。
    for name in ['integrated_base','camera_bracket','mount_coupon']:
        p='new_parts/'+name+'.stl';files[p]=(ROOT/(name+'.stl')).read_bytes()
        for r in rows:
            if r['id']==name:r['sha256']=sha(ROOT/(name+'.stl'))
    # 独立双夹座和三个D档均明确用途；安装只选择每柱内外两片。
    added=['single_coupon','clamp_outer','clamp_inner','liner_m3_d5p1','liner_m3_d5p2','liner_m3_d5p3']
    for name in added:
        p='new_parts/'+name+'.stl';files[p]=(ROOT/(name+'.stl')).read_bytes();q=8 if name=='liner_m3_d5p2' else 0
        rows.append({'id':name,'path':p,'quantity':q,'kind':'装机候选，先试配' if q else '试片/未选档','PETG_color':'灰色' if q else '白色','sha256':sha(ROOT/(name+'.stl'))})
    # 安装实体与类型独立核验，备用衬片和小样不算进三十二实体。
    assert len(rows)==29 and sum(r['quantity'] for r in rows)==32 and sum(r['quantity']>0 for r in rows)==19
    qty={'total_entities':32,'distinct_installed_types':19,'STL_types':29,'liner_choice':'D5.2 only provisional; fit real posts first; 8 pieces of chosen sizes','parts':rows}
    save('print_quantities.json',qty)
    # 四柱上端改用同一种普通M3母/平垫，无额外小规格母和垫。
    hardware=verified['hardware'];save('hardware_quantities.json',hardware)
    files['hardware_quantities.json']=(ROOT/'hardware_quantities.json').read_bytes()
    files['print_quantities.json']=(ROOT/'print_quantities.json').read_bytes()
    files['PRINT_GUIDE.txt']=(ROOT/'PRINT_GUIDE.txt').read_bytes()
    # 旧底座打印朝向保持，新高度来自装车平移；打印包络仍188x244x123。
    settings=json.loads(files['recommended_settings.json']);settings.pop('v10_replacement',None)
    settings['V11']={'posts':'M3x0.5, 60 body + 6 external; AF4.6; lower interface precondition only','base_bounds_mm':[188,244,123],
        'mount':'3.4 through /2mm floor /9.6 straight well /11.6 nominal mouth','chosen_liner':'D5.2 candidate; paired trial mandatory',
        'support':'same fixed PETG build-plate-only; physical removal not verified'}
    files['recommended_settings.json']=(json.dumps(settings,ensure_ascii=False,indent=2)+'\n').encode()
    # 所有安装件按真实切片汇总，支撑量只计耗材，不计装机质量。
    v7=json.loads((V7/'exports/slicing_comparison.json').read_text(encoding='utf8'))
    oldmass={r['id']:r['candidate']['mass'] for r in v7['parts']}
    v9=json.loads((ROOT.parent/'x2d_integrated_v9/final_slicing.json').read_text(encoding='utf8'))['parts']
    v10=json.loads((oldroot/'slicing.json').read_text(encoding='utf8'))['record']['mass']
    totals={k:0. for k in ['model_g','support_g','adhesion_g','total_g']}
    for r in rows:
        # 安装数量为零的样件不进入整套耗材估计。
        if not r['quantity']:continue
        name=r['id']
        if name in slices:mass=slices[name]['record']['mass']
        elif name in v9:mass=v9[name]['record']['mass']
        elif name=='board_tray':mass=v10
        else:mass=oldmass[name]
        for key in totals:totals[key]+=r['quantity']*mass[key]
    save('material_summary.json',{'installed_32_entities_offline_g':totals,'support_not_installed_weight':True,'baseline_source':'V7/V9/V10 frozen actual fixed profiles; all nine V11 parts separately sliced'})
    # 先试单孔和双夹座，约六克；四孔片核柱距，大底座留到试装通过后。
    archive=ROOT/'v11-m3-petg-print-set.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        # 按字节写入新旧来源，压缩过程不改变任何STL朝向或比例。
        for n,b in files.items():z.writestr(n,b)
    # 解压真实字节与数量表逐个对照，同时验证旧小孔和旧D档已经排除。
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==33
        for r in rows:assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
        assert not any('liner_d' in n or 'brace_coupon' in n for n in z.namelist())
    # 打包说明只讲本版M3接口，避免继承旧规格说明导致用户误装。
    save('package_check.json',{'file':archive.name,'sha256':sha(archive),'packaging_script_sha256':sha(Path(__file__)),'entries':33,'STL_types':29,'installed_entities':32,'installed_types':19,
        'old_D4_D8_removed':True,'mount_coupon_matches_formal_M3':True,'V10_retained_STL_byte_count':20,'V11_STL_count':9,'all_CRC_bytes_and_quantities_match':True})
    print('PASS V11 29 STL/32 entities, 9 current +20 inherited, no old liner/mount specs; CRC/bytes/quantities',flush=True)


if __name__=='__main__':main()
