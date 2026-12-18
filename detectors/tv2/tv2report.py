#!/usr/bin/env python3
"""Builds the TV2 evidence tables from measured outputs (no hand-typed results)."""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import zipfile
from bisect import bisect_right
from collections import Counter
from datetime import datetime, timedelta, timezone
from functools import cache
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
        self.official = {s: official_run_dir(s) for s in OFFICIAL_SPLITS}
        self.official_results = {s: rows(p / "per-sample.csv") for s, p in self.official.items()}
        self.official_metrics = {s: load(p / "metrics.json") for s, p in self.official.items()}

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
           "Nguồn số liệu: export headless của Ghidra 12.2 trong `ghidra-headless/` và đặc trưng của extractor. "
           "Ảnh GUI tương ứng và điều TV2 đọc được trong từng ảnh ở [gui-images.md](gui-images.md).", ""]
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
           "## Ảnh GUI", "",
           "Bốn ảnh GUI có chú thích (`P1-1-hash-loop.png` đến `P1-4-pointer-use.png`) và điều TV2 đọc được trong từng ảnh ở [gui-images.md](gui-images.md). "
           "Bản văn bản ở [p1-decompile-annotated.md](p1-decompile-annotated.md) lấy từ decompiler chạy headless."]
    write("evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md", "\n".join(out))
    sections = [("Vòng hash — `FUN_140001000`", 0x1000, [("0x1505", "seed DJB2 = 5381"), ("* 0x21", "h = h * 33 + byte")]),
                ("Duyệt export và so sánh — `FUN_1400010b0`", 0x10B0,
                 [("_Buf = (byte *)", "con trỏ tên export = module base + RVA tên"), ("FUN_140001000(_Buf)", "hash tên export"),
                  ("iVar3 == param_2", "so hash với giá trị đích"), ("*param_3 = _Buf", "ghi tên được chọn ra tham số out")]),
                ("Resolve — `FUN_140001360`", 0x1360, [("GetProcAddress", "tên đã chọn đi vào GetProcAddress")])]
    text = ["# Decompile P1 có chú thích (bản văn bản)", "",
            "Mã dưới đây do decompiler Ghidra 12.2 xuất ở chế độ headless. Dòng `// [TV2]` do script TV2 chèn. **Đây không phải ảnh GUI.** "
            "Ảnh GUI ở [gui-images.md](gui-images.md).", ""]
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
           f"Nhãn chính thức của TV4 trùng nhãn đề xuất ở cả 5 mẫu dev; lượt chấm theo {OFFICIAL_OK} ở `{data.rel_path(data.official['dev'])}` cho cùng kết quả. Xem `{OFFICIAL_DOC}`.", "",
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
    for role, meaning in (("TV2C-B6", "Mẫu thật: có duyệt export nhưng thiếu bước hash"), ("E1", "Mẫu thật: có mã resolve, không lời gọi nào nối với địa chỉ resolve"), ("B2", "Mẫu thật: không có chuỗi export")):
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


METRIC_HEAD = ["Tập", "Detector", "Số mẫu", "Phân tích ok", "TP", "TN", "FP", "FN", "Unknown", "Precision", "Recall", "F1",
               "Trung vị ms", "`metrics.json` median ms"]
# Review TV1 on PR #17 (12/12/2026): the evaluator's "median" is times[n // 2], the upper middle value when n is even.
# The stored metrics.json files stay as they are; the report recomputes the usual median from per-sample.csv.
MEDIAN_NOTE = ("Cột \"Trung vị ms\" là trung vị thông thường của thời gian trích đặc trưng từng mẫu, tính lại từ `per-sample.csv`: "
               "với số mẫu chẵn, lấy trung bình hai giá trị ở giữa. Cột \"`metrics.json` median ms\" chép nguyên trường `analysis_ms.median` của run; "
               "`detectors/tv2/tv2evaluate.py` tính trường này bằng `times[len(times) // 2]`, tức phần tử thứ ⌊n/2⌋+1 sau khi sắp xếp. "
               "Khi số mẫu chẵn, đó là giá trị giữa phía trên chứ không phải trung vị thông thường; khi số mẫu lẻ, hai cột bằng nhau. "
               "Các `metrics.json` đã lưu không bị sửa.")


def median_ms(results, detector):
    """Usual median of per-sample analysis time: the mean of the two middle values when the count is even."""
    times = [float(r["analysis_ms"]) for r in results if r["detector"] == detector and r["analysis_ms"] not in ("", None)]
    return round(statistics.median(times), 2) if times else None


def metric_row(split, detector, item, results):
    c = item["counts"]
    na = lambda v: "N/A" if v is None else v
    return (split, detector, item["samples_total"], item["analysis_succeeded"], c["TP"], c["TN"], c["FP"], c["FN"], c["UNKNOWN"],
            na(item["precision"]), na(item["recall"]), na(item["f1"]), na(median_ms(results, detector.upper())), item["analysis_ms"]["median"])


def analysis(data):
    metrics = [metric_row(s, name, item, data.results[s]) for s in ("dev", "test", "probe") for name, item in data.metrics[s]["detectors"].items()]
    head = METRIC_HEAD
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
    e1_ptr = e1["rel.resolve_to_pointer_use"]
    e1_c4702 = (ROOT / "evidence/TV2-shared/build" / BUILD / "E1.build.log").read_text(encoding="utf-8", errors="replace").count("C4702")
    e1_line, e1_value, e1_xor = e1_target_hash()
    e1_runs = [r for b in TV1_BATCHES for r in read_csv(ROOT / "evidence/G2/TV1/G2-TV1-03/correctness" / b / "correctness-summary.csv") if r["sample_id"] == "E1"]
    e1_exit10 = sum(r["exit_code"] == "10" and r["marker_exists"] == "False" for r in e1_runs)
    crt_common = data.features("B1")["features"]["f.code.non_import_indirect_calls"]["value"]
    out = ["# Phân tích kết quả và lỗi", "",
           f"Các bảng dưới dùng nhãn và split do TV2 đề xuất, {TEAM_OK}. Các mẫu P1–P5, E1, E2 cùng một họ PoC và cùng cấu hình compiler, nên đây là thử nghiệm nội bộ, không phải đánh giá held-out của nhóm.", "",
           f"Theo {OFFICIAL_OK}, nhãn trùng ở cả 13 mẫu; E1, E2 tách khỏi test thành nhóm `diagnostic`. Kết quả chấm lại theo split chính thức ở `{OFFICIAL_DOC}`. Lỗi duy nhất trên test chính thức vẫn là FP của D0 ở TV2C-B5.", "",
           "## Tổng hợp", "", table(head, metrics), "", MEDIAN_NOTE, "",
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
           f"- Quét tuyến tính tính cả mã mà luồng điều khiển không tới. Ở E1, extractor thấy 3 lời gọi gián tiếp tại 0x154F, 0x159E, 0x15AB mà Ghidra không disassemble; đây là khác biệt duy nhất trong `ghidra-crosscheck.csv`. "
           f"Khi build E1, MSVC báo C4702 (mã không tới được) {e1_c4702} lần (`evidence/TV2-shared/build/{BUILD}/E1.build.log`).",
           f"- E1: quan hệ resolve → dùng con trỏ ở mức `{e1_ptr['status']}`, giá trị `{str(e1_ptr['value']).lower()}` (\"{e1_ptr['detail']}\"). "
           f"Hằng hash đích của CreateFileW trong E1 là `{e1_value:#010x}` (`{e1_line}`); XOR với DJB2(\"CreateFileW\") `{djb2('CreateFileW'):#010x}` cho `{e1_xor:#010x}`. "
           f"Như vậy binary có đủ mã resolve nhưng không có lời gọi nào nối được với địa chỉ resolve. TV2 không chạy E1; log correctness hai batch của TV1 ghi E1 exit 10, không marker ở {e1_exit10}/{len(e1_runs)} lượt.", "",
           "## Phân biệt nguồn lỗi", "",
           "- Lỗi mẫu: không phát hiện trong phần phân tích tĩnh. Phiên này không chạy các binary.",
           "- Lỗi công cụ: crash số dịch âm ở extractor 1.0.0 đã sửa ở 1.0.1; hai mẫu GCC vượt ngân sách vẫn còn.",
           f"- Thiếu dữ liệu: {tv3_pr_summary()}, nên chưa đối chiếu được FP/FN với quan sát resolve lúc chạy (mục 5 của `{D1_CHECK_DOC}`). TV4 chấm cùng prediction và ra cùng FP/FN, xem `" + OFFICIAL_DOC + "`.",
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


# Address cells of TV3 tables may hold a status token instead of an address: G1-TV3-02 writes `not_verified` where the
# value was not observed (PR #4, final re-review by TV1). The token means "no observation", never a wrong address.
TV3_ADDRESS_TOKENS = frozenset({"not_verified"})


def tv3_address(value):
    """One address cell of a TV3 table: int for a hex address, None for an accepted status token.
    Any other text raises ValueError, so a new token is reported instead of being read as an address."""
    text = (value or "").strip()
    if text.lower() in TV3_ADDRESS_TOKENS:
        return None
    if re.fullmatch(r"0[xX][0-9a-fA-F]+", text):
        return int(text, 16)
    raise ValueError(f"không nhận ra giá trị {text!r}")


def tv3_resolution_rva(rows):
    """Checks RVA = observed address − module base for each row of `evidence/G1/TV3/api-resolution.csv`.

    Observed addresses are RAX after resolve (`returned_address`) and the call target (`call_target_address`); every
    one present must give the row's RVA. Older tables have no `call_target_address` column; a missing column is no
    observation. Status per row: `ok`, `mismatch`, `not_verified` (no address observed, or no base/RVA) or
    `unreadable` (a cell is neither a hex address nor an accepted token, or a needed column is missing)."""
    out = []
    for r in rows:
        try:
            columns = [k for k in ("returned_address", "call_target_address") if r.get(k) is not None]
            if not columns:
                raise ValueError("thiếu cột returned_address và call_target_address")
            observed = [(k, tv3_address(r[k])) for k in columns]
            base, rva = tv3_address(r["module_base"]), tv3_address(r["rva"])
        except (KeyError, ValueError) as error:
            out.append({"api": r.get("api", ""), "sources": (), "status": "unreadable", "detail": str(error)})
            continue
        present = [(k, v) for k, v in observed if v is not None]
        if not present or base is None or rva is None:
            status = "not_verified"
        else:
            status = "ok" if all(v - base == rva for _, v in present) else "mismatch"
        out.append({"api": r.get("api", ""), "sources": tuple(k for k, _ in present), "status": status, "detail": ""})
    return out


def tv3_sha_values(text):
    """SHA-256 of B1 and B2 from `evidence/G1/TV3/G1-TV3-02/README.md`: the table row `| B1 | `build` · `SHA` |`
    (since PR #4), else the older `**SHA-256 B1:**` block. Each value is taken by its label, never by position."""
    found = dict(re.findall(r"^\| (B1|B2) \| `[^`]+` · `([0-9A-F]{64})`", text, re.M))
    return found or dict(re.findall(r"\*\*SHA-256 (B1|B2):\*\*\s*`([0-9A-F]{64})`", text))


def tv3_resolution_summary(checked):
    """(evidence text, verdict) for the TV3 RVA row of the TV1 review."""
    count = Counter(c["status"] for c in checked)
    with_address = count["ok"] + count["mismatch"]
    via_target = sum(c["sources"] == ("call_target_address",) for c in checked)
    text = (f"{len(checked)} dòng; {with_address} dòng có địa chỉ quan sát"
            + (f" ({via_target} dòng chỉ có đích gọi vì `returned_address` = `not_verified`)" if via_target else "")
            + f", {count['ok']}/{with_address} khớp RVA. Dòng không có địa chỉ quan sát (`not_verified`): {count['not_verified']}, tính là chưa xác minh, không tính là sai")
    if count["unreadable"]:
        text += ". Không đọc được: " + "; ".join(f"{c['api']}: {c['detail']}" for c in checked if c["status"] == "unreadable")
    if count["mismatch"]:
        verdict = "Sai"
    elif count["unreadable"]:
        verdict = "Không đọc được"
    elif not with_address:
        verdict = "Chưa xác minh"
    else:
        verdict = "Đúng phép tính" + (f"; {count['not_verified']} dòng chưa xác minh" if count["not_verified"] else "")
    return text, verdict


def e1_target_hash():
    """The CreateFileW target E1 passes to its resolver (MOV EDX at RVA 0x14CE) and its XOR with DJB2("CreateFileW")."""
    line = find_asm("E1", "RVA_000014CE")
    value = int(line.upper().rsplit("0X", 1)[1], 16) if "MOV EDX,0X" in line.upper() else None
    return line, value, (djb2("CreateFileW") ^ value) if value is not None else None


TV1_COMMIT = "d63711f"
TV1_PREV = "1aadb9d"
TV1_FIX = "e4ded37"
TV1_MERGE = "5715cc9"
TV1_HISTORY = {"B1": ("G1-TV1-02", "20261102-071845-521"), "B2": ("G1-TV1-02", "20261103-080051-392"),
               "P1": ("G1-TV1-03", "20261103-081929-608")}
TV1_BATCH_OLD = "20261209-091442-620"
TV1_BATCH = "20261211-203259-830"
TV1_BATCHES = (TV1_BATCH_OLD, TV1_BATCH)
TV1_R9 = "evidence/G1/TV1/G1-TV1-01/r9/20261211"
REVIEW_FILE = "evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md"
REVIEW_AT = "20:19:11 ngày 11/12/2026 (UTC+7)"
R9_FILE = "evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md"
# Second PR #11 review (GitHub API): posted on the PR head at that time, which only reworded TV1 docs after d63711f.
REVIEW2_ID, REVIEW2_AT, TV1_PR11_HEAD = "6300280977", "21:23:06 ngày 11/12/2026 (UTC+7)", "5e09c88"
# TV1 review of PR #17 (issue comment 7643089365, GitHub API), on TV2 commit 5e663f8.
TV1_PR17_FILE = "evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md"
TV1_PR17_AT, TV1_PR17_ON = "10:09:11 ngày 12/12/2026 (UTC+7)", "5e663f8"
# TV1 final re-review of PR #17 (issue comment 7672103878, GitHub API), on c2cb9fe and head 5defa52; PR #17 merged into dev at ce56b3d.
TV1_PR17_FINAL_AT, TV1_PR17_FINAL_ON = "19:22:13 ngày 13/12/2026 (UTC+7)", "5defa52"
TV2_PR17_MERGE, TV2_PR17_MERGED_AT = "ce56b3d", "13:08:13 ngày 14/12/2026"
# What TV2 read in each published R9 image, keyed by file name. The SHA-256 prefix is the file that was read;
# if TV1 replaces an image, the review row asks for a new reading instead of reusing this text.
R9_SEEN = {
    "01-vmware-cpu.png": ("1075C9A7", "VMware: 2 processor × 2 core, tổng 4 lõi; RAM 4 GB; Network Adapter NAT"),
    "02-vmware-memory.png": ("8E2BA6D5", "VMware cấp 4096 MB"),
    "03-vmware-network.png": ("9427CD09", "NAT; ô `Connected` và `Connect at power on` đều bỏ chọn. Ô `Connected` bị làm mờ, thường gặp khi VM đang tắt"),
    "04-snapshot-manager.png": ("4E35DE69", "Snapshot `TV1-R9-Preflight-20261211` tạo 11/12/2026 8:24:24 CH, mô tả ghi build chung `20261118-094956` và adapter đã ngắt; `You Are Here` nằm ngay sau snapshot"),
    "05-network-isolation.png": ("2D3F2BAF", "Giờ guest `2026-12-11T20:26:15.9861958+07:00`; `Ethernet0 Disconnected 0 bps`. Hai lệnh `Get-NetRoute` có trong ảnh nhưng ảnh dừng ngay sau dòng adapter, không thấy dấu nhắc kế tiếp"),
    "06-windows-cpu-information.png": ("F0FDFD58", "Windows 10 Home, `10.0.19045`, 64-bit; guest thấy 1 processor, 2 core, 2 logical; RAM 4.293.971.968 byte"),
    "07-runtime-information.png": ("AD4DD9B2", "PowerShell `5.1.19041.6456`, CLR `4.0.30319.42000`; `vcruntime140.dll` `14.51.36247.0`"),
    "08-correctness-summary.png": ("B2C58FC1", "`Import-Csv` từ thư mục batch `20261211-203259-830`: 27 lượt, 3 lượt mỗi mẫu, 27 `True`, 27 timeout `False`"),
    "09-correctness-details.png": ("BE5FB610", "`Format-Table` 27 dòng: run ID `20261211-203259-830-<mẫu>-<1..3>`; B1/B2/P1–P5 exit 0, có marker; E1 exit 10, E2 exit 20, không marker; cả 27 PASS"),
}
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
                "Bốn ảnh ngày 07/12 TV1 giữ cục bộ. Ảnh R9 `06-windows-cpu-information.png` (11/12) ghi Windows 10 Home, `10.0.19045`, 64-bit; "
                "ảnh `07-runtime-information.png` ghi PowerShell BuildVersion `10.0.19041.6456`. Chưa có ảnh đã commit ghi 22H2", "Khớp một phần"))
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

    source = (ROOT / "samples/common/tv1_program.h").read_text(encoding="utf-8")
    marker = re.search(r'#define TV1_MARKER "(.*)"', source).group(1).encode().decode("unicode_escape").encode("ascii")
    want_exit = {s: {"E1": 10, "E2": 20}.get(s, 0) for s in TV1_ROLES}
    report_text = (ROOT / report.strip("`")).read_text(encoding="utf-8-sig")

    def utc(value):
        return datetime.strptime(value[:26], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=timezone.utc)

    for batch in TV1_BATCHES:
        base = ROOT / "evidence/G2/TV1/G2-TV1-03/correctness" / batch
        label = f"Batch `{batch}`: "
        runs = read_csv(base / "correctness-summary.csv")
        per = Counter(r["sample_id"] for r in runs)
        ids = {r["run_id"] for r in runs}
        ok = len(runs) == len(ids) == 27 and all(per[s] == 3 for s in TV1_ROLES) and all(
            sorted(r["run_id"][len(f"{batch}-{s}-"):] for r in runs if r["sample_id"] == s and r["run_id"].startswith(f"{batch}-{s}-")) == ["1", "2", "3"]
            for s in TV1_ROLES)
        out.append((label + "27 lượt, ba lượt cho mỗi mẫu", report,
                    f"`correctness-summary.csv` có {len(runs)} dòng, {len(ids)} run ID khác nhau, hậu tố 1–3 cho cả chín mẫu", verdict(ok)))

        ok = all(r["sha256"].upper() == sha256(exe[r["sample_id"]]) and r["build_id"] == sub_build.get(r["sample_id"]) == TV1_SUB_BUILD for r in runs)
        out.append((label + "SHA-256 và build ID của từng lượt", report,
                    f"Mỗi dòng có SHA-256 bằng EXE tương ứng trong ZIP và `build_id` bằng build con `{TV1_SUB_BUILD}` trong `tv1/build-manifest.csv` của gói", verdict(ok)))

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
        out.append((label + "exit code, marker và stdout", report,
                    f"B1, B2, P1–P5 exit 0, marker đúng 16 byte của `TV1_MARKER`: {marked}/{expected_marked}. E1 exit 10, E2 exit 20, không có marker: {absent}/{len(runs) - expected_marked}. "
                    f"Stdout trùng thông báo trong `samples/common/tv1_program.h`: {'có' if stdout_ok else 'không'}. Không timeout, không FAIL, collector `not_collected`: {'đúng' if exits_ok else 'sai'}",
                    verdict(exits_ok and stdout_ok and marked == expected_marked == 21 and absent == 6)))
        out.append((label + "CSV khớp JSON từng lượt, stderr rỗng, không có tệp lạ", report,
                    f"So {len(runs[0])} trường của mỗi dòng CSV với `run-metadata.json`: {'khớp' if fields_ok else 'lệch'}; stderr rỗng: {'cả 27' if stderr_ok else 'không'}; mỗi thư mục run chỉ có tệp dự kiến: {'đúng' if files_ok else 'sai'}",
                    verdict(fields_ok and stderr_ok and files_ok and len(runs[0]) == 14)))

        logs = read_csv(base / "log-sha256.csv")
        present = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()} - {"log-sha256.csv"}
        same = sum(r["path"] in present and sha256((base / r["path"]).read_bytes()) == r["sha256"].upper() for r in logs)
        out.append((label + "103 tệp log công bố giữ nguyên byte", report,
                    f"`log-sha256.csv` có {len(logs)} dòng, trùng đúng tập {len(present)} tệp đã commit, {same} SHA-256 khớp. Chỉ kiểm được bản công bố; bản gốc trên máy TV1 không có trong repo",
                    verdict({r["path"] for r in logs} == present and same == len(logs) == 103)))

        spans = sorted((utc(r["started_utc"]), utc(r["finished_utc"])) for r in runs)
        first, last = min(r["started_utc"] for r in runs), max(r["finished_utc"] for r in runs)
        batch_at = datetime.strptime(batch[:15], "%Y%m%d-%H%M%S").replace(tzinfo=timezone(timedelta(hours=7)))
        ok = all(a <= b for a, b in spans) and all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1)) and batch_at <= spans[0][0] \
            and first[11:-1] in report_text and last[11:-1] in report_text
        out.append((label + "thời gian ghi trong báo cáo", report,
                    f"Lượt đầu bắt đầu {first[11:-1]} UTC, lượt cuối kết thúc {last[11:-1]} UTC ngày {first[:10]}; các lượt nối tiếp, không chồng nhau; batch ID (UTC+7) trước lượt đầu",
                    verdict(ok)))
    return out


