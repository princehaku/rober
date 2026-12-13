#!/usr/bin/env python3
"""用官方离线切片统计对照完整装机套件，保留同配置和同朝向证据。"""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

# 切片器与配置变化都会失效缓存，避免旧切片冒充新几何证据。
CONTRACT = "x2d-v6-offline-2"
HERE = Path(__file__).resolve().parent
PROFILES = HERE / "slicing_profiles"
FILENAMES = ("machine.json", "process.json", "filament.json")
# 将安装计数写为输入门，禁止把试片与五档衬片全部求和。
# 这些数量对应 v5 装机口径；衬片固定 d7，其他直径须另成一组对照。
# 以相对路径约束组成，可以保留各版 BOM 自己的可读 ID。
EXPECTED_ENTITIES = 35
EXPECTED_PARTS = {f"new_parts/{name}.stl": quantity for name, quantity in {
    "base": 1, "bucket": 1, "lidar_bracket": 1, "camera_bracket": 1,
    "side_frame_right": 1, "side_frame_left": 1, "carrier_right": 1, "carrier_left": 1,
    "board_tray": 1, "board_clip": 4, "liner_d7": 8, "rear_barrel": 2,
    "rear_nut_cap": 2, "lower_sleeve": 1, "upper_sleeve": 1,
}.items()}
# 丝杆和止推片沿用旧传动；五个变化来源的驱动件仍各装一件。
EXPECTED_PARTS.update({f"drive_new/{name}.stl": 1 for name in
                       ("lower_shell", "upper_shell", "slider", "input_gear", "shaft_cap")})
EXPECTED_PARTS.update({"drive_reused/screw.stl": 1, "drive_reused/washer.stl": 2})
# 3MF 的前九项表示旋转/缩放；后三项只作排床平移。
IDENTITY = [1, 0, 0, 0, 1, 0, 0, 0, 1]


def read_json(path):
    # 官方资源有时带 BOM，统一读取可保持跨平台复现。
    # 配置按原文本存档；此处读取不会改写输入文件。
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save_json(path, value):
    # 每个持久化报告使用 UTF-8，便于审查中文风险说明。
    # 保留缩进使每件数量、支撑量及指纹都可直接审阅。
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    # 大文件逐块读取，避免切片包与模型同时占用大量内存。
    # 按字节计指纹，STL 仅尺寸相等不足以判定相同几何。
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fingerprint(value):
    # JSON 键排序使缓存指纹不依赖字典插入顺序。
    # 所有计量规则也纳入合同版本，解析行为变化会强制重切。
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def check_script_unchanged(expected, path=None):
    # 长批次中源文件可能被编辑；此时不能把新文件哈希附到旧函数输出上。
    # 原始切片工件仍可复用，下一次运行只需按新解析器重算派生数据。
    if sha(Path(path) if path is not None else Path(__file__)) != expected:
        raise RuntimeError("切片批次期间脚本发生变化；拒绝写入正式报告，请重新运行")


def validate_quantities(data):
    # 数量须逐项为正整数，布尔值也不能混作数量 1。
    parts = data.get("parts", [])
    if not parts or len({p["id"] for p in parts}) != len(parts):
        raise ValueError("装机数量表为空或零件 ID 重复")
    if any(type(p.get("quantity")) is not int or p["quantity"] <= 0 for p in parts):
        raise ValueError("装机数量必须为正整数")
    if sum(p["quantity"] for p in parts) != EXPECTED_ENTITIES or data.get("total_entities") != EXPECTED_ENTITIES:
        raise ValueError("装机数量必须准确合计 35；试片和备用档不得计入")
    # 合计正确仍可能遗漏一件并重复另一件，因此还核对完整组成。
    # 固定组成让两版报告的装机意义相同。
    if {p["path"]: p["quantity"] for p in parts} != EXPECTED_PARTS or len(parts) != len(EXPECTED_PARTS):
        raise ValueError("装机组成偏离锁定的 22 类/35 实体数量表")
    # 相对路径只允许访问当前版本的 exports，防止跨版本误取同名件。
    for part in parts:
        # 路径在当前平台解释；绝对路径不能绕开根目录选择。
        relative = Path(part["path"])
        if relative.is_absolute() or ".." in relative.parts or relative.suffix.lower() != ".stl":
            raise ValueError("STL 路径须为 exports 下的相对路径")
    return parts


