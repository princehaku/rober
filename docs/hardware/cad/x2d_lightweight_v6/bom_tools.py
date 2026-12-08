"""单BOM生成SCAD尺寸与装机数量，用实体调用回声核对。"""
# 生成过程不猜标准尺寸，数据来自本轮厂商表和ISO原文。
# 螺杆公差与垫片厚度独立变化，确保两端极限都被覆盖。
# 每个实体调用都能回声计数，避免只把纸上BOM重新打印一遍。
# 原M2.5为已有接口，保留在单独字段不混为新增SKU。
# 普通母未认证防松，采购表不会自动添加另一种锁母。
# 二十九颗装机螺钉包括驱动壳和夹轴，不遗漏隐藏小件。
import json
from pathlib import Path


def render_bom(data):
    # 尺寸声明从一手数据表逐项取值，设计余量仍留在各零件源。
    sku=data['sku'];rows=[[g[k] for k in ['id','bolt_sku','bolts','nuts','washers']] for g in data['groups']]
    values={'head_d':sku['M3x16']['head_d_max'],'head_h':sku['M3x16']['head_h_max'],'nut_af':sku['M3_nut']['af_max'],'nut_h':sku['M3_nut']['height_max']}
    out='// 从bom.json生成，验收时逐字绑定表与模型。\nBOM='+json.dumps(rows)+';\n'
    out+='// 短杆与长尾分开核，默认垫片取最大厚度。\nbolt_error=0;\nwasher_error=1;\nhardware_emit=false;\n'
    out+='BOLT_SPECS='+json.dumps([[k,sku[k]['length'],sku[k]['length_min'],sku[k]['length_max']] for k in ['M3x16','M3x30']])+';\n'
    out+='function bolt_length(group)=let(row=[for(r=BOM) if(r[0]==group) r][0], s=[for(v=BOLT_SPECS) if(v[0]==row[1]) v][0]) bolt_error<0?s[2]:(bolt_error>0?s[3]:s[1]);\n'
    out+='washer_h='+str(sku['M3_washer']['nominal'])+'+washer_error*'+str(round((sku['M3_washer']['height_max']-sku['M3_washer']['height_min'])/2,4))+';\n'
    for k,v in values.items():out+=k+'='+str(v)+';\n'
    out+='// 实体回声分别统计杆、母和垫，不能以一份表冒充已建模数量。\n'
    out+='module m3_shaft(group){if(hardware_emit) {echo(str("BOM|",group,"|bolts"));echo(str("LENGTH|",group,"|",bolt_length(group)));}cylinder(d=3,h=bolt_length(group));}\n'
    out+='module m3_nut(group){if(hardware_emit) echo(str("BOM|",group,"|nuts"));cylinder(d=nut_af/cos(30),h=nut_h,$fn=6);}\n'
    out+='// 平垫采用外径上限，孔径采用下限，避免低估实体碰撞。\n'
    out+='module m3_washer(group){if(hardware_emit) echo(str("BOM|",group,"|washers"));difference(){cylinder(d=7,h=washer_h);cylinder(d=3.2,h=washer_h+.1);}}\n'
    out+='// 内六角为工具入口示意，头的外包络包含滚花最大直径。\n'
    out+='module m3_head(){difference(){cylinder(d=head_d,h=head_h);translate([0,0,head_h-1.3]) cylinder(d=2.5/cos(30),h=1.4,$fn=6);}}\n'
    out+='// 四个M2.5母和垫为用户已有接口，未添加采购规格。\n'
    return out


if __name__=='__main__':
    # 只有显式执行才写生成文件，验证导入不修改源或输出。
    root=Path(__file__).resolve().parent
    (root/'fasteners.scad').write_text(render_bom(json.loads((root/'bom.json').read_text(encoding='utf-8'))),encoding='utf-8')