def tv1_r9(data):
    """Checks TV1's R9 package for batch TV1_BATCH: image bytes, what each image shows, and its timing against the runs."""
    zone = timezone(timedelta(hours=7))
    base = ROOT / TV1_R9
    listed = {r["file"]: r for r in read_csv(base / "image-sha256.csv")}
    runs = read_csv(ROOT / "evidence/G2/TV1/G2-TV1-03/correctness" / TV1_BATCH / "correctness-summary.csv")
    start = min(datetime.fromisoformat(r["started_utc"][:26] + "+00:00") for r in runs).astimezone(zone)
    end = max(datetime.fromisoformat(r["finished_utc"][:26] + "+00:00") for r in runs).astimezone(zone)
    images, same, seen_ok = [], 0, True
    for name in sorted(p.name for p in (base / "publication-redacted").glob("*.png")):
        value = sha256((base / "publication-redacted" / name).read_bytes())
        row = listed.get(name, {})
        same += value == row.get("publication_sha256", "").upper()
        prefix, text = R9_SEEN.get(name, ("", ""))
        read_now = bool(prefix) and value.startswith(prefix)
        seen_ok &= read_now
        when = datetime.fromisoformat(row["original_last_write_time"][:26] + row["original_last_write_time"][-6:]) if row else None
        place = "không có trong danh mục" if when is None else ("trước batch" if when < start else "sau batch" if when > end else "trong batch")
        images.append((f"`{name}`", when.strftime("%H:%M:%S") if when else "—", place,
                       text if read_now else "Ảnh khác bản TV2 đã đọc, cần đọc lại"))
    files_ok = same == len(images) == len(listed) == len(R9_SEEN) == 9

    snapshot = datetime(2026, 12, 11, 20, 24, 24, tzinfo=zone)
    offline = datetime.fromisoformat("2026-12-11T20:26:15.986195+07:00")
    def gap(t):
        seconds = round((start - t).total_seconds())
        return f"{seconds // 60} phút {seconds % 60} giây"
    imports = {s: {r["library"].upper() for r in rows(EXPORT / s / "imports.csv")} for s in TV1_ROLES}
    network = sorted({lib for libs in imports.values() for lib in libs
                      if not (lib in ("KERNEL32.DLL", "VCRUNTIME140.DLL") or lib.startswith("API-MS-WIN-CRT-"))})
    # DLL names the code itself refers to (the LoadLibraryW argument); import-table names have no code reference.
    loaded = sorted({r["value"].lower() for s in TV1_ROLES for r in ghidra_strings(s)
                     if r["value"].lower().endswith(".dll") and r["referenced_from_rva"]})
    preflight = (ROOT / "evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md").read_text(encoding="utf-8-sig")
    online = "Adapter Ethernet hoạt động" in preflight and "tuyến mặc định" in preflight
    conditions = [
        (f"Batch `{TV1_BATCH_OLD}` (đã quyết định)", "`evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md`",
         ("Preflight ghi adapter Ethernet hoạt động và có tuyến mặc định IPv4. " if online else "Preflight không ghi trạng thái mạng. ")
         + f"Snapshot duy nhất TV1 công bố tạo ngày 11/12, sau batch này. TV2 không chấp thuận ngoại lệ ở review PR #11", "Không có minh chứng VM cô lập"),
        ("Tạo snapshot", "`04-snapshot-manager.png`",
         f"Snapshot tạo lúc {snapshot:%H:%M:%S}, trước lượt đầu của batch {gap(snapshot)}. Mô tả ghi build chung và adapter đã ngắt", "Đạt"),
        ("Ngắt adapter", "`03-vmware-network.png`, `05-network-isolation.png`",
         f"VMware bỏ chọn `Connected` và `Connect at power on`. Guest ghi `Ethernet0 Disconnected` lúc {offline:%H:%M:%S}, trước batch {gap(offline)}", "Đạt ở preflight"),
        ("Chụp Snapshot Manager và trạng thái mạng", "`04`, `05`",
         "Có cả hai ảnh. Ảnh 05 không cho thấy trọn đầu ra hai lệnh `Get-NetRoute`, nhưng adapter duy nhất đang `Disconnected`", "Đạt, đầu ra tuyến không trọn"),
        ("Chạy lại 27 lượt với batch ID mới", "`08`, `09`, bảng correctness ở trên",
         f"Batch `{TV1_BATCH}` chạy {start:%H:%M:%S}–{end:%H:%M:%S} (UTC+7). Hai ảnh đọc lại CSV sau phiên khớp từng dòng CSV", "Đạt"),
        ("Mạng tại lúc chạy (TV2 không yêu cầu)", "Không có",
         f"Không có ảnh hay log mạng trong khoảng {offline:%H:%M:%S}–{end:%H:%M:%S}. Checker không ghi trạng thái mạng", "Không có minh chứng"),
        ("Dấu hiệu mạng trong binary (phân tích tĩnh)", "Imports và strings Ghidra của chín mẫu trên bộ chung",
         f"DLL ngoài KERNEL32, VCRUNTIME140 và `api-ms-win-crt-*` trong bảng import: {', '.join(network) or 'không có'}. "
         f"Tên DLL được mã tham chiếu (đối số `LoadLibraryW`): {', '.join(f'`{n}`' for n in loaded) or 'không có'}. Ba API resolve động là API tệp (`{'`, `'.join(FILE_APIS)}`). "
         "Đây là bằng chứng tĩnh, không phải quan sát lúc chạy: không kết luận được mẫu có phát sinh lưu lượng mạng hay VM có cô lập suốt batch",
         "Không thấy dấu hiệu mạng trong binary" if not network and loaded == ["kernel32.dll"] else "Có DLL khác"),
        ("Cấu hình CPU", "`01-vmware-cpu.png`, `06-windows-cpu-information.png`",
         "VMware cấp 2 socket × 2 lõi; Windows 10 Home chỉ dùng 1 socket nên guest thấy 2 lõi. Không ảnh hưởng correctness, cần ghi khi so thời gian với TV3", "Ghi nhận"),
    ]
    return images, conditions, files_ok and seen_ok and not network and loaded == ["kernel32.dll"], files_ok, seen_ok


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
    e1_line, _, e1_xor = e1_target_hash()
    def order(role):
        return [find_asm(role, f"RSP + {slot}],0x").split(",")[-1] for slot in ("0x80", "0x84", "0x88")]
    checks = [
        ("P1 dùng DJB2, seed 5381, h*33+byte", "`docs/TV1-HUONG-DAN.md` mục 3", f"`{find_asm('P1', '0x1505')}`; `{find_asm('P1', 'IMUL EAX,dword ptr [RSP],0x21')}`", "Khớp"),
        ("P2 dùng FNV-1a", "`docs/TV1-HUONG-DAN.md` mục 4", f"`{find_asm('P2', '0x811c9dc5')}`; `{find_asm('P2', '0x1000193')}`", "Khớp"),
        ("P3 dùng CRC32 phản chiếu", "`docs/TV1-HUONG-DAN.md` mục 4", f"`{find_asm('P3', '0xedb88320')}`", "Khớp"),
        ("P4 đổi seed thành 1337", "`docs/TV1-HUONG-DAN.md` mục 5", f"`{find_asm('P4', '0x539')}`", "Khớp"),
        ("P5 đổi thứ tự resolve", "`samples/common/tv1_program.h`", f"Thứ tự slot P1 = {order('P1')}, P5 = {order('P5')}", "Khớp"),
        ("E1 đổi bit cao (bit 31) của hash CreateFileW", "`docs/TV1-HUONG-DAN.md` mục 6",
         f"`{e1_line}`; DJB2(\"CreateFileW\") = `{djb2('CreateFileW'):#010x}`, XOR hai giá trị = `{e1_xor:#010x}`. "
         "Tĩnh chỉ thấy hằng đích; việc E1 thoát 10 vì không tìm được export khớp là log correctness của TV1",
         "Khớp" if e1_xor == 0x80000000 else "Không khớp"),
        ("E2 dừng sớm nhưng giữ đường hashing", "`docs/TV1-HUONG-DAN.md` mục 6", f"`--continue` tham chiếu tại {e2_strings['--continue']['referenced_from_rva']}; `strcmp` tại {e2_strcmp}; chuỗi quan hệ tới resolve đã xác minh: {chain_e2}", "Khớp"),
        ("GetProcAddress nhận tên, không nhận hash", "`docs/TV1-HUONG-DAN.md` mục 3", "P1 + 0x13A7 nạp RDX từ biến tên, P1 + 0x13B1 gọi GetProcAddress", "Khớp"),
        ("Không nhúng tên API đích trong P1", "`docs/TV1-HUONG-DAN.md` mục 3", f"Không có ASCII/UTF-16 của ba tên trong file: {names_absent}; không import ba API này: {not (p1_imports & set(FILE_APIS))}", "Khớp"),
        ("Duyệt hết tên export để phát hiện collision", "`samples/common/tv1_resolver.h`", f"Sau khi ghi tên, mã vẫn quay lại vòng lặp: `{find_asm('P1', 'RVA_0000130E')}`", "Khớp"),
        ("Không duyệt PEB, không tự tính địa chỉ qua AddressOfFunctions", "`docs/TV1-HUONG-DAN.md` phần giới hạn", f"Truy cập GS trong các hàm đã xuất: {len(peb)}; đọc export +0x1C hoặc +0x24 trong hàm tìm tên: {len(field_reads)}", "Khớp"),
    ]
    claims, claim_rows = tv1_claims()
    batch_rows = tv1_batch(data)
    batch_ok = all(r[3] == "Khớp" for r in batch_rows)
    r9_images, r9_rows, r9_ok, r9_files, r9_seen = tv1_r9(data)
    tv2_sha = {s: data.manifest[s]["sha256"] for s in ("B1", "B2", "P1")}
    stamp = pe_timestamp(ROOT / data.manifest["B1"]["binary"])
    fixed_prev, fixed, fixed_now = "Đã sửa ở `c6c7a7a`", f"Đã sửa ở `{TV1_FIX}`", "Đã sửa ở `cdca089`"
    partial, new = f"Sửa một phần ở `{TV1_FIX}`", "Mới"
    settled = "Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026"
    build_doc = json.loads((ROOT / "evidence/TV2-shared/build" / BUILD / "build-manifest.json").read_text(encoding="utf-8-sig"))
    sub_ids = ", ".join(f"`{x}`" for x in sorted({s["sub_build_id"] for s in build_doc["samples"] if s["group"] == "tv1_sample"}))
    next_steps = (ROOT / "docs/TV1-NEXT-STEPS.md").read_text(encoding="utf-8-sig")
    response_doc = (ROOT / "docs/TV1-REVIEW-RESPONSE.md").read_text(encoding="utf-8-sig")
    tv1_status = dict(re.findall(r"^\| (R\d+) \| ([^|]+?) \|", response_doc, re.M))
    status_count = Counter(tv1_status.values())
    readme_02 = (ROOT / "evidence/G1/TV1/G1-TV1-02/README.md").read_text(encoding="utf-8-sig")
    readme_03 = (ROOT / "evidence/G1/TV1/G1-TV1-03/README.md").read_text(encoding="utf-8-sig")
    # R14: the checker step must not ask for the parent build ID. TV1 shortened TV1-NEXT-STEPS.md in 5e09c88 and dropped
    # the checker step; the batch records still have to name both IDs.
    correctness_tv1 = (ROOT / "evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md").read_text(encoding="utf-8-sig")
    r14_both_ids = BUILD in correctness_tv1 and TV1_SUB_BUILD in correctness_tv1
    r14_in_steps = f"build_id={TV1_SUB_BUILD}" in next_steps
    r14_fixed = f"build_id={BUILD}" not in next_steps and (r14_in_steps or r14_both_ids)
    r14_text = (f"`docs/TV1-NEXT-STEPS.md` dùng `build_id={TV1_SUB_BUILD}` và giữ build cha trong hồ sơ batch; báo cáo correctness ghi cả hai ID" if r14_in_steps else
                f"`docs/TV1-NEXT-STEPS.md` (bản rút gọn, commit `{last_commit('docs/TV1-NEXT-STEPS.md')}`) không còn bước checker và không yêu cầu `build_id={BUILD}`; "
                f"`evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` ghi cả build chung `{BUILD}` và build con `{TV1_SUB_BUILD}`") if r14_fixed else \
        "`docs/TV1-NEXT-STEPS.md` vẫn yêu cầu build cha"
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
         f"{partial}. Phần còn thiếu TV1 ghi `missing`. TV2 đóng với giới hạn ở review PR #11"),
        ("R9", "Nên sửa", "`README-TV1.md:18`", "Ghi Windows 10 x64 VM, nhưng `evidence/G1/TV1/G1-TV1-01/README.md` vẫn là chưa thực hiện. TV3 ghi Windows 11 x64.", "TV1 điền G1-TV1-01. Nhóm ghi rõ phiên bản Windows của từng kết quả động.",
         f"{partial}. Batch `{TV1_BATCH_OLD}` không được chấp thuận ngoại lệ (PR #11). `{TV1_COMMIT}` thêm batch `{TV1_BATCH}` và chín ảnh. TV2 đóng với giới hạn ngày 11/12/2026"),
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
        ("R5, R10, R11", "resolved", f"`docs/TV1-TV3-HANDOFF.md` ghi phương án A, giới hạn linker timestamp và bảng trách nhiệm TV1–TV4. TV1 đã nhận gói; ZIP, 13 EXE và 54 lượt của hai batch khớp (mục \"Correctness trên bộ chung\")", "Đồng ý" if batch_ok else "Cần xem lại"),
        ("R6", "resolved", "`scripts/tv1-build.ps1` ghi `build_flags` bằng chính danh sách đối số, gồm `/utf-8` và `/INCREMENTAL:NO`. Chỉ áp dụng cho build mới (xem R14)", "Đồng ý"),
        ("R7", "resolved", "Phần giới hạn của `docs/TV1-HUONG-DAN.md` ghi sáu C4702 của E1 và cách đối chiếu", "Đồng ý"),
        ("R8", tv1_status.get("R8", "không có dòng"),
         "TV1 đã tìm lại và ghi `missing` cho ba mục: strings B1/B2 lịch sử, source commit lúc build lịch sử, log exit của tiến trình audit. Các build lịch sử không còn là bộ đánh giá. "
         f"Với bộ chung, strings B1/B2 có ở {strings['B1']}, {strings['B2']} (cùng SHA-256 bộ chung: {'đúng' if strings_same_sha else 'sai'}), nguồn khớp `0620b59`, build log ở `evidence/TV2-shared/build/{BUILD}/`",
         f"Quyết định TV2 (PR #11): đóng với giới hạn. Phần lịch sử giữ `missing`, bộ chung dùng bằng chứng trên, mã thoát audit ghi ở lần audit mới trên VM (G2-TV1-03). Biên bản `{REVIEW_FILE}`"),
        ("R9", tv1_status.get("R9", "không có dòng"),
         f"Batch `{TV1_BATCH_OLD}`: preflight ghi Ethernet hoạt động, có tuyến mặc định, chưa có snapshot. "
         f"Batch `{TV1_BATCH}`: {'chín ảnh khớp SHA-256 công bố' if r9_files else 'ảnh không khớp danh mục SHA-256'}; snapshot và adapter ngắt có ảnh trước batch; 27 lượt khớp; không có minh chứng mạng lúc chạy (mục \"Hồ sơ R9\")",
         f"Quyết định TV2: batch `{TV1_BATCH_OLD}` không chấp thuận ngoại lệ (PR #11); batch `{TV1_BATCH}` đóng R9 với giới hạn (`{R9_FILE}`)"
         + ("" if r9_ok and batch_ok else ". Kiểm tra hiện tại không còn khớp, cần xem lại quyết định")),
        ("R12", "resolved", "Nội dung khớp bản UTF-16 LE. Git lưu bản UTF-8 với LF; CRLF chỉ xuất hiện khi checkout trên Windows với `core.autocrlf=true`", "Đồng ý"),
        ("R13", "resolved", "Đã có dòng trống sau danh sách trạng thái", "Đồng ý"),
        ("R14", tv1_status.get("R14", "không có dòng"), r14_text,
         "Quyết định TV2 (PR #11): đã xử lý" if r14_fixed else "Chưa sửa"),
        ("R15", tv1_status.get("R15", "không có dòng"),
         f"README G1-TV1-03 bỏ câu exit=0 và ghi log chưa tìm thấy; README G1-TV1-02 trỏ tới log imports; phản hồi ghi {kept['historical']} tệp nguyên byte và {kept['publication-redacted']} bản biên tập, đúng số tệp trong `historical/` và `publication-redacted/`" if r15_fixed else "Còn chỗ chưa sửa",
         "Quyết định TV2 (PR #11): đã xử lý" if r15_fixed else "Chưa sửa"),
    ]
    checklist_doc = "evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md"
    checklist_text = (ROOT / checklist_doc).read_text(encoding="utf-8-sig")
    signs = re.findall(r"^\| (\d+) \| ", checklist_text, re.M)
    row11 = next((l for l in checklist_text.splitlines() if l.startswith("| 11 |")), "")
    e1_ptr = data.features("E1")["features"]["rel.resolve_to_pointer_use"]
    official_split_of = {r["role"]: r["split"] for r in rows(ROOT / OFFICIAL_MANIFEST)}
    e_split = ", ".join(f"{s} `{official_split_of.get(s, 'không có')}`" for s in ("E1", "E2"))
    answers = [
        ("1. Bộ dấu hiệu có khớp cơ chế PoC không",
         f"`{checklist_doc}`: {len(signs)} dấu hiệu phù hợp cơ chế trong phạm vi tài liệu TV2 tại `3c87301`. TV1 khớp SHA-256 chín mẫu; phần lệnh và luồng dữ liệu lấy từ tài liệu TV2, chưa disassemble độc lập",
         f"Đúng nội dung checklist của TV2. Dòng 11 ghi feature dùng con trỏ của E1 là `false`: features ghi giá trị `{str(e1_ptr['value']).lower()}`, trạng thái `{e1_ptr['status']}`"
         + (" (khớp)" if e1_ptr["value"] is False and "`false`" in row11 else " (cần xem lại)") + ". Đủ cho G1-TV2-01.04 ở mức TV1 đồng ý; không phải kiểm độc lập. "
         f"TV1 xác nhận lại static checklist trong phạm vi tài liệu và SHA-256 khi review PR #17 (`{TV1_PR17_ON}`, `{TV1_PR17_FILE}`)"),
        ("2. Binary và commit chốt", f"13 EXE build `{BUILD}`; nguồn khớp `0620b59`, `1befa67`, `dc9887b`", "Khớp gói và báo cáo bàn giao TV2"),
        ("3. Nhãn E1, E2", "Giữ nhãn có mã API hashing, thuộc test; E1 exit 10, E2 exit 20, không marker",
         f"Nhãn khớp `configs/tv2/ground-truth-provisional.csv`: {e_labels}. \"Thuộc test\" theo split đề xuất của TV2; split chính thức của TV4 xếp {e_split}"),
    ]
    tv3_text = (ROOT / "evidence/G1/TV3/G1-TV3-02/README.md").read_text(encoding="utf-8-sig")
    tv3_sha = tv3_sha_values(tv3_text)
    builds = []
    for s in ("B1", "B2", "P1"):
        shas = [claims[s]["sha256"], tv2_sha[s], tv3_sha.get(s)]
        builds.append((s, *[f"`{x[:16]}…`" if x else "Chưa có" for x in shas],
                       "Khác nhau" if len({x for x in shas if x}) > 1 else "Giống nhau"))
    rva_text, rva_verdict = tv3_resolution_summary(tv3_resolution_rva(rows(ROOT / "evidence/G1/TV3/api-resolution.csv")))
    b2_call, b2_slot = find_asm("B2", "CALL qword ptr [RSP + 0x68]"), find_asm("B2", "MOV qword ptr [RSP + 0x68],RAX")
    b2_name = next(r for r in ghidra_strings("B2") if r["value"] == "CreateFileW")
    tv3_rows = [
        ("B2 gọi `GetProcAddress` với ba tên API", f"B2 của TV2 gọi `GetProcAddress` {len(api_calls('B2', 'GetProcAddress'))} lần; chuỗi `CreateFileW` được tham chiếu tại {b2_name['referenced_from_rva']}", "Phù hợp"),
        ("`call qword ptr [rsp+68]` tới `CreateFileW`", f"Địa chỉ trả về được lưu bằng `{b2_slot}` rồi gọi bằng `{b2_call}`", "Phù hợp về dạng lệnh"),
        ("RVA trong `evidence/G1/TV3/api-resolution.csv`", f"Lấy địa chỉ quan sát (RAX sau resolve và đích gọi, cột nào có) trừ module base: {rva_text}", rva_verdict),
        ("Exit code 30 là lỗi tạo marker", "`samples/common/tv1_program.h:98` đặt `rc = 30` khi `CreateFileW` thất bại", "Phù hợp"),
    ]
    batch_note = "đã kiểm lại từng lượt ở cả hai batch và khớp" if batch_ok else "có mục không khớp ở phần correctness"
    status_text = ", ".join(f"{n} mục `{k}`" for k, n in status_count.most_common())
    ready = r9_ok and batch_ok
    tv1_tree = last_commit("docs/TV1-REVIEW-RESPONSE.md")
    pr11_dev = merged_at(TV1_PR11_HEAD, "origin/dev")
    pr11_when = datetime.fromisoformat(git_out("log", "-1", "--format=%cI", pr11_dev).decode().strip()).strftime("%H:%M:%S ngày %d/%m/%Y") if pr11_dev else None
    pr11_tv2 = merged_at(TV1_PR11_HEAD, "HEAD")
    pr11_state = (f"PR #11 đã merge vào `dev` tại `{pr11_dev}` lúc {pr11_when} (UTC+7) với head `{TV1_PR11_HEAD}`" if pr11_dev
                  else f"`{TV1_PR11_HEAD}` chưa có trong `origin/dev` trên máy này")
    text = ["# Review phần PoC của TV1", "",
            f"- Phiên bản được review: `{TV1_COMMIT}` (11/12/2026, nhánh `tv1`, head của PR #11 lúc review), đã có trong nhánh `TV2` qua merge `{TV1_MERGE}`. Lần review trước dùng `{TV1_PREV}`.",
            f"- Sau review, TV1 đẩy `{TV1_PR11_HEAD}` lúc 21:21:10 ngày 11/12/2026: chỉ sửa câu chữ trong tài liệu TV1, không đổi ảnh, CSV hay log của hai batch. {pr11_state}. "
            + (f"`{TV1_PR11_HEAD}` cũng có trong `TV2` (nhánh `TV2` đã lên bằng `dev`). " if pr11_tv2 and pr11_tv2 == pr11_dev
               else f"`{TV1_PR11_HEAD}` vào `TV2` qua merge `{pr11_tv2}`. " if pr11_tv2 else "")
            + f"Các bảng đối chiếu tài liệu TV1 bên dưới đọc bản trong cây `TV2` (commit cuối của `docs/TV1-REVIEW-RESPONSE.md`: `{tv1_tree}`).",
            "- Người thực hiện: AI hỗ trợ TV2. Không có tệp TV1 nào bị sửa nội dung.",
            f"- Quyết định lần 1: TV2 đăng review PR #11 (`6299323538`, `COMMENTED`) lúc {REVIEW_AT} trên `{TV1_PREV}`. Nội dung: đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch `{TV1_BATCH_OLD}`, R14/R15 đã xử lý, G1-TV1-02/03 chưa phê duyệt. Nguyên văn ở `{REVIEW_FILE}`.",
            f"- Quyết định lần 2 (nội dung review `{TV1_COMMIT}`): thành viên TV2 đóng R9 với giới hạn theo batch `{TV1_BATCH}`, phê duyệt G1-TV1-02 và phê duyệt G1-TV1-03 với giới hạn R8. "
            f"Đăng trên PR #11: review `{REVIEW2_ID}` (`COMMENTED`) lúc {REVIEW2_AT} trên `{TV1_PR11_HEAD}`, head của PR lúc đó. Biên bản `{R9_FILE}`.",
            f"- TV1 review PR #17 lúc {TV1_PR17_AT} trên commit TV2 `{TV1_PR17_ON}`: xác nhận đối chiếu R1–R15, R8/R9 đóng với giới hạn, static checklist trong phạm vi tài liệu và SHA-256, 22/22 ảnh Ghidra, 26/26 kết quả phân loại, 11/11 checksum lock; "
            f"kết luận `APPROVE_WITH_LIMITATIONS` trong phạm vi chuyên môn TV1. Ba nhóm yêu cầu hiệu đính được xử lý ngày 13/12/2026. Biên bản `{TV1_PR17_FILE}`.",
            f"- TV1 re-review lần cuối PR #17 lúc {TV1_PR17_FINAL_AT} trên `c2cb9fe` và head `{TV1_PR17_FINAL_ON}`: toàn bộ finding của TV1 đã xử lý, không yêu cầu sửa thêm, giữ `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1. "
            f"PR #17 merge vào `dev` lúc {TV2_PR17_MERGED_AT} (`{TV2_PR17_MERGE}`). Nguyên văn ở cuối `{TV1_PR17_FILE}`.",
            f"- TV1 trả lời R1–R15 trong `docs/TV1-REVIEW-RESPONSE.md` (bản `{tv1_tree}`): {status_text}. Sau review lúc 20:19, TV1 thêm batch `{TV1_BATCH}` và chín ảnh cho R9."
            + (" Bản này vẫn ghi R9 là `WAITING_REVIEW`, vì TV1 đẩy nó lúc 21:21:10, trước khi TV2 đăng quyết định đóng R9 lúc 21:23:06; TV1 chưa cập nhật dòng này." if tv1_status.get("R9") == "WAITING_REVIEW" else ""),
            f"- Binary kiểm tra: build `{BUILD}` do TV2 build lại từ source, là bộ chung nhóm đã chọn. TV1 chạy correctness hai lần trên chính bộ này (batch `{TV1_BATCH_OLD}` và `{TV1_BATCH}`).", "",
            "## Kết luận", "",
            f"Thành viên TV2 quyết định ngày 11/12/2026 theo đề xuất của AI trong bản review này (`{R9_FILE}`). Cột lý do được tính lại mỗi lần sinh tài liệu"
            + ("." if ready else "; hiện có mục không khớp, cần xem lại quyết định."), "",
            table(["Mục", "Quyết định của TV2", "Lý do"], [
                ("R9", "Đóng với giới hạn",
                 "TV1 đã làm đủ bốn việc TV2 nhờ: có snapshot và adapter ngắt trước batch, có ảnh Snapshot Manager và ảnh trạng thái mạng, đã chạy lại 27 lượt với batch ID mới và cả 27 lượt khớp. "
                 "Giới hạn: không có minh chứng mạng từ lúc chụp ảnh mạng tới hết batch, ảnh tuyến không trọn, ảnh 08–09 là bản đọc lại sau phiên. "
                 "Correctness chỉ xét exit code, marker và stdout. Phân tích tĩnh không thấy dấu hiệu mạng trong chín binary (dòng \"Dấu hiệu mạng trong binary\" của bảng \"Hồ sơ R9\"), "
                 "nhưng đó không phải quan sát lúc chạy, nên quyết định này không kết luận VM được cô lập suốt batch. "
                 f"Batch `{TV1_BATCH_OLD}` giữ quyết định không chấp thuận. Hiệu đính 13/12/2026 theo review TV1 trên PR #17: review đã đăng ghi \"Chín mẫu không import DLL mạng nên các giới hạn này không đổi kết quả correctness\"; "
                 "câu đó được thu hẹp như trên, quyết định không đổi."
                 if ready else "Có mục trong bảng \"Hồ sơ R9\" hoặc correctness không khớp"),
                ("G1-TV1-02", "Phê duyệt",
                 f"B1/B2 đạt 6/6 ở mỗi batch, {batch_note}. Nội dung marker kiểm từ byte đã commit; ảnh 09 gắn cờ marker với run ID. Imports và strings trên cùng SHA-256 có ở export Ghidra của TV2, nguồn khớp `0620b59`. R8 đã đóng với giới hạn."),
                ("G1-TV1-03", "Phê duyệt với giới hạn R8",
                 f"P1 đạt 3/3 ở mỗi batch, {batch_note}. Audit DJB2 khớp ba hash. Mã thoát của tiến trình audit vẫn thiếu; theo quyết định R8, ghi ở lần audit mới trên VM (G2-TV1-03)."),
            ]), "",
            f"## Hồ sơ R9 (batch `{TV1_BATCH}`)", "",
            f"Đối chiếu các việc TV2 nhờ ở review PR #11 với `{TV1_R9}/REPORT.md` và ảnh. Kiểm bằng `tv1_r9()` trong `detectors/tv2/tv2report.py`.", "",
            table(["Yêu cầu", "Nguồn", "Bằng chứng", "Kết quả"], r9_rows), "",
            f"Chín ảnh ở `{TV1_R9}/publication-redacted/`. Giờ sửa ảnh gốc (UTC+7) lấy từ `image-sha256.csv` do TV1 ghi; ảnh gốc giữ trên máy TV1. "
            f"SHA-256 của chín bản công bố khớp danh mục: {'có' if r9_files else 'không'}. Cột cuối là nội dung TV2 đọc trực tiếp từ ảnh"
            + ("." if r9_seen else "; có ảnh đã đổi sau lần đọc."), "",
            table(["Ảnh", "Giờ sửa ảnh gốc", "So với batch", "TV2 đọc được"], r9_images), "",
            f"## Phản hồi của TV1 (`docs/TV1-REVIEW-RESPONSE.md`, bản `{tv1_tree}`)", "",
            "Cột cuối ghi quyết định của TV2 nếu đã có (review PR #11 và biên bản R9). Các ô còn lại là kết quả kiểm của AI.", "",
            table(["Mã", "TV1 ghi", "TV2 kiểm", "Quyết định hoặc đề xuất"], response), "",
            "## Ba câu hỏi trong static checklist", "",
            table(["Câu hỏi (`tv2/G1-TV2-01/static-checklist.md`)", "TV1 trả lời", "Đối chiếu"], answers), "",
            "## Correctness trên bộ chung (hai batch)", "",
            "Kiểm bằng `tv1_batch()` trong `detectors/tv2/tv2report.py`, trên tệp TV1 đã commit, ZIP TV2 giữ cục bộ, binary TV2 và manifest của TV2, TV4. TV2 không chạy lại mẫu.", "",
            table(["Điều TV1 ghi", "Nguồn", "Cách kiểm và bằng chứng", "Kết quả"], batch_rows), "",
            "## Đối chiếu mô tả với binary", "", table(["Mô tả được kiểm", "Nguồn", "Bằng chứng trên binary", "Kết quả"], checks), "",
            f"## Đối chiếu tài liệu của TV1 (bản `{tv1_tree}` trong cây `TV2`)", "", table(["Điều TV1 ghi", "Nguồn", "Cách kiểm và bằng chứng", "Kết quả"], claim_rows), "",
            "## Điểm đề nghị TV1 xem", "", table(["Mã", "Mức", "Vị trí", "Nhận xét", "Đề xuất", "Tình trạng"], findings), "",
            "## Danh sách lỗi đã sửa", "",
            table(["Mã", "Lỗi", "Cách xử lý"], [(f[0], f[3], how_fixed(f)) for f in findings if f[5] in (fixed, fixed_prev, fixed_now, settled)]), "",
            "## Binary của các thành viên", "",
            f"Không ghép địa chỉ, ảnh hoặc log giữa các cột. Bộ chung của nhóm là cột TV2 ({TEAM_OK}). Cột TV1 là build lịch sử; hai batch correctness ngày 09/12 và 11/12/2026 của TV1 chạy trên cột TV2.", "",
            table(["Mẫu", "TV1", "TV2", "TV3", "So sánh"], builds), "",
            "## Đối chiếu sơ bộ với bằng chứng động của TV3", "",
            "Binary của TV3 khác binary của TV2, nên bảng này chỉ so cơ chế và dạng lệnh, không so RVA trong mã.", "",
            table(["TV3 ghi nhận", "Phía phân tích tĩnh", "Kết quả"], tv3_rows), "",
            "## Phạm vi chưa kiểm", "",
            "- TV2 không chạy các binary, nên chưa tự kiểm hành vi runtime, địa chỉ forwarded export hay collision trên DLL thật. Kết quả runtime ở trên là log của TV1.",
            "- Chưa có binary lịch sử của TV1 và binary của TV3 để tự tính SHA-256.",
            "- Đã xem chín ảnh R9 bản công bố. Chưa xem ảnh gốc, bốn ảnh VM ngày 07/12, các tệp lịch sử gốc và log gốc của hai batch trên máy TV1. Chỉ kiểm các bản TV1 đã commit.",
            f"- Bảng TV3 chỉ dùng `evidence/G1/TV3/G1-TV3-02/README.md` và `evidence/G1/TV3/api-resolution.csv`. Telemetry TV3 trên bộ chung được đối chiếu ở `{D1_CHECK_DOC}` (mục 5): {tv3_pr_summary()}."]
    write("tv2/G3-TV2-03/tv1-review.md", "\n".join(text))