def check_resolved(config):
    # 读取切片器实际展开配置，避免误把默认 2 墙当作 6 墙。
    # 六顶底层配合 0.2 mm 对应至少 1.2 mm 外皮预算。
    # 支撑与附着同时固定，避免结构变化被其他设置差异掩盖。
    # 材料密度和直径也进入检查，保证克数转换口径一致。
    expected = {
        "printer_model": "Bambu Lab X2D", "layer_height": "0.2", "wall_loops": "6",
        "top_shell_layers": "6", "bottom_shell_layers": "6", "sparse_infill_density": "15%",
        "sparse_infill_pattern": "gyroid", "enable_support": "1", "support_type": "normal(auto)",
        "support_on_build_plate_only": "1", "support_threshold_angle": "30", "brim_type": "outer_only",
        "brim_width": "5", "brim_object_gap": "0.1", "curr_bed_type": "Textured PEI Plate",
        "filament_type": ["PETG"], "filament_density": ["1.27"], "filament_diameter": ["1.75"],
        "filament_map": ["1"], "use_relative_e_distances": "1",
    }
    for key, value in expected.items():
        # 每项报出真实值，配置失败时可以直接定位根因。
        if config.get(key) != value:
            raise ValueError(f"实际切片配置偏离固定输入：{key}={config.get(key)!r}，要求 {value!r}")


def check_orientation(archive):
    # 排列允许平移；每层模型变换的旋转与缩放都必须保持单位矩阵。
    # 导入时的居中和平面排床各自会产生一层变换，都要检查。
    # 主比较只比较几何；后续旋转优化需新增两版成对对照。
    transforms = []
    xml = ET.fromstring(archive.read("3D/3dmodel.model"))
    for element in xml.iter():
        # 同时覆盖 component 和 build item，避免只查最外层。
        if "transform" not in element.attrib:
            continue
        values = [float(v) for v in element.attrib["transform"].split()]
        if len(values) != 12 or any(abs(a - b) > 1e-6 for a, b in zip(values[:9], IDENTITY)):
            raise ValueError("切片器旋转或缩放了模型；同朝向对照被拒绝")
        transforms.append(values)
    if not transforms:
        # 缺少变换记录时不能默认为朝向正确。
        raise ValueError("3MF 缺少可核对的模型变换")
    return transforms


def feature_mass(gcode, official_total):
    # 只累计层内有 XY 路径的正挤出，排除退料恢复和机器启动脚本。
    # 已验证固定配置使用相对 E；G2/G3 圆弧与 G1 使用相同 E 计量。
    lengths = defaultdict(float)
    active, role = False, "Custom"
    for line in gcode.splitlines():
        # 启动脚本有正 E 清料，不能错误归到上一个模型角色。
        if line.startswith("; CHANGE_LAYER"):
            active = True
        if not active:
            continue
        if line.startswith("; FEATURE:"):
            # 官方 G-code 的角色标签是分项统计的来源。
            role = line.split(":", 1)[1].strip()
        code = line.split(";", 1)[0].strip()
        if re.match(r"G[0123] ", code) and re.search(r"\b[XY][-\d.]", code):
            # 单独的恢复 E 移动不铺料，跳过它可防重复计量。
            match = re.search(r"\bE([-\d.]+)", code)
            if match and float(match[1]) > 0:
                lengths[role] += float(match[1])
    # 密度和直径来自已锁定的官方 Generic PETG 配置，单位在此显式转换。
    grams_per_mm = math.pi * (1.75 / 2) ** 2 * 1.27 / 1000
    # 角色用料保留浮点精度，先乘装机数量再在展示时舍入。
    grams = {key: length * grams_per_mm for key, length in lengths.items()}
    # 分项之和须贴合官方总量；出现新挤出语法时直接失败，防止漏算支撑。
    if abs(sum(grams.values()) - official_total) > max(0.01, official_total * 0.0002):
        raise ValueError("G-code 角色挤出之和与官方总量不一致，需人工核对解析器")
    support = sum(value for key, value in grams.items() if key.startswith("Support"))
    # Support transition/interface 都属于支撑耗材。
    adhesion = sum(value for key, value in grams.items() if key in {"Brim", "Skirt"})
    # 其它类别单独保留；当前单材料配置未产生清料塔挤出。
    other = sum(value for key, value in grams.items() if key in {"Custom", "Flush", "Wipe tower", "Prime tower"})
    return {"model_g": sum(grams.values()) - support - adhesion - other, "support_g": support,
            "adhesion_g": adhesion, "other_toolpath_g": other, "total_g": official_total,
            "feature_g": grams, "role_sum_g": sum(grams.values())}


