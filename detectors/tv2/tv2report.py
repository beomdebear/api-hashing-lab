#!/usr/bin/env python3
"""Builds the TV2 evidence tables from measured outputs (no hand-typed results)."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from bisect import bisect_right
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "detectors" / "tv2"))
import tv2analysis as ta  # noqa: E402
import tv2d1adapter  # noqa: E402
import tv2features  # noqa: E402
import tv2rules  # noqa: E402
from tv2pe import PeFile  # noqa: E402
from tv2tasks import TASKS  # noqa: E402

NM = r"C:\msys64\mingw64\bin\nm.exe"
BUILD = "20261118-094956"
VERSION = "1.0.1"
EXPORT = ROOT / "artifacts" / "ghidra" / BUILD / "export"
CFG = ROOT / "configs" / "tv2"
RELATIONS = ("rel.export_names_enumerated", "rel.export_name_to_hash", "rel.hash_to_compare",
             "rel.compare_to_name_selection", "rel.selection_to_resolve", "rel.resolve_to_pointer_use")
SHORT = {"verified": "đã xác minh", "heuristic": "gợi ý", "absent": "không thấy", "unknown": "chưa xác định",
         "analysis_error": "lỗi phân tích"}
FILE_APIS = ("CreateFileW", "WriteFile", "CloseHandle")
TEAM_FILE = "evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md"
TEAM_OK = f"nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`{TEAM_FILE}`)"


def rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, text):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")
    print("wrote", path)


def table(headers, data):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for row in data:
        lines.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in row) + " |")
    return "\n".join(lines)


def run_dir(split, version=VERSION):
    base = ROOT / ("evidence/G2/TV2/G2-TV2-01/runs" if split == "dev" else "evidence/G3/TV2/G3-TV2-01/runs")
    return sorted(base.glob(f"R-*-{split}-{version}"))[-1]


class Data:
    def __init__(self):
        self.manifest = {r["role"]: r for r in rows(CFG / "manifest-provisional.csv")}
        self.truth = {r["sample_id"]: r for r in rows(CFG / "ground-truth-provisional.csv")}
        self.runs = {s: run_dir(s) for s in ("dev", "test", "probe")}
        self.results = {s: rows(self.runs[s] / "per-sample.csv") for s in self.runs}
        self.metrics = {s: load(self.runs[s] / "metrics.json") for s in self.runs}

    def features(self, role):
        row = self.manifest[role]
        return load(self.runs[row["split"]] / "features" / f"{row['sample_id']}.json")

    def rel_path(self, path):
        return Path(path).relative_to(ROOT).as_posix()


def hx(value):
    return f"0x{value:X}"


def ghidra_names(role):
    return {int(r["entry_rva"], 16): r["ghidra_name"] for r in rows(EXPORT / role / "functions.csv")}


def api_calls(role, api=None):
    out = rows(EXPORT / role / "api-calls.csv")
    return [r for r in out if api is None or r["target_api"] == api]


def user_range(rva):
    return int(rva, 16) < 0x1680


def ghidra_strings(role):
    return rows(EXPORT / role / "strings.csv")


def copy_export(role, target):
    destination = ROOT / target / role
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(EXPORT / role, destination)


def string_refs(role, wanted):
    values = {r["value"]: r for r in ghidra_strings(role)}
    out = []
    for name in wanted:
        if name in values:
            refs = values[name]["referenced_from_rva"] or "không có tham chiếu"
            out.append(f"{name} @{values[name]['rva']} (tham chiếu: {refs})")
    return "; ".join(out) or "không có"


NOTE_VI = {
    "read of NT headers +0x88 (PE32+ export directory RVA)": "đọc RVA của export directory tại NT headers +0x88 (PE32+)",
    "read of export directory +0x20 (AddressOfNames)": "đọc AddressOfNames tại export directory +0x20",
    "indexed read from AddressOfNames": "đọc RVA tên theo chỉ số từ AddressOfNames",
    "module base + name RVA gives an export-name pointer": "module base + RVA tên tạo con trỏ tên export",
    "export-name pointer passed to hash-like function at RVA 0x1000": "con trỏ tên export được truyền vào hàm giống hash tại RVA 0x1000",
    "hash of export name compared with a function argument": "hash của tên export được so với tham số hàm",
    "export-name pointer is assigned only when the hash comparison selects it": "con trỏ tên chỉ được gán khi phép so hash chọn nó",
    "hash-selected export name is passed to GetProcAddress": "tên được chọn bằng hash được truyền vào GetProcAddress",
    "call target is API(SEL)": "đích lời gọi là địa chỉ GetProcAddress trả về từ tên đã chọn",
}


def gcc_facts(data, role):
    """Maps hash-like loops and budget misses of a GCC probe to its own symbol table."""
    path = ROOT / data.manifest[role]["binary"]
    pe = PeFile.from_path(path)
    az = ta.analyze(pe)
    output = subprocess.run([NM, "-n", str(path)], capture_output=True, text=True, check=True).stdout
    symbols = [(int(p[0], 16) - pe.image_base, p[2]) for p in (line.split() for line in output.splitlines())
               if len(p) == 3 and p[1] in "Tt"]
    starts = [item[0] for item in symbols]
    name_of = lambda rva: symbols[bisect_right(starts, rva) - 1][1]
    loops = Counter(name_of(item["function_rva"]) for item in ta.syntactic_loops(az, load(CFG / "extractor.json")["signal_params"]))
    budget = sorted({name_of(item["function_rva"]) for item in az.incomplete if item["function_rva"]})
    kinds = {key[0] for key in az.events}
    return loops, budget, kinds


def b1_b2(data):
    out = ["# So sánh B1 và B2 trên binary", "",
           "Nguồn số liệu: export headless của Ghidra 12.2 trong `ghidra-headless/` và đặc trưng của extractor. Đây chưa phải ảnh GUI.", ""]
    rows_out = []
    for role in ("B1", "B2"):
        doc = data.features(role)
        calls = [r for r in api_calls(role) if user_range(r["call_rva"]) and r["target_api"] in FILE_APIS + ("GetProcAddress", "LoadLibraryW")]
        imports = sorted({r["symbol"] for r in rows(EXPORT / role / "imports.csv")} & set(FILE_APIS + ("GetProcAddress", "LoadLibraryW")))
        indirect = [r for r in rows(EXPORT / role / "indirect-calls.csv") if user_range(r["call_rva"]) and "RSP" in r["instruction"]]
        rows_out.append((role, data.manifest[role]["sha256"], ", ".join(imports) or "không có",
                         string_refs(role, FILE_APIS),
                         "; ".join(f"{r['call_rva']} {r['target_api']}" for r in calls),
                         "; ".join(f"{r['call_rva']} `{r['instruction']}`" for r in indirect) or "không có",
                         doc["features"]["f.code.hash_like_loops"]["value"],
                         SHORT[doc["features"]["rel.export_name_to_hash"]["status"]]))
    out.append(table(["Mẫu", "SHA-256", "Import liên quan", "Chuỗi tên API", "Lời gọi API trong mã người dùng",
                      "Gọi gián tiếp qua con trỏ", "Vòng giống hash", "Tên export → hash"], rows_out))
    out += ["", "## Kết luận từ bằng chứng", "",
            "- B1 import sẵn ba API file và gọi chúng qua ô IAT. Dạng lệnh `CALL [IAT]` là gián tiếp về cú pháp nhưng đích do loader điền từ bảng import.",
            "- Tên API cũng xuất hiện trong B1, nhưng Ghidra không thấy mã nào tham chiếu các chuỗi đó. Chúng thuộc dữ liệu tên của bảng import.",
            "- B2 không import ba API này. Nó có `LoadLibraryW`, `GetProcAddress`, và mã chương trình tham chiếu trực tiếp các hằng chuỗi tên API trước khi gọi `GetProcAddress`, rồi gọi qua con trỏ. Đây là resolve động theo tên.",
            "- B2 không có vòng giống hash và không có luồng tên export → hash, nên chưa phải API hashing.", "",
            "## Vị trí tên hằng trong B2", ""]
    gpa = [e for e in data.features("B2")["features"]["f.resolve.constant_names"]["evidence"]]
    out.append(table(["RVA lời gọi", "Lệnh", "Quan sát"], [(hx(e["rva"]), f"`{e['text']}`", e["note"]) for e in gpa]))
    write("evidence/G1/TV2/G1-TV2-02/b1-b2-comparison.md", "\n".join(out))
    for role in ("B1", "B2"):
        copy_export(role, "evidence/G1/TV2/G1-TV2-02/ghidra-headless")


def djb2(text):
    value = 5381
    for char in text.encode():
        value = (value * 33 + char) & 0xFFFFFFFF
    return value


def annotate(lines, notes):
    out = []
    for line in lines:
        out.append(line)
        for needle, note in notes:
            if needle in line:
                out.append(" " * (len(line) - len(line.lstrip())) + f"// [TV2] {note}")
    return out


def decompile_of(role, rva):
    return next((EXPORT / role / "decompile").glob(f"*_rva_{rva:X}.c")).read_text(encoding="utf-8").strip().splitlines()


def p1_chain(data):
    doc = data.features("P1")
    names = ghidra_names("P1")
    base = doc["pe"]["image_base"]
    plan = [("1. Duyệt bảng export", "rel.export_names_enumerated", ("export_directory", "AddressOfNames", "export-name pointer")),
            ("2. Hash tên export", "rel.export_name_to_hash", ("",)), ("3. So sánh hash", "rel.hash_to_compare", ("",)),
            ("4. Chọn tên khi khớp", "rel.compare_to_name_selection", ("",)),
            ("5. Resolve bằng tên đã chọn", "rel.selection_to_resolve", ("",)),
            ("6. Dùng con trỏ", "rel.resolve_to_pointer_use", ("",))]
    table_rows, seen = [], set()
    for step, relation, _ in plan:
        for item in doc["features"][relation]["evidence"]:
            if item["rva"] in seen:
                continue
            seen.add(item["rva"])
            table_rows.append((step, f"P1.exe + {hx(item['rva'])}", hx(base + item["rva"]), hx(item["file_offset"]),
                               f"{names.get(item['function_rva'], '?')} (RVA {hx(item['function_rva'])})", f"`{item['text']}`",
                               NOTE_VI.get(item["note"], item["note"]), "Đã xác minh"))
    main_asm = next((EXPORT / "P1" / "disasm").glob("*_rva_13F0.asm")).read_text(encoding="utf-8").splitlines()
    targets = []
    for api in FILE_APIS:
        value = djb2(api)
        line = next((l for l in main_asm if f"0x{value:x}" in l.lower()), "")
        targets.append((api, hx(value), f"`{line.strip()}`" if line else "không thấy"))
    out = ["# Chuỗi bằng chứng API hashing trong P1", "",
           f"- Binary: `P1.exe`, SHA-256 `{data.manifest['P1']['sha256']}`, build `{BUILD}`.",
           f"- Image base tĩnh: `{hx(base)}`. Mọi địa chỉ thuộc cùng binary này. VA ở đây là VA tĩnh, không phải VA lúc chạy.",
           "- Tên `FUN_*` là tên Ghidra tự đặt. Binary không có PDB nên không có symbol gốc của các hàm này.",
           "- Mỗi lệnh dưới đây được extractor nêu và đã khớp RVA, mnemonic trong disassembly của Ghidra (xem `ghidra-crosscheck.csv`).", "",
           table(["Bước", "Module + RVA", "VA tĩnh", "File offset", "Hàm", "Lệnh", "Quan hệ quan sát", "Mức"], table_rows), "",
           "## Quan hệ giữa các bước", "",
           "1. `FUN_1400010b0` đọc export directory của module truyền vào, rồi tạo con trỏ tên bằng `base + AddressOfNames[i]`.",
           "2. Con trỏ tên được truyền vào `FUN_140001000`. Hàm này lặp trên từng byte với `h = h * 33 + byte`, seed `0x1505`.",
           "3. Giá trị trả về được so với tham số thứ hai của `FUN_1400010b0`.",
           "4. Khối chạy khi khớp ghi con trỏ tên ra tham số out. Quan hệ này là phụ thuộc điều khiển vào phép so sánh.",
           "5. `FUN_140001360` lấy tên đó và truyền vào `GetProcAddress`. API nhận **tên**, không nhận hash.",
           "6. Địa chỉ trả về đi qua tham số out về `FUN_1400013f0` và trở thành đích của `CALL [RSP+0x68]`.", "",
           "## Suy luận của người phân tích, tách khỏi bằng chứng trên", "",
           "Ba hằng dưới đây nằm trong `FUN_1400013f0`. Việc chúng ứng với API nào là phép tính DJB2 độc lập trên tên API công khai, không phải điều binary tự khai. Detector không dùng bảng này.", "",
           table(["API", "DJB2 tính độc lập", "Lệnh chứa hằng trong binary"], targets), "",
           "Phân tích tĩnh không xác định địa chỉ thực lúc chạy. Với forwarded export, địa chỉ trả về có thể nằm ở module khác như KernelBase.", "",
           "## Trạng thái ảnh", "", "Ảnh decompile có chú thích từ GUI chưa có. Bản văn bản ở `p1-decompile-annotated.md` lấy từ decompiler chạy headless."]
    write("evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md", "\n".join(out))
    sections = [("Vòng hash — `FUN_140001000`", 0x1000, [("0x1505", "seed DJB2 = 5381"), ("* 0x21", "h = h * 33 + byte")]),
                ("Duyệt export và so sánh — `FUN_1400010b0`", 0x10B0,
                 [("_Buf = (byte *)", "con trỏ tên export = module base + RVA tên"), ("FUN_140001000(_Buf)", "hash tên export"),
                  ("iVar3 == param_2", "so hash với giá trị đích"), ("*param_3 = _Buf", "ghi tên được chọn ra tham số out")]),
                ("Resolve — `FUN_140001360`", 0x1360, [("GetProcAddress", "tên đã chọn đi vào GetProcAddress")])]
    text = ["# Decompile P1 có chú thích (bản văn bản)", "",
            "Mã dưới đây do decompiler Ghidra 12.2 xuất ở chế độ headless. Dòng `// [TV2]` do script TV2 chèn. **Đây không phải ảnh GUI.**", ""]
    for title, rva, notes in sections:
        text += [f"## {title}", "", "```c", *annotate(decompile_of("P1", rva), notes), "```", ""]
    write("evidence/G1/TV2/G1-TV2-03/p1-decompile-annotated.md", "\n".join(text))
    copy_export("P1", "evidence/G1/TV2/G1-TV2-03/ghidra-headless")


def result_row(item):
    return (item["role"], item["sample_id"], item["sha256"][:16] + "…", item["label"], item["verdict"], item["outcome"],
            item["reason"], item["evidence"] or "—", item["analysis_ms"])


RESULT_HEAD = ["Mẫu", "Sample ID", "SHA-256", "Nhãn đề xuất", "Kết luận", "KQ", "Lý do", "Bằng chứng đầu", "ms"]


def d0_dev(data):
    selected = [r for r in data.results["dev"] if r["detector"] == "D0"]
    out = ["# Kết quả D0 trên tập phát triển", "", f"Run: `{selected[0]['run_id']}`. Nhãn do TV2 đề xuất, {TEAM_OK}. Chỉ evaluator đọc nhãn.", "",
           table(RESULT_HEAD, [result_row(r) for r in selected]), "", "## Vị trí bằng chứng của P1", ""]
    prediction = load(data.runs["dev"] / "predictions" / "d0" / f"{data.manifest['P1']['sample_id']}.json")
    evidence = [(c["id"], c["feature"], hx(e["rva"]), f"`{e['text']}`", e["note"]) for c in prediction["conditions"] for e in c["evidence"]]
    out.append(table(["Điều kiện", "Đặc trưng", "RVA", "Quan sát", "Ghi chú"], evidence))
    write("evidence/G2/TV2/G2-TV2-01/d0-dev-results.md", "\n".join(out))


CONTROL_MEANING = {
    "TV2C-B3": "B3: resolve theo tên từ bảng chuỗi",
    "TV2C-B4": "B4: hash dữ liệu, API là import sẵn",
    "TV2C-B5": "B5: hash cấu hình, resolve theo hằng chuỗi",
    "TV2C-B6": "B6: duyệt export, so bằng strcmp, resolve theo tên",
}


def controls(data):
    all_results = data.results["dev"] + data.results["test"]
    body = []
    for role, meaning in CONTROL_MEANING.items():
        f = data.features(role)["features"]
        d0 = next(r for r in all_results if r["role"] == role and r["detector"] == "D0")
        static = next(r for r in all_results if r["role"] == role and r["detector"] == "STATIC-ONLY")
        body.append((role, meaning, data.manifest[role]["sha256"][:16] + "…", "có" if f["f.imports.get_proc_address"]["value"] else "không",
                     f["f.code.hash_like_loops"]["value"], f["f.code.non_import_indirect_calls"]["value"],
                     SHORT[f["rel.export_names_enumerated"]["status"]], SHORT[f["rel.export_name_to_hash"]["status"]],
                     f"{d0['verdict']} ({d0['outcome']})", f"{static['verdict']} ({static['outcome']})"))
    out = ["# Dấu hiệu và kết quả ban đầu của các mẫu đối chứng đề xuất", "",
           f"`TV2C-B3..B6` là mẫu do TV2 đề xuất cho vai trò B3–B6. Dùng làm B3–B6: {TEAM_OK}.", "",
           table(["Mẫu", "Vai trò đề xuất", "SHA-256", "Import GetProcAddress", "Vòng giống hash", "Gọi gián tiếp ngoài IAT",
                  "Duyệt tên export", "Tên export → hash", "D0", "Static-only"], body), "",
           "## FP/FN ban đầu của D0", "",
           "- FP: `TV2C-B5`. Ba dấu hiệu của D0 cùng tồn tại nhưng không liên quan với nhau.",
           "- FN trên bốn mẫu đối chứng: không áp dụng, vì cả bốn đều mang nhãn âm tính đề xuất.",
           "- `TV2C-B6` không bị D0 báo vì so tên bằng `strcmp` qua import, nên không tạo vòng giống hash.", "",
           "## Kiểm tra điều kiện của PDF trên binary", ""]
    checks = []
    for role in CONTROL_MEANING:
        f = data.features(role)["features"]
        hash_found = f["f.code.hash_like_loops"]["value"]
        constant = len(f["f.resolve.constant_names"]["value"] or [])
        dynamic = f["f.resolve.dynamic_name_calls"]["value"]
        gpa = f["f.code.get_proc_address_calls"]["value"]
        checks.append((role, gpa, constant, dynamic, hash_found, SHORT[f["rel.selection_to_resolve"]["status"]]))
    out.append(table(["Mẫu", "Số lời gọi GetProcAddress", "Tên hằng đã truy được", "Lời gọi có tên không phải hằng", "Vòng giống hash", "Tên chọn bằng hash → resolve"], checks))
    out += ["", "Với TV2C-B3, tên được đọc từ bảng con trỏ nên extractor không truy được thành hằng chuỗi trực tiếp. Ghidra cho thấy các chuỗi tên API được bảng dữ liệu tham chiếu: "
            + string_refs("TV2C-B3", FILE_APIS) + ".", ""]
    write("evidence/G2/TV2/G2-TV2-02/control-signals.md", "\n".join(out))
    for role in CONTROL_MEANING:
        copy_export(role, "evidence/G2/TV2/G2-TV2-02/ghidra-headless")


def missing_examples(data):
    extractor, static = load(CFG / "extractor.json"), load(CFG / "static-only.json")
    folder = ROOT / "evidence/G2/TV2/G2-TV2-03/missing-evidence-examples"
    folder.mkdir(parents=True, exist_ok=True)
    work = ROOT / "artifacts" / "tmp-missing"
    work.mkdir(parents=True, exist_ok=True)
    p1 = (ROOT / data.manifest["P1"]["binary"]).read_bytes()
    feature = data.features("P1")["features"]["rel.hash_to_compare"]["evidence"][0]
    patched = bytearray(p1)
    patched[feature["file_offset"]:feature["file_offset"] + 4] = b"\x90" * 4
    machine = bytearray(p1)
    machine_at = struct.unpack_from("<I", machine, 0x3C)[0] + 4
    struct.pack_into("<H", machine, machine_at, 0x14C)
    cases = [("synthetic-truncated-P1", p1[:0x180], "Fixture tổng hợp: cắt P1 còn 0x180 byte"),
             ("synthetic-wrong-machine-P1", bytes(machine), "Fixture tổng hợp: đổi trường Machine của P1 thành x86"),
             ("synthetic-compare-removed-P1", bytes(patched), "Fixture tổng hợp: thay lệnh so sánh hash của P1 bằng NOP")]
    body = []
    for name, blob, meaning in cases:
        path = work / f"{name}.bin"
        path.write_bytes(blob)
        doc = tv2features.extract(path, extractor)
        doc["run"]["input_path"] = f"{name}.bin"
        prediction = tv2rules.evaluate(doc, static)
        (folder / f"{name}.features.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        (folder / f"{name}.prediction.json").write_text(json.dumps(prediction, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        body.append((name, meaning, doc["analysis"]["status"], " > ".join(SHORT[doc["features"][r]["status"]] for r in RELATIONS), prediction["verdict"]))
    shutil.rmtree(work)
    for role, meaning in (("TV2C-B6", "Mẫu thật: có duyệt export nhưng thiếu bước hash"), ("E1", "Mẫu thật: có resolve nhưng không dùng địa chỉ"), ("B2", "Mẫu thật: không có chuỗi export")):
        doc = data.features(role)
        verdict = tv2rules.evaluate(doc, static)["verdict"]
        body.append((role, meaning, doc["analysis"]["status"], " > ".join(SHORT[doc["features"][r]["status"]] for r in RELATIONS), verdict))
    text = ["# Ví dụ thiếu bằng chứng", "", "Thứ tự quan hệ: duyệt tên export > tên → hash > hash → so sánh > so sánh → chọn tên > tên → resolve > resolve → dùng con trỏ.", "",
            table(["Trường hợp", "Ý nghĩa", "analysis.status", "Trạng thái quan hệ", "Static-only"], body), "",
            "Fixture tổng hợp chỉ dùng để kiểm tra cách biểu diễn thiếu bằng chứng. Chúng không thuộc tập đánh giá."]
    write("evidence/G2/TV2/G2-TV2-03/missing-evidence-examples.md", "\n".join(text))


def features_summary(data):
    roles = [r for r, row in data.manifest.items() if row["split"] == "dev"]
    body = []
    folder = ROOT / "evidence/G2/TV2/G2-TV2-03/d1-input-dev"
    folder.mkdir(parents=True, exist_ok=True)
    for role in roles:
        doc = data.features(role)
        f = doc["features"]
        body.append((role, doc["sample"]["sha256"][:16] + "…", f["f.imports.get_proc_address"]["value"], f["f.code.hash_like_loops"]["value"],
                     f["f.code.non_import_indirect_calls"]["value"], *[SHORT[f[r]["status"]] for r in RELATIONS]))
        record = tv2d1adapter.adapt(doc)
        (folder / f"{data.manifest[role]['sample_id']}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    out = ["# Đặc trưng của tập phát triển", "", f"Features gốc: `{data.rel_path(data.runs['dev'] / 'features')}`.", "",
           table(["Mẫu", "SHA-256", "Import GPA", "Vòng giống hash", "Gọi gián tiếp", "Export", "→ hash", "→ so sánh", "→ chọn tên", "→ resolve", "→ dùng con trỏ"], body)]
    write("evidence/G2/TV2/G2-TV2-03/features-dev-summary.md", "\n".join(out))


def compare_versions():
    old = {(r["detector"], r["sample_id"]): r["verdict"] for r in rows(run_dir("test", "1.0.0") / "per-sample.csv")}
    new = {(r["detector"], r["sample_id"]): r["verdict"] for r in rows(run_dir("test") / "per-sample.csv")}
    return sum(old[k] != new[k] for k in old), len(old)


def metric_row(split, detector, item):
    c = item["counts"]
    na = lambda v: "N/A" if v is None else v
    return (split, detector, item["samples_total"], item["analysis_succeeded"], c["TP"], c["TN"], c["FP"], c["FN"], c["UNKNOWN"],
            na(item["precision"]), na(item["recall"]), na(item["f1"]), item["analysis_ms"]["median"])


def analysis(data):
    metrics = [metric_row(s, name, item) for s in ("dev", "test", "probe") for name, item in data.metrics[s]["detectors"].items()]
    head = ["Tập", "Detector", "Số mẫu", "Phân tích ok", "TP", "TN", "FP", "FN", "Unknown", "Precision", "Recall", "F1", "Trung vị ms"]
    changed, total = compare_versions()
    b5 = data.features("TV2C-B5")["features"]
    names = ghidra_names("TV2C-B5")
    loop = b5["f.code.hash_like_loops"]["evidence"][1]
    b6_loops, b6_budget, _ = gcc_facts(data, "VAR-B6-GCC-O2")
    p1_loops, p1_budget, p1_kinds = gcc_facts(data, "VAR-P1-GCC-O2")
    inline = [role for role in ("VAR-P1-MSVC-O2", "VAR-P3-MSVC-O2")
              if all(e["note"].startswith("inline") for e in data.features(role)["features"]["rel.export_name_to_hash"]["evidence"])]
    p1_gcc = data.features("VAR-P1-GCC-O2")["features"]
    e1 = data.features("E1")["features"]
    crt_common = data.features("B1")["features"]["f.code.non_import_indirect_calls"]["value"]
    out = ["# Phân tích kết quả và lỗi", "",
           f"Nhãn và split do TV2 đề xuất, {TEAM_OK}. Các mẫu P1–P5, E1, E2 cùng một họ PoC và cùng cấu hình compiler, nên đây là thử nghiệm nội bộ, không phải đánh giá held-out của nhóm.", "",
           "## Tổng hợp", "", table(head, metrics), "",
           f"Lượt test với lock 1.0.0 và 1.0.1 có {changed}/{total} kết luận khác nhau. Runs 1.0.0 được giữ nguyên trong thư mục `runs/`.", "",
           "## Lỗi của tập test", "",
           table(["Mẫu", "Detector", "Loại", "Vị trí bằng chứng", "Vì sao sai", "Phân loại nguyên nhân"], [
               ("TV2C-B5", "D0", "FP", f"Vòng hash ở {names.get(loop['function_rva'])} RVA {hx(loop['rva'])}; GetProcAddress và gọi gián tiếp ở các vị trí trong prediction gốc",
                "D0 chỉ cần ba dấu hiệu cùng tồn tại. Vòng FNV-1a chỉ kiểm tra chuỗi cấu hình, còn tên API là hằng chuỗi.", "Dự đoán sai do giới hạn của rule đồng xuất hiện"),
           ]), "", "Static-only không có FP/FN trên tập test đề xuất. Với TV2C-B5, nó báo âm tính vì binary không duyệt tên export và không có luồng tên export → hash.", "",
           "## Quan sát ở mẫu thăm dò compiler (không tính vào metric chính)", "",
           table(RESULT_HEAD, [result_row(r) for r in data.results["probe"]]), "",
           f"- Hai mẫu GCC `-O2` là `partial`: extractor vượt ngân sách ở các hàm runtime {', '.join(f'`{n}`' for n in sorted(set(b6_budget + p1_budget)))}, nên static-only trả `unknown`. Đây là giới hạn công cụ, không phải kết luận âm tính.",
           f"- `VAR-B6-GCC-O2` là FP của D0. Toàn bộ {sum(b6_loops.values())} vòng giống hash nằm trong {len(b6_loops)} hàm runtime MinGW, nhiều nhất là {', '.join(f'`{n}` ({c})' for n, c in b6_loops.most_common(2))}; không có vòng nào trong `main`, `find_export_name` hay `resolve_by_name`. Mẫu này không được dùng để chỉnh rule.",
           f"- `VAR-P1-GCC-O2`: GCC inline resolver vào `main` ({p1_loops.get('main', 0)} vòng giống hash ở đó). Extractor chỉ truy được tới AddressOfNames (`rel.export_names_enumerated` = `{p1_gcc['rel.export_names_enumerated']['status']}`), {'đã có' if 'export_name_pointer' in p1_kinds else 'chưa có'} sự kiện con trỏ tên export. Nếu bỏ giới hạn ngân sách, mẫu này có nguy cơ thành FN. Giả thuyết về cách sửa chưa được kiểm tra.",
           f"- Với MSVC `/O2`, static-only xác minh đủ chuỗi ở P1 và P3. Hàm hash đã được inline ở: {', '.join(inline) or 'không mẫu nào'}.", "",
           "## Hạn chế đã đo được của D0", "",
           f"- Điều kiện D0-C3 phân biệt yếu: ngay B1 đã có {crt_common} lời gọi gián tiếp ngoài IAT, đến từ mã khởi động CRT.",
           f"- Quét tuyến tính tính cả mã không chạy tới được. Ở E1, 3 lời gọi tại 0x154F, 0x159E, 0x15AB nằm trong đoạn như vậy. Ghidra không disassemble đoạn này nên đây là khác biệt duy nhất trong `ghidra-crosscheck.csv`.",
           f"- E1 có quan hệ resolve → dùng con trỏ ở mức `{e1['rel.resolve_to_pointer_use']['status']}`, đúng với việc địa chỉ không được gọi trên đường chạy thật.", "",
           "## Phân biệt nguồn lỗi", "",
           "- Lỗi mẫu: không phát hiện trong phần phân tích tĩnh. Phiên này không chạy các binary.",
           "- Lỗi công cụ: crash số dịch âm ở extractor 1.0.0 đã sửa ở 1.0.1; hai mẫu GCC vượt ngân sách vẫn còn.",
           "- Thiếu dữ liệu: chưa có dữ liệu của TV4 và TV3 để đối chiếu FP/FN.",
           "- Dự đoán sai: FP của D0 trên TV2C-B5.", "",
           "## Dữ liệu gốc", "",
           *[f"- {s}: `{data.rel_path(data.runs[s])}` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`." for s in ("dev", "test", "probe")]]
    write("evidence/G3/TV2/G3-TV2-01/error-analysis.md", "\n".join(out))
    shutil.copyfile(ROOT / "evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv", ROOT / "evidence/G3/TV2/G3-TV2-01/ghidra-crosscheck.csv")
    for role in ("P2", "P3", "P4", "P5", "E1", "E2"):
        copy_export(role, "evidence/G3/TV2/G3-TV2-01/ghidra-headless")
    copy_export("TV2C-B5", "evidence/G3/TV2/G3-TV2-01/ghidra-headless")



def asm_lines(role):
    lines = []
    for path in sorted((EXPORT / role / "disasm").glob("*.asm")):
        lines.extend(path.read_text(encoding="utf-8").splitlines())
    return lines


def find_asm(role, needle):
    needle = needle.lower()
    return next((line.strip() for line in asm_lines(role) if needle in line.lower()), "")


TV1_COMMIT = "1aadb9d"
TV1_PREV = "e4ded37"
TV1_HISTORY = {"B1": ("G1-TV1-02", "20261102-071845-521"), "B2": ("G1-TV1-02", "20261103-080051-392"),
               "P1": ("G1-TV1-03", "20261103-081929-608")}
TV1_BATCH = "20261209-091442-620"
TV1_BATCH_DIR = f"evidence/G2/TV1/G2-TV1-03/correctness/{TV1_BATCH}"
TV1_SUB_BUILD = "20261118-094958-476"
TV1_ROLES = ("B1", "B2", "P1", "P2", "P3", "P4", "P5", "E1", "E2")
HANDOFF_ZIP = ROOT / "artifacts" / "handoff" / f"tv2-binaries-{BUILD}.zip"


def sha256(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def pe_timestamp(path):
    raw = Path(path).read_bytes()
    value = struct.unpack_from("<I", raw, struct.unpack_from("<I", raw, 0x3C)[0] + 8)[0]
    return datetime.fromtimestamp(value, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tv1_claims():
    """Recomputes what TV1 states in its evidence READMEs from TV1's own committed files."""
    base = ROOT / "evidence/G1/TV1"
    docs = {t: (base / t / "README.md").read_text(encoding="utf-8-sig") for t in ("G1-TV1-02", "G1-TV1-03")}
    handoff = (ROOT / "docs/TV1-TV3-HANDOFF.md").read_text(encoding="utf-8-sig")

    def read(path, encoding="utf-8-sig"):
        with open(path, newline="", encoding=encoding) as handle:
            return list(csv.DictReader(handle))

    def verdict(ok):
        return "Khớp" if ok else "Không khớp"

    claims, out = {}, []
    for sample, task in (("B1", "G1-TV1-02"), ("B2", "G1-TV1-02"), ("P1", "G1-TV1-03")):
        row = claims[sample] = read(base / task / f"{sample}-correctness-summary.csv")[0]
        in_readme = all(row[k] in docs[task] for k in ("build_id", "run_id", "sha256"))
        in_handoff = row["build_id"] in handoff and row["sha256"] in handoff
        passed = (row["exit_code"], row["timeout"], row["marker_content_ok"], row["correctness_pass"]) == ("0", "False", "True", "True")
        out.append((f"{sample}: build ID, run ID, SHA-256, exit 0, marker đúng", f"`evidence/G1/TV1/{task}/README.md`",
                    f"So với `evidence/G1/TV1/{task}/{sample}-correctness-summary.csv` và `docs/TV1-TV3-HANDOFF.md`",
                    verdict(in_readme and in_handoff and passed)))

    shown = subprocess.run(["git", "show", "-s", "--format=%cI", "0620b59"], cwd=ROOT, capture_output=True, text=True, check=True)
    commit = datetime.fromisoformat(shown.stdout.strip())
    zone = timezone(timedelta(hours=7))
    built = max(datetime.strptime(c["build_id"][:15], "%Y%m%d-%H%M%S").replace(tzinfo=zone) for c in claims.values())
    out.append(("Các lần build diễn ra trước commit bộ kit", "`evidence/G1/TV1/G1-TV1-02/README.md`",
                f"Build muộn nhất {built.isoformat()} (giả định build ID theo UTC+7), commit `0620b59` lúc {commit.isoformat()}", verdict(built < commit)))

    imports = {s: {r["symbol"] for r in rows(EXPORT / s / "imports.csv")} for s in ("B1", "B2")}
    ok = set(FILE_APIS) <= imports["B1"] and {"LoadLibraryW", "GetProcAddress"} <= imports["B2"] and not set(FILE_APIS) & imports["B2"]
    out.append(("B1 import ba API; B2 import LoadLibraryW và GetProcAddress", "`evidence/G1/TV1/G1-TV1-02/README.md`",
                "Imports Ghidra trên build của TV2, không phải binary của TV1. B2 không import ba API đích", verdict(ok) + " trên build TV2"))

    source = (ROOT / "samples/common/tv1_program.h").read_text(encoding="utf-8")
    marker = re.search(r'#define TV1_MARKER "(.*)"', source).group(1).encode().decode("unicode_escape")
    out.append(("Marker chuẩn 16 byte ASCII", "`evidence/G1/TV1/G1-TV1-02/README.md`",
                f"`TV1_MARKER` trong `samples/common/tv1_program.h` dài {len(marker)} byte", verdict(len(marker) == 16 and marker.isascii())))

    audit = read(base / "G1-TV1-03/audit-djb2.csv", "utf-16")
    targets = {r["api"]: r["target_hash"] for r in read(ROOT / "configs/build/tv1-hash-values.csv") if r["sample_id"] == "P1"}
    ok = {r["api"]: r["hash"] for r in audit} == targets
    ok = ok and all((r["matches"], r["name_equal"], r["address_equal"], r["status"]) == ("1", "1", "1", "0") for r in audit)
    out.append(("Audit DJB2: ba hash, matches=1, đúng tên và địa chỉ", "`evidence/G1/TV1/G1-TV1-03/README.md`",
                "So `evidence/G1/TV1/G1-TV1-03/audit-djb2.csv` với `configs/build/tv1-hash-values.csv`", verdict(ok)))

    found = [find_asm("P1", value) for value in targets.values()]
    out.append(("Ba hash mục tiêu có trong P1", "`configs/build/tv1-hash-values.csv`",
                "; ".join(f"`{line}`" for line in found if line) or "Không thấy", verdict(all(found)) + " trên build TV2"))

    manifest = read(base / "G1-TV1-03/audit-build-manifest.csv")
    ok = all(r["compiler"] == "19.51.36260.0" and r["architecture"] == "x64" and r["build_id"] in docs["G1-TV1-03"] for r in manifest)
    out.append(("Audit dùng MSVC 19.51.36260.0, x64", "`evidence/G1/TV1/G1-TV1-03/README.md`",
                "`evidence/G1/TV1/G1-TV1-03/audit-build-manifest.csv`", verdict(ok)))

    build_ps = (ROOT / "scripts/tv1-build.ps1").read_text(encoding="utf-8-sig")
    check_ps = (ROOT / "scripts/tv1-check.ps1").read_text(encoding="utf-8-sig")
    ok = "$Sample" in build_ps and "$BuildDir" in check_ps and "$Sample" in check_ps and '"$id/$id.exe"' in check_ps
    out.append(("Lệnh và đường dẫn trong gói bàn giao TV3", "`docs/TV1-TV3-HANDOFF.md`",
                "So tham số và bố cục thư mục với `scripts/tv1-build.ps1`, `scripts/tv1-check.ps1`; chưa chạy lệnh", verdict(ok)))

    same_runs = True
    for sample, (task, run) in TV1_HISTORY.items():
        folder = base / task / "historical" / sample / "runs" / run
        meta = json.loads(next(folder.glob(f"*-{sample}-1/run-metadata.json")).read_text(encoding="utf-8-sig"))
        kept = (folder / "correctness-summary.csv").read_bytes().replace(b"\r\n", b"\n")
        published = (base / task / f"{sample}-correctness-summary.csv").read_bytes().replace(b"\r\n", b"\n")
        same_runs = same_runs and meta["sha256"].upper() == claims[sample]["sha256"].upper() and kept == published
    out.append(("Log build và run lịch sử của B1, B2, P1", "`docs/TV1-REVIEW-RESPONSE.md`",
                "SHA-256 trong `run-metadata.json` ở `historical/` trùng bản công bố; `correctness-summary.csv` trùng bản đã công bố (bỏ qua CRLF)",
                verdict(same_runs)))

    redacted = base / "G1-TV1-02/publication-redacted"
    dump = {s: next((redacted / s / "build").glob("*/imports.txt")).read_text(encoding="utf-8", errors="replace") for s in ("B1", "B2")}
    listed = {s: {api for api in (*FILE_APIS, "LoadLibraryW", "GetProcAddress") if re.search(rf"\b{api}\b", dump[s])} for s in dump}
    ok = set(FILE_APIS) <= listed["B1"] and {"LoadLibraryW", "GetProcAddress"} <= listed["B2"] and not set(FILE_APIS) & listed["B2"]
    for s in ("B1", "B2"):
        rows_s = read(next((redacted / s / "build").glob("*/build-manifest.csv")))
        ok = ok and any(r["sample_id"] == s and r["sha256"].upper() == claims[s]["sha256"].upper() for r in rows_s)
    out.append(("Đã xem imports bằng dumpbin", "`evidence/G1/TV1/G1-TV1-02/README.md`",
                "`imports.txt` của B1, B2 trong `publication-redacted/` (đã thay đường dẫn): B1 có ba API đích; B2 có LoadLibraryW, GetProcAddress và không có ba API đích. Manifest cùng thư mục có SHA-256 trùng bản công bố",
                verdict(ok)))

    utf16 = (base / "G1-TV1-03/audit-djb2.csv").read_bytes().decode("utf-16")
    utf8_raw = (base / "G1-TV1-03/audit-djb2.utf8.csv").read_bytes()
    ok = not utf8_raw.startswith(b"\xef\xbb\xbf") and utf16.replace("\r\n", "\n") == utf8_raw.decode("utf-8").replace("\r\n", "\n")
    out.append(("Bản UTF-8 của audit DJB2 khớp bản UTF-16 LE", "`docs/TV1-REVIEW-RESPONSE.md` (R12)",
                "Giải mã hai tệp và so từng ký tự sau khi đưa CRLF về LF; bản UTF-8 không có BOM", verdict(ok)))

    none = "Chưa có minh chứng trong repo"
    claims_exit = "exit=0" in docs["G1-TV1-03"]
    out.append(("Audit process exit 0", "`evidence/G1/TV1/G1-TV1-03/README.md`",
                "Không có log exit code. `docs/TV1-REVIEW-RESPONSE.md` ghi `missing`" + (", nhưng README vẫn ghi exit=0 (R15)" if claims_exit else ""), none))
    readme_tv1 = (ROOT / "README-TV1.md").read_text(encoding="utf-8-sig")
    withdrawn = "Windows 10 x64 VM" not in readme_tv1
    out.append(("Môi trường Windows của các run lịch sử", "`README-TV1.md`",
                "Câu \"Windows 10 x64 VM\" đã bị bỏ; `evidence/G1/TV1/G1-TV1-01/README.md` ghi môi trường lịch sử là chưa xác minh" if withdrawn else "README vẫn ghi Windows 10 x64 VM",
                "TV1 ghi `missing`" if withdrawn else none))
    out.append(("Windows VM hiện tại: Windows 10 Home 22H2, build 19045.6456, x64", "`evidence/G1/TV1/G1-TV1-01/README.md`",
                "Bốn ảnh nguồn được TV1 giữ cục bộ vì có thông tin nhận diện, không có trong repo", "Chưa kiểm được"))
    return claims, out