# ---------------------------------------------------------------------------
# Official split and labels published by TV4, and the TV4 D1 check
# ---------------------------------------------------------------------------
TAG = "tv4split"
TV4_TRUTH, TV4_SPLIT, TV4_MANIFEST = "evaluation/ground-truth.csv", "evaluation/split.json", "evaluation/manifest.csv"
OFFICIAL_MANIFEST = "configs/tv2/manifest-official-tv4.csv"
OFFICIAL_DOC = "evidence/G3/TV2/G3-TV2-01/official-split-results.md"
D1_CHECK_DOC = "evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md"
D1_CODE, D1_CONFIG, TV4_FREEZE = "detectors/d1/d1_detector.py", "configs/tv4/d1-config.json", "configs/tv4/experiment-freeze-week7.json"
TV4_DEV_EVAL = "evidence/G2/TV4/G2-TV4-03/dev-eval"
TV4_EVAL = {"test": "evidence/G3/TV4/G3-TV4-01/test-eval", "diagnostic": "evidence/G3/TV4/G3-TV4-01/diagnostic-eval"}
TV3_TABLES = ("evidence/G2/TV3/G2-TV3-03/dynamic-features.csv", "evidence/G2/TV3/G2-TV3-03/debug-reference.csv")
# TV3 tables on the 13 shared SHA-256 (TV3 review of PR #17, 12/12/2026: PR #17 must not carry unreviewed TV3 files).
# `rev` is the PR head TV2 checked. Once `rev` is in HEAD (the PR reached dev and TV2 merged dev), the copy in the tree
# is read; until then the file is read at `rev` with `git show`. `also`: other commits TV2 or TV3 named for the same file.
TV3_PR_TABLES = (
    {"pr": "PR #8", "branch": "tv3/g2-tv3-03", "rev": "9bb7bdc", "also": ("46634a2", "82b0509"), "kind": "dynamic",
     "path": "evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv"},
    {"pr": "PR #7", "branch": "tv3/g2-tv3-02", "rev": "3e38ac8", "also": (), "kind": "lifecycle",
     "path": "evidence/G2/TV3/G2-TV3-02/tv2-common-13/reconciled-runs.csv"},
)
TV3_STATUS_COLS = ("collector_status", "api_resolution_status", "indirect_call_status", "module_map_status", "memory_snapshot_status")
OFFICIAL_SPLITS = ("dev", "test", "diagnostic")
OFFICIAL_OK = "nhãn và split chính thức do TV4 công bố ngày 11/12/2026 (`evaluation/ground-truth.csv`, `evaluation/split.json`)"
# TV4 G3 replay with D1 v1.3.0 (PR #22). On 18/12/2026 TV4 asked TV2 to check the D0/D1 table and re-review the 12 doc points.
# `rev` is the PR head TV2 checked. TV4 files are read at `rev` with `git show` until `rev` is in HEAD (PR #22 merged into
# dev, then dev merged into TV2); from then on the copy committed in HEAD is read. New commits on PR #22: update `rev`.
TV4_G3 = {"pr": "PR #22", "branch": "codex/quyen-g3-final", "rev": "5db1504", "asked": "18/12/2026"}
# Full replay TV2 ran once, by hand: `python scripts/run_week8_eval.py --g3 --out-root <tmp>` in a detached worktree at `rev`,
# then rows compared on split, mode, sample, SHA-256, label, status, binary verdict, outcome (timings and paths ignored).
TV4_G3_REPLAY = {"rev": "5db1504", "date": "18/12/2026", "rows": (52, 52), "matrices": (12, 12), "python": "3.11.9"}
TV4_G3_TABLES = {"dev": f"{TV4_DEV_EVAL}/per-sample.csv", "test": f"{TV4_EVAL['test']}/per-sample.csv",
                 "diagnostic": f"{TV4_EVAL['diagnostic']}/per-sample.csv"}
TV4_G3_DIRS = {"dev": TV4_DEV_EVAL, **TV4_EVAL}
TV4_DEBUGGER, TV4_LOG_REVIEW = "evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv", "evidence/G3/TV4/G3-TV4-01/tv3-input/log-review.csv"
TV4_G3_FREEZE = "configs/tv4/experiment-freeze-g3-final.json"
TV4_MODES = (("d0", "D0"), ("static-only", "SR-R1"), ("d1", "D1"), ("dynamic-only", "Dynamic-only"))
# TV3's own copy of the x64dbg table (PR #18, merged into dev on 18/12/2026).
TV3_DEBUGGER = "evidence/G3/TV3/G3-TV3-01/runtime-full/debugger.csv"
TV3_RECONCILE = "evidence/G3/TV3/G3-TV3-01/runtime-full/offline-review-reconciliation.csv"


def official_run_dir(split):
    base = ROOT / ("evidence/G2/TV2/G2-TV2-01/runs" if split == "dev" else "evidence/G3/TV2/G3-TV2-01/runs")
    found = sorted(base.glob(f"R-*-{split}-{VERSION}-{TAG}"))
    if not found:
        raise SystemExit(f"no official {split} run; run scripts/tv2-evaluate-all.ps1 with -Tag {TAG}")
    return found[-1]


def git_out(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).stdout


def last_commit(path):
    return git_out("log", "-1", "--format=%h", "--", path).decode().strip() or "chưa commit"


@cache
def merged_at(rev, ref):
    """The commit on ref's first-parent line that brought rev in (rev itself on a fast-forward); None if ref lacks rev."""
    first = git_out("rev-list", "--first-parent", ref).decode().split()
    if not first:
        return None
    if git_out("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}").decode().strip() in first:
        return rev
    later = set(git_out("rev-list", "--ancestry-path", f"{rev}..{ref}").decode().split())
    hits = [c for c in first if c in later]
    return hits[-1][:7] if hits else None


@cache
def merge_conflicts(base, other):
    """Files a merge of other into base would leave in conflict (`git merge-tree`, nothing is written to the work tree)."""
    done = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", base, other], cwd=ROOT, capture_output=True)
    if done.returncode == 0:
        return ()
    names = []
    for line in done.stdout.decode().splitlines()[1:]:
        if not line.strip():
            break
        names.append(line.strip())
    return tuple(names)


@cache
def tv3_pr_tables():
    """Each TV3 PR table read at its pinned commit. `rows` is None when the commit is not in the local repo."""
    shared = frozenset(r["sha256"].upper() for r in read_csv(ROOT / TV4_MANIFEST))
    out = []
    for t in TV3_PR_TABLES:
        blob_id = lambda rev: git_out("rev-parse", "--verify", "--quiet", f"{rev}:{t['path']}").strip()
        dev, tv2 = merged_at(t["rev"], "origin/dev"), merged_at(t["rev"], "HEAD")
        in_tree = bool(tv2) and blob_id("HEAD") == blob_id(t["rev"])
        source = "HEAD" if in_tree else t["rev"]
        blob = git_out("show", f"{source}:{t['path']}")
        rows = list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig")))) if blob else None
        same = [a for a in t["also"] if blob_id(a) and blob_id(a) == blob_id(t["rev"])]
        state = (f"đã vào `dev` và `TV2` ở `{dev}`" if dev and dev == tv2 else
                 f"đã vào `dev` ở `{dev}` và `TV2` ở `{tv2}`" if dev and tv2 else f"đã vào `dev` ở `{dev}`, chưa vào `TV2`" if dev
                 else "chưa vào `dev`")
        out.append({**t, "blob": blob, "rows": rows, "same_as": same, "shared": shared, "dev": dev, "tv2": tv2, "in_tree": in_tree,
                    "source": source, "state": state, "changed_in_tree": bool(tv2) and not in_tree,
                    "shas": frozenset(r["sha256"].upper() for r in rows or [] if r.get("sha256"))})
    return out