def check_print_bounds(path):
    # 新导出为二进制、历史丝杆为 ASCII；均检查真实顶点包络。
    # 不以 CAD 体积估计用料，减少几何和切片两套计量混淆。
    # 无额外第三方库依赖，复现此对照不要求安装完整 CAD 环境。
    blob = Path(path).read_bytes()
    count = struct.unpack_from("<I", blob, 80)[0] if len(blob) >= 84 else -1
    if count > 0 and len(blob) == 84 + count * 50:
        triangles = (struct.unpack_from("<9f", blob, offset + 12) for offset in range(84, len(blob), 50))
    else:
        # 历史 ASCII 来源保持原字节，读取时只提取标准 vertex 行。
        text = blob.decode("ascii")
        number = r"([-+\d.eE]+)"
        vertices = re.findall(r"(?m)^\s*vertex\s+" + r"\s+".join([number] * 3) + r"\s*$", text)
        if not text.lstrip().startswith("solid") or not vertices or len(vertices) % 3:
            raise ValueError(f"无法验证 STL 顶点：{path}")
        # 三顶点重新组合为三角形，后续与二进制采用同一包络逻辑。
        triangles = ([float(v) for row in vertices[i:i + 3] for v in row] for i in range(0, len(vertices), 3))
    low, high = [math.inf] * 3, [-math.inf] * 3
    for points in triangles:
        # 每个三角形均逐顶点更新三轴包络，异常浮点不能越过尺寸门。
        for i, value in enumerate(points):
            if not math.isfinite(value):
                raise ValueError("STL 顶点含非有限数值")
            low[i % 3], high[i % 3] = min(low[i % 3], value), max(high[i % 3], value)
    extent = [b - a for a, b in zip(low, high)]
    # 本地手册主喷嘴高度采用 260 mm；Studio 内置 261 mm 不扩大项目预算。
    if any(value > limit + 1e-3 for value, limit in zip(extent, (246, 246, 260))):
        raise ValueError("模型加两侧 5 mm 附着余量超出本地主喷嘴打印预算")
    return {"min_mm": low, "max_mm": high, "extents_mm": extent}