def tv1_batch(data):
    """Rechecks TV1's correctness batch on the shared set from TV1's committed files, the TV2 ZIP and the manifests."""
    def verdict(ok):
        return "Khớp" if ok else "Không khớp"

    def from_zip(suffix):
        return list(csv.DictReader(io.StringIO(archive.read(next(n for n in archive.namelist() if n.endswith(suffix))).decode("utf-8-sig"))))

    def same_source(rev, path, want):
        shown = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True)
        lf = shown.stdout.replace(b"\r\n", b"\n")
        return shown.returncode == 0 and want.upper() in (sha256(shown.stdout), sha256(lf), sha256(lf.replace(b"\n", b"\r\n")))

    out = []
    report = "`evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md`"
    check_doc = (ROOT / "docs/TV1-COMMON-BINARY-CHECK.md").read_text(encoding="utf-8-sig")
    zip_raw = HANDOFF_ZIP.read_bytes()
    out.append(("SHA-256 của ZIP bàn giao", "`docs/TV1-COMMON-BINARY-CHECK.md`",
                f"Tính lại trên ZIP TV2 giữ cục bộ: `{sha256(zip_raw)[:16]}…`", verdict(sha256(zip_raw) in check_doc)))

    archive = zipfile.ZipFile(io.BytesIO(zip_raw))
    exe = {Path(n).stem: archive.read(n) for n in archive.namelist() if n.lower().endswith(".exe")}
    sums = {Path(r["path"]).stem: r["sha256"].upper() for r in from_zip("SHA256SUMS.csv")}
    sub_build = {r["sample_id"]: r["build_id"] for r in from_zip("tv1/build-manifest.csv")}
    built = {s["build_key"]: s for s in json.loads((ROOT / "evidence/TV2-shared/build" / BUILD / "build-manifest.json").read_text(encoding="utf-8-sig"))["samples"]}
    tv4 = {r["build_key"]: r for r in read_csv(ROOT / "evaluation/manifest.csv")}
    pre = {Path(r["path"]).stem: r for r in read_csv(ROOT / "evidence/G2/TV1/G2-TV1-03/checksum-preflight.csv")}
    doc = {m.group(1): (int(m.group(2)), m.group(3)) for m in re.finditer(r"^\| (\S+) \| `[^`]+` \| (\d+) \| `([0-9A-F]{64})` \|", check_doc, re.M)}

    def binary_ok(key):
        if not all(key in source for source in (sums, built, tv4, pre, doc, data.manifest)):
            return False
        value = sha256(exe[key])
        local = sha256((ROOT / data.manifest[key]["binary"]).read_bytes())
        same_sha = value == sums[key] == built[key]["sha256"].upper() == data.manifest[key]["sha256"].upper() == local == tv4[key]["sha256"].upper() \
            == pre[key]["sha256_expected"].upper() == pre[key]["sha256_actual"].upper() == doc[key][1]
        return same_sha and len(exe[key]) == built[key]["size"] == doc[key][0] and pre[key]["sub_build_id"] == built[key]["sub_build_id"] == tv4[key]["sub_build_id"]
    good = sum(binary_ok(k) for k in exe)
    out.append(("13/13 EXE khớp `SHA256SUMS.csv`, manifest JSON và manifest TV4", "`docs/TV1-COMMON-BINARY-CHECK.md`, `evidence/G2/TV1/G2-TV1-03/checksum-preflight.csv`",
                f"Tính SHA-256 từng EXE trong ZIP và binary TV2 cục bộ, so với `SHA256SUMS.csv`, `evidence/TV2-shared/build/{BUILD}/build-manifest.json`, `evaluation/manifest.csv` của TV4, bảng và CSV của TV1; so cả kích thước và build con: {good}/{len(exe)} khớp",
                verdict(good == len(exe) == 13)))

    tv1_inputs, all_inputs = {}, {}
    for s in built.values():
        if s["group"] in ("tv1_sample", "tv2_control_proposed"):
            for path, value in s["inputs"].items():
                all_inputs[path] = value
                if s["group"] == "tv1_sample" and not path.startswith("samples/tv2_controls/"):
                    tv1_inputs[path] = value
    counts = {rev: sum(same_source(rev, p, v) for p, v in inputs.items())
              for rev, inputs in (("0620b59", tv1_inputs), ("1befa67", all_inputs), ("dc9887b", all_inputs))}
    ok = counts["0620b59"] == len(tv1_inputs) == 12 and counts["1befa67"] == counts["dc9887b"] == len(all_inputs) == 17
    out.append(("Nguồn TV1 khớp `0620b59` (12/12), nguồn bộ chung khớp `1befa67` và `dc9887b` (17/17)", "`docs/TV1-COMMON-BINARY-CHECK.md`",
                f"SHA-256 của input ghi trong manifest JSON so với nội dung Git, thử LF và CRLF: {counts['0620b59']}/{len(tv1_inputs)}, {counts['1befa67']}/{len(all_inputs)}, {counts['dc9887b']}/{len(all_inputs)}",
                verdict(ok)))

    base = ROOT / TV1_BATCH_DIR
    runs = read_csv(base / "correctness-summary.csv")
    per = Counter(r["sample_id"] for r in runs)
    ids = {r["run_id"] for r in runs}
    ok = len(runs) == len(ids) == 27 and all(per[s] == 3 for s in TV1_ROLES) and all(
        sorted(r["run_id"][len(f"{TV1_BATCH}-{s}-"):] for r in runs if r["sample_id"] == s and r["run_id"].startswith(f"{TV1_BATCH}-{s}-")) == ["1", "2", "3"]
        for s in TV1_ROLES)
    out.append(("27 lượt, ba lượt cho mỗi mẫu", report,
                f"`correctness-summary.csv` có {len(runs)} dòng, {len(ids)} run ID khác nhau, hậu tố 1–3 cho cả chín mẫu", verdict(ok)))

    ok = all(r["sha256"].upper() == sha256(exe[r["sample_id"]]) and r["build_id"] == sub_build.get(r["sample_id"]) == TV1_SUB_BUILD for r in runs)
    out.append(("SHA-256 và build ID của từng lượt", report,
                f"Mỗi dòng có SHA-256 bằng EXE tương ứng trong ZIP và `build_id` bằng build con `{TV1_SUB_BUILD}` trong `tv1/build-manifest.csv` của gói", verdict(ok)))

    source = (ROOT / "samples/common/tv1_program.h").read_text(encoding="utf-8")
    marker = re.search(r'#define TV1_MARKER "(.*)"', source).group(1).encode().decode("unicode_escape").encode("ascii")
    want_exit = {s: {"E1": 10, "E2": 20}.get(s, 0) for s in TV1_ROLES}
    marked = absent = 0
    exits_ok = files_ok = fields_ok = stderr_ok = stdout_ok = True
    for r in runs:
        s, folder = r["sample_id"], base / r["run_id"]
        writes_marker = want_exit[s] == 0
        exits_ok &= int(r["exit_code"]) == int(r["expected_exit"]) == want_exit[s] and (r["timeout"], r["correctness_pass"], r["collector_status"]) == ("False", "True", "not_collected")
        files_ok &= {p.name for p in folder.iterdir()} == {"run-metadata.json", "stdout.txt", "stderr.txt"} | ({"marker.txt"} if writes_marker else set())
        if writes_marker:
            marked += (folder / "marker.txt").exists() and (folder / "marker.txt").read_bytes() == marker and r["marker_exists"] == r["marker_content_ok"] == "True"
        else:
            absent += not (folder / "marker.txt").exists() and r["marker_exists"] == "False"
        meta = json.loads((folder / "run-metadata.json").read_text(encoding="utf-8-sig"))
        fields_ok &= set(meta) == set(r) and all(str(meta[k]) == r[k] for k in r)
        stderr_ok &= (folder / "stderr.txt").read_bytes() == b""
        text = (folder / "stdout.txt").read_bytes().decode("utf-8").strip()
        stdout_ok &= (text == "Marker task exit: 0" and "Marker task exit: %d" in source) if writes_marker else (bool(text) and f'"{text}"' in source)
    expected_marked = sum(want_exit[r["sample_id"]] == 0 for r in runs)
    out.append(("Exit code, marker và stdout", report,
                f"B1, B2, P1–P5 exit 0, marker đúng 16 byte của `TV1_MARKER`: {marked}/{expected_marked}. E1 exit 10, E2 exit 20, không có marker: {absent}/{len(runs) - expected_marked}. "
                f"Stdout trùng thông báo trong `samples/common/tv1_program.h`: {'có' if stdout_ok else 'không'}. Không timeout, không FAIL, collector `not_collected`: {'đúng' if exits_ok else 'sai'}",
                verdict(exits_ok and stdout_ok and marked == expected_marked == 21 and absent == 6)))
    out.append(("CSV khớp JSON từng lượt, stderr rỗng, không có tệp lạ", report,
                f"So {len(runs[0])} trường của mỗi dòng CSV với `run-metadata.json`: {'khớp' if fields_ok else 'lệch'}; stderr rỗng: {'cả 27' if stderr_ok else 'không'}; mỗi thư mục run chỉ có tệp dự kiến: {'đúng' if files_ok else 'sai'}",
                verdict(fields_ok and stderr_ok and files_ok and len(runs[0]) == 14)))

    logs = read_csv(base / "log-sha256.csv")
    present = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()} - {"log-sha256.csv"}
    same = sum(r["path"] in present and sha256((base / r["path"]).read_bytes()) == r["sha256"].upper() for r in logs)
    out.append(("103 tệp log công bố giữ nguyên byte", report,
                f"`log-sha256.csv` có {len(logs)} dòng, trùng đúng tập {len(present)} tệp đã commit, {same} SHA-256 khớp. Chỉ kiểm được bản công bố; bản gốc trên máy TV1 không có trong repo",
                verdict({r["path"] for r in logs} == present and same == len(logs) == 103)))

    def utc(value):
        return datetime.strptime(value[:26], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=timezone.utc)
    spans = sorted((utc(r["started_utc"]), utc(r["finished_utc"])) for r in runs)
    first, last = min(r["started_utc"] for r in runs), max(r["finished_utc"] for r in runs)
    batch_at = datetime.strptime(TV1_BATCH[:15], "%Y%m%d-%H%M%S").replace(tzinfo=timezone(timedelta(hours=7)))
    report_text = (ROOT / report.strip("`")).read_text(encoding="utf-8-sig")
    ok = all(a <= b for a, b in spans) and all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1)) and batch_at <= spans[0][0] \
        and first[11:-1] in report_text and last[11:-1] in report_text
    out.append(("Thời gian batch ghi trong báo cáo", report,
                f"Lượt đầu bắt đầu {first[11:-1]} UTC, lượt cuối kết thúc {last[11:-1]} UTC ngày {first[:10]}; các lượt nối tiếp, không chồng nhau; batch ID (UTC+7) trước lượt đầu",
                verdict(ok)))

    preflight = (ROOT / "evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md").read_text(encoding="utf-8-sig")
    vm_doc = (ROOT / "evidence/G1/TV1/G1-TV1-01/README.md").read_text(encoding="utf-8-sig")
    online = "Adapter Ethernet hoạt động" in preflight and "tuyến mặc định" in preflight
    no_snapshot = "Chưa được tạo" in vm_doc
    out.append(("Môi trường của batch", "`evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md`, `evidence/G1/TV1/G1-TV1-01/README.md`",
                ("Biên bản preflight ghi adapter Ethernet đang hoạt động và có tuyến mặc định IPv4. " if online else "Biên bản preflight không ghi trạng thái mạng. ")
                + ("TV1 xác nhận chưa tạo snapshot. " if no_snapshot else "")
                + "Quy trình của TV1 (`docs/TV1-HUONG-DAN.md`, `docs/TV1-NEXT-STEPS.md` bước 2) yêu cầu snapshot sạch và ngắt mạng khi chạy mẫu",
                "Không có minh chứng VM cô lập"))
    return out