def tv3_pr_states():
    return "; ".join(f"{t['pr']} {t['state']}" for t in sorted(tv3_pr_tables(), key=lambda t: t["pr"]))


def tv3_pr_summary():
    """One clause on TV3 telemetry for the shared set, reused wherever a report says what D1 is missing."""
    dyn = next(t for t in tv3_pr_tables() if t["kind"] == "dynamic")
    if dyn["rows"] is None:
        return f"bảng telemetry 13 mẫu của TV3 ({dyn['pr']}, `{dyn['rev']}`) chưa đọc được trên máy này (cần `git fetch`)"
    unmeasured = sum(all(r.get(c) == "not_measured" for c in TV3_STATUS_COLS[1:]) for r in dyn["rows"])
    return (f"telemetry lifecycle của TV3 đã có trên {len(dyn['shas'] & dyn['shared'])}/{len(dyn['shared'])} SHA-256 bộ chung "
            f"({tv3_pr_states()}), nhưng {unmeasured}/{len(dyn['rows'])} lượt chưa đo API-resolution, gọi gián tiếp, "
            "module map và memory (`not_measured`)")


@cache
def tv4_g3():
    """Where TV4's G3 files are read: the pinned PR #22 head until it reaches TV2 through dev, then HEAD."""
    rev = TV4_G3["rev"]
    have = bool(git_out("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}").strip())
    dev = merged_at(rev, "origin/dev") if have else None
    tv2 = merged_at(rev, "HEAD") if have else None
    state = (f"đã vào `dev` và `TV2` ở `{dev}`" if dev and dev == tv2 else f"đã vào `dev` ở `{dev}` và `TV2` ở `{tv2}`" if dev and tv2
             else f"đã vào `dev` ở `{dev}`, chưa vào `TV2`" if dev else "chưa vào `dev`" if have
             else "commit chưa có trên máy này, cần `git fetch`")
    ref = "HEAD" if tv2 or not have else rev
    return {**TV4_G3, "have": have, "dev": dev, "tv2": tv2, "ref": ref, "state": state, "merged": bool(tv2),
            "label": f"{TV4_G3['pr']} (`{TV4_G3['branch']}` ở `{rev}`, {state})",
            "read": "đọc bản trong cây" if ref == "HEAD" else f"đọc tại `{rev}` bằng `git show`"}


def tv4_ref(path):
    """A PR #22 path as the docs print it: `rev:path` until the PR reaches TV2, so no one opens the older copy in the tree."""
    g3 = tv4_g3()
    return f"`{path}`" if g3["ref"] == "HEAD" else f"`{g3['rev']}:{path}`"


def tv4_text(path, ref=None):
    return git_out("show", f"{ref or tv4_g3()['ref']}:{path}").decode("utf-8-sig")


def tv4_csv(path, ref=None):
    return list(csv.DictReader(io.StringIO(tv4_text(path, ref))))


def tv4_json_dir(folder, ref=None):
    ref = ref or tv4_g3()["ref"]
    names = git_out("ls-tree", "--name-only", f"{ref}:{folder}").decode().split()
    return {n: json.loads(tv4_text(f"{folder}/{n}", ref)) for n in sorted(names) if n.endswith(".json")}


@cache
def tv4_g3_rows():
    return tuple(r for split in OFFICIAL_SPLITS for r in tv4_csv(TV4_G3_TABLES[split]))


def confusion(found):
    counts = Counter(r["outcome"] for r in found)
    return {k: counts.get(k, 0) for k in ("TP", "TN", "FP", "FN")}


def rates(c):
    """Precision, recall, F1, FPR; None when the denominator is 0."""
    ratio = lambda a, b: a / b if b else None
    return (ratio(c["TP"], c["TP"] + c["FP"]), ratio(c["TP"], c["TP"] + c["FN"]),
            ratio(2 * c["TP"], 2 * c["TP"] + c["FP"] + c["FN"]), ratio(c["FP"], c["FP"] + c["TN"]))


def rate_text(value):
    return "—" if value is None else f"{value:.3f}"


def counts_text(counter):
    return ", ".join(f"`{k}` {v}" for k, v in sorted(counter.items()))


def md_row(text, first):
    """Cells of the first markdown table row whose first cell is `first`; None if there is none."""
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0] == first:
                return cells
    return None


def cell_number(cell):
    try:
        return float(cell.replace(",", "."))
    except ValueError:
        return None


def expand_roles(text):
    """'B1–B4, P1' → {'B1', 'B2', 'B3', 'B4', 'P1'}."""
    out = set()
    for part in re.split(r"[,;]", text.replace("`", "")):
        part = part.strip()
        span = re.fullmatch(r"([A-Za-z]+)(\d+)\s*[–-]\s*(?:[A-Za-z]+)?(\d+)", part)
        if span:
            out |= {f"{span.group(1)}{n}" for n in range(int(span.group(2)), int(span.group(3)) + 1)}
        elif part:
            out.add(part)
    return out


def run_ids(pred, signal):
    """TV3 run IDs behind one dynamic signal of a D1 prediction."""
    return [m.group(1) for e in pred.get("evidence", []) if e.get("source") == "dynamic" and e.get("signal") == signal
            for m in [re.search(r"run_id=(\S+)", e.get("detail") or "")] if m]


@cache
def tv4_debugger():
    """The x64dbg table D1 used, TV4's log review, and TV3's own copy on HEAD (compared row by row)."""
    rows_ = tv4_csv(TV4_DEBUGGER)
    review = tv4_csv(TV4_LOG_REVIEW)
    shared = frozenset(r["sha256"].upper() for r in read_csv(ROOT / TV4_MANIFEST))
    key = lambda rs, cols: sorted(tuple((r.get(c) or "").strip().lower() for c in cols) for r in rs)
    tv3 = list(csv.DictReader(io.StringIO(git_out("show", f"HEAD:{TV3_DEBUGGER}").decode("utf-8-sig"))))
    cols = list(rows_[0]) if rows_ else []
    changed = [r for r in review if r.get("previous_status") != r.get("proposed_status")]
    valid_before = Counter(r["sample_id"] for r in review if r.get("previous_status") == "success")
    return {"rows": rows_, "review": review, "changed": changed, "valid_before": valid_before,
            "shas": frozenset(r["sha256"].upper() for r in rows_), "shared": shared,
            "vm_same": sum(r["sha256"].upper() == r["binary_sha256_vm"].upper() for r in rows_),
            "resolution": Counter(r["resolution_status"] for r in rows_), "indirect": Counter(r["indirect_call_status"] for r in rows_),
            "not_observed": Counter(r["sample_id"] for r in rows_ if r["resolution_status"] != "observed"),
            "collector": Counter(r["collector_status"] for r in rows_),
            "tv3_same": bool(tv3) and key(tv3, cols) == key(rows_, cols), "tv3_rows": len(tv3)}


def tv4_debugger_summary():
    t = tv4_debugger()
    if not t["rows"]:
        return f"bảng x64dbg {tv4_ref(TV4_DEBUGGER)} chưa đọc được ở {tv4_g3()['label']}"
    g3 = tv4_g3()
    return (f"bảng x64dbg {len(t['rows'])} lượt TV4 dùng cho D1 ({tv4_ref(TV4_DEBUGGER)}; {g3['pr']}, {g3['state']}) trùng "
            f"{len(t['shas'] & t['shared'])}/{len(t['shared'])} SHA-256 bộ chung và đo API-resolution: {counts_text(t['resolution'])}")


def same_content(path, expected):
    """True when the file matches by SHA-256 as in the working tree, as committed (LF) or as committed with CRLF."""
    blob = git_out("show", f"HEAD:{path}")
    crlf = blob.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    work = (ROOT / path).read_bytes() if (ROOT / path).is_file() else b""
    return expected.upper() in {sha256(work), sha256(blob), sha256(crlf)}


def import_tv4_d1():
    sys.path.insert(0, str(ROOT / "detectors" / "d1"))
    import d1_detector  # noqa: E402  (TV4 code, read only)
    return d1_detector


def official_split(data):
    truth4 = {r["sample_id"]: r for r in read_csv(ROOT / TV4_TRUTH)}
    split_doc = load(ROOT / TV4_SPLIT)
    tv4_manifest = {r["sample_id"]: r for r in read_csv(ROOT / TV4_MANIFEST)}
    official = read_csv(ROOT / OFFICIAL_MANIFEST)
    same_label = sum(data.truth[r["sample_id"]]["label"] == truth4[r["sample_id"]]["label"] for r in official)
    approved = sum(truth4[r["sample_id"]]["label_status"] == "approved" for r in official)
    moved = [r for r in official if data.manifest[r["role"]]["split"] != r["split"]]
    proposed = [r["role"] for r in official if tv4_manifest[r["sample_id"]]["record_status"] == "proposed_control"]
    # Same detector, same bytes: the official runs must equal the 18/11 runs of lock 1.0.1.
    old_dirs = [data.runs["dev"], data.runs["test"]]
    same_features = same_predictions = total = 0
    for split, run in data.official.items():
        for path in sorted((run / "features").glob("*.json")):
            old = next(d for d in old_dirs if (d / "features" / path.name).is_file())
            a, b = load(path), load(old / "features" / path.name)
            same_features += a["features"] == b["features"] and a["analysis"] == b["analysis"]
            for det in ("d0", "static-only"):
                p, q = load(run / "predictions" / det / path.name), load(old / "predictions" / det / path.name)
                total += 1
                same_predictions += p["verdict"] == q["verdict"] and p["conditions"] == q["conditions"]
    n_samples = sum(len(list((run / "features").glob("*.json"))) for run in data.official.values())
    data.official_check = (same_features, n_samples, same_predictions, total)
    # TV4 scored TV2's predictions with the same split (G3 replay, PR #22); compare outcome by outcome.
    g3 = tv4_g3()
    tv4_rows = tv4_g3_rows()
    tv4_outcome = {(r["mode"], r["sample_id"]): r["outcome"] for r in tv4_rows}
    mode = {"D0": "d0", "STATIC-ONLY": "static-only"}
    ours = [r for s in OFFICIAL_SPLITS for r in data.official_results[s]]
    compared = [(r, tv4_outcome.get((mode[r["detector"]], r["sample_id"]))) for r in ours]
    agree = sum(r["outcome"] == other for r, other in compared if other)
    differ = [f"{r['role']} {r['detector']}: TV2 {r['outcome']}, TV4 {other}" for r, other in compared if other and other != r["outcome"]]
    ours_runs = {data.rel_path(p) for p in data.official.values()}
    tv4_runs = {r["evidence_ref"].split("/predictions/")[0] for r in tv4_rows if r["mode"] in mode.values()}
    data.tv4_static_check = (agree, len(compared), len(tv4_runs & ours_runs), len(ours_runs), sorted(tv4_runs - ours_runs))
    metrics = [metric_row(s, name, item, data.official_results[s]) for s in OFFICIAL_SPLITS for name, item in data.official_metrics[s]["detectors"].items()]
    head = METRIC_HEAD
    rows_out =[(s, r["detector"], *result_row(r)) for s in ("test", "diagnostic") for r in data.official_results[s]]
    sources = [(f"`{TV4_SPLIT}`", last_commit(TV4_SPLIT), f"`{split_doc['status']}`, phiên bản {split_doc['version']}, ngày {split_doc['approved_date']}"),
               (f"`{TV4_TRUTH}`", last_commit(TV4_TRUTH), f"{approved}/{len(official)} mẫu `label_status=approved`; E1, E2 `evaluation_role=diagnostic`"),
               (f"`{TV4_MANIFEST}`", last_commit(TV4_MANIFEST), f"`record_status=proposed_control` ở {', '.join(proposed) or 'không mẫu nào'}"),
               (f"`{OFFICIAL_MANIFEST}`", "—",
                "TV2 sinh ngày 11/12/2026 bằng `detectors/tv2/tv2manifest.py --official-from-tv4`: chỉ lấy sample ID, SHA-256, split, đường dẫn binary; không chép cột nhãn. Nguồn và SHA-256 ở `configs/tv2/manifest-official-tv4.source.json`")]
    out = ["# Kết quả theo nhãn và split chính thức của TV4", "",
           f"Detector, extractor và lock giữ nguyên (`configs/tv2/locks/rule-lock-{VERSION}.json`, `lock OK` trước khi chạy). Chỉ đổi manifest và tệp nhãn mà evaluator đọc. Kết quả theo split tạm của TV2 ngày 18/11/2026 giữ nguyên trong `runs/` và trong `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.", "",
           "## 1. Nguồn", "", table(["Tệp", "Commit cuối", "Nội dung dùng"], sources), "",
           "## 2. So với đề xuất của TV2", "",
           f"- Nhãn: {same_label}/{len(official)} mẫu trùng `configs/tv2/ground-truth-provisional.csv`.",
           f"- Split: tập dev và tập test chính thức giống đề xuất, trừ {len(moved)} mẫu chuyển nhóm: "
           + ", ".join(f"{r['role']} từ `{data.manifest[r['role']]['split']}` sang `{r['split']}`" for r in moved) + ".",
           f"- Quy tắc của TV4 trong `{TV4_SPLIT}`: {split_doc['rules']['diagnostic_separation']}",
           "- Năm mẫu probe compiler chỉ có ở TV2 và không thuộc split của TV4. Kết quả probe vẫn là lượt ngày 18/11/2026.", "",
           "## 3. Kết quả", "", table(head, metrics), "",
           "Nhóm `diagnostic` báo riêng, không cộng vào metric chính của dev hay test. Thời gian là thời gian trích đặc trưng của lượt này, đo trên máy host.", "",
           MEDIAN_NOTE, "",
           "## 4. Từng mẫu của test và diagnostic", "",
           table(["Tập", "Detector", "Mẫu", "Sample ID", "SHA-256", "Nhãn TV4", "Kết luận", "KQ", "Lý do", "Bằng chứng đầu", "ms"], rows_out), "",
           "## 5. Kiểm lại", "",
           f"- Features: {same_features}/{n_samples} mẫu có phần `features` và `analysis` giống hệt lượt 1.0.1 ngày 18/11/2026 (`{data.runs['dev'].name}`, `{data.runs['test'].name}`). Chỉ run ID, analysis ID và thời gian khác.",
           f"- Prediction: {same_predictions}/{total} cặp mẫu × detector giống kết luận và điều kiện.",
           f"- Bảng của TV4 ở {g3['label']}, {g3['read']} ({tv4_ref(TV4_G3_TABLES['dev'])}, {tv4_ref(TV4_G3_TABLES['test'])}, {tv4_ref(TV4_G3_TABLES['diagnostic'])}) chấm prediction của TV2 theo cùng split: {agree}/{len(compared)} kết quả TP/TN/FP/FN trùng"
           + (f"; khác: {'; '.join(differ)}." if differ else ".")
           + f" Cột `evidence_ref` của các dòng D0, static-only trỏ tới {len(tv4_runs & ours_runs)}/{len(ours_runs)} run ở mục 6"
           + (f"; trỏ thêm tới {', '.join(f'`{p}`' for p in sorted(tv4_runs - ours_runs))}." if tv4_runs - ours_runs else "."),
           "- Lỗi duy nhất trên test chính thức vẫn là FP của D0 ở TV2C-B5. Phân tích vị trí và nguyên nhân ở `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.", "",
           "## 6. Dữ liệu gốc", "",
           *[f"- {s}: `{data.rel_path(data.official[s])}` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`." for s in OFFICIAL_SPLITS],
           "- Tái lập: `pwsh -NoProfile -File scripts/tv2-evaluate-all.ps1 -Splits 'dev,test,diagnostic' -Manifest configs/tv2/manifest-official-tv4.csv -Truth evaluation/ground-truth.csv -Tag tv4split`."]
    write(OFFICIAL_DOC, "\n".join(out))
    for split in ("test", "diagnostic"):
        folder = ROOT / f"evidence/G2/TV2/G2-TV2-03/d1-input-{split}"
        folder.mkdir(parents=True, exist_ok=True)
        for path in sorted((data.official[split] / "features").glob("*.json")):
            (folder / path.name).write_text(json.dumps(tv2d1adapter.adapt(load(path)), indent=2) + "\n", encoding="utf-8", newline="\n")