def worker(job_path):
    # Windows 官方 GUI 包会把输出重开到父控制台；无控制台 worker 可保留管道。
    # 主入口启动的 worker 没有可见窗口，不启动 Studio 编辑界面。
    # 切片超时只影响当前离线任务，未向任何打印机发送命令。
    job = read_json(job_path)
    result = subprocess.run(job["command"], capture_output=True, timeout=job["timeout"],
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    folder = Path(job_path).parent
    (folder / "stdout.log").write_bytes(result.stdout)
    (folder / "stderr.log").write_bytes(result.stderr)
    save_json(folder / "process_status.json", {"exit_code": result.returncode})


def slice_one(slicer, stl, cache, inputs, derivation_sha256=None):
    # 指纹包含工具、所有配置、几何和控制参数，缓存不会按文件名盲目复用。
    # 未变件跨版本复用已有真实切片，变化件必然产生新指纹。
    # 批次统一传入入口哈希；独立调用探针也在进入时固定解析器版本。
    derivation_sha256 = derivation_sha256 or sha(Path(__file__))
    stl_hash = sha(stl)
    key = fingerprint({"inputs": inputs, "stl_sha256": stl_hash})
    folder = cache / key
    folder.mkdir(parents=True, exist_ok=True)
    record_path = folder / "record.json"
    reused = False
    if record_path.exists():
        # 原始结果、解析设置和 3MF 任一变化都会使记录失效。
        record = read_json(record_path)
        # 缓存工件也核对哈希，避免外部修改临时 3MF 后仍复用旧统计。
        if all(sha(folder / name) == digest for name, digest in record["artifacts_sha256"].items()):
            reused = True
    command = [str(slicer), "--datadir", str(cache / "appdata"), "--load-settings",
               ";".join(str(PROFILES / name) for name in FILENAMES[:2]), "--load-filaments",
               str(PROFILES / FILENAMES[2]), "--curr-bed-type", "Textured PEI Plate", "--arrange", "1",
               "--allow-rotations=0",
               "--slice", "0", "--debug", "3", "--export-settings", str(folder / "resolved.json"),
               "--export-3mf", "sliced.3mf", "--outputdir", str(folder), str(stl)]
    # 官方默认排床允许旋转，所以显式禁旋；源码 Config.cpp 支持此布尔写法。
    # 明确不给 orient、no-check 或任何发送打印参数。
    job_path = folder / "job.json"
    # 3MF 文件名传相对值；官方 CLI 会自动拼接 outputdir。
    # 绝对文件名在 Windows 会被重复拼接，初轮探针已验证此行为。
    if not reused:
        save_json(job_path, {"command": command, "timeout": 240})
        subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker-job", str(job_path)],
                       check=True, timeout=260, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    # 命中只复用原始切片工件，当前解析器仍须重验配置、朝向与角色统计。
    # 派生记录不作为数据源，修复解析逻辑后无需重新切整个套件。
    status = read_json(folder / "process_status.json")
    # 同时检查系统退出码与切片器结果，避免只看某一层成功状态。
    result = read_json(folder / "result.json")
    if status["exit_code"] or result.get("return_code"):
        raise RuntimeError(f"切片失败：{stl.name}，日志 {folder}，{status}，{result.get('error_string')}")
    config = read_json(folder / "resolved.json")
    # 配置检查在读取耗材统计之前执行，错误口径不能产出收益结论。
    check_resolved(config)
    plates = result["sliced_plates"]
    if len(plates) != 1 or len(plates[0]["filaments"]) != 1:
        raise ValueError("比较必须使用单板、单材料和主喷嘴")
    # 官方 total_used_g 已包含模型、支撑、附着，角色分项另由真实 G-code 复合。
    total = sum(item["total_used_g"] for item in plates[0]["filaments"])
    with zipfile.ZipFile(folder / "sliced.3mf") as archive:
        # 直接读取官方工件，无需解压到仓库或提交可打印 G-code。
        transforms = check_orientation(archive)
        mass = feature_mass(archive.read("Metadata/plate_1.gcode").decode(), total)
        # X2D 主喷嘴编号 0，对应配置中一基的 filament_map=1。
        plate = json.loads(archive.read("Metadata/plate_1.json"))
        if plate["first_extruder"] != 0:
            raise ValueError("切片未使用 X2D 主喷嘴")
    record = {"cache_key": key, "stl_sha256": stl_hash, "resolved_sha256": sha(folder / "resolved.json"),
              "derivation_script_sha256": derivation_sha256,
              "mass": mass, "estimated_seconds": plates[0]["total_predication"], "transforms": transforms,
              "bounds": check_print_bounds(stl), "warning_message": plates[0].get("warning_message", ""),
              "artifacts_sha256": {name: sha(folder / name) for name in ("sliced.3mf", "result.json", "resolved.json")}}
    save_json(record_path, record)
    # 切片与所有守护检查通过后才创建可复用记录。
    return record, reused, folder


def compare(args):
    # 配置与官方可执行文件绑定，避免在不同版本或不同填充之间制造收益。
    # 发布压缩包来源和签名在 provenance 中留档，程序本体留本地忽略目录。
    # 整批只取一次版本；退出前检查文件未变，避免运行途中修改导致错误绑定。
    script_start_sha256 = sha(Path(__file__))
    provenance = read_json(PROFILES / "provenance.json")
    slicer = Path(args.slicer).resolve()
    if sha(slicer) != provenance["exe_sha256"] or sha(slicer.with_name("BambuStudio.dll")) != provenance["dll_sha256"]:
        raise ValueError("切片工具与锁定官方发布的哈希不一致")
    profiles = {name: sha(PROFILES / name) for name in FILENAMES}
    # 预设变更必须同步登记来源和指纹，禁止静默换材料或支撑。
    if profiles != provenance["profiles_sha256"]:
        raise ValueError("切片配置哈希变化；拒绝使用未登记配置比较")
    # 数量表也在入口冻结，运行中换表不能给旧汇总附上新指纹。
    quantity_map_start_sha256 = sha(args.quantity_map)
    parts = validate_quantities(read_json(args.quantity_map))
    # 默认缓存位于 TEMP；不把大文件和切片器配置写到用户全局目录。
    cache = Path(args.cache_dir or Path(tempfile.gettempdir()) / "rober-x2d-v6-slice-cache").resolve()
    inputs = {"contract": CONTRACT, "tool_exe_sha256": provenance["exe_sha256"],
              "tool_dll_sha256": provenance["dll_sha256"], "profiles_sha256": profiles,
              "orientation": "exported STL, translation only", "bed": provenance["comparison_bed"]}
    rows, folders, resolved = [], set(), set()
    for part in parts:
        # 一类一板固定了附着的重复次数，使数量乘法可复核。
        pair = []
        for version, root in (("baseline", args.baseline), ("candidate", args.candidate)):
            # 同一路径和同数量用于两版，任何文件缺失都会失败。
            stl = Path(root).resolve() / "exports" / part["path"]
            record, reused, folder = slice_one(slicer, stl, cache, inputs, script_start_sha256)
            pair.append({**record, "cache_reused": reused})
            folders.add(folder)
            # 即使某件使用缓存，也收集其实际解析配置指纹。
            resolved.add(record["resolved_sha256"])
            print(f"{version} {part['id']} x{part['quantity']}: {record['mass']['total_g']:.3f} g; cache={reused}", flush=True)
        rows.append({**part, "geometry_changed": pair[0]["stl_sha256"] != pair[1]["stl_sha256"],
                     "baseline": pair[0], "candidate": pair[1],
                     "delta_total_g": (pair[1]["mass"]["total_g"] - pair[0]["mass"]["total_g"]) * part["quantity"]})
    # 全量已解析配置必须逐字节相同，除重点参数检查外再防其它隐含设置漂移。
    if len(resolved) != 1:
        raise ValueError("两版或零件之间的实际解析配置存在差异，拒绝出比较结论")
    totals = {version: {key: sum(row[version]["mass"][key] * row["quantity"] for row in rows)
                        for key in ("model_g", "support_g", "adhesion_g", "other_toolpath_g", "total_g")}
              for version in ("baseline", "candidate")}
    # 每类单独一板的附着均按安装数量计；合板可能减少附着，须另做成对比较。
    output = Path(args.output).resolve()
    # 总量使用未舍入的每件统计，防止小零件累计产生舍入误差。
    report = {"schema_version": 1, "base_native_orientation_note": "v7 base is deliberately rotated 90 degrees in CAD export to fit the official arranger; this total comparison includes that manufacturing orientation change", "status": "offline_sliced_estimate", "tool": provenance, "inputs": inputs,
              "derivation_script_sha256": script_start_sha256,
              "quantity_map_sha256": quantity_map_start_sha256, "total_entities": EXPECTED_ENTITIES,
              "distinct_installed_types": len(parts), "resolved_config_sha256": list(resolved)[0],
              "parts": rows, "totals": totals,
              "saving_percent": 100 * (1 - totals["candidate"]["total_g"] / totals["baseline"]["total_g"]),
              "comparison_scope": "one part per plate; identical settings and installed quantities; v7 base exported Z90 vs v6 Z0; slicer arrangement translation only",
              "aggregation_rule": "multiply freshly derived per-part mass by the hashed quantity-map quantities; sum 35 entities",
              "risks": ["仅为官方 Generic PETG 1.27 g/cm3 估计，实际品牌、板型与流量待确认",
                        "自动床面支撑仅用于一致比较；困支撑、拆除与外观仍须逐板预览和试打",
                        "不包含实际打印机额外清料、校准或失败用料；未登录、未连接、未发送打印",
                        "几何、切片不能认证 PETG 负载、蠕变、N20能力或实车稳定"]}
    # 先做退出守护，再发布正式结果；校验失败不会覆盖上一份报告。
    check_script_unchanged(script_start_sha256)
    # 正式导出可能与切片并行；输入字节中途变化必须重算，不能补写新哈希。
    for row in rows:
        for version, root in (("baseline", args.baseline), ("candidate", args.candidate)):
            if sha(Path(root).resolve() / "exports" / row["path"]) != row[version]["stl_sha256"]:
                raise RuntimeError("切片批次期间 STL 发生变化；拒绝发布，请等待导出冻结后重跑")
    # 材料/工艺及数量的最终字节核对补足逐件解析设置检查。
    if sha(args.quantity_map) != quantity_map_start_sha256 or any(sha(PROFILES / name) != profiles[name] for name in FILENAMES):
        raise RuntimeError("切片批次期间配置或数量表发生变化；拒绝发布")
    save_json(output, report)
    # 正式报告只在完整套件全部通过后写入，半套结果留在缓存供定位。
    # 小型日志包保留实际执行输出；大 3MF 和 G-code 仅留临时缓存。
    with zipfile.ZipFile(output.with_name("slicing_logs.zip"), "w", zipfile.ZIP_DEFLATED) as archive:
        for folder in sorted(folders):
            for name in ("job.json", "stdout.log", "stderr.log", "result.json", "record.json", "process_status.json"):
                archive.write(folder / name, f"{folder.name}/{name}")
        # 实际配置全量相同，只存一份完整解析内容供离线审核。
        archive.write(sorted(folders)[0] / "resolved.json", "resolved_settings.json")
    print(json.dumps({"totals": totals, "saving_percent": report["saving_percent"]}, ensure_ascii=False), flush=True)


def self_test():
    # 反例覆盖错误数量、配置漂移、旋转和漏算，确保失效数据会被拒绝。
    checks = 0
    bad_values = [{"total_entities": 35, "parts": [{"id": "x", "path": "x.stl", "quantity": 34}]},
                  {"total_entities": 35, "parts": [{"id": "x", "path": "../x.stl", "quantity": 35}]}]
    for value in bad_values:
        try:
            validate_quantities(value)
        except ValueError:
            checks += 1
        else:
            raise AssertionError("非法数量或路径未被拒绝")
    # 合计 35 仍要核组成；把全套误替成一个零件应被明确拒绝。
    wrong_composition = {"total_entities": 35, "parts": [{"id": "base", "path": "new_parts/base.stl", "quantity": 35}]}
    try:
        validate_quantities(wrong_composition)
    except ValueError:
        checks += 1
    else:
        raise AssertionError("错误装机组成未被拒绝")
    try:
        check_resolved({"wall_loops": "2"})
    except ValueError:
        checks += 1
    try:
        feature_mass("; CHANGE_LAYER\n; FEATURE: Brim\nG1 X1 E1", 10)
    except ValueError:
        checks += 1
    # 正例复核相对 E 的实体/支撑/附着可精确复合总量。
    factor = math.pi * (1.75 / 2) ** 2 * 1.27 / 1000
    mass = feature_mass("; CHANGE_LAYER\n; FEATURE: Support\nG1 X1 E2\nG1 E.8\n; FEATURE: Brim\nG2 X2 E1", 3 * factor)
    assert abs(mass["support_g"] - 2 * factor) < 1e-9 and abs(mass["adhesion_g"] - factor) < 1e-9
    checks += 1
    # 用真实 ZIP/XML 接口验证自动排床的旋转守护，覆盖先前发现的回归。
    with tempfile.TemporaryDirectory() as temporary:
        path = Path(temporary) / "orientation.3mf"
        for transform, should_pass in (("1 0 0 0 1 0 0 0 1 10 20 0", True),
                                       ("0 -1 0 1 0 0 0 0 1 10 20 0", False)):
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("3D/3dmodel.model", f'<model><build><item transform="{transform}"/></build></model>')
            try:
                with zipfile.ZipFile(path) as archive:
                    check_orientation(archive)
            except ValueError:
                assert not should_pass
            else:
                assert should_pass
            checks += 1
        # 在临时源文件模拟批次中途编辑，确认版本漂移会阻止发布。
        script = Path(temporary) / "parser.py"
        script.write_text("initial", encoding="utf-8")
        initial = sha(script)
        check_script_unchanged(initial, script)
        script.write_text("changed", encoding="utf-8")
        try:
            check_script_unchanged(initial, script)
        except RuntimeError:
            checks += 1
        else:
            raise AssertionError("批次期间源码变化未被拒绝")
    print(f"PASS {checks} material comparison guard checks")


if __name__ == "__main__":
    # 内部 worker 与自检不要求真实打印机；正常入口只执行离线切片。
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("slicer", "baseline", "candidate", "quantity-map", "output", "cache-dir", "worker-job"):
        parser.add_argument("--" + flag)
    parser.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.worker_job:
        worker(arguments.worker_job)
    elif arguments.self_test:
        self_test()
    else:
        if not all((arguments.slicer, arguments.baseline, arguments.candidate, arguments.quantity_map, arguments.output)):
            parser.error("需要 --slicer/--baseline/--candidate/--quantity-map/--output")
        compare(arguments)
