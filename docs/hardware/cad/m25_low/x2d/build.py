"""从低位版原始 ZIP 生成可编辑的 X2D 工程，再独立重开实切所有盘。"""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import trimesh

# 导入旧版只读工具，沿用同一套配置校验、离线进程、耗材统计逻辑。
# 任何临时设置、Studio 数据目录和切片工件均在系统临时目录内。
HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "M25-low-X2D-PETG.zip"
EXE = HERE.parents[4] / "tools/bambu-studio/2.9.2.65/bambu-studio.exe"
sys.path.insert(0, str(HERE.parents[1] / "x2d_upright_v7"))
import slice_compare as slicer

# 按原数量表的耗材颜色分盘，主喷嘴每盘只用一色，避免盘中换料。
# 坐标是模型外包框中心，单位毫米。最大件单独居中，禁止自动旋转。
# 相同零件分开成独立对象，确保上机前仍能挪位、删除或单独试切。
COLORS = {"绿色": "#299955", "橙色": "#ED8129", "灰色": "#9399A1",
          "黑色": "#303238", "白色": "#ECEEF2"}
# 中框与大斗虽然同色，斗身高，单独一盘可降低试装改框后重复耗料。
# 上盖纵向长 244，两端各留 6，取消自动排床才能保存这一中心位置。
PARTS = [
    ("绿色 底条与防倾脚", [("skid", 53, 128), ("skid", 203, 128),
                              ("bottom", 128, 108), ("bottom", 128, 148)]),
    ("橙色 主板中框", [("middle", 128, 128)]),
    ("灰色 转轴与丝杆", [(k, 86 + 42 * (i % 3), 170 - 42 * (i // 3))
                           for i, k in enumerate(("rear_barrel", "lower_sleeve", "rear_barrel",
                                                  "rear_nut_cap", "screw", "rear_nut_cap",
                                                  "washer", "upper_sleeve", "washer"))]),
    ("黑色 驱动", [("lower_shell", 81, 150), ("upper_shell", 175, 150),
                     ("slider", 82, 65), ("input_gear", 128, 65), ("shaft_cap", 174, 65)]),
    ("橙色 后卸斗", [("bucket", 128, 128)]),
    ("灰色 一体上盖", [("upper", 128, 128)]),
]
# 先单柱，再四孔，避免用大件试孔。粗柱备选与正式孔径分离。
# 试样数量独立计算，装机数量不含其中任何一件。
FIT = [
    ("白色 先试 AF4 单柱", [("coupon", 128, 128)]),
    ("白色 再试四孔", [("mount_coupon", 128, 128)]),
    ("白色 铰链与传动", [("hinge_coupon", 100, 151), ("shaft_coupon", 156, 151),
                            ("thread_coupon", 100, 105), ("male_coupon", 156, 105)]),
    ("白色 仅备选 AF4.5 单柱", [("coupon_af45", 128, 128)]),
]


def run_cli(folder, args, name):
    # 只用官方 CLI 的本地数据与导出命令。设置路径传绝对值，3MF 传相对名。
    # Windows 便携版借用既有后台进程，隔离用户配置，不打开设备界面。
    command = [str(EXE), "--datadir", str(folder / "studio"), "--debug", "3",
               "--outputdir", str(folder), "--export-settings", str(folder / (name + ".json")),
               "--export-3mf", name + ".3mf", *args]
    # 每个进程必须在隔离目录中写 result.json，避免覆盖工作区同名文件。
    # 外层限时比切片进程多留二十秒容纳初始化和数据落盘。
    job = folder / "job.json"
    slicer.save_json(job, {"command": command, "timeout": 600})
    subprocess.run([sys.executable, "-B", slicer.__file__, "--worker-job", str(job)],
                   cwd=folder, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                   timeout=620, check=True)
    # 同查进程和应用返回值，不能只据文件是否生成判定成功。
    status = slicer.read_json(folder / "process_status.json")
    result = slicer.read_json(folder / "result.json")
    if status["exit_code"] or result["return_code"]:
        raise RuntimeError((name, result))
    print(name, result["error_string"], flush=True)
    return result


def sources(folder):
    # 对齐已发布 ZIP、数量表和离线工具指纹，避免把后续版本误写成这批零件。
    # 核对所有 STL 的每一字节，排除整车查看模型和非制造附件。
    locked = slicer.read_json(HERE.parent / "slicing.json")["inputs"]
    assert slicer.sha(EXE) == locked["tool_exe_sha256"]
    assert slicer.sha(EXE.with_name("BambuStudio.dll")) == locked["tool_dll_sha256"]
    for name, digest in locked["profiles_sha256"].items():
        assert slicer.sha(slicer.PROFILES / name) == digest
    assert slicer.sha(KIT) == "35a63326d7619ad88969fb09b96891509dec66f70f0659d365cdba4f67fc2fe4"
    # 数量表在包内和目录各有一份，二者一致才可继续。
    # 压缩包按记录中的明确条目读取，不展开全部附件。
    with ZipFile(KIT) as archive:
        assert archive.testzip() is None
        bom = json.loads(archive.read("print_quantities.json"))
        assert bom == slicer.read_json(HERE.parent / "print_quantities.json")
        rows = {r["id"]: r for r in bom["parts"]}
        for key, row in rows.items():
            body = archive.read(row["path"])
            assert sha256(body).hexdigest() == row["sha256"]
            local = folder / (key + ".stl")
            local.write_bytes(body)
            # 旧丝杆等从原点两侧展开，不能统一假设左下角为零。
            bounds = slicer.check_print_bounds(local)
            assert np.allclose(bounds["extents_mm"], row["size_mm"], atol=.001)
            assert abs(bounds["min_mm"][2]) < .001
            row["center"] = np.mean([bounds["min_mm"], bounds["max_mm"]], axis=0)
    # 原表中零数量代表不装机，试配则每类只取一件。
    # 核对每种数量避免总数刚好相同却漏打第二片防倾脚。
    for layout, qty in ((PARTS, 21), (FIT, 7)):
        ids = Counter(k for _, plate in layout for k, *_ in plate)
        assert ids == {k: r["quantity"] or 1 for k, r in rows.items()
                       if bool(r["quantity"]) == (layout is PARTS)}
        assert sum(ids.values()) == qty
    return rows, locked


def projects(folder, rows, layout, stem):
    # 2.9.2.65 未切片导出默认会缺 X2D 第二个槽。补齐同一官方版本
    # 首次切片后给出的物理喷嘴信息，保证用户重开工程可以直接切片。
    machine = slicer.read_json(slicer.PROFILES / "machine.json")
    machine.update(extruder_nozzle_count=["1"] * 2, extruder_nozzle_diameter=["0.4"] * 2,
                   extruder_nozzle_slot=["0", "1"], extruder_nozzle_stats=["Standard#1"] * 2,
                   extruder_nozzle_stats_new=["Standard#1"] * 2,
                   extruder_nozzle_volume_type=["Standard"] * 2)
    slicer.save_json(folder / "machine.json", machine)
    # 色号表顺序取自首次出现顺序，不能用无序集合生成可变的料号。
    # 备用孔也归白色试样，统一料槽方便小批试打。
    hues = list(dict.fromkeys(name.split()[0] for name, _ in layout))
    # 只改颜色，所有料槽复用同一固定 PETG 预设，未指定机器上的 AMS 槽位。
    # 多色工程中的颜色索引从 1 计，独立于物理喷嘴编号。
    filaments = []
    for i, hue in enumerate(hues):
        mat = slicer.read_json(slicer.PROFILES / "filament.json")
        mat["filament_colour"] = mat["default_filament_colour"] = [COLORS[hue]]
        filaments.append(str(folder / f"color{i}.json"))
        slicer.save_json(filaments[-1], mat)
    plates = []
    for name, items in layout:
        listing = []
        hue = name.split()[0]
        for k, x, y in items:
            assert rows[k]["PETG_color"] == hue
            cx, cy, _ = rows[k]["center"]
            # 每次只放一个模型，避免复制时对前一份再叠加一次坐标变换。
            # 模型文件仅写基本名，去掉制作主机的绝对路径和用户信息。
            listing.append(dict(path=k + ".stl", count=1, pos_x=[x - cx], pos_y=[y - cy],
                                pos_z=[0], filaments=[1 + hues.index(hue)]))
        plates.append(dict(plate_name=name, need_arrange=False, objects=listing))
    # 优先让官方装配列表生成盘缩略图及对象关系。
    # 没有编辑阶段的切片数据，重开时必须重新计算各盘。
    slicer.save_json(folder / "plates.json", {"plates": plates})
    run_cli(folder, ["--load-settings", str(folder / "machine.json") + ";" + str(slicer.PROFILES / "process.json"),
                     "--load-filaments", ";".join(filaments), "--curr-bed-type", "Textured PEI Plate",
                     "--allow-rotations=0", "--load-assemble-list", str(folder / "plates.json")], stem)
    # 导出阶段根本不启用切片。另起独立 CLI 只传入工程，不重新加载预设和排盘。
    # 生成含刀路的验证包仅在临时目录解析，禁止把它当作交付物。
    project = folder / (stem + ".3mf")
    result = run_cli(folder, ["--slice", "0", str(project)], stem + "-test")
    return project, result, hues


def preset(config, hues):
    # 原单材料校验接收单值列表。先逐个确认所有色槽参数相同，再以第一槽校验。
    # 验证多喷嘴机型的两槽信息，盘级物理喷嘴仍需从实际切片 XML 校验。
    assert config["printer_settings_id"] == "Bambu Lab X2D 0.4 nozzle"
    assert config["extruder_nozzle_slot"] == ["0", "1"]
    assert config["extruder_nozzle_diameter"] == ["0.4", "0.4"]
    assert config["filament_colour"] == [COLORS[h] for h in hues]
    assert config["filament_settings_id"] == ["Generic PETG @BBL X2D 0.4 nozzle"] * len(hues)
    # 装机四色均使用同种 PETG，单材料流程不会用第二支喷嘴生产支撑。
    # 这种简化仅适用于所有色槽物性一致的工程。
    c = config.copy()
    for k in ("filament_type", "filament_density", "filament_diameter"):
        assert c[k] == [c[k][0]] * len(hues)
        c[k] = c[k][:1]
    slicer.check_resolved(c)


def attr(node, key):
    return node.find(f"metadata[@key='{key}']").attrib["value"]


def geometry(folder, archive, layout, hues):
    # 交付包不允许携带切片文件、工作站路径或设备信息。机器预设中的
    # 开始和结束模板与实际生成的分层挤出指令不同，必须留给重新切片。
    assert archive.testzip() is None
    assert not any("gcode" in f.lower() for f in archive.namelist())
    assert not ET.fromstring(archive.read("Metadata/slice_info.config")).findall("plate")
    for f in archive.namelist():
        if not f.endswith(".png"):
            assert not re.search(rb"(?i)(?<![a-z])[a-z]:[\\/]|/Users/|/home/|AppData|rober-x2d", archive.read(f))
    preset(json.loads(archive.read("Metadata/project_settings.config")), hues)
    slicer.check_orientation(archive)
    # 方向校验覆盖顶层构建变换和组件变换，不接受缩放、翻转。
    # 单元按毫米处理，错误单位会导致回读尺寸断言不通过。
    main = ET.fromstring(archive.read("3D/3dmodel.model"))
    settings = ET.fromstring(archive.read("Metadata/model_settings.config"))
    data = {o.get("id"): o for o in settings.findall("object")}
    items = {o.get("objectid"): o for o in main.findall(".//{*}item")}
    assert len(settings.findall("plate")) == len(layout)
    assert len(items) == len(data) == sum(len(p) for _, p in layout)
    maximum = 0.
    # 由盘记录定位对象，对齐平台内局部坐标。复用相同对象时也逐件查数量。
    # 根据 3MF 中的原始中心偏移还原顶点，逐三角比较，防止薄壁或齿形丢失。
    seen = set()
    for p, (name, expected) in zip(settings.findall("plate"), layout):
        assert attr(p, "locked") == "false" and attr(p, "gcode_file") == ""
        assert attr(p, "plater_name") == name
        assert len(p.findall("model_instance")) == len(expected)
        # 原生多盘模型允许不同实例共享同一几何资源。
        # 每份实例的对象标识仍须独立，才能单独选择删除。
        for inst, (k, x, y) in zip(p.findall("model_instance"), expected):
            ident = attr(inst, "object_id")
            assert ident not in seen and items[ident].get("printable") == "1"
            seen.add(ident)
            assert int(attr(data[ident], "extruder")) == 1 + hues.index(name.split()[0])
            part = data[ident].find("part")
            assert attr(part, "source_file") == k + ".stl"
            offset = [float(attr(part, "source_offset_" + a)) for a in "xyz"]
            # 组件路径相对压缩包根目录，按 XML 引用取出，不能依赖文件顺序。
            # 三角顶点按原 STL 面顺序比较，验证未做网格修复或改面。
            comp = main.find(f".//{{*}}object[@id='{ident}']/{{*}}components/{{*}}component")
            file = next(v.lstrip("/") for n, v in comp.attrib.items() if n.endswith("}path"))
            mesh = ET.fromstring(archive.read(file))
            vertices = np.array([[float(v.get(a)) for a in "xyz"] for v in mesh.findall(".//{*}vertex")])
            faces = [[int(t.get(i)) for i in ("v1", "v2", "v3")] for t in mesh.findall(".//{*}triangle")]
            reference = trimesh.load_mesh(folder / (k + ".stl"), process=False).triangles
            assert len(reference) == len(faces)
            maximum = max(maximum, float(np.max(abs(vertices[faces] + offset - reference))))
    # 浮点坐标转文本有微量舍入，容许上限比打印公差小得多。
    # 不按区间放过孔径变化或额外的裁切。
    assert maximum < .0001
    return maximum


def checks(folder, project, result, hues, layout, rows):
    # 用户拿到的工程必须能在独立进程只读入 3MF 就复原配置。
    # 同时核对正式项目和重新切片展开后的参数，防止只有预览符合。
    with ZipFile(project) as model:
        delta = geometry(folder, model, layout, hues)
    preset(slicer.read_json(folder / (project.stem + "-test.json")), hues)
    plates = []
    # 验证阶段才读取已切片包，报告只保留数值。
    # 逐盘检查模型、载入的耗材索引与实际选用喷嘴。
    with ZipFile(folder / (project.stem + "-test.3mf")) as sliced:
        slicer.check_orientation(sliced)
        info = ET.fromstring(sliced.read("Metadata/slice_info.config")).findall("plate")
        assert len(layout) == len(info) == len(result["sliced_plates"])
        for i, ((name, items), xml, p) in enumerate(zip(layout, info, result["sliced_plates"]), 1):
            # 物理喷嘴与颜色索引分开核验。多色项目中 first_extruder
            # 是本盘从零起的耗材编号，不能把第二种颜色误判为第二喷嘴。
            color = hues.index(name.split()[0])
            sheet = json.loads(sliced.read(f"Metadata/plate_{i}.json"))
            assert p["id"] == i and not p["warning_message"] and not p["filament_change_times"]
            assert sheet["filament_ids"] == [color] and sheet["first_extruder"] == color
            assert sheet["bed_type"] == "textured_plate" and sheet["filament_colors"] == [COLORS[hues[color]]]
            # 物理喷嘴编号从零计，挤出机编号从一计。
            # 各盘只允许一条实际喷嘴记录，强制排除自动分配给辅助喷头。
            assert attr(xml, "outside") == "false" and attr(xml, "filament_maps").split() == ["1"] * len(hues)
            assert [(n.get("id"), n.get("extruder_id"), n.get("nozzle_diameter"))
                    for n in xml.findall("nozzle")] == [("0", "1", "0.4")]
            assert len(p["filaments"]) == 1 and p["filaments"][0]["id"] == 1 + color
            assert len(items) == len(p["objects"]) == len(xml.findall("object")) == len(sheet["bbox_objects"])
            assert all(o.get("skipped") == "false" for o in xml.findall("object"))
            # Studio 多盘坐标采用平台宽度的 1.2 倍间距，右移后逐行向下。
            # 回读所有层模型包络、Z 贴床和含外沿首层范围。每对模型以
            # 外包框之间的轴向分隔保守检查，给每侧 5 mm 外沿另留间隙。
            cols = int(np.ceil(np.sqrt(len(layout))))
            boxes = []
            for (k, x, y), obj in zip(items, p["objects"]):
                box = obj["bbox"]
                assert obj["name"] == k + "_1"
                sx, sy, sz = (box[n] for n in ("width", "depth", "height"))
                assert np.allclose([sx, sy, sz], rows[k]["size_mm"], atol=.001)
                assert abs(box["z"]) < .001 and sz <= 260
                assert abs(box["x"] + sx/2 - x - 307.2*((i - 1) % cols)) < .001
                assert abs(box["y"] + sy/2 - y + 307.2*((i - 1) // cols)) < .001
                assert min(x - sx/2, y - sy/2, 256 - x - sx/2, 256 - y - sy/2) > 5.1
                boxes.append((x, y, sx, sy))
            # 两轴中任一轴分开就足以保证矩形不相交。
            # 要求最近一对也保留足够的双侧外沿距离。
            gaps = [max(abs(x-a) - (sx+u)/2, abs(y-b) - (sy+v)/2)
                    for (x,y,sx,sy),(a,b,u,v) in combinations(boxes, 2)]
            assert not gaps or min(gaps) >= 12
            # 首层范围来自切片器的盘内坐标，含实际生成的附着路径。
            # 上层越界单独依据切片器整盘结果检查。
            left, front, right, back = sheet["bbox_all"]
            assert min(left, front, 256-right, 256-back) > 0
            # 依据实际分层正挤出计算模型、附着和支撑，逐盘对齐官方总耗料。
            # 查看整车、装机件和白色试样的数量与重量不能混算。
            mass = slicer.feature_mass(sliced.read(f"Metadata/plate_{i}.gcode").decode(),
                                       p["filaments"][0]["total_used_g"])
            plates.append(dict(plate=i, label=name, pieces=dict(Counter(k for k, *_ in items)),
                               first_layer_bbox_mm=sheet["bbox_all"], min_gap_mm=min(gaps, default=None),
                               seconds=round(p["total_predication"]), physical_nozzle=0,
                               outside=False, warnings=p["warning_message"],
                               **{k: round(mass[k], 5) for k in ("model_g","support_g","adhesion_g","total_g")}))
    return dict(sha256=slicer.sha(project), max_vertex_error_mm=delta, plates=plates,
                total_g=round(sum(p["total_g"] for p in plates), 3))


def main():
    # 两个正式交付文件都验完才写回。运行中断时不覆盖已有项目。
    # 3MF 内日期和随机 UUID 会变化，验收依据是重新读取实际字节及几何。
    if not __debug__:
        raise SystemExit("请勿用 -O 跳过断言")
    with TemporaryDirectory(prefix="rober-x2d-") as work:
        folder = Path(work)
        rows, locked = sources(folder)
        report = dict(source_sha256=slicer.sha(KIT), inputs=locked, projects={})
        for stem, layout in (("M25-low-X2D-Fit", FIT), ("M25-low-X2D-PETG", PARTS)):
            project, result, hues = projects(folder, rows, layout, stem)
            entry = checks(folder, project, result, hues, layout, rows)
            report["projects"][project.name] = entry
            print(project.name, len(layout), entry["total_g"], "g", flush=True)
        # 最终只复制未切片工程，保存摘要供复查复制后的项目。
        # 文件名不复用临时实切命名，避免用户直接误发旧刀路。
        for name, entry in report["projects"].items():
            (HERE / name).write_bytes((folder / name).read_bytes())
            assert slicer.sha(HERE / name) == entry["sha256"]
        slicer.save_json(HERE / "verification.json", report)


if __name__ == "__main__":
    main()