def d1_check(data):
    d1 = import_tv4_d1()
    config = load(ROOT / D1_CONFIG)
    freeze = load(ROOT / TV4_FREEZE)
    contract = config["input_contract"]
    rules = config["static_rules"]
    sr_r1 = load(CFG / "static-only.json")
    required_sr = [c["feature"].removeprefix("rel.") for c in sr_r1["conditions"]]
    body, same = [], 0
    for split in OFFICIAL_SPLITS:
        ours = {r["sample_id"]: r for r in data.official_results[split] if r["detector"] == "STATIC-ONLY"}
        for path in sorted((data.official[split] / "features").glob("*.json")):
            record = tv2d1adapter.adapt(load(path))
            status, _, _ = d1.evaluate_static((record, path.name), config)
            binary = d1.STATUS_TO_BINARY[status]
            mine = ours[path.stem]
            same += binary == mine["verdict"]
            body.append((mine["role"], split, mine["verdict"], f"`{status}` ({binary})", record["values"]["resolve_to_pointer_use"],
                         record["values"]["export_names_enumerated"], record["values"]["compare_to_name_selection"], "có" if binary == mine["verdict"] else "**không**"))
    # D1 outputs TV4 committed: the G3 replay of PR #22 (read at the pinned head until it reaches TV2)
    g3 = tv4_g3()
    signals, per_status, tv4_d1 = {}, Counter(), {}
    for split, folder in TV4_G3_DIRS.items():
        for pred in tv4_json_dir(f"{folder}/d1-out/d1").values():
            tv4_d1[pred["sample_id"]] = pred
            key = (split, pred["status"])
            per_status[key] += 1
            entry = signals.setdefault(key, Counter())
            for ev in pred["evidence"]:
                entry[f"{ev['source']}: `{ev['signal']}`"] += 1
    data.tv4_d1 = tv4_d1
    d1_rows = [(split, f"`{status}`", per_status[(split, status)], "; ".join(f"{k} ×{v}" for k, v in sorted(c.items())))
               for (split, status), c in sorted(signals.items(), key=lambda kv: (OFFICIAL_SPLITS.index(kv[0][0]), kv[0][1]))]
    d1_total, d1_failed = sum(per_status.values()), sum(n for (_, st), n in per_status.items() if st == "analysis_failed")
    code_same = all(git_out("rev-parse", "--verify", "--quiet", f"HEAD:{p}").strip() == git_out("rev-parse", "--verify", "--quiet", f"{g3['ref']}:{p}").strip()
                    for p in (D1_CODE, D1_CONFIG))
    shared = {r["sha256"].upper() for r in read_csv(ROOT / TV4_MANIFEST)}
    tv3 = []
    for path in TV3_TABLES:
        table_rows = read_csv(ROOT / path)
        cols = [c for c in (table_rows[0] if table_rows else {}) if "sha256" in c.lower()]
        values = {r[c].upper() for r in table_rows for c in cols if r.get(c)}
        builds = sorted({r.get("build_id", "") for r in table_rows if r.get("build_id")})
        tv3.append((f"`{path}`", last_commit(path), len(table_rows), ", ".join(f"`{c}`" for c in cols), f"{len(values & shared)}/{len(values)}", ", ".join(f"`{b}`" for b in builds) or "không ghi"))
    # TV3 tables for the 13 shared SHA-256: in the tree once the PR is merged into TV2, else at the PR head with `git show`
    tv3_pr = []
    for t in tv3_pr_tables():
        rev = f"`{t['rev']}`" + (f" (blob giống {', '.join(f'`{a}`' for a in t['same_as'])})" if t["same_as"] else "")
        where = (f"`{t['path']}` (trong cây, giống blob ở `{t['rev']}`)" if t["in_tree"] else f"`{t['rev']}:{t['path']}`"
                 + (" (**bản trong cây đã khác**)" if t["changed_in_tree"] else ""))
        if t["rows"] is None:
            tv3_pr.append((f"{t['pr']} `{t['branch']}`", t["state"], rev, where, "chưa đọc được: commit không có trên máy, chạy `git fetch`", "", "", "", ""))
            continue
        rows_ = t["rows"]
        batches = ", ".join(f"`{b}`" for b in sorted({r.get("batch_id", "") for r in rows_} - {""}))
        builds = ", ".join(f"`{b}`" for b in sorted({r.get("build_id", "") for r in rows_} - {""})) or "không ghi"
        states = "; ".join(f"`{c}`: " + ", ".join(f"`{v}` ×{n}" for v, n in sorted(Counter(r[c] for r in rows_).items()))
                           for c in TV3_STATUS_COLS if c in rows_[0])
        tv3_pr.append((f"{t['pr']} `{t['branch']}`", t["state"], rev, where, len(rows_), f"{len(t['shas'] & t['shared'])}/{len(t['shas'])}", batches, builds, states))
    # Trial: TV4's own D1 functions, in memory, on TV2's d1-input records with three dynamic inputs:
    # (a) Procmon only (TV3 13-sample table), (b) Procmon + the x64dbg table of PR #22, as in TV4's G3 replay,
    # (c) as (b) but the runs TV4 changed after reviewing the logs keep their first collector status.
    dyn_table = next(t for t in tv3_pr_tables() if t["kind"] == "dynamic")
    dbg = tv4_debugger()
    trial, trial_status, data.d1_trial = [], Counter(), {}
    variant_status = {"procmon": Counter(), "first_status": Counter()}
    if dyn_table["rows"] is not None:
        first = {r["run_id"]: r["previous_status"] for r in dbg["changed"]}
        with tempfile.TemporaryDirectory() as tmp:
            procmon = Path(tmp) / Path(dyn_table["path"]).name
            procmon.write_bytes(dyn_table["blob"])
            maps = {"procmon": d1.load_dynamic_csv(procmon)}
            for variant, override in ((("debugger", {}), ("first_status", first)) if dbg["rows"] else ()):
                path = Path(tmp) / f"debugger-{variant}.csv"
                with path.open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=list(dbg["rows"][0]), lineterminator="\n")
                    writer.writeheader()
                    writer.writerows({**r, "collector_status": override.get(r["run_id"], r["collector_status"])} for r in dbg["rows"])
                maps[variant] = d1.load_dynamic_csv(procmon, path)
        main = "debugger" if "debugger" in maps else "procmon"
        for split in OFFICIAL_SPLITS:
            ours = {r["sample_id"]: r for r in data.official_results[split] if r["detector"] == "STATIC-ONLY"}
            for path in sorted((data.official[split] / "features").glob("*.json")):
                record = tv2d1adapter.adapt(load(path))
                sha = d1.normalize_sha(record.get("sha256"))
                s_res = d1.evaluate_static((record, path.name), config)
                out = {}
                for variant, dynamic_map in maps.items():
                    d_res = d1.aggregate_dynamic_runs(dynamic_map.get(sha, []), config)
                    out[variant] = (d_res, d1.fuse_d1(s_res, d_res, config)[0])
                d_res, status = out[main]
                trial_status[status] += 1
                for variant in variant_status:
                    if variant in out:
                        variant_status[variant][out[variant][1]] += 1
                committed = tv4_d1.get(path.stem, {}).get("status")
                data.d1_trial[path.stem] = {"status": status, "committed": committed, "procmon": out["procmon"][1],
                                            "first_status": out["first_status"][1] if "first_status" in out else None}
                n_dbg = sum(r["sha256"].upper() == sha.upper() for r in dbg["rows"])
                trial.append((ours[path.stem]["role"], split, f"`{sha[:16]}…`", f"{len(maps['procmon'].get(sha, []))} / {n_dbg}",
                              f"`{s_res[0]}`", f"`{d_res[0]}`", f"`{status}`", f"`{committed}`" if committed else "không có",
                              "có" if status == committed else "**không**", f"`{out['procmon'][1]}`",
                              f"`{out['first_status'][1]}`" if "first_status" in out else "—"))
    trial_same = sum(v["status"] == v["committed"] for v in data.d1_trial.values())
    role_by_id = {r["sample_id"]: r["role"] for s in OFFICIAL_SPLITS for r in data.official_results[s]}
    first_failed = sorted(role_by_id[sid] for sid, v in data.d1_trial.items() if v["first_status"] == "analysis_failed")
    data.d1_first_failed = first_failed
    fallback = config["fusion_rules"].get("allow_static_fallback_when_dynamic_missing", False)
    min_runs = config["dynamic_rules"]["min_valid_runs_for_majority"]
    frozen = freeze["frozen_artifacts_sha256"]
    frozen_bad = [p for p, h in frozen.items() if not same_content(p, h)]
    freeze_commit = last_commit(TV4_FREEZE)
    changed_after = [p for p in frozen_bad if git_out("diff", "--name-only", freeze_commit, "HEAD", "--", p).strip()]
    lock_ref = freeze["tv2_lock_ref"]
    ref_rev, ref_path = lock_ref.removeprefix("origin/TV2@").split(":", 1)
    lock_same = git_out("show", f"{ref_rev}:{ref_path}") == git_out("show", f"HEAD:{ref_path}")
    bins = freeze["shared_binaries_sha256"]
    role_of = lambda k: ("TV2C-" + k) if k in ("B3", "B4", "B5", "B6") else k
    bins_ok = sum(v["sha256"].upper() == data.manifest[role_of(k)]["sha256"].upper() for k, v in bins.items())
    # Freeze G3 of PR #22: each hash against the LF bytes Git stores at the same commit (TV4's `canonical_lf_git_bytes`).
    g3_text = tv4_text(TV4_G3_FREEZE)
    g3_freeze = json.loads(g3_text) if g3_text.strip() else None
    g3_lines = []
    if g3_freeze:
        arts = g3_freeze["frozen_artifacts_sha256"]
        g3_bad = [p for p, h in arts.items() if sha256(git_out("show", f"{g3['ref']}:{p}")) != h.upper()]
        g3_bins = sum(v["sha256"].upper() == data.manifest[role_of(k)]["sha256"].upper() for k, v in g3_freeze["shared_binaries_sha256"].items())
        g3_rev, g3_path = g3_freeze["tv2_lock_ref"].removeprefix("origin/TV2@").split(":", 1)
        g3_lock = git_out("show", f"{g3_rev}:{g3_path}") == git_out("show", f"HEAD:{g3_path}")
        g3_lines = [f"- {tv4_ref(TV4_G3_FREEZE)} ở {g3['label']}: `newline_policy` = `{g3_freeze.get('newline_policy')}`, `evaluation_date` = {g3_freeze.get('evaluation_date')}, `timeline`: \"{g3_freeze.get('timeline')}\"",
                    f"- `frozen_artifacts_sha256`: {len(arts) - len(g3_bad)}/{len(arts)} tệp khớp byte Git lưu ở cùng commit (LF)."
                    + (f" Không khớp: {', '.join(f'`{p}`' for p in g3_bad)}." if g3_bad else ""),
                    f"- `shared_binaries_sha256`: {g3_bins}/{len(g3_freeze['shared_binaries_sha256'])} SHA-256 khớp manifest của TV2. `tv2_lock_ref` = `{g3_freeze['tv2_lock_ref']}`: {'giống' if g3_lock else '**khác**'} `{g3_path}` hiện tại.",
                    "- Freeze G3 ghi lại lượt chấm lại sau khi đã xem test, không phải bằng chứng khóa trước test. Bằng chứng khóa trước test của phần tĩnh là lock 1.0.1 của TV2 (commit `1befa67`)."]
    handoff = [
        ("1. D1 nhận JSON từng mẫu hay bảng gộp", f"`static_format`: {contract['static_format']}; khóa ghép `{contract['join_key']}`", "Khớp `schemas/tv2/d1-static-input-1.0.schema.json`. Dynamic của TV3 vẫn là CSV gộp"),
        ("2. Xử lý `null`", contract["null_policy"], "Khớp đề xuất: không coi là benign. TV4 thêm: `null` ở trường bắt buộc làm nhánh static thành `analysis_failed`"),
        ("3. Static-only có phải SR-R1", "Đánh giá tuần 8 (`scripts/run_week8_eval.py`) lấy kết luận STATIC-ONLY từ `per-sample.csv` của TV2. Nhánh static bên trong D1 (`static_rules`) là rule riêng của TV4",
         f"Chế độ static-only của nhóm là SR-R1. Nhánh static trong D1 khác SR-R1 ở hai điểm, xem mục 3"),
        ("4. Split chính thức", f"`{TV4_SPLIT}`, trạng thái `{load(ROOT / TV4_SPLIT)['status']}`", "Đã công bố, xem `evidence/G3/TV2/G3-TV2-01/official-split-results.md`"),
    ]
    counts = lambda c: ", ".join(f"`{k}` {v}" for k, v in sorted(c.items()))
    dbg_rows = []
    if dbg["rows"]:
        short_before = sorted(s for s in {r["sample_id"] for r in dbg["review"]} if dbg["valid_before"].get(s, 0) < min_runs)
        moves = Counter(f"`{r['previous_status']}` → `{r['proposed_status']}`" for r in dbg["changed"])
        confirm = ROOT / "evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md"
        n_changed = len(dbg["changed"])
        confirmed = confirm.is_file() and f"{n_changed}/{n_changed}" in confirm.read_text(encoding="utf-8-sig")
        dbg_rows = [
            ("Số lượt", f"{len(dbg['rows'])}; SHA-256 trùng bộ chung {len(dbg['shas'] & dbg['shared'])}/{len(dbg['shared'])}; `binary_sha256_vm` = `sha256` ở {dbg['vm_same']}/{len(dbg['rows'])} lượt"),
            ("`collector_status`", counts(dbg["collector"])),
            ("`resolution_status`", f"{counts(dbg['resolution'])}. Không quan sát được ở: " + ", ".join(f"{k} ×{v}" for k, v in sorted(dbg["not_observed"].items()))),
            ("`indirect_call_status`", counts(dbg["indirect"])),
            (f"Đối soát log của TV4 ({tv4_ref(TV4_LOG_REVIEW)})", f"{n_changed}/{len(dbg['review'])} lượt đổi trạng thái thu: {', '.join(f'{k} ×{v}' for k, v in moves.items())}. "
             f"Trước đối soát, {len(short_before)} mẫu có ít hơn {min_runs} lượt `success`: {', '.join(short_before) or 'không'}"),
            (f"Bản của TV3 (`{TV3_DEBUGGER}`)", (f"{'trùng' if dbg['tv3_same'] else '**khác**'} nội dung {dbg['tv3_rows']} dòng, so từng ô sau khi bỏ dấu ngoặc kép, khoảng trắng và chữ hoa/thường"
                                                if dbg["tv3_rows"] else "chưa có trong `HEAD`")),
            ("Xác nhận của TV3", f"`evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md` ghi operator TV3 xác nhận {n_changed}/{n_changed} hiệu chỉnh, kèm dòng log gốc từng lượt"
             if confirmed else "chưa thấy tệp xác nhận của TV3 trong `HEAD`"),
        ]
    conflicts = merge_conflicts("origin/dev", g3["rev"]) if g3["have"] and not g3["dev"] else []
    todo = []
    if not g3["merged"]:
        todo.append(f"- TV4: đưa {g3['pr']} vào `dev`."
                    + (f" Thử merge head `{g3['rev']}` với `origin/dev` hiện tại: conflict ở {', '.join(f'`{p}`' for p in conflicts)}. Sau khi giải, nội dung các tệp này đổi nên cần sinh lại `final-sha256-list.txt` và freeze G3, rồi báo head mới." if conflicts else ""))
    todo.append(f"- TV3: bảng x64dbg của TV3 (`{TV3_DEBUGGER}`) đã có trong `TV2` và trùng bảng D1 dùng (mục 5.3); không còn dữ liệu TV3 nào chặn bảng D0/D1."
                if dbg["tv3_same"] else f"- TV3: đối chiếu bảng x64dbg TV4 dùng ({tv4_ref(TV4_DEBUGGER)}) với bản của TV3 (mục 5.3).")
    todo.append(f"- TV2: khi {g3['pr']} có head mới, cập nhật `rev` trong `TV4_G3`, chạy lại `python scripts/run_week8_eval.py --g3 --out-root <thư mục tạm>` của TV4 trong worktree tách tại head đó, "
                "cập nhật `TV4_G3_REPLAY`, rồi chạy generator. Khi PR vào `dev` và `TV2` merge `dev`, generator tự đọc bản trong cây.")
    week7 = ([f"- `frozen_artifacts_sha256`: {len(frozen) - len(frozen_bad)}/{len(frozen)} tệp khớp nội dung trong repo (thử working tree, bản commit LF và bản CRLF). "
              f"Không khớp: {', '.join(f'`{p}`' for p in frozen_bad)}. "
              f"{len(frozen_bad) - len(changed_after)}/{len(frozen_bad)} tệp không khớp không đổi kể từ commit freeze `{freeze_commit}`, nên hash có thể đã được tính trên một nội dung khác bản đã commit. "
              "TV2 không kết luận nội dung nào đúng; cần TV4 giải thích hoặc tính lại."] if frozen_bad else
             [f"- `frozen_artifacts_sha256`: {len(frozen)}/{len(frozen)} tệp khớp nội dung trong repo (bản ở commit `{freeze_commit}`)."
              + (f" `frozen_at_utc` = `{freeze['frozen_at_utc']}`, sau lượt test ngày 11/12/2026, nên bản này không chứng minh cấu hình được khóa trước test." if freeze.get("frozen_at_utc") else "")])
    out = ["# Đối chiếu D1 của TV4 với đầu vào static của TV2", "",
           "TV2 chỉ đọc mã, cấu hình và kết quả TV4 đã commit, và chỉ chạy các hàm D1 của TV4 trong bộ nhớ trên đầu vào của TV2 và các bảng dynamic đã commit. Không tệp nào của TV4 bị sửa.", "",
           "## 1. Tệp đã đọc", "",
           table(["Tệp", "Commit cuối", "SHA-256 working tree"], [(f"`{p}`", last_commit(p), sha256((ROOT / p).read_bytes())[:16] + "…")
                                                                  for p in (D1_CODE, D1_CONFIG, TV4_FREEZE, TV4_SPLIT, TV4_TRUTH)]), "",
           f"`{D1_CODE}` và `{D1_CONFIG}` trong `HEAD` {'giống' if code_same else '**khác**'} bản ở {g3['label']}. Kết quả D1 ở mục 4 và bảng x64dbg ở mục 5.3 {g3['read'].replace('đọc', 'được đọc', 1)}.", "",
           "## 2. Các câu hỏi trong `tv2/G2-TV2-03/D1-HANDOFF.md`", "",
           table(["Câu hỏi", "TV4 chốt", "Đối chiếu"], handoff), "",
           "## 3. Nhánh static của D1 chạy trên đầu vào TV2", "",
           f"SR-R1 của TV2 bắt buộc {len(required_sr)} quan hệ ở mức `verified`: {', '.join(f'`{f}`' for f in required_sr)}. "
           f"Nhánh static của D1 bắt buộc {len(rules['required_chain_fields'])} trường ≥ {rules['min_chain_score']}, thêm `resolve_to_pointer_use`, và chỉ đòi 1.0 ở {', '.join(f'`{f}`' for f in rules['strict_core_fields'])}. "
           "Vì vậy một mẫu resolve xong mà không dùng con trỏ sẽ dương theo SR-R1 nhưng âm theo D1, còn mức `heuristic` (0.5) được D1 chấp nhận ở các trường không thuộc lõi.", "",
           table(["Mẫu", "Tập", "SR-R1 (TV2)", "Nhánh static D1", "→ dùng con trỏ", "Duyệt export", "→ chọn tên", "Cùng kết luận"], body), "",
           f"Trên bộ chung, {same}/{len(body)} mẫu cùng kết luận nhị phân. E1 qua được nhánh static của D1 vì `resolve_to_pointer_use` = 0.5 (heuristic), đúng bằng ngưỡng.", "",
           "## 4. Kết quả D1 TV4 đã commit", "",
           f"Nguồn: lượt chấm lại G3 của TV4 ở {g3['label']}, {g3['read']}: {tv4_ref(TV4_DEV_EVAL + '/d1-out/d1/')}, {tv4_ref(TV4_EVAL['test'] + '/d1-out/d1/')}, {tv4_ref(TV4_EVAL['diagnostic'] + '/d1-out/d1/')}.", "",
           table(["Tập", "Trạng thái D1", "Số mẫu", "Tín hiệu"], d1_rows), "",
           f"- Lượt G3 dùng `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` của TV2, bảng Procmon 13 mẫu của TV3 (mục 5.2) và bảng x64dbg (mục 5.3): "
           f"{d1_total - d1_failed}/{d1_total} mẫu có kết luận, {d1_failed} mẫu `analysis_failed`.",
           "- Các lượt D1 trước đó đều trả `analysis_failed` 13/13: lượt dev đầu vì bảng TV3 khi đó không có SHA-256 trùng bộ chung (mục 5.1); lượt dev ở PR #16 vì Procmon chỉ ghi `api_resolution_status=not_measured`; "
           "lượt test, diagnostic ngày 11/12/2026 vì còn thiếu đầu vào static (`missing_static_input` 8/8). Các lượt đó còn trong lịch sử Git của các thư mục `d1-out/`.", "",
           "## 5. Telemetry của TV3", "",
           "### 5.1. Bảng có trong nhánh `TV2`", "",
           table(["Tệp", "Commit cuối", "Dòng", "Cột SHA-256", "SHA-256 trùng bộ chung", "Build"], tv3), "",
           "Đây là các bảng lịch sử, thu trên binary khác bộ chung. Kết luận \"0 SHA-256 trùng\" chỉ đúng cho các bảng này.", "",
           "### 5.2. Bảng 13 mẫu trong các PR của TV3", "",
           "TV3 nêu PR #7 (`3e38ac8`) và PR #8 (`82b0509`) khi review PR #17 ngày 12/12/2026. TV2 không gộp riêng nhánh PR nào của TV3 vào `TV2`, để PR #17 không mang thêm tệp TV3 chưa được review. "
           "PR đã vào `dev` và `TV2` (qua merge `dev`) được đọc trong cây; PR còn mở được đọc tại head ghi dưới đây bằng `git show`. Trạng thái merge tính từ `origin/dev` và `HEAD` trên máy này.", "",
           table(["PR, nhánh", "Trạng thái merge", "Commit", "Tệp đã đọc", "Dòng", "SHA-256 trùng bộ chung", "Batch", "Build", "Trạng thái thu"], tv3_pr), "",
           "### 5.3. Bảng x64dbg D1 dùng", "",
           f"{tv4_ref(TV4_DEBUGGER)} ở {g3['label']}, {g3['read']}. TV4 lập bảng này từ 39 log x64dbg của TV3 và ghi phần đối soát ở {tv4_ref(TV4_LOG_REVIEW)}. "
           "Đường dẫn `runs/...` trong bảng trỏ vào gói của TV3 ngoài Git; TV2 không đọc log gốc, các số dưới đây chỉ là đọc bảng.", "",
           table(["Mục", "Giá trị"], dbg_rows) if dbg_rows else "Chưa đọc được bảng.", "",
           "### 5.4. D1 chạy thử trên cùng đầu vào", "",
           f"TV2 gọi các hàm của TV4 (`evaluate_static`, `aggregate_dynamic_runs`, `fuse_d1`) trong bộ nhớ với `{D1_CONFIG}`, đầu vào static `d1-input-*` (cùng nội dung với bản ghi sinh từ run chính thức) và ba bộ dữ liệu động: "
           "(a) chỉ bảng Procmon ở mục 5.2; (b) Procmon và bảng x64dbg ở mục 5.3, như lượt G3 của TV4; (c) như (b), nhưng các lượt TV4 đổi trạng thái sau khi đối soát log giữ trạng thái thu ban đầu. "
           "Đây là lượt chạy thử của TV2, không thay lượt chạy tích hợp của TV4.", "",
           table(["Mẫu", "Tập", "SHA-256", "Lượt Procmon / x64dbg", "Nhánh static D1", "Nhánh dynamic D1 (b)", "D1 (b)", "D1 TV4 đã commit", "Trùng", "D1 (a)", "D1 (c)"], trial)
           if trial else "Chưa chạy được vì chưa đọc được bảng dynamic ở mục 5.2.", "",
           *([f"Kết quả: (b) {counts(trial_status)}; trùng D1 TV4 đã commit ở {trial_same}/{len(trial)} mẫu. (a) {counts(variant_status['procmon'])}."
              + (f" (c) {counts(variant_status['first_status'])}" + (f"; `analysis_failed` ở {', '.join(first_failed)}." if first_failed else ".") if variant_status["first_status"] else "")]
             if trial else []), "",
           "### 5.5. Kết luận về telemetry", "",
           f"- Procmon: {tv3_pr_summary()}.",
           f"- x64dbg: {tv4_debugger_summary()}.",
           f"- D1 cần ít nhất {min_runs} lượt hợp lệ cho mỗi mẫu, và `allow_static_fallback_when_dynamic_missing` = `{str(fallback).lower()}` nên không quay về kết luận static khi thiếu dữ liệu động. "
           "Khi dữ liệu động hợp lệ nhưng không thấy resolve (E1, E2), D1 kết luận theo nhánh static.",
           *([f"- Độ phủ của D1 phụ thuộc đợt đối soát log: nếu {len(dbg['changed'])} lượt giữ trạng thái ban đầu, D1 trả `analysis_failed` ở {len(first_failed)}/{len(trial)} mẫu (cột (c))."] if dbg["changed"] and trial else []),
           "- `analysis_failed` nghĩa là thiếu dữ liệu, không phải âm tính. Không tính các mẫu này là `not_detected` hay TN.", "",
           "## 6. Freeze của TV4", "",
           f"### 6.1. Bản tuần 7 (`{TV4_FREEZE}`, trong cây)", "",
           f"- `tv2_lock_ref` = `{lock_ref}`: {'giống' if lock_same else '**khác**'} `{ref_path}` hiện tại.",
           f"- `shared_binaries_sha256`: {bins_ok}/{len(bins)} SHA-256 khớp manifest của TV2.",
           *week7, "",
           f"### 6.2. Freeze G3 ({tv4_ref(TV4_G3_FREEZE)})", "",
           *(g3_lines or [f"Chưa đọc được ở {g3['label']}."]), "",
           "## 7. Việc còn lại", "", *todo]
    write(D1_CHECK_DOC, "\n".join(out))