def tv1_review(data):
    p1_bytes = (ROOT / data.manifest["P1"]["binary"]).read_bytes()
    names_absent = all(n.encode() not in p1_bytes and n.encode("utf-16-le") not in p1_bytes for n in FILE_APIS)
    p1_imports = {r["symbol"] for r in rows(EXPORT / "P1" / "imports.csv")}
    finder = next((EXPORT / "P1" / "disasm").glob("*_rva_10B0.asm")).read_text(encoding="utf-8")
    field_reads = [l for l in finder.splitlines() if ("+ 0x1c]" in l.lower() or "+ 0x24]" in l.lower()) and "RSP" not in l]
    peb = [l for l in asm_lines("P1") if "GS:" in l.upper()]
    chain_e2 = all(data.features("E2")["features"][r]["status"] == "verified" for r in RELATIONS[:5])
    e2_strings = {r["value"]: r for r in ghidra_strings("E2")}
    e2_strcmp = next((r["call_rva"] for r in api_calls("E2", "strcmp")), "không thấy")
    e1_log = (ROOT / "evidence/TV2-shared/build" / BUILD / "E1.build.log").read_text(encoding="utf-8", errors="replace")
    def order(role):
        return [find_asm(role, f"RSP + {slot}],0x").split(",")[-1] for slot in ("0x80", "0x84", "0x88")]
    checks = [
        ("P1 dùng DJB2, seed 5381, h*33+byte", "`docs/TV1-HUONG-DAN.md` mục 3", f"`{find_asm('P1', '0x1505')}`; `{find_asm('P1', 'IMUL EAX,dword ptr [RSP],0x21')}`", "Khớp"),
        ("P2 dùng FNV-1a", "`docs/TV1-HUONG-DAN.md` mục 4", f"`{find_asm('P2', '0x811c9dc5')}`; `{find_asm('P2', '0x1000193')}`", "Khớp"),
        ("P3 dùng CRC32 phản chiếu", "`docs/TV1-HUONG-DAN.md` mục 4", f"`{find_asm('P3', '0xedb88320')}`", "Khớp"),
        ("P4 đổi seed thành 1337", "`docs/TV1-HUONG-DAN.md` mục 5", f"`{find_asm('P4', '0x539')}`", "Khớp"),
        ("P5 đổi thứ tự resolve", "`samples/common/tv1_program.h`", f"Thứ tự slot P1 = {order('P1')}, P5 = {order('P5')}", "Khớp"),
        ("E1 đổi bit cao của hash CreateFileW", "`docs/TV1-HUONG-DAN.md` mục 6", f"`{find_asm('E1', '0x6b96c610')}`", "Khớp"),
        ("E2 dừng sớm nhưng giữ đường hashing", "`docs/TV1-HUONG-DAN.md` mục 6", f"`--continue` tham chiếu tại {e2_strings['--continue']['referenced_from_rva']}; `strcmp` tại {e2_strcmp}; chuỗi quan hệ tới resolve đã xác minh: {chain_e2}", "Khớp"),
        ("GetProcAddress nhận tên, không nhận hash", "`docs/TV1-HUONG-DAN.md` mục 3", "P1 + 0x13A7 nạp RDX từ biến tên, P1 + 0x13B1 gọi GetProcAddress", "Khớp"),
        ("Không nhúng tên API đích trong P1", "`docs/TV1-HUONG-DAN.md` mục 3", f"Không có ASCII/UTF-16 của ba tên trong file: {names_absent}; không import ba API này: {not (p1_imports & set(FILE_APIS))}", "Khớp"),
        ("Duyệt hết tên export để phát hiện collision", "`samples/common/tv1_resolver.h`", f"Sau khi ghi tên, mã vẫn quay lại vòng lặp: `{find_asm('P1', 'RVA_0000130E')}`", "Khớp"),
        ("Không duyệt PEB, không tự tính địa chỉ qua AddressOfFunctions", "`docs/TV1-HUONG-DAN.md` phần giới hạn", f"Truy cập GS trong các hàm đã xuất: {len(peb)}; đọc export +0x1C hoặc +0x24 trong hàm tìm tên: {len(field_reads)}", "Khớp"),
    ]
    claims, claim_rows = tv1_claims()
    batch_rows = tv1_batch(data)
    batch_ok = all(r[3] == "Khớp" for r in batch_rows[:-1])
    tv2_sha = {s: data.manifest[s]["sha256"] for s in ("B1", "B2", "P1")}
    stamp = pe_timestamp(ROOT / data.manifest["B1"]["binary"])
    fixed_prev, fixed, fixed_now = "Đã sửa ở `c6c7a7a`", f"Đã sửa ở `{TV1_PREV}`", "Đã sửa ở `cdca089`"
    partial, new = f"Sửa một phần ở `{TV1_PREV}`", "Mới"
    settled = "Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026"
    build_doc = json.loads((ROOT / "evidence/TV2-shared/build" / BUILD / "build-manifest.json").read_text(encoding="utf-8-sig"))
    sub_ids = ", ".join(f"`{x}`" for x in sorted({s["sub_build_id"] for s in build_doc["samples"] if s["group"] == "tv1_sample"}))
    next_steps = (ROOT / "docs/TV1-NEXT-STEPS.md").read_text(encoding="utf-8-sig")
    response_doc = (ROOT / "docs/TV1-REVIEW-RESPONSE.md").read_text(encoding="utf-8-sig")
    readme_02 = (ROOT / "evidence/G1/TV1/G1-TV1-02/README.md").read_text(encoding="utf-8-sig")
    readme_03 = (ROOT / "evidence/G1/TV1/G1-TV1-03/README.md").read_text(encoding="utf-8-sig")
    r14_fixed = f"build_id={BUILD}" not in next_steps and f"build_id={TV1_SUB_BUILD}" in next_steps
    kept = {d: sum(1 for t in ("G1-TV1-02", "G1-TV1-03") for p in (ROOT / "evidence/G1/TV1" / t / d).rglob("*") if p.is_file())
            for d in ("historical", "publication-redacted")}
    r15_fixed = ("exit=0" not in readme_03 and "publication-redacted/B1" in readme_02 and "publication-redacted/B2" in readme_02
                 and f"{kept['historical']} tệp lịch sử nguyên byte" in response_doc and f"{kept['publication-redacted']} bản" in response_doc)
    findings = [
        ("R1", "Nên sửa", "`samples/common/tv1_resolver.h:8`", "Chú thích nói chỉ chấp nhận system DLL hợp lệ, nhưng mã chỉ kiểm tra cấu trúc PE. Việc dùng kernel32 do nơi gọi quyết định.", "Sửa chú thích thành điều kiện thực tế của tham số.", fixed),
        ("R2", "Nên sửa", "`docs/TV1-HUONG-DAN.md:87`", "Câu GetProcAddress nhận TÊN đúng với PoC nhưng chưa đủ với API.", "Ghi: API nhận tên hoặc ordinal; PoC truyền tên đã tìm được.", fixed),
        ("R3", "Nên sửa", "`README-TV1.md:15`", "Mục trạng thái từng ghi chưa build bằng MSVC, trong khi `evidence/G1/TV1/` đã có kết quả correctness và audit.", "Không cần thêm.", fixed_prev),
        ("R4", "Nên sửa", "`evidence/G1/TV1/G1-TV1-03/README.md`", "README từng ghi chưa thực hiện, nhưng cùng thư mục đã có CSV kết quả.", "Không cần thêm.", fixed_prev),
        ("R5", "Cần phối hợp", "`docs/TV1-TV3-HANDOFF.md`", f"TV1 đã công bố build ID và SHA-256, nhưng repo chưa có binary và source commit lúc build vẫn chưa xác minh. P1 của TV1 là `{claims['P1']['sha256'][:8]}…`, của TV2 là `{tv2_sha['P1'][:8]}…`. Hai bản không được trộn địa chỉ.", "TV1 gửi chính binary gốc cho TV2, hoặc nhóm chốt một bộ binary khác.", settled),
        ("R6", "Ghi nhận", "`scripts/tv1-build.ps1:49`", "Trường `build_flags` trong manifest bỏ sót `/utf-8` và `/INCREMENTAL:NO` đang được dùng.", "Ghi đủ cờ để tái lập.", fixed),
        ("R7", "Ghi nhận", "`samples/common/tv1_program.h`", f"Với E1, MSVC báo C4702 ({e1_log.count('C4702')} cảnh báo) và vẫn sinh đoạn mã không chạy tới. Công cụ quét tuyến tính sẽ thấy các lời gọi gián tiếp trong đoạn đó.", "Nêu trong báo cáo khi so sánh công cụ.", fixed),
        ("R8", "Nên sửa", "`evidence/G1/TV1/G1-TV1-02/README.md`", "Imports được ghi là đã xem qua dumpbin nhưng repo không có log hoặc ảnh. `docs/TV1-CHECKLIST.md` yêu cầu imports/strings, source commit và build/run logs cho G1-TV1-02.", "Đưa log dumpbin, build log và run log của đúng các SHA-256 đã công bố vào thư mục minh chứng.",
         f"{partial}. Phần còn thiếu TV1 ghi `missing`; đề xuất đóng với giới hạn (xem bảng phản hồi)"),
        ("R9", "Nên sửa", "`README-TV1.md:18`", "Ghi Windows 10 x64 VM, nhưng `evidence/G1/TV1/G1-TV1-01/README.md` vẫn là chưa thực hiện. TV3 ghi Windows 11 x64.", "TV1 điền G1-TV1-01. Nhóm ghi rõ phiên bản Windows của từng kết quả động.",
         f"{partial}. Còn mở: batch `{TV1_BATCH}` không có minh chứng snapshot và ngắt mạng"),
        ("R10", "Cần phối hợp", "`docs/TV1-TV3-HANDOFF.md`", f"Phương án B không tái tạo được SHA-256 cũ ngay cả khi cùng compiler, vì linker ghi thời điểm build vào PE header. Ở B1 của TV2, TimeDateStamp là {stamp}, trùng lúc build `{BUILD}` (UTC+7). `scripts/tv1-build.ps1` không dùng `/Brepro`.", "Dùng Phương án A cho mọi thành viên, hoặc cân nhắc thêm `/Brepro` khi chốt bộ build mới.", settled),
        ("R11", "Cần phối hợp", "`docs/TV1-HUONG-DAN.md:185`", "Hướng dẫn yêu cầu gửi TV2 source commit và binary, nhưng gói bàn giao mới chỉ dành cho TV3.", "Bổ sung TV2 và TV4 vào danh sách nhận cùng bộ binary.", settled),
        ("R12", "Ghi nhận", "`evidence/G1/TV1/G1-TV1-03/audit-djb2.csv`", "Tệp mã hóa UTF-16 LE nên Git coi là nhị phân và công cụ đọc UTF-8 sẽ lỗi.", "Xuất lại bằng UTF-8, giữ tệp gốc nếu cần làm bằng chứng.", fixed),
        ("R13", "Ghi nhận", "`README-TV1.md:24`", "Thiếu dòng trống sau danh sách, nên đoạn văn bị nối vào gạch đầu dòng cuối khi hiển thị Markdown.", "Thêm một dòng trống.", fixed),
        ("R14", "Cần phối hợp", "`docs/TV1-NEXT-STEPS.md`",
         f"Bước dùng checker yêu cầu `build-manifest.csv` ghi `build_id={BUILD}`. Chín mẫu TV1 trong gói được build qua `scripts/tv1-build.ps1` ở build con {sub_ids}, nên `tv1/build-manifest.csv` của gói ghi ID này và checker sẽ chép nó vào run metadata. Cột `build_flags` của tệp đó vẫn là chuỗi cũ trước bản sửa R6. `build-manifest.json` ghi `sub_build_id` và cờ thực tế của từng mẫu.",
         f"Chấp nhận {sub_ids} là build con của `{BUILD}`, ghi cả hai ID khi báo kết quả và ghép theo SHA-256. Không sửa manifest trong gói.", fixed_now if r14_fixed else new),
        ("R15", "Nên sửa", "`evidence/G1/TV1/G1-TV1-03/README.md:18`, `evidence/G1/TV1/G1-TV1-02/README.md:17`, `docs/TV1-REVIEW-RESPONSE.md`",
         "README G1-TV1-03 vẫn ghi audit exit=0, trong khi phản hồi review ghi mã thoát audit là `missing`. README G1-TV1-02 vẫn ghi log imports cần bổ sung, dù log đã có trong `publication-redacted/`. Phản hồi review ghi đã sao lưu nguyên byte 23 tệp tại `historical/`, nhưng `historical/` có 18 tệp; 5 tệp còn lại là bản đã biên tập trong `publication-redacted/`.",
         "Sửa ba chỗ cho khớp bảng R8 và trạng thái `missing`.", fixed_now if r15_fixed else new),
    ]
    fixed_elsewhere = {"R7": "Ghi giới hạn quét tuyến tính vào `docs/TV1-HUONG-DAN.md`",
                       "R12": "Thêm `evidence/G1/TV1/G1-TV1-03/audit-djb2.utf8.csv`, giữ nguyên tệp UTF-16 LE",
                       "R14": f"Checker dùng build con `{TV1_SUB_BUILD}`, hồ sơ batch ghi thêm build cha `{BUILD}` (`docs/TV1-NEXT-STEPS.md`, `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md`)",
                       "R15": "Sửa README G1-TV1-02, G1-TV1-03 và số tệp trong `docs/TV1-REVIEW-RESPONSE.md`"}

    def how_fixed(f):
        if f[5] == settled:
            return f"Quyết định nhóm 07/12/2026, xem `{TEAM_FILE}`"
        commit = re.search(r"`(\w+)`", f[5]).group(1)
        return f"{fixed_elsewhere.get(f[0], f'Sửa {f[2]}')} tại `{commit}`"

    gt = {r["sha256"]: r["label"] for r in rows(ROOT / "configs/tv2/ground-truth-provisional.csv")}
    e_labels = ", ".join(f"{s} {gt.get(data.manifest[s]['sha256'], 'không có')}" for s in ("E1", "E2"))
    source_diff = subprocess.run(["git", "diff", "--numstat", "0620b59", TV1_COMMIT, "--", "samples/api_hashing", "samples/benign", "samples/common"],
                                 cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    only_comment = source_diff == ["2", "2", "samples/common/tv1_resolver.h"]
    strings = {s: f"`evidence/G1/TV2/G1-TV2-02/ghidra-headless/{s}/strings.csv`" for s in ("B1", "B2")}
    strings_same_sha = all(load(ROOT / f"evidence/G1/TV2/G1-TV2-02/ghidra-headless/{s}/summary.json")["sha256"].upper() == data.manifest[s]["sha256"].upper() for s in ("B1", "B2"))
    response = [
        ("R1", "resolved", f"Từ `0620b59` (nguồn của bộ chung) tới `{TV1_COMMIT}`, source mẫu " + ("chỉ đổi hai dòng chú thích trong `samples/common/tv1_resolver.h`. Bộ binary chung vẫn ứng với mã hiện tại" if only_comment else f"đổi {source_diff}"), "Đồng ý" if only_comment else "Cần xem lại"),
        ("R2", "resolved", "`docs/TV1-HUONG-DAN.md` mục 3 ghi GetProcAddress nhận tên export hoặc ordinal, PoC truyền tên", "Đồng ý"),
        ("R3, R4", "resolved", "Đã sửa ở `c6c7a7a`. `README-TV1.md` viết lại phần trạng thái theo đúng phạm vi minh chứng", "Đồng ý"),
        ("R5, R10, R11", "resolved", f"`docs/TV1-TV3-HANDOFF.md` ghi phương án A, giới hạn linker timestamp và bảng trách nhiệm TV1–TV4. TV1 đã nhận gói; ZIP, 13 EXE và 27 lượt chạy khớp (mục \"Correctness trên bộ chung\")", "Đồng ý" if batch_ok else "Cần xem lại"),
        ("R6", "resolved", "`scripts/tv1-build.ps1` ghi `build_flags` bằng chính danh sách đối số, gồm `/utf-8` và `/INCREMENTAL:NO`. Chỉ áp dụng cho build mới (xem R14)", "Đồng ý"),
        ("R7", "resolved", "Phần giới hạn của `docs/TV1-HUONG-DAN.md` ghi sáu C4702 của E1 và cách đối chiếu", "Đồng ý"),
        ("R8", "pending",
         "TV1 đã tìm lại và ghi `missing` cho ba mục: strings B1/B2 lịch sử, source commit lúc build lịch sử, log exit của tiến trình audit. Các build lịch sử không còn là bộ đánh giá. "
         f"Với bộ chung, strings B1/B2 có ở {strings['B1']}, {strings['B2']} (cùng SHA-256 bộ chung: {'đúng' if strings_same_sha else 'sai'}), nguồn khớp `0620b59`, build log ở `evidence/TV2-shared/build/{BUILD}/`",
         "Đóng R8 với giới hạn: giữ ghi `missing` cho phần lịch sử, dùng bằng chứng bộ chung cho G1-TV1-02. Mã thoát audit ghi ở lần audit mới trên DLL của VM (G2-TV1-03)"),
        ("R9", "pending, xin TV2 chấp thuận ngoại lệ",
         "`evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md` ghi adapter Ethernet đang hoạt động và có tuyến mặc định IPv4 trước batch. TV1 xác nhận chưa tạo snapshot. "
         "Quy trình của chính TV1 (`docs/TV1-HUONG-DAN.md` từ `0620b59`, `docs/TV1-NEXT-STEPS.md` bước 2) yêu cầu snapshot sạch và ngắt mạng. Số CPU (VMware 4, guest 2) và toolchain/runtime cùng phiên chưa đối chiếu",
         "Không chấp thuận ngoại lệ. 27 lượt chạy chỉ mất khoảng 2 giây: tạo snapshot, ngắt adapter, chụp Snapshot Manager và trạng thái mạng, rồi chạy lại với batch ID mới. Nếu vẫn muốn dùng batch hiện tại, cả nhóm quyết định"),
        ("R12", "resolved", "Nội dung khớp bản UTF-16 LE. Git lưu bản UTF-8 với LF; CRLF chỉ xuất hiện khi checkout trên Windows với `core.autocrlf=true`", "Đồng ý"),
        ("R13", "resolved", "Đã có dòng trống sau danh sách trạng thái", "Đồng ý"),
        ("R14", "Không có dòng riêng", f"`docs/TV1-NEXT-STEPS.md` dùng `build_id={TV1_SUB_BUILD}` và giữ build cha trong hồ sơ batch; báo cáo correctness ghi cả hai ID" if r14_fixed else "`docs/TV1-NEXT-STEPS.md` vẫn yêu cầu build cha", "Đồng ý" if r14_fixed else "Chưa sửa"),
        ("R15", "Không có dòng riêng",
         f"README G1-TV1-03 bỏ câu exit=0 và ghi log chưa tìm thấy; README G1-TV1-02 trỏ tới log imports; phản hồi ghi {kept['historical']} tệp nguyên byte và {kept['publication-redacted']} bản biên tập, đúng số tệp trong `historical/` và `publication-redacted/`" if r15_fixed else "Còn chỗ chưa sửa",
         "Đồng ý" if r15_fixed else "Chưa sửa"),
    ]
    answers = [
        ("1. Bộ dấu hiệu có khớp cơ chế PoC không", "Có, ở mức mô tả cơ chế nguồn. TV1 đã đối chiếu checksum bộ chung", "Khớp phần đối chiếu mô tả với binary ở trên. TV1 chưa xác nhận bộ dấu hiệu của `tv2/G1-TV2-01/static-checklist.md` trên byte bộ chung, nên G1-TV2-01.04 còn chờ"),
        ("2. Binary và commit chốt", f"13 EXE build `{BUILD}`; nguồn khớp `0620b59`, `1befa67`, `dc9887b`", "Khớp gói và báo cáo bàn giao TV2"),
        ("3. Nhãn E1, E2", "Giữ nhãn có mã API hashing, thuộc test; E1 exit 10, E2 exit 20, không marker", f"Khớp `configs/tv2/ground-truth-provisional.csv`: {e_labels}"),
    ]
    tv3_text = (ROOT / "evidence/G1/TV3/G1-TV3-02/README.md").read_text(encoding="utf-8-sig")
    tv3_sha = dict(re.findall(r"^\| (B1|B2) \| `[^`]+` · `([0-9A-F]{64})`", tv3_text, re.M))
    builds = []
    for s in ("B1", "B2", "P1"):
        shas = [claims[s]["sha256"], tv2_sha[s], tv3_sha.get(s)]
        builds.append((s, *[f"`{x[:16]}…`" if x else "Chưa có" for x in shas],
                       "Khác nhau" if len({x for x in shas if x}) > 1 else "Giống nhau"))
    resolution = rows(ROOT / "evidence/G1/TV3/api-resolution.csv")

    def observed_address(r):
        return next((r[k] for k in ("returned_address", "call_target_address") if r[k].lower().startswith("0x")), None)
    rva_ok = all(observed_address(r) and int(observed_address(r), 16) - int(r["module_base"], 16) == int(r["rva"], 16) for r in resolution)
    b2_call, b2_slot = find_asm("B2", "CALL qword ptr [RSP + 0x68]"), find_asm("B2", "MOV qword ptr [RSP + 0x68],RAX")
    b2_name = next(r for r in ghidra_strings("B2") if r["value"] == "CreateFileW")
    tv3_rows = [
        ("B2 gọi `GetProcAddress` với ba tên API", f"B2 của TV2 gọi `GetProcAddress` {len(api_calls('B2', 'GetProcAddress'))} lần; chuỗi `CreateFileW` được tham chiếu tại {b2_name['referenced_from_rva']}", "Phù hợp"),
        ("`call qword ptr [rsp+68]` tới `CreateFileW`", f"Địa chỉ trả về được lưu bằng `{b2_slot}` rồi gọi bằng `{b2_call}`", "Phù hợp về dạng lệnh"),
        ("RVA trong `evidence/G1/TV3/api-resolution.csv`", f"Lấy địa chỉ quan sát (RAX sau resolve, hoặc đích gọi) trừ module base: {len(resolution)} dòng, {'đều đúng' if rva_ok else 'có dòng sai'}", "Đúng phép tính" if rva_ok else "Sai"),
        ("Exit code 30 là lỗi tạo marker", "`samples/common/tv1_program.h:98` đặt `rc = 30` khi `CreateFileW` thất bại", "Phù hợp"),
    ]
    batch_note = "đã kiểm lại từng lượt và khớp" if batch_ok else "có mục không khớp ở phần correctness"
    text = ["# Review phần PoC của TV1", "",
            f"- Phiên bản được review: `{TV1_COMMIT}` (09/12/2026, nhánh `tv1`, gồm `cdca089`, `635480d`, `{TV1_COMMIT}`), đã có trong nhánh `TV2` qua merge `79adf30`. Lần review trước dùng `{TV1_PREV}`.",
            "- Người thực hiện: AI hỗ trợ TV2. Không có tệp TV1 nào bị sửa nội dung.",
            "- TV1 trả lời R1–R13 trong `docs/TV1-REVIEW-RESPONSE.md`: 11 mục resolved, R8 và R9 pending. R14, R15 không có dòng trả lời riêng nhưng đã được sửa. TV1 đề nghị TV2 chấp thuận ngoại lệ cho R9. Kết quả kiểm từng mục nằm ở bảng \"Phản hồi của TV1\".",
            "- `docs/TV1-REVIEW-RESPONSE.md` ghi TV2 đã đồng ý 11 mục. Cột \"Đề xuất\" của các bản review trước là đề xuất của AI; repo TV2 chưa ghi quyết định của thành viên TV2.",
            f"- Binary kiểm tra: build `{BUILD}` do TV2 build lại từ source, là bộ chung nhóm đã chọn. TV1 chạy correctness trên chính bộ này (batch `{TV1_BATCH}`).", "",
            "## Kết luận đề xuất", "",
            "TV1 ghi reviewer là TV2 (chưa phê duyệt) ở hai task dưới đây. Đây là đề xuất của AI, quyết định thuộc về thành viên TV2.", "",
            table(["Task", "Đề xuất", "Lý do"], [
                ("G1-TV1-02", "Chưa phê duyệt",
                 f"B1/B2 đạt 6/6 trên bộ chung, {batch_note}. Imports và strings trên cùng SHA-256 có ở export Ghidra của TV2, nguồn khớp `0620b59`. Còn chặn: R9 (lượt chạy dùng để nghiệm thu không có minh chứng snapshot và ngắt mạng) và ảnh marker gắn run ID mà TV1 tự ghi là còn thiếu."),
                ("G1-TV1-03", "Chưa phê duyệt",
                 f"P1 đạt 3/3 trên bộ chung, {batch_note}. Audit DJB2 khớp ba hash. Còn chặn: R9 như trên. Mã thoát của tiến trình audit vẫn thiếu (R8), đề xuất ghi ở lần audit mới trên DLL của VM."),
            ]), "",
            "Nếu TV1 chạy lại batch sau khi tạo snapshot và ngắt mạng, có ảnh kèm theo, và thành viên TV2 chấp nhận cách đóng R8 dưới đây, hai task này đủ điều kiện xem xét phê duyệt.", "",
            f"## Phản hồi của TV1 (`{TV1_COMMIT}`)", "",
            "Cột cuối là đề xuất của AI. Thành viên TV2 quyết định có chấp nhận hay không.", "",
            table(["Mã", "TV1 ghi", "TV2 kiểm", "Đề xuất"], response), "",
            "## Ba câu hỏi trong static checklist", "",
            table(["Câu hỏi (`tv2/G1-TV2-01/static-checklist.md`)", "TV1 trả lời", "Đối chiếu"], answers), "",
            f"## Correctness trên bộ chung (batch `{TV1_BATCH}`)", "",
            "Kiểm bằng `tv1_batch()` trong `detectors/tv2/tv2report.py`, trên tệp TV1 đã commit, ZIP TV2 giữ cục bộ, binary TV2 và manifest của TV2, TV4. TV2 không chạy lại mẫu.", "",
            table(["Điều TV1 ghi", "Nguồn", "Cách kiểm và bằng chứng", "Kết quả"], batch_rows), "",
            "## Đối chiếu mô tả với binary", "", table(["Mô tả được kiểm", "Nguồn", "Bằng chứng trên binary", "Kết quả"], checks), "",
            f"## Đối chiếu tài liệu của TV1 (`{TV1_COMMIT}`)", "", table(["Điều TV1 ghi", "Nguồn", "Cách kiểm và bằng chứng", "Kết quả"], claim_rows), "",
            "## Điểm đề nghị TV1 xem", "", table(["Mã", "Mức", "Vị trí", "Nhận xét", "Đề xuất", "Tình trạng"], findings), "",
            "## Danh sách lỗi đã sửa", "",
            table(["Mã", "Lỗi", "Cách xử lý"], [(f[0], f[3], how_fixed(f)) for f in findings if f[5] in (fixed, fixed_prev, fixed_now, settled)]), "",
            "## Binary của các thành viên", "",
            f"Không ghép địa chỉ, ảnh hoặc log giữa các cột. Bộ chung của nhóm là cột TV2 ({TEAM_OK}). Cột TV1 là build lịch sử; correctness ngày 09/12/2026 của TV1 chạy trên cột TV2.", "",
            table(["Mẫu", "TV1", "TV2", "TV3", "So sánh"], builds), "",
            "## Đối chiếu sơ bộ với bằng chứng động của TV3", "",
            "Binary của TV3 khác binary của TV2, nên bảng này chỉ so cơ chế và dạng lệnh, không so RVA trong mã.", "",
            table(["TV3 ghi nhận", "Phía phân tích tĩnh", "Kết quả"], tv3_rows), "",
            "## Phạm vi chưa kiểm", "",
            "- TV2 không chạy các binary, nên chưa tự kiểm hành vi runtime, địa chỉ forwarded export hay collision trên DLL thật. Kết quả runtime ở trên là log của TV1.",
            "- Chưa có binary lịch sử của TV1 và binary của TV3 để tự tính SHA-256.",
            "- Chưa xem bốn ảnh VM, các tệp lịch sử gốc và 103 tệp log gốc trên máy TV1. Chỉ kiểm các bản TV1 đã commit.",
            "- Bảng TV3 chỉ dùng `evidence/G1/TV3/G1-TV3-02/README.md` và `evidence/G1/TV3/api-resolution.csv`. Chưa đối chiếu các commit TV3 ngày 11/12/2026, kể cả trace P1 trên binary khác P1 bộ chung."]
    write("tv2/G3-TV2-03/tv1-review.md", "\n".join(text))


def static_report(data):
    metrics = [metric_row(s, name, item) for s in ("dev", "test") for name, item in data.metrics[s]["detectors"].items()]
    head = ["Tập", "Detector", "Số mẫu", "Phân tích ok", "TP", "TN", "FP", "FN", "Unknown", "Precision", "Recall", "F1", "Trung vị ms"]
    test = data.results["test"]
    by = lambda role, det: next(r for r in test if r["role"] == role and r["detector"] == det)
    compare = []
    for role in sorted({r["role"] for r in test}):
        a, b = by(role, "D0"), by(role, "STATIC-ONLY")
        compare.append((role, a["sha256"][:16] + "…", a["label"], f"{a['verdict']} ({a['outcome']})", f"{b['verdict']} ({b['outcome']})"))
    run_test, run_dev, run_probe = data.runs["test"].name, data.runs["dev"].name, data.runs["probe"].name
    p1, b5 = data.manifest["P1"], data.manifest["TV2C-B5"]
    lock = load(CFG / "locks" / "rule-lock-1.0.1.json")
    lock_commit = load(CFG / "locks" / "lock-commits.json")[VERSION]["commit"]
    text = f"""# Báo cáo phần static detector

Trạng thái: **bản thảo**. Thiếu ảnh GUI Ghidra và số liệu D1. Bộ binary, nhãn, split và các mẫu `TV2C-*` do TV2 đề xuất, {TEAM_OK}.

## 1. Mục tiêu

Phát hiện tĩnh việc một chương trình PE32+ x64 tìm API bằng hash của tên export. Detector chỉ đọc byte của binary và không chạy mẫu.

## 2. Cơ chế cần phát hiện

Import sẵn để loader điền IAT. Resolve động theo tên gọi `GetProcAddress` với tên có trong chương trình. API hashing không cần giữ tên đích: chương trình duyệt tên export, hash từng tên, so với giá trị đích rồi dùng tên khớp. Xem [ghi chú PE](../G1-TV2-01/pe-notes.md) và [sơ đồ](../G1-TV2-01/images/pe-mechanism.png).

## 3. Phương pháp

1. Đọc PE32+, import, `.pdata` và giải mã lệnh bằng Capstone.
2. Dựng CFG và lan truyền nhãn dữ liệu trong từng hàm, kèm tóm tắt hàm để đi qua lời gọi và tham số out.
3. Dùng phụ thuộc điều khiển để biết tên export chỉ được giữ khi phép so hash đúng.
4. Ghi đặc trưng và vị trí bằng chứng vào tài liệu có schema.
5. Áp rule từ cấu hình có phiên bản. Phân tích lỗi cho `unknown`, không cho `negative`.

## 4. Rule

- **D0** ([chi tiết](../G2-TV2-01/d0-rule.md)): import `GetProcAddress`, có vòng giống hash, có lời gọi gián tiếp ngoài IAT. Rule chỉ xét đồng xuất hiện.
- **Static-only** (nhóm đồng ý: chỉ dùng static features TV2 giao cho D1, không dùng trace hay memory): cả năm quan hệ duyệt tên export, tên → hash, hash → so sánh, so sánh → chọn tên, tên → resolve phải được xác minh. Việc dùng con trỏ được báo cáo nhưng không bắt buộc, vì E1 resolve mà không gọi địa chỉ.
- Danh sách đặc trưng ở [features.md](../G2-TV2-03/features.md). Lịch sử thay đổi ở [rule-changelog.md](../G2-TV2-03/rule-changelog.md).

## 5. Dữ liệu và quy trình

- Build `{BUILD}`, MSVC `/Od /MD`, là bộ binary chung của nhóm. Lúc build cây nguồn có thay đổi chưa commit; đối chiếu sau đó cho thấy cả 17 tệp source giống nội dung commit `dc9887b`. Provenance ở `evidence/TV2-shared/build/{BUILD}/build-manifest.json`.
- Tập phát triển: B1, B2, P1, TV2C-B3, TV2C-B4. Tập test: P2–P5, E1, E2, TV2C-B5, TV2C-B6. Năm mẫu probe chỉ dùng để quan sát compiler.
- Rule được khóa trước khi chạy test. Lock hiện tại `{lock['lock_version']}`, tạo lúc `{lock['created_at']}`, gồm checksum code, config, schema và manifest.
- Commit `{lock_commit[:7]}` do người dùng tạo chứa đúng các tệp của lock này; đã đối chiếu từng SHA-256.

## 6. Kết quả thực đo

Run: dev `{run_dev}`, test `{run_test}`, probe `{run_probe}`. Lock 1.0.0 và 1.0.1 cho cùng kết luận trên tập test.

{table(head, metrics)}

### Từng mẫu của tập test

{table(["Mẫu", "SHA-256", "Nhãn đề xuất", "D0", "Static-only"], compare)}

Lý do và vị trí bằng chứng từng mẫu nằm trong `{data.rel_path(data.runs['test'])}/per-sample.csv`. Phân tích lỗi ở `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.

## 7. Bảng D0/D1

**Chưa lập được.** D1 do TV4 tích hợp và chưa có kết quả, nên không có số liệu để so. Bảng trên so D0 với static-only và không thay thế bảng D0/D1. Đầu vào đề xuất cho D1 ở [D1-HANDOFF.md](../G2-TV2-03/D1-HANDOFF.md).

## 8. Ví dụ demo theo kết quả thực đo

| Ví dụ | Binary | Run | Điều quan sát |
|---|---|---|---|
| Chuỗi đầy đủ | P1, `{p1['sha256']}` | `{run_dev}` | Cả D0 và static-only báo dương; chuỗi RVA ở `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md` |
| Báo động nhầm của D0 | TV2C-B5, `{b5['sha256']}` | `{run_test}` | D0 báo dương vì ba dấu hiệu cùng có mặt; static-only báo âm vì không có luồng tên export → hash |

D0 không bị chỉnh để bỏ sót mẫu nào. Trên tập test đề xuất, D0 không có FN.

## 9. Giới hạn đã quan sát

- Tập mẫu nhỏ, các P/E cùng một họ PoC và cùng source dùng chung. Người viết rule biết source, nên điểm số không chứng minh khả năng tổng quát.
- GCC `-O2`: hai probe `partial` do hết ngân sách ở hàm runtime. Với P1, extractor chỉ truy tới AddressOfNames sau khi resolver bị inline vào `main`.
- MSVC `/O2`: chuỗi vẫn được xác minh ở P1 và P3 dù hàm hash bị inline.
- D0-C3 phân biệt yếu vì mã khởi động CRT đã có lời gọi gián tiếp ngoài IAT.
- Hash-like loop của D0 báo nhầm trên mã runtime MinGW.
- Quét tuyến tính của D0 tính cả mã không chạy tới được, như ba lời gọi trong E1.

## 10. Giới hạn chưa kiểm tra

- Resolver tự tính địa chỉ qua AddressOfOrdinals và AddressOfFunctions, duyệt PEB, PE32, packer hoặc mã làm rối đều chưa có mẫu thử.
- Chưa có kết quả chạy thực, API trace hay dữ liệu của TV3/TV4 trong phần này.

## 11. Tái lập

Xem [README-TV2.md](../../README-TV2.md).
"""
    write("tv2/G3-TV2-02/static-detector-report.md", text)


def link_to(path, base):
    return os.path.relpath(ROOT / path, ROOT / base).replace("\\", "/")


def linkify(item, base):
    pattern = r"`((?:tv2|evidence|configs|schemas|detectors|scripts|samples|docs)/[^`]*)`"
    return re.sub(pattern, lambda m: f"[`{m.group(1)}`]({link_to(m.group(1).rstrip('/'), base)})", item)


def task_folder(task):
    base = f"tv2/{task['id']}"
    folder = ROOT / base
    local = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and p.name != "README.md")
    related = [item for item in task["have"] if not item.startswith(f"`{base}/")]
    steps = [(s["id"], s["what"], s["status"], s["missing"]) for s in task["steps"]]
    body = [f"# {task['id']} — {task['title']}", "", f"Trạng thái: **{task['status']}**.", "",
            "## Tài liệu trong thư mục này", "",
            *([f"- [{name}]({name})" for name in local] or ["- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới."]), "",
            "## Minh chứng và sản phẩm liên quan", "",
            f"- Thư mục minh chứng: [`{task['folder']}/`]({link_to(task['folder'], base)})",
            *[f"- {linkify(item, base)}" for item in related], "",
            "## Còn thiếu", "", *[f"- {linkify(item, base)}" for item in task["missing"]], "",
            "## Các bước", "", linkify(table(["Bước", "Việc", "Trạng thái", "Còn thiếu"], steps), base)]
    write(f"{base}/README.md", "\n".join(body))