GUI_RESULT = ROOT / "artifacts" / "ghidra" / BUILD / "gui-capture-result.json"
GUI_PROJECT = ROOT / "artifacts" / "ghidra" / BUILD / "projects"
GUI_RUN = "12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7)"
GUI_SHEETS = "Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026)"
# Images TV2 opened on 12/12/2026 and compared with their sheet. Key: file name -> (SHA-256 prefix of the
# image that was read, what TV2 saw). A replaced image no longer matches and is reported as "cần đọc lại".
GUI_SEEN = {
    "B1-imports.png": ("37EF3006EF05D13D", "KERNEL32.DLL có CloseHandle, CreateFileW, WriteFile; không có LoadLibraryW, GetProcAddress"),
    "B1-strings.png": ("7EC5EA9FE7ABC5B7", "Bảng đủ dòng tới `ff00001268`: CreateFileW `1400029fa`, WriteFile `140002a08`, CloseHandle `140002a14`. "
                       "Bảng không có cột tham chiếu, nên ảnh không tự cho thấy các chuỗi này không được mã tham chiếu; điều đó lấy từ "
                       "`evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv` (cột tham chiếu trống)"),
    "B1-calls.png": ("B978B15FC2F557C1", "Dòng `[TV2]` tại `140001048 CALL qword ptr [->KERNEL32.DLL::CreateFileW]`; Decompiler `FUN_140001000` có "
                     "`CreateFileW(u_marker_txt_140003000, …)`. Hai lời gọi WriteFile, CloseHandle nằm dưới khung nhìn"),
    "B2-imports.png": ("858910ED9C42EE76", "KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle"),
    "B2-strings.png": ("97123CC7D93DB04B", "Bảng đủ dòng tới `ff00001268`: CreateFileW `140003038`, WriteFile `140003048`, CloseHandle `140003058`"),
    "B2-calls.png": ("48D181FEE6DE260C", "`LEA param_2,[s_CreateFileW_140003038]` tại `140001058` rồi `CALL [->GetProcAddress]` tại `140001064` có dòng `[TV2]`; "
                     "Decompiler có `LoadLibraryW(u_kernel32_dll_140003000)` và ba `GetProcAddress(hModule, s_…)` cho CreateFileW, WriteFile, CloseHandle"),
    "P1-D0-C1-imports.png": ("EDEC1B608F32CD18", "KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle"),
    "P1-1-hash-loop.png": ("6C066980C27FB15B", "Dòng `[TV2] h = h * 33` tại `140001026 IMUL EAX,…,0x21`, `[TV2] h = h + byte` tại `140001032 ADD`; "
                           "Decompiler `FUN_140001000`: `local_18 = 0x1505`, vòng `local_18 = local_18 * 0x21 + (uint)*local_10`"),
    "P1-2-export-hash-compare.png": ("538673908206C3BD", "Dòng `[TV2][3]` tại `1400012dd CALL FUN_140001000`, `[TV2][4]` tại `1400012e2 CMP`; "
                                     "Decompiler `FUN_1400010b0`: `_Buf = … param_1 + …`, `iVar3 = FUN_140001000(_Buf)`, `if (iVar3 == param_2)`, `*param_3 = _Buf`"),
    "P1-3-resolve.png": ("504354FC1F4B228E", "Dòng `[TV2][6]` tại `1400013a7 MOV param_2,[RSP+local_18]` và `1400013b1 CALL [->GetProcAddress]`; "
                         "Decompiler `FUN_140001360`: `uVar1 = FUN_1400010b0(…)`, `GetProcAddress(param_1, local_18[0])`"),
    "P1-4-pointer-use.png": ("3903A9E9BD88098B", "Dòng `[TV2][7]` tại `1400015b1 CALL qword ptr [RSP + local_60]`; Decompiler `FUN_1400013f0`: "
                             "`local_68 = (*local_28[0])(u_marker_txt_140004058, …)`. Lời gọi resolver `140001509` nằm ngoài khung nhìn; "
                             "quan hệ resolver → `local_28` ở `p1-evidence-chain.md`"),
    "P1-D0-C2-hash-loop.png": ("6927863E0E9D0161", "Bốn dòng `[TV2] D0-C2`: nạp byte `14000101f`, trộn IMUL `140001026`, kết hợp ADD `140001032`, "
                               "cạnh quay lui JMP `140001044`; Decompiler có vòng `local_18 * 0x21 + …`"),
    "P1-D0-C3-indirect-call.png": ("82005A1B347FE4D1", "Dòng `[TV2] D0-C3` tại `1400015b1 CALL qword ptr [RSP + local_60]`; Decompiler `(*local_28[0])(u_marker_txt_140004058, …)`"),
    "B3-name-table.png": ("1136CD5549B572EF", "`LEA RCX,[PTR_s_CreateFileW_140003240]`, rồi dòng `[TV2]` tại `140001161 CALL [->GetProcAddress]`; Decompiler "
                          "`FUN_1400010e0`: vòng `local_48 < 3` gọi `GetProcAddress(local_40, (&PTR_s_Create…)[…])`. Chú thích `0x1046` ở hàm khác, không có trong ảnh (phiếu cho phép)"),
    "B4-data-hash.png": ("DAA4AE23081DEDB0", "Dòng `[TV2]` tại `140001026 IMUL`; Decompiler `FUN_140001000`: seed `0x1505`, `local_18 * 0x21 + (uint)*local_10`"),
    "B4-static-imports.png": ("CA8DC365B8E1992B", "Dòng `[TV2]` tại `1400010b9 CALL [->KERNEL32.DLL::CreateFileW]`; Decompiler `FUN_140001060`: "
                              "`FUN_140001000((byte *)s_D08_LAB_MARKER…)`, `CreateFileW(u_marker_txt_140003038, …)`, `WriteFile(…)`"),
    "B6-export-strcmp.png": ("35140F694AA18480", "Dòng `[TV2]` tại `1400011ca CALL API-MS-WIN-CRT-STRING-L1-1-0.DLL::strcmp`; Decompiler `FUN_1400010e0`: "
                             "kiểm `0x5a4d`, duyệt tên export, `iVar3 = strcmp(_Str1, param_2)`"),
    "B6-resolve.png": ("2E320FD36EBFE8FB", "Dòng `[TV2]` tại `140001224 CALL [->GetProcAddress]`; Decompiler `FUN_1400011f0`: "
                       "`lpProcName = FUN_1400010e0(…)`, `GetProcAddress(param_1, lpProcName)`"),
    "B5-FP-D0-C1-imports.png": ("5EDED8E83163C5A0", "KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle"),
    "B5-FP-D0-C2-hash-loop.png": ("8AA26B00D136A5DD", "Dòng `[TV2]` tại `140001111 XOR` và `140001125 IMUL …,0x1000193`; Decompiler `FUN_1400010e0`: "
                                  "seed `0x811c9dc5`, `local_18 = (local_18 ^ *local_10) * 0x1000193`"),
    "B5-FP-D0-resolve-by-name.png": ("056F4C53976F432A", "`LEA RDX,[s_CreateFileW_140003070]`, dòng `[TV2]` tại `14000119e` và `1400011b5 CALL [->GetProcAddress]`; "
                                     "Decompiler `FUN_140001140`: `FUN_1400010e0(\"mode=marker;version=…\")`, `LoadLibraryW`, ba `GetProcAddress(hModule, s_…)`"),
    "B5-FP-D0-C3-indirect-call.png": ("AD737A24F476BC8E", "Dòng `[TV2] D0-C3` tại `140001046 CALL qword ptr [RSP + local_res8]`; Decompiler `FUN_140001000`: "
                                      "`(*(code *)param_1)(u_marker_txt_140003000, …)`"),
}


# Captions changed after the capture of 12/12/2026. The image keeps the old caption in its title band, so the page says so.
CAPTION_REVISED = {
    "B1-strings.png": ("Defined Strings: tên API thuộc bảng import, Ghidra không thấy mã nào tham chiếu các chuỗi này",
                       "Hiệu đính 13/12/2026 theo review TV1 trên PR #17. Câu cũ nói quá điều ảnh cho thấy: bảng trong ảnh không có cột tham chiếu. "
                       "Việc ba chuỗi không được mã tham chiếu lấy từ `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv` (cột `referenced_from_rva` trống). "
                       "Đọc bảng import của PE (không đọc từ ảnh): {hint_names}. Ảnh không chụp lại."),
}


def import_name_rvas(data, role, names):
    """RVA of the name inside each import's Hint/Name entry, read from the thunk the loader overwrites."""
    pe = PeFile.from_path(str(ROOT / data.manifest[role]["binary"]))
    found = {}
    for entry in pe.imports:
        if entry.name in names:
            thunk = struct.unpack("<Q", pe.read_rva(entry.iat_rva, 8))[0]
            found[entry.name] = (entry.dll, (thunk & 0x7FFFFFFF) + 2)
    return found


def b1_hint_names(data):
    strings = {r["value"]: int(r["rva"], 16) for r in ghidra_strings("B1")}
    found = import_name_rvas(data, "B1", FILE_APIS)
    parts = [f"{n} ở RVA {hx(found[n][1])} là tên trong mục Hint/Name của import {found[n][0]}"
             + ("" if strings.get(n) == found[n][1] else f" (**khác** RVA chuỗi Ghidra {hx(strings[n]) if n in strings else 'không có'})")
             for n in FILE_APIS if n in found]
    return "; ".join(parts) or "không thấy ba API trong bảng import"


def gui_shots():
    """Reads the shot list from the capture script itself, so names, RVAs and captions cannot drift."""
    spec = importlib.util.spec_from_file_location("tv2_gui_capture", ROOT / "scripts" / "ghidra" / "tv2_gui_capture.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [(program.removesuffix(".exe"), shot) for program, shots in module.SHOTS.items() for shot in shots]


def gui_images(data):
    """Writes gui-images.md in each evidence folder that has captures. Returns {folder: all images present and read}."""
    result = load(GUI_RESULT) if GUI_RESULT.is_file() else {"exit": "không có tệp", "images": []}
    original = [p.stat().st_mtime for p in GUI_PROJECT.rglob("*") if p.is_file()] if GUI_PROJECT.is_dir() else []
    touched = (datetime.fromtimestamp(max(original), timezone(timedelta(hours=7))).strftime("%d/%m/%Y %H:%M") if original else "không đọc được")
    groups = {}
    for role, shot in gui_shots():
        groups.setdefault(shot["out"].rsplit("/images/", 1)[0], []).append((role, shot))
    where = {"imports": "Symbol Tree > Imports", "strings": "Defined Strings"}
    status = {}
    for folder, shots in groups.items():
        table_rows, figures, ok = [], [], True
        for role, shot in shots:
            path, name = ROOT / shot["out"], Path(shot["out"]).name
            want, seen = GUI_SEEN.get(name, ("", ""))
            if path.is_file():
                digest = sha256(path.read_bytes())
                when = datetime.fromtimestamp(path.stat().st_mtime, timezone(timedelta(hours=7))).strftime("%d/%m %H:%M:%S")
                read = bool(want) and digest.startswith(want)
                cell, check = f"[`{name}`](images/{name})", seen if read else "Ảnh khác bản TV2 đã đọc: cần đọc lại"
                revised = []
                if name in CAPTION_REVISED:
                    old, note = CAPTION_REVISED[name]
                    revised = [f"Dải tiêu đề trong ảnh còn chú thích cũ: \"{old}\". " + note.format(hint_names=b1_hint_names(data)), ""]
                figures += [f"### {name}", "", shot["note"] + ".", "", *revised, f"![{shot['note']}](images/{name})", ""]
            else:
                digest, when, read, cell, check = "—", "—", False, f"`{name}`", "Chưa có ảnh"
            ok = ok and read
            caption = shot["note"] + (" (chú thích hiệu đính 13/12/2026; dải tiêu đề trong ảnh còn câu cũ, xem mục Ảnh)" if name in CAPTION_REVISED else "")
            table_rows.append((cell, role, data.manifest[role]["sha256"][:8], where.get(shot["type"], f"RVA {hx(shot.get('rva', 0))}"),
                               caption, digest[:16], when, check))
        status[folder] = ok
        task = Path(folder).name
        text = [f"# Ảnh GUI Ghidra của {task}", "",
                f"- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, {GUI_RUN}. `artifacts/ghidra/{BUILD}/gui-capture-result.json` "
                f"(không có trong Git) ghi exit `{result['exit']}` và {len(result['images'])} ảnh.",
                "- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, "
                "rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. "
                "Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.",
                "- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. "
                "Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.",
                f"- Project gốc `artifacts/ghidra/{BUILD}/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa {touched}.",
                f"- TV2 đã mở từng ảnh, so với phiếu của nó ở {GUI_SHEETS} và so SHA-256 mẫu trên dải tiêu đề với manifest. "
                "Cột \"TV2 đọc được\" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi \"cần đọc lại\".", "",
                table(["Ảnh", "Mẫu", "SHA-256 mẫu", "Vị trí", "Ảnh chứng minh", "SHA-256 ảnh", "Giờ lưu (UTC+7)", "TV2 đọc được"], table_rows), "",
                "## Ảnh", "", *(figures or ["Chưa có ảnh nào."])]
        write(f"{folder}/gui-images.md", "\n".join(text))
    return status


TV4_DOCS_FILE = "tv2/G3-TV2-03/tv4-docs-review.md"
TV4_REPORT, TV4_DEMO, TV4_SLIDES = "docs/final-report-draft.md", "docs/demo-script-10min.md", "docs/presentation-slides-outline.md"
TV4_CHECKLIST, TV4_SHA_LIST = "evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md", "evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt"
TV4_SUMMARY = "evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md"
TV2_PR = f"PR #17 (`TV2` → `dev`, merge ở `{TV2_PR17_MERGE}` ngày 14/12/2026)"


TV4_DOCS_BASE = "870e8c5"  # `dev` on 15/12/2026: the TV4 text behind the 12 findings TV2 sent to TV4


def line_of(path, snippet, ref=None):
    """`path:line` of the first line holding snippet, in the work tree or in commit `ref`; None when absent."""
    if ref:
        text = git_out("show", f"{ref}:{path}").decode("utf-8-sig")
    else:
        target = ROOT / path
        text = target.read_text(encoding="utf-8-sig") if target.is_file() else ""
    for number, line in enumerate(text.splitlines(), 1):
        if snippet in line:
            return f"`{path}:{number}`"
    return None


def tv4_sha_list(ref=None):
    """TV4's final SHA-256 list at `ref` (default: the PR #22 source). Text files are checked against the bytes Git stores
    at the same commit (as stored, LF, CRLF); binaries are reference hashes and are compared with the TV2 manifest."""
    ref = ref or tv4_g3()["ref"]
    text = tv4_text(TV4_SHA_LIST, ref)
    split = re.search(r"(?im)^#?\s*shared\b.*$", text)
    files_part, bin_part = (text[:split.start()], text[split.end():]) if split else (text, "")
    same, differ = [], []
    for want, name in re.findall(r"^([0-9A-Fa-f]{64})\s+\*?(\S+)\s*$", files_part, flags=re.M):
        raw = git_out("show", f"{ref}:{name}")
        lf = raw.replace(b"\r\n", b"\n")
        (same if raw and want.upper() in {sha256(raw), sha256(lf), sha256(lf.replace(b"\n", b"\r\n"))} else differ).append(name)
    return same, differ, {s.upper() for s in re.findall(r"\b([0-9A-Fa-f]{64})\b", bin_part)}


def finding_state(old_now, fixes, extra=True):
    """Result of one finding on the new text: old text gone and every fix present → fixed."""
    if any(old_now):
        return "**Chưa sửa**"
    return "Đã sửa" if all(fixes) and extra else "Cần đọc lại"


def tv4_docs_review(data):
    """Re-reviews TV4's final docs at the PR #22 source: recomputed matches, a fix check for each of the 12 findings sent
    on 15/12/2026, new notes, and the 15/12 table kept as history (located in `dev` at TV4_DOCS_BASE)."""
    g3 = tv4_g3()
    ref = g3["ref"]
    report, demo, readme = tv4_text(TV4_REPORT), tv4_text(TV4_DEMO), tv4_text("README.md")
    verdict = lambda ok: "Khớp" if ok else "**Không khớp**"
    short = lambda role: role.replace("TV2C-", "")
    at = lambda path, snippet: line_of(path, snippet, ref)
    close = lambda cell, value: (cell_number(cell) is None) == (value is None) and (value is None or abs(cell_number(cell) - value) < 0.0005)
    found = list(tv4_g3_rows())
    tv4_counts = lambda split, mode: confusion([r for r in found if r["split"] == split and r["mode"] == mode])
    matches = []
    # 1. Test metrics in the report: D0, SR-R1 from the official TV2 run; D1 from TV4's table, recomputed and re-run by TV2.
    test = data.official_metrics["test"]["detectors"]
    for det, name in (("d0", "D0"), ("static-only", "SR-R1"), ("d1", "D1")):
        if det == "d1":
            c = tv4_counts("test", "d1")
            source = "bảng TV4; TV2 tính lại và chạy lại D1, mục 7 của `tv2/G3-TV2-02/static-detector-report.md`"
        else:
            c = {k: test[det]["counts"][k] for k in ("TP", "TN", "FP", "FN")}
            source = f"`{data.rel_path(data.official['test'])}/metrics.json`"
        p, r, f1, fpr = rates(c)
        cells = md_row(report, name)
        ok = bool(cells) and len(cells) >= 9 and cells[1:5] == [str(c[k]) for k in ("TP", "TN", "FP", "FN")] \
            and all(close(x, v) for x, v in zip(cells[5:9], (p, r, f1, fpr)))
        matches.append((f"Metric {name} trên test", at(TV4_REPORT, f"| {name} |") or "không thấy",
                        f"TP={c['TP']} TN={c['TN']} FP={c['FP']} FN={c['FN']}, P={rate_text(p)} R={rate_text(r)} F1={rate_text(f1)} FPR={rate_text(fpr)} ({source})",
                        verdict(ok)))
    # 2. Split membership (table rows such as `| dev | B1–B4, P1 |`).
    for split in OFFICIAL_SPLITS:
        roles = {short(r["role"]) for r in data.official_results[split]}
        cells = md_row(report, split)
        matches.append((f"Tập `{split}`", at(TV4_REPORT, f"| {split} |") or "không thấy", ", ".join(sorted(roles)),
                        verdict(bool(cells) and len(cells) > 1 and expand_roles(cells[1]) == roles)))
    # 3. Diagnostic, B5 and the x64dbg counts.
    diag = data.official_metrics["diagnostic"]["detectors"]
    n_diag = len({r["sample_id"] for r in data.official_results["diagnostic"]})
    d1_diag = tv4_counts("diagnostic", "d1")
    e_said = "Trên E1/E2, D0, SR-R1 và D1 đều TP"
    matches.append(("E1/E2 là TP của D0, SR-R1, D1", at(TV4_REPORT, e_said) or "không thấy",
                    f"D0 TP={diag['d0']['counts']['TP']}/{n_diag}, SR-R1 TP={diag['static-only']['counts']['TP']}/{n_diag} (run TV2); D1 TP={d1_diag['TP']}/{n_diag} (bảng TV4)",
                    verdict(e_said in report and diag["d0"]["counts"]["TP"] == diag["static-only"]["counts"]["TP"] == d1_diag["TP"] == n_diag)))
    b5 = {r["detector"]: r["outcome"] for r in data.official_results["test"] if r["role"] == "TV2C-B5"}
    b5_d1 = next((r["outcome"] for r in found if r["mode"] == "d1" and r["sample_id"] == data.manifest["TV2C-B5"]["sample_id"]), None)
    matches.append(("FP của D0 trên B5; D1 phân loại đúng", at(TV4_REPORT, "D0 báo nhầm B5") or "không thấy",
                    f"TV2C-B5: D0 {b5.get('D0')}, SR-R1 {b5.get('STATIC-ONLY')} (`evidence/G3/TV2/G3-TV2-01/error-analysis.md`); D1 {b5_d1} (bảng TV4)",
                    verdict("D0 báo nhầm B5" in report and b5.get("D0") == "FP" and b5.get("STATIC-ONLY") == "TN" and b5_d1 == "TN")))
    dbg = tv4_debugger()
    if dbg["rows"]:
        linked = dbg["indirect"].get("true", 0)
        said = f"Có {linked} lượt ghi nhận ít nhất một liên kết và {len(dbg['rows']) - linked} lượt không thấy liên kết"
        matches.append(("Số lượt x64dbg có liên kết", at(TV4_REPORT, said) or "không thấy",
                        f"{tv4_ref(TV4_DEBUGGER)}: `indirect_call_status` {counts_text(dbg['indirect'])}; `resolution_status` {counts_text(dbg['resolution'])}",
                        verdict(said in report and dbg["resolution"].get("observed", 0) == linked)))
    # 4. Samples, binaries, package, compiler.
    manifest4 = {r["role"]: r for r in tv4_csv(TV4_MANIFEST)}
    controls = [manifest4[k] for k in ("B3", "B4", "B5", "B6") if k in manifest4]
    accepted = [r["role"] for r in controls if r["record_status"] == "accepted_control"]
    same_sha = sum(r["sha256"].upper() == data.manifest["TV2C-" + r["role"]]["sha256"].upper() for r in controls)
    matches.append(("B3–B6 là đối chứng chính thức", at(TV4_REPORT, "`accepted_control`") or f"`{TV4_MANIFEST}`",
                    f"{tv4_ref(TV4_MANIFEST)}: `record_status=accepted_control` ở {len(accepted)}/4 mẫu ({', '.join(accepted) or 'không'}); SHA-256 trùng manifest TV2 {same_sha}/4",
                    verdict(len(accepted) == 4 and same_sha == 4)))
    same, differ, shas = tv4_sha_list()
    want_shas = {r["sha256"].upper() for r in data.manifest.values() if r["split"] != "probe"}
    matches.append(("SHA-256 13 binary", f"`{TV4_SHA_LIST}`", f"{len(shas & want_shas)}/{len(want_shas)} trùng manifest TV2", verdict(shas == want_shas)))
    matches.append(("SHA-256 tệp văn bản trong danh sách cuối", f"`{TV4_SHA_LIST}`",
                    f"{len(same)}/{len(same) + len(differ)} tệp khớp byte Git lưu ở cùng commit" + (f"; không khớp: {', '.join(f'`{n}`' for n in differ)}" if differ else ""),
                    verdict(bool(same) and not differ)))
    freeze_text = tv4_text(TV4_G3_FREEZE)
    freeze_bad = None
    if freeze_text.strip():
        arts = json.loads(freeze_text)["frozen_artifacts_sha256"]
        freeze_bad = [p for p, h in arts.items() if sha256(git_out("show", f"{ref}:{p}")) != h.upper()]
        matches.append(("Freeze G3", at(TV4_REPORT, "[Freeze G3]") or f"{tv4_ref(TV4_G3_FREEZE)}",
                        f"{len(arts) - len(freeze_bad)}/{len(arts)} tệp trong {tv4_ref(TV4_G3_FREEZE)} khớp byte Git lưu ở cùng commit (mục 6.2 của `{D1_CHECK_DOC}`)",
                        verdict(not freeze_bad)))
    zip_sha = sha256(HANDOFF_ZIP.read_bytes()) if HANDOFF_ZIP.is_file() else None
    matches.append(("SHA-256 gói ZIP bộ binary", at("README.md", "tv2-binaries-") or "không thấy",
                    f"`{zip_sha[:16]}…` (tệp ở `artifacts/handoff/`)" if zip_sha else "Máy này không có gói ZIP",
                    verdict(zip_sha in readme) if zip_sha else "Không kiểm được"))
    compiler = re.search(r"cl\.exe (\d+\.\d+\.\d+\.\d+)", (ROOT / f"evidence/TV2-shared/build/{BUILD}/build-manifest.json").read_text(encoding="utf-8")).group(1)
    matches.append(("Phiên bản MSVC", at(TV4_REPORT, "cl.exe") or "không thấy", f"`cl.exe {compiler}` (build manifest)", verdict(f"cl.exe {compiler}" in report)))
    p1_imports = {r["symbol"] for r in rows(EXPORT / "P1" / "imports.csv")}
    matches.append(("Bảng import của P1 không có API ghi file", at(TV4_DEMO, "Bảng import P1") or "không thấy",
                    f"P1 không import {', '.join(FILE_APIS)}: {not (p1_imports & set(FILE_APIS))} (ảnh `P1-D0-C1-imports.png`)",
                    verdict("không có ba API ghi file" in demo and not (p1_imports & set(FILE_APIS)))))
    replay_rev = "9b7ac87"
    if g3["have"] and replay_rev in report:
        changed = [p for p in git_out("diff", "--name-only", replay_rev, g3["rev"]).decode().split() if not p.endswith(".md") and not p.startswith("ui/")]
        inputs = [p for p in changed if p.startswith(("scripts/", "detectors/", "configs/", "evaluation/", "schemas/")) or "/d1-input-" in p or "/tv3-input/" in p or "/runs/" in p]
        matches.append((f"Tái lập của TV3 ở `{replay_rev}` dùng được cho `{g3['rev']}`", at(TV4_REPORT, replay_rev) or "không thấy",
                        f"Giữa hai commit, ngoài tệp `.md` và `ui/`, chỉ đổi: {', '.join(f'`{p}`' for p in changed) or 'không tệp nào'}. TV2 chạy lại ở `{g3['rev']}`: mục 7 của báo cáo static",
                        verdict(not inputs)))
    # Findings sent on 15/12/2026: where each was in `dev` then, and whether the PR #22 text fixes it.
    sr_conditions = len(load(CFG / "static-only.json")["conditions"])
    images_at = git_out("ls-tree", "-r", "--name-only", "3c87301", "--", "evidence/G1/TV2/G1-TV2-03/images").decode().split()
    added = git_out("log", "--diff-filter=A", "--format=%h", "-1", "--", "evidence/G1/TV2/G1-TV2-03/images/P1-1-hash-loop.png").decode().strip()
    negatives = sorted(short(r["role"]) for r in data.official_results["test"] if r["detector"] == "D0" and r["label"] == "negative")
    e2 = {r["detector"]: r["outcome"] for r in data.official_results["diagnostic"] if r["role"] == "E2"}
    _, base_differ, _ = tv4_sha_list(TV4_DOCS_BASE)
    base_total = len(tv4_sha_list(TV4_DOCS_BASE)[0]) + len(base_differ)
    findings = [
        ("Cần sửa", [(TV4_REPORT, "chuỗi 6 bước `SR-R1`"), (TV4_SLIDES, "6 mắt xích")],
         "Gọi SR-R1 là chuỗi 6 bước/6 mắt xích",
         f"SR-R1 bắt buộc {sr_conditions} quan hệ (duyệt tên export → hash → so sánh → chọn tên → resolve); dùng con trỏ được báo cáo nhưng không bắt buộc, vì ở E1 không có lời gọi nào nối được với địa chỉ resolve (`configs/tv2/static-only.json`)",
         "Ghi SR-R1 = 5 quan hệ bắt buộc. Chuỗi 6 bước vẫn đúng khi mô tả P1 trên Ghidra",
         [(TV4_REPORT, "yêu cầu năm quan hệ"), (TV4_SLIDES, "SR-R1 có năm quan hệ bắt buộc")], True),
        ("Cần sửa", [(TV4_CHECKLIST, "origin/TV2@3c87301")],
         "Dòng TV2: \"Ảnh Ghidra … Đạt\", trỏ `origin/TV2@3c87301`",
         f"Tại `3c87301` chưa có ảnh GUI ({'0 tệp' if not images_at else 'có ảnh'} trong `images/`); ảnh vào ở commit `{added}`, {TV2_PR}. TV2 còn chờ TV4 xác nhận B3–B6 và bảng D0/D1",
         f"Trỏ tới {TV2_PR}; ghi TV2 \"Đạt, còn 2 việc chờ TV3/TV4\"",
         [(TV4_CHECKLIST, "Ảnh Ghidra đã vào dev qua [PR #17]")], True),
        ("Cần ghi rõ", [("README.md", "Bộ phát hiện D1 (`d1`, `static-only`, `dynamic-only`)"), (TV4_REPORT, "Khớp nhánh tĩnh (JSON từng mẫu của TV2)")],
         "Gọi `static-only` là một chế độ của `d1_detector.py`; không nói nhánh static của D1 khác SR-R1",
         "Số liệu static-only chính thức lấy từ `per-sample.csv` của TV2 (SR-R1) qua `scripts/run_week8_eval.py`. Nhánh static của D1 bắt buộc thêm `resolve_to_pointer_use` và nhận mức `heuristic` ở trường ngoài lõi (mục 3 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`)",
         "Ghi static-only = SR-R1 của TV2; chế độ `static-only` của `d1_detector.py` là nhánh static của D1, khác SR-R1 ở hai điểm",
         [("README.md", "**Static-only chính thức là SR-R1 của TV2**"), (TV4_REPORT, "**Số liệu static-only chính thức dùng SR-R1 của TV2**")], True),
        ("Cần giải thích", [(TV4_REPORT, "Khóa cấu hình trước khi mở `test`")],
         "Dẫn bản freeze tuần 7 làm bằng chứng khóa cấu hình",
         f"Freeze tuần 7 bản `4130b20`: 7/11 hash không khớp nội dung đã commit. `{TV4_SHA_LIST}` ở `{TV4_DOCS_BASE}`: {len(base_differ)}/{base_total} tệp văn bản không khớp, kể cả khi đổi LF/CRLF: {', '.join(f'`{n}`' for n in base_differ)}",
         f"TV4 tính lại hoặc giải thích. Có thể dẫn thêm lock 1.0.1 của TV2 (commit `{load(CFG / 'locks' / 'lock-commits.json')[VERSION]['commit'][:7]}`), tạo trước khi chạy test",
         [(TV4_REPORT, "ở commit `1befa67` có trước lượt test 11/12/2026"), (TV4_REPORT, "ghi nhận bản chấm lại ngày 17/12 sau khi đã xem test")],
         freeze_bad == [] and not differ),
        ("Nên sửa", [(TV4_REPORT, "do telemetry TV3 hiện có chưa trùng SHA-256")],
         "Nguyên nhân `analysis_failed` của D1 chỉ ghi là thiếu telemetry",
         "Ở lượt D1 đó, test và diagnostic còn thiếu đầu vào static (`missing_static_input` 8/8, mục 4 của `d1-tv4-check.md`). TV2 đã giao `evidence/G2/TV2/G2-TV2-03/d1-input-test/` và `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/` ngày 11/12/2026",
         "Thêm nguyên nhân thứ hai; chạy lại D1 với `d1-input-*` khi có telemetry",
         [(TV4_REPORT, "thiếu JSON tĩnh trên test/diagnostic")], True),
        ("Nên sửa", [(TV4_DEMO, "20261209-091442-620-P1-1"), ("README.md", "20261209-091442-620-P1-1")],
         "Demo và README dùng hồ sơ P1 của lượt `20261209-091442-620-P1-1`",
         "Theo biên bản chốt R9, batch `20261209-091442-620` không dùng để nghiệm thu; batch được chấp nhận là `20261211-203259-830` (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`)",
         "Dùng lượt P1 của batch `20261211-203259-830`, hoặc ghi rõ lượt 09/12 chỉ để minh họa",
         [(TV4_DEMO, "`20261211-203259-830-P1-1`"), ("README.md", "20261211-203259-830-P1-1/run-metadata.json")], True),
        ("Nên sửa", [(TV4_DEMO, "Nhấn mạnh cải thiện từ `D0`")],
         "\"Cải thiện từ D0 (FPR=0.50) sang chuỗi quan hệ (FPR=0.00)\"",
         f"Test chỉ có {len(negatives)} mẫu âm ({', '.join(negatives)}): FPR 0,50 là 1/{len(negatives)} mẫu. Người viết rule biết source (mục 9 của `tv2/G3-TV2-02/static-detector-report.md`)",
         f"Nói rõ 1/{len(negatives)} mẫu âm và giới hạn tập nhỏ",
         [(TV4_DEMO, "FPR giảm từ 1/2 xuống 0/2"), (TV4_DEMO, "người viết rule biết mã nguồn")], True),
        ("Nên sửa", [(TV4_DEMO, "`E2` dừng sớm / `analysis_failed`")],
         "Gộp \"E2 dừng sớm\" với \"`analysis_failed` khi thiếu telemetry\" thành một giới hạn",
         f"E2 được phát hiện ở nhánh tĩnh (D0 {e2.get('D0')}, static-only {e2.get('STATIC-ONLY')}); `analysis_failed` là của D1/dynamic-only do thiếu telemetry API-resolution trên SHA-256 bộ chung",
         "Tách hai ý: E2 là mẫu chẩn đoán; `analysis_failed` là giới hạn dữ liệu động",
         [(TV4_DEMO, "E2 dừng sớm nhưng D0, SR-R1 và D1 vẫn là TP"), (TV4_DEMO, "Phân biệt với `analysis_failed` khi phép đo thiếu")], True),
        ("Nên sửa", [(TV4_REPORT, "từ `origin/TV2:evidence/G1/TV2/G1-TV2-03/`")],
         "Chỗ chèn ảnh [TV2] chỉ trỏ `evidence/G1/TV2/G1-TV2-03/`",
         "Ảnh B1/B2 ở `evidence/G1/TV2/G1-TV2-02/images/`, P1 ở `evidence/G1/TV2/G1-TV2-03/images/`, D0 ở `evidence/G2/TV2/G2-TV2-01/images/`, FP B5 ở `evidence/G3/TV2/G3-TV2-01/images/`; mỗi thư mục có `gui-images.md`",
         "Sửa đường dẫn; gợi ý `P1-2-export-hash-compare.png` và `B5-FP-D0-resolve-by-name.png` (đã chèn ở mục 8 báo cáo static TV2)",
         [(TV4_REPORT, "../evidence/G1/TV2/G1-TV2-02/images/"), (TV4_REPORT, "../evidence/G2/TV2/G2-TV2-01/images/"),
          (TV4_REPORT, "P1-2-export-hash-compare.png"), (TV4_REPORT, "B5-FP-D0-resolve-by-name.png")], True),
        ("Gợi ý", [(TV4_SLIDES, "compiler `/O2`"), (TV4_SUMMARY, "Các cờ tối ưu hóa mạnh (`/O2`")],
         "Nêu `/O2` là giới hạn ở dạng \"có thể làm gãy\"",
         "TV2 đã đo trên probe: MSVC `/O2` vẫn xác minh chuỗi ở P1, P3; GCC `-O2` có hai probe `partial` do hết ngân sách (mục 9 của báo cáo static TV2)",
         "Dẫn số liệu probe của TV2 thay cho phỏng đoán",
         [(TV4_SLIDES, "MSVC `/O2` vẫn xác minh được P1, P3"), (TV4_SUMMARY, "TV2 xác minh được chuỗi ở P1 và P3 trên MSVC `/O2`")], True),
        ("Gợi ý", [(TV4_REPORT, "**Bản chất kỹ thuật:**")],
         "Mô tả cơ chế của PoC (truyền tên cho `GetProcAddress`) như bản chất chung của API hashing",
         "Resolver tự tính địa chỉ qua AddressOfFunctions hoặc duyệt PEB chưa có mẫu thử (mục 10 của báo cáo static TV2); chính chương 5 của TV4 cũng xếp vào hướng mở rộng",
         "Viết \"Trong PoC của nhóm, …\" hoặc nêu cả biến thể không qua `GetProcAddress`",
         [(TV4_REPORT, "Trong PoC của nhóm,")], True),
        ("Gợi ý", [("README.md", "--static-dir <tv2_static_json_dir>")],
         "Bước 4 để trống thư mục static",
         "Đầu vào static của TV2: `evidence/G2/TV2/G2-TV2-03/d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/`",
         "Điền đường dẫn cụ thể",
         [("README.md", "`evidence/G2/TV2/G2-TV2-03/d1-input-dev/`")], True),
    ]
    rereview, history, states = [], [], Counter()
    for number, (level, places, said, tv2, ask, fixes, extra) in enumerate(findings, 1):
        before = [line_of(path, snippet, TV4_DOCS_BASE) for path, snippet in places]
        old_now = [at(path, snippet) for path, snippet in places]
        fixed_at = [at(path, snippet) for path, snippet in fixes]
        state = finding_state(old_now, fixed_at, extra)
        states[state] += 1
        before_cell = ", ".join(b or f"`{path}`: không thấy" for b, (path, _) in zip(before, places))
        fix_cell = "; ".join(f"{loc or f'`{path}`: không thấy'} \"{snippet}\"" for loc, (path, snippet) in zip(fixed_at, fixes))
        if number == 4:
            fix_cell += f"; freeze G3 {'khớp' if freeze_bad == [] else '**chưa khớp**'}, danh sách SHA-256 {'khớp' if not differ else '**chưa khớp**'} (mục 1)"
        rereview.append((f"T{number}", level, ask, before_cell, fix_cell, state))
        history.append((f"T{number}", level, before_cell, said, tv2, ask))
    # New notes from the re-review (not part of the 15/12 message).
    notes = []
    first_failed = getattr(data, "d1_first_failed", [])
    if dbg["changed"]:
        g3_readme = "evidence/G3/TV4/G3-TV4-01/README.md"
        said_before = line_of(g3_readme, "incomplete", ref)
        notes.append(("N1", "Nên ghi rõ", at(TV4_REPORT, "lượt được rà soát lại") or "không thấy",
                      f"Báo cáo nói {len(dbg['changed'])} lượt được rà soát lại"
                      + (f"; {said_before} ghi các lượt này trước đó là `incomplete`" if said_before else "")
                      + f". Chưa tài liệu nào nói độ phủ của D1 phụ thuộc vào đợt đối soát: nếu giữ trạng thái ban đầu, D1 trả `analysis_failed` ở "
                      f"{len(first_failed)}/{len(getattr(data, 'd1_trial', {})) or 13} mẫu ({', '.join(first_failed)}) (mục 5.4 của `{D1_CHECK_DOC}`)",
                      "Thêm một câu vào mục giới hạn của báo cáo, dẫn `evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md` của TV3"))
    d0d1_link = at(TV4_CHECKLIST, "bảng D0/D1")
    if d0d1_link:
        notes.append(("N2", "Gợi ý", d0d1_link,
                      "Dòng TV2 trỏ \"bảng D0/D1\" sang bảng của TV4. Bảng D0/D1 của TV2 (G3-TV2-02) nằm ở mục 7 của `tv2/G3-TV2-02/static-detector-report.md`, đọc cùng ba bảng `per-sample.csv`",
                      "Khi bản mới của báo cáo static TV2 vào `dev`, trỏ thêm tới mục 7"))
    conflicts = merge_conflicts("origin/dev", g3["rev"]) if g3["have"] and not g3["dev"] else ()
    listed = set(same) | set(differ)
    if conflicts:
        notes.append(("N3", "Cần làm trước khi merge", "—",
                      f"Thử merge `{g3['rev']}` với `origin/dev` hiện tại (`{git_out('rev-parse', '--short', 'origin/dev').decode().strip()}`): conflict ở {', '.join(f'`{p}`' for p in conflicts)}. "
                      + (f"{len(listed & set(conflicts))} tệp trong số này có trong `{TV4_SHA_LIST}`, nên checksum sẽ đổi sau khi giải conflict." if listed & set(conflicts) else ""),
                      "Gộp `dev`, giải conflict, sinh lại danh sách SHA-256 và freeze G3, rồi báo head mới để TV2 kiểm lại"))
    ok_count = sum(m[3] == "Khớp" for m in matches)
    levels = Counter(f[0] for f in findings)
    text = ["# Đối chiếu tài liệu cuối của TV4 với kết quả TV2", "",
            f"Phạm vi G3-TV2-03: \"liên kết minh chứng trong báo cáo\". Lượt re-review ngày {g3['asked']} theo đề nghị của TV4, trên {g3['label']}, {g3['read']}. Tệp đã đọc: `{TV4_REPORT}`, `{TV4_DEMO}`, `{TV4_SLIDES}`, `README.md`, "
            f"`{TV4_CHECKLIST}`, `{TV4_SHA_LIST}`, `{TV4_SUMMARY}`, {tv4_ref(TV4_G3_FREEZE)}. 12 điểm góp ý gửi TV4 được viết trên bản ở `dev` `{TV4_DOCS_BASE}` (15/12/2026). "
            "Sinh bởi `detectors/tv2/tv2report.py`; mỗi dòng \"Khớp\" và mỗi kết quả sửa được tính lại ở mọi lần chạy.", "",
            f"**Kết quả:** {ok_count}/{len(matches)} ý so được khớp kết quả TV2. 12 điểm góp ý: "
            + ", ".join(f"{n} {k.strip('*').lower()}" for k, n in states.most_common()) + "."
            + (f" {len(notes)} ghi chú mới (mục 3)." if notes else ""), "",
            "## 1. Những ý khớp", "", table(["Ý", f"Vị trí ở `{g3['rev']}`", "Kết quả TV2", "Đối chiếu"], matches), "",
            "## 2. Kết quả sửa 12 điểm góp ý", "",
            "\"Đã sửa\": đoạn cũ không còn và mọi đoạn sửa đều tìm thấy. Vị trí cũ tính trên bản ở `dev` mà TV2 đã đối chiếu.", "",
            table(["#", "Mức", "Đề nghị ngày 15/12/2026", f"Vị trí cũ (`dev` `{TV4_DOCS_BASE}`)", f"Bản ở `{g3['rev']}`", "Kết quả"], rereview), "",
            "## 3. Ghi chú mới khi re-review", "",
            table(["#", "Mức", "Vị trí", "Ghi chú", "Đề nghị"], notes) if notes else "Không có.", "",
            f"## 4. 12 điểm đã gửi ngày 15/12/2026 (bản ở `dev` `{TV4_DOCS_BASE}`)", "",
            f"Gồm {', '.join(f'{n} {k.lower()}' for k, n in levels.items())}. Bảng giữ nguyên nội dung đã gửi để đối chiếu.", "",
            table(["#", "Mức", "Vị trí", "TV4 viết", "Đối chiếu TV2", "Đề nghị"], history), "",
            "## 5. Ngoài phạm vi lần đối chiếu này", "",
            "- Chỗ chèn của TV1, TV3 trong báo cáo và phần runner của TV4.",
            f"- Dòng TV3 trong checklist nghiệm thu. Dữ liệu TV3 dùng cho D1 được kiểm ở mục 5 của `{D1_CHECK_DOC}`: Procmon, {tv3_pr_summary()}; x64dbg, {tv4_debugger_summary()}.",
            f"- Video demo dự phòng: {at(TV4_CHECKLIST, 'quay video dự phòng') or 'checklist TV4'} ghi còn chờ quay."]
    write(TV4_DOCS_FILE, "\n".join(text))


def d0_d1_section(data):
    """Section 7 of the static report and the D1 demo rows: TV4's three per-sample tables, checked against TV2's own runs
    (`official_split`) and TV2's in-memory D1 trial (`d1_check`), which must run first."""
    g3 = tv4_g3()
    found = list(tv4_g3_rows())
    if not found:
        return f"**Chưa lập được.** Chưa đọc được ba bảng `per-sample.csv` của TV4 ở {g3['label']}.", []
    role = {r["sample_id"]: r["role"] for s in OFFICIAL_SPLITS for r in data.official_results[s]}
    split_of = {r["sample_id"]: r["split"] for r in found}
    by = {(r["mode"], r["sample_id"]): r for r in found}
    ids = sorted(split_of, key=lambda sid: (OFFICIAL_SPLITS.index(split_of[sid]), role.get(sid, sid)))
    outcome = lambda mode, sid: by.get((mode, sid), {}).get("outcome")
    metric_rows = []
    for split in OFFICIAL_SPLITS:
        for mode, name in TV4_MODES:
            part = [r for r in found if r["split"] == split and r["mode"] == mode]
            c = confusion(part)
            metric_rows.append((split, name, f"{sum(c.values())}/{len(part)}", c["TP"], c["TN"], c["FP"], c["FN"], *(rate_text(v) for v in rates(c))))

    def cell(mode, sid):
        r = by.get((mode, sid))
        return "—" if not r else r["outcome"] if mode in ("d0", "static-only") else f"{r['outcome']} (`{r['predicted_status']}`)"

    per = [(role.get(sid, sid), split_of[sid], by[("d0", sid)]["ground_truth_label"] if ("d0", sid) in by else "—", *(cell(m, sid) for m, _ in TV4_MODES)) for sid in ids]
    agree, total, runs_ok, runs_total, _ = data.tv4_static_check
    trial = getattr(data, "d1_trial", {})
    d1_rows = {sid: r for (mode, sid), r in by.items() if mode == "d1"}
    trial_same = sum(trial.get(sid, {}).get("status") == r["predicted_status"] for sid, r in d1_rows.items())
    rep = TV4_G3_REPLAY
    replay = (f"- Tái lập toàn bộ: ngày {rep['date']}, TV2 chạy `python scripts/run_week8_eval.py --g3 --out-root <thư mục tạm>` của TV4 (Python {rep['python']}) trong một worktree tách tại `{rep['rev']}`: "
              f"{rep['rows'][0]}/{rep['rows'][1]} dòng theo mẫu và {rep['matrices'][0]}/{rep['matrices'][1]} ma trận nhầm lẫn (tập × chế độ) trùng bản TV4 đã commit. "
              "So theo tập, chế độ, mẫu, SHA-256, nhãn, trạng thái, kết luận nhị phân và TP/TN/FP/FN; bỏ qua thời gian đo và đường dẫn đầu ra."
              if rep["rev"] == g3["rev"] else f"- Tái lập toàn bộ: chưa chạy lại ở `{g3['rev']}` (lượt gần nhất ở `{rep['rev']}`, ngày {rep['date']}).")

    def why(sid):
        pred = getattr(data, "tv4_d1", {}).get(sid) or {}
        static = sorted({e["signal"] for e in pred.get("evidence", []) if e.get("source") == "static"})
        agg = pred.get("aggregation") or {}
        return (f"nhánh static `{'`, `'.join(static) or 'không có'}`; dynamic {agg.get('valid_runs', '?')} lượt hợp lệ trong {agg.get('total_runs_considered', '?')} lượt Procmon và x64dbg; "
                f"lý do D1 ghi: \"{pred.get('reason', '')}\"")

    d0_d1 = [sid for sid in ids if outcome("d0", sid) != outcome("d1", sid)]
    sr_d1 = sum(outcome("static-only", sid) == outcome("d1", sid) for sid in ids)
    positives = [sid for sid in ids if by.get(("d0", sid), {}).get("ground_truth_label") == "positive"]
    dyn_pos = {}
    for sid in positives:
        if ("dynamic-only", sid) in by:
            dyn_pos.setdefault(by[("dynamic-only", sid)]["predicted_status"], []).append(role.get(sid, sid))
    negatives_test = sorted(role.get(sid, sid) for sid in ids if split_of[sid] == "test" and by.get(("d0", sid), {}).get("ground_truth_label") == "negative")
    dbg = tv4_debugger()
    first_failed = getattr(data, "d1_first_failed", [])
    freeze_text = tv4_text(TV4_G3_FREEZE)
    timeline = json.loads(freeze_text).get("timeline") if freeze_text.strip() else None
    confirm = (ROOT / "evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md").is_file()
    preds = getattr(data, "tv4_d1", {})
    d1_version = next(iter(preds.values()))["detector"]["version"] if preds else "?"
    reading = [f"- D0 và D1 khác kết quả ở {len(d0_d1)}/{len(ids)} mẫu"
               + (": " + "; ".join(f"{role.get(sid, sid)} ({split_of[sid]}): D0 {outcome('d0', sid)}, D1 {outcome('d1', sid)} ({why(sid)})" for sid in d0_d1) if d0_d1 else "") + ".",
               f"- SR-R1 và D1 cùng kết quả ở {sr_d1}/{len(ids)} mẫu. Trên bộ này, thêm dữ liệu động không đổi F1 so với SR-R1.",
               f"- Dynamic-only không có dự đoán dương trên {len(positives)} mẫu dương: "
               + "; ".join(f"`{st}` ở {', '.join(sorted(rs))}" for st, rs in sorted(dyn_pos.items()))
               + ". `dynamic_resolution_observed` chỉ cho biết có resolve lúc chạy, không phân biệt tìm theo hash hay theo tên, nên được chấm là âm.",
               "- E1, E2 là TP của D0, SR-R1 và D1 vì cả ba dựa vào mã có trong binary; debugger không thấy resolve ở các lượt của hai mẫu này, nên dynamic-only trả `not_detected`."
               if all(outcome(m, sid) == "TP" for m in ("d0", "static-only", "d1") for sid in ids if split_of[sid] == "diagnostic") else
               "- Nhóm diagnostic: xem bảng từng mẫu."]
    limits = [f"- Không phải lượt chấm mù. Freeze G3 ghi: \"{timeline}\" (mục 6.2 của `{D1_CHECK_DOC}`). Lock 1.0.1 của D0 và SR-R1 có trước lượt test (commit `1befa67`)." if timeline else
              "- Lượt G3 chấm lại sau khi đã xem test.",
              f"- Test chỉ có {len(negatives_test)} mẫu âm ({', '.join(negatives_test)}), và người viết rule biết source mẫu."]
    if dbg["changed"]:
        limits.append(f"- Bảng x64dbg do TV4 lập từ log của TV3; log nằm ngoài Git và TV2 không đọc. {len(dbg['changed'])}/{len(dbg['review'])} lượt được đổi trạng thái thu sau khi đối soát log. "
                      f"Nếu giữ trạng thái ban đầu, D1 trả `analysis_failed` ở {len(first_failed)}/{len(trial) or len(ids)} mẫu"
                      + (f" ({', '.join(first_failed)})" if first_failed else "") + f" (mục 5.4 của `{D1_CHECK_DOC}`)."
                      + (" TV3 đã xác nhận các hiệu chỉnh này ở `evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md`." if confirm else ""))
    if not g3["merged"]:
        limits.append(f"- {g3['pr']} {g3['state']}. Các tệp cùng đường dẫn trong `TV2` hiện là lượt chấm cũ; bảng trên đọc theo `{g3['rev']}`.")
    text = "\n".join([
        f"Nguồn: ba bảng `per-sample.csv` của TV4 ở {g3['label']}, {g3['read']}: {tv4_ref(TV4_G3_TABLES['dev'])}, {tv4_ref(TV4_G3_TABLES['test'])}, {tv4_ref(TV4_G3_TABLES['diagnostic'])}. "
        f"TV4 chấm D1 v{d1_version} (`{D1_CONFIG}`) trên đầu vào static `d1-input-*` của TV2, bảng Procmon 13 mẫu của TV3 và bảng x64dbg {tv4_ref(TV4_DEBUGGER)}. "
        "Dòng D0 và SR-R1 là prediction của TV2 (cột `evidence_ref` trỏ về run ở mục 6). Chỉ evaluator của TV4 đọc nhãn.", "",
        "### Metric", "",
        table(["Tập", "Chế độ", "Chấm", "TP", "TN", "FP", "FN", "Precision", "Recall", "F1", "FPR"], metric_rows), "",
        "TV2 tính lại các số trên từ cột `outcome` của ba bảng. Dấu — là mẫu số bằng 0. Nhóm `diagnostic` báo riêng, không cộng vào test.", "",
        "### Từng mẫu", "",
        table(["Mẫu", "Tập", "Nhãn TV4", "D0", "SR-R1", "D1", "Dynamic-only"], per), "",
        "### Kiểm lại của TV2", "",
        f"- D0, SR-R1: {agree}/{total} dòng trùng TP/TN/FP/FN với `per-sample.csv` của TV2; `evidence_ref` trỏ tới {runs_ok}/{runs_total} run chính thức (`{OFFICIAL_DOC}`, mục 5).",
        f"- D1: TV2 gọi lại các hàm D1 của TV4 trong bộ nhớ trên cùng đầu vào: {trial_same}/{len(d1_rows)} mẫu cùng trạng thái với bảng TV4 (mục 5.4 của `{D1_CHECK_DOC}`).",
        replay, "",
        "### Đọc bảng", "", *reading, "",
        "### Giới hạn của bảng", "", *limits])
    demo = []
    for name, label in (("TV2C-B5", "D1 không lặp lại FP của D0"), ("P1", "D1 trên chuỗi đầy đủ")):
        sid = data.manifest[name]["sample_id"]
        pred = getattr(data, "tv4_d1", {}).get(sid)
        if not pred:
            continue
        runs_ = run_ids(pred, "runtime_resolve_and_indirect_call")
        demo.append((label, f"{name}, `{data.manifest[name]['sha256']}`",
                     f"{tv4_ref(f'{TV4_G3_DIRS[split_of[sid]]}/d1-out/d1/{sid}.json')} ({g3['pr']}); lượt x64dbg của TV3: {', '.join(f'`{r}`' for r in runs_) or 'không có'}",
                     f"D1 `{pred['status']}`: {why(sid)}"))
    return text, demo


def static_report(data, gui=None):
    metrics = [metric_row(s, name, item, data.official_results[s]) for s in OFFICIAL_SPLITS for name, item in data.official_metrics[s]["detectors"].items()]
    head = METRIC_HEAD
    compare = []
    for split in ("test", "diagnostic"):
        found = data.official_results[split]
        by = lambda role, det: next(r for r in found if r["role"] == role and r["detector"] == det)
        for role in sorted({r["role"] for r in found}):
            a, b = by(role, "D0"), by(role, "STATIC-ONLY")
            compare.append((role, split, a["sha256"][:16] + "…", a["label"], f"{a['verdict']} ({a['outcome']})", f"{b['verdict']} ({b['outcome']})"))
    run_test, run_dev, run_diag, run_probe = data.official["test"].name, data.official["dev"].name, data.official["diagnostic"].name, data.runs["probe"].name
    g3 = tv4_g3()
    d0_d1, d1_demo = d0_d1_section(data)
    d1_demo_rows = "".join(f"| {' | '.join(row)} |\n" for row in d1_demo)
    p1, b5 = data.manifest["P1"], data.manifest["TV2C-B5"]
    lock = load(CFG / "locks" / "rule-lock-1.0.1.json")
    lock_commit = load(CFG / "locks" / "lock-commits.json")[VERSION]["commit"]
    gui = gui or {}
    gui_ok = bool(gui) and all(gui.values())
    gaps = ([] if gui_ok else ["ảnh GUI Ghidra"]) + ([] if g3["merged"] else [f"{g3['pr']} của TV4, nguồn kết quả D1 ở mục 7 ({g3['state']})"])
    status = f"Trạng thái: **bản thảo**. Còn chờ {'; '.join(gaps)}." if gaps else "Trạng thái: **đủ nội dung**, chờ nhóm review."
    p1_dir, b5_dir = "evidence/G1/TV2/G1-TV2-03", "evidence/G3/TV2/G3-TV2-01"
    figures = (f"""
Ảnh GUI Ghidra có chú thích của hai ví dụ đầu. Dải tối phía trên mỗi ảnh do script ghép sau khi chụp; cách tạo ảnh và điều TV2 đọc được trong từng ảnh ở `{p1_dir}/gui-images.md` và `{b5_dir}/gui-images.md`.

![P1: tên export được hash rồi so với giá trị đích](../../{p1_dir}/images/P1-2-export-hash-compare.png)

![TV2C-B5: GetProcAddress nhận hằng chuỗi tên API, không lấy tên từ hash](../../{b5_dir}/images/B5-FP-D0-resolve-by-name.png)
""" if gui_ok else "\nẢnh GUI Ghidra cho hai ví dụ này chưa đủ hoặc chưa được TV2 đọc lại.\n")
    text = f"""# Báo cáo phần static detector

{status} Bộ binary và các mẫu `TV2C-*` do TV2 đề xuất, {TEAM_OK}. Kết quả chấm theo {OFFICIAL_OK}.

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
- **Static-only** (nhóm đồng ý: chỉ dùng static features TV2 giao cho D1, không dùng trace hay memory): cả năm quan hệ duyệt tên export, tên → hash, hash → so sánh, so sánh → chọn tên, tên → resolve phải được xác minh. Việc dùng con trỏ được báo cáo nhưng không bắt buộc, vì ở E1 không có lời gọi nào nối được với địa chỉ resolve (`rel.resolve_to_pointer_use` = `heuristic`, giá trị `false`) dù binary có đủ mã resolve.
- Danh sách đặc trưng ở [features.md](../G2-TV2-03/features.md). Lịch sử thay đổi ở [rule-changelog.md](../G2-TV2-03/rule-changelog.md).

## 5. Dữ liệu và quy trình

- Build `{BUILD}`, MSVC `/Od /MD`, là bộ binary chung của nhóm. Lúc build cây nguồn có thay đổi chưa commit; đối chiếu sau đó cho thấy cả 17 tệp source giống nội dung commit `dc9887b`. Provenance ở `evidence/TV2-shared/build/{BUILD}/build-manifest.json`.
- Split chính thức của TV4: dev gồm B1, B2, TV2C-B3, TV2C-B4, P1; test gồm TV2C-B5, TV2C-B6, P2–P5; `diagnostic` gồm E1, E2. E1, E2 có mã API hashing nhưng không tới hành vi ghi marker (log correctness của TV1: E1 exit 10, E2 exit 20, không marker), nên được báo riêng và không tính vào metric chính.
- Split tạm của TV2 ngày 18/11/2026 xếp E1, E2 vào test. Kết quả đó giữ trong `evidence/G3/TV2/G3-TV2-01/error-analysis.md`; nhãn hai bản trùng nhau ở cả 13 mẫu.
- Năm mẫu probe chỉ có ở TV2, dùng để quan sát compiler.
- Rule được khóa trước khi chạy test. Lock hiện tại `{lock['lock_version']}`, tạo lúc `{lock['created_at']}`, gồm checksum code, config, schema và manifest.
- Commit `{lock_commit[:7]}` do người dùng tạo chứa đúng các tệp của lock này; đã đối chiếu từng SHA-256.

## 6. Kết quả thực đo

Run: dev `{run_dev}`, test `{run_test}`, diagnostic `{run_diag}`, probe `{run_probe}`. So với lượt 1.0.1 ngày 18/11/2026, lượt chấm theo split chính thức có {data.official_check[0]}/{data.official_check[1]} features và {data.official_check[2]}/{data.official_check[3]} prediction giống hệt (`{OFFICIAL_DOC}`). Lock 1.0.0 và 1.0.1 cho cùng kết luận trên tập test.

{table(head, metrics)}

{MEDIAN_NOTE}

### Từng mẫu của test và diagnostic

{table(["Mẫu", "Tập", "SHA-256", "Nhãn TV4", "D0", "Static-only"], compare)}

Lý do và vị trí bằng chứng từng mẫu nằm trong `{data.rel_path(data.official['test'])}/per-sample.csv` và `{data.rel_path(data.official['diagnostic'])}/per-sample.csv`. Phân tích lỗi ở `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.

## 7. Bảng D0/D1

{d0_d1}

Đầu vào static cho D1 ở [D1-HANDOFF.md](../G2-TV2-03/D1-HANDOFF.md); đối chiếu chi tiết ở `{D1_CHECK_DOC}`.

## 8. Ví dụ demo theo kết quả thực đo

| Ví dụ | Binary | Run | Điều quan sát |
|---|---|---|---|
| Chuỗi đầy đủ | P1, `{p1['sha256']}` | `{run_dev}` | Cả D0 và static-only báo dương; chuỗi RVA ở `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md` |
| Báo động nhầm của D0 | TV2C-B5, `{b5['sha256']}` | `{run_test}` | D0 báo dương vì ba dấu hiệu cùng có mặt; static-only báo âm vì không có luồng tên export → hash |
{d1_demo_rows}{figures}
D0 không bị chỉnh để bỏ sót mẫu nào. Trên tập test chính thức, D0 không có FN.

## 9. Giới hạn đã quan sát

- Tập mẫu nhỏ, các P/E cùng một họ PoC và cùng source dùng chung. Người viết rule biết source, nên điểm số không chứng minh khả năng tổng quát.
- GCC `-O2`: hai probe `partial` do hết ngân sách ở hàm runtime. Với P1, extractor chỉ truy tới AddressOfNames sau khi resolver bị inline vào `main`.
- MSVC `/O2`: chuỗi vẫn được xác minh ở P1 và P3 dù hàm hash bị inline.
- D0-C3 phân biệt yếu vì mã khởi động CRT đã có lời gọi gián tiếp ngoài IAT.
- Hash-like loop của D0 báo nhầm trên mã runtime MinGW.
- Quét tuyến tính của D0 tính cả mã mà luồng điều khiển không tới, như ba lời gọi gián tiếp trong E1 mà Ghidra không disassemble (MSVC báo C4702 khi build E1).

## 10. Giới hạn chưa kiểm tra

- Resolver tự tính địa chỉ qua AddressOfOrdinals và AddressOfFunctions, duyệt PEB, PE32, packer hoặc mã làm rối đều chưa có mẫu thử.
- Dữ liệu lúc chạy chỉ có ở mức từng lượt: {tv4_debugger_summary()}. TV2 chưa đối chiếu từng API hay địa chỉ resolve lúc chạy với RVA trong chuỗi tĩnh, vì log x64dbg nằm ngoài Git.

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
    official_split(data)
    d1_check(data)
    tv1_review(data)
    gui = gui_images(data)
    static_report(data, gui)
    tv4_docs_review(data)
    tracker_and_readmes()


if __name__ == "__main__":
    main()