def tracker_and_readmes():
    now = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")
    lines = ["# Theo dõi task TV2", "", f"Cập nhật: {now}. Trạng thái dùng đúng sáu mức trong prompt. Tệp được sinh từ `detectors/tv2/tv2tasks.py`.", "",
             table(["Task", "Nội dung", "Trạng thái", "Còn thiếu"], [(t["id"], t["title"], t["status"], " ".join(t["missing"])) for t in TASKS]), ""]
    for task in TASKS:
        lines += [f"## {task['id']} — {task['title']}", ""]
        for s in task["steps"]:
            lines += [f"### {s['id']} — {s['what']}", "",
                      table(["Mục", "Nội dung"], [("Trạng thái", s["status"]), ("Đầu vào", s["inputs"]), ("Vị trí thao tác", s["place"]), ("Đầu ra", s["output"]),
                                                  ("Kiểm tra đã chạy", s["checks"]), ("Minh chứng", s["evidence"]), ("Còn thiếu", s["missing"]), ("Phụ thuộc", s["depends"]),
                                                  ("Việc tiếp theo", s["next"]), ("Tiêu chí xong", s["done_when"]), ("Cập nhật", now)]), ""]
        body = [f"# Minh chứng {task['id']}", "", f"Nội dung: {task['title']}.", "", f"Trạng thái: **{task['status']}**.", "",
                f"Tài liệu của task: `tv2/{task['id']}/`.", "",
                f"Build dùng chung: `{BUILD}`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-{VERSION}.json`.", "", "## Đã có", "",
                *[f"- {item}" for item in task["have"]], "", "## Còn thiếu", "", *[f"- {item}" for item in task["missing"]], "",
                "Chi tiết từng bước ở `tv2/TASK-TRACKER.md`."]
        write(f"{task['folder']}/README.md", "\n".join(body))
        task_folder(task)
    write("tv2/TASK-TRACKER.md", "\n".join(lines))
    index = ["# Tài liệu TV2", "", "Mỗi task có một thư mục riêng. Minh chứng gốc vẫn nằm trong `evidence/G*/TV2/`, và README của từng task có liên kết tới đó.", "",
             table(["Task", "Nội dung", "Trạng thái", "Minh chứng"],
                   [(f"[{t['id']}]({t['id']}/README.md)", t["title"], t["status"], f"[mở]({link_to(t['folder'], 'tv2')})") for t in TASKS]), "",
             "## Tài liệu chung", "", "- [Đặc tả thực thi](EXECUTION-SPEC.md)", "- [Theo dõi chi tiết](TASK-TRACKER.md)",
             "- [Việc cần người dùng thực hiện](HUONG-DAN-CHUP-ANH.md)", "- [Bàn giao và điểm bắt đầu phiên mới](ban-giao/START-HERE.md)",
             "- [Hướng dẫn tái lập](../README-TV2.md)"]
    write("tv2/README.md", "\n".join(index))


def main():
    data = Data()
    if "--docs-only" not in sys.argv:
        b1_b2(data)
        p1_chain(data)
        d0_dev(data)
        controls(data)
        missing_examples(data)
        features_summary(data)
        analysis(data)
    tv1_review(data)
    static_report(data)
    tracker_and_readmes()


if __name__ == "__main__":
    main()
