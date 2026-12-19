#!/usr/bin/env python3
"""API Hashing Lab Dashboard Server (thuần Python stdlib, chạy offline 100%).

Đọc trực tiếp dữ liệu thật từ repo (manifest, ground truth, TV1 correctness,
TV2 D0/STATIC-ONLY dev & test, TV3 39 lượt PR #8 + x64dbg debug-reference và ảnh minh chứng).
"""

from __future__ import annotations

import argparse
import csv
import json
import mimetypes
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
UI_DIR = Path(__file__).resolve().parent

SPLIT_BY_ROLE: dict[str, str] = {
    "B1": "dev",
    "B2": "dev",
    "B3": "dev",
    "B4": "dev",
    "P1": "dev",
    "B5": "test",
    "B6": "test",
    "P2": "test",
    "P3": "test",
    "P4": "test",
    "P5": "test",
    "E1": "diagnostic",
    "E2": "diagnostic",
}


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_json_safe(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8-sig"))


def safe_div(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def compute_binary_metrics(records: list[dict[str, Any]], detector_key: str) -> dict[str, Any]:
    tp = tn = fp = fn = failed = 0
    latencies: list[float] = []
    for rec in records:
        pred = rec.get(detector_key)
        if not pred or pred.get("analysis_status") != "ok":
            failed += 1
            continue
        ms = pred.get("analysis_ms")
        if ms is not None:
            latencies.append(ms)
        outcome = pred.get("outcome")
        if outcome == "TP":
            tp += 1
        elif outcome == "TN":
            tn += 1
        elif outcome == "FP":
            fp += 1
        elif outcome == "FN":
            fn += 1
        else:
            failed += 1

    total = len(records)
    scored = tp + tn + fp + fn
    prec = safe_div(tp, tp + fp)
    rec_val = safe_div(tp, tp + fn)
    f1 = (
        round(2 * prec * rec_val / (prec + rec_val), 4)
        if prec is not None and rec_val is not None and (prec + rec_val) > 0
        else None
    )
    fpr = safe_div(fp, fp + tn)
    return {
        "total": total,
        "scored": scored,
        "failed": failed,
        "coverage": safe_div(scored, total),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "precision": prec,
        "recall": rec_val,
        "f1": f1,
        "fpr": fpr,
        "mean_ms": round(sum(latencies) / len(latencies), 2) if latencies else None,
    }


def build_detector_demo_scenarios(
    samples: list[dict[str, Any]],
    debug_refs: list[dict[str, str]],
) -> dict[str, Any]:
    """Xây dựng kịch bản Replay Detector Demo cho B1, B2, P1 và B5 từ dữ liệu thực nghiệm đã lưu."""
    by_role = {s["role"]: s for s in samples}
    ghidra_paths = {
        "B1": REPO_ROOT / "evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1",
        "B2": REPO_ROOT / "evidence/G1/TV2/G1-TV2-02/ghidra-headless/B2",
        "P1": REPO_ROOT / "evidence/G1/TV2/G1-TV2-03/ghidra-headless/P1",
        "B5": REPO_ROOT / "evidence/G2/TV2/G2-TV2-02/ghidra-headless/TV2C-B5",
    }

    configs: dict[str, dict[str, Any]] = {
        "B1": {
            "title": "B1 · Gọi API tĩnh thông thường (IAT)",
            "subtitle": "Đối chứng cơ bản – không resolve động, không API hashing",
            "mechanism_chain": [
                {"step": "1. Nạp thư viện", "detail": "Windows loader tự nạp KERNEL32.dll qua bảng Import (IAT)."},
                {"step": "2. Đọc tên hàm", "detail": "Không duyệt Export Directory của DLL."},
                {"step": "3. Tính & so hash", "detail": "Không có vòng lặp tính hash hay so sánh giá trị hash."},
                {"step": "4. Tìm địa chỉ", "detail": "Không gọi GetProcAddress; địa chỉ có sẵn trong IAT."},
                {"step": "5. Gọi hàm", "detail": "Gọi trực tiếp CreateFileW / WriteFile / CloseHandle tạo D08 LAB MARKER."},
            ],
            "detector_chain": [
                {"step": "1. Export enumeration", "status": "absent", "detail": "Không thấy thao tác đọc Export Address Table (0.0)."},
                {"step": "2. Hash loop trên tên API", "status": "absent", "detail": "Không có vòng lặp hash (hash_like_loops = 0)."},
                {"step": "3. So sánh hash mục tiêu", "status": "absent", "detail": "Không có phép so sánh hash (0.0)."},
                {"step": "4. Gọi GetProcAddress", "status": "absent", "detail": "Không import/gọi GetProcAddress (0)."},
                {"step": "5. Gọi gián tiếp & Runtime", "status": "matched", "detail": "Ba lượt x64dbg cùng SHA-256 có phép đo đã đối soát."},
            ],
            "why_conclusion": "",
        },
        "B2": {
            "title": "B2 · Tìm API động bằng tên rõ (GetProcAddress)",
            "subtitle": "Đối chứng phân biệt Dynamic API Resolution thông thường với API hashing",
            "mechanism_chain": [
                {"step": "1. Nạp thư viện", "detail": "Nạp KERNEL32.dll qua LoadLibrary / GetModuleHandle."},
                {"step": "2. Đọc tên hàm", "detail": "Không duyệt Export Table; chuỗi tên 'CreateFileW', 'WriteFile', 'CloseHandle' nằm rõ trong binary."},
                {"step": "3. Tính & so hash", "status": "absent", "detail": "Không tính hash hay so sánh hash."},
                {"step": "4. Tìm địa chỉ", "detail": "Truyền thẳng chuỗi tên rõ cho GetProcAddress (3 lần gọi)."},
                {"step": "5. Gọi hàm", "detail": "Gọi qua con trỏ hàm (indirect call) để ghi D08 LAB MARKER."},
            ],
            "detector_chain": [
                {"step": "1. Export enumeration", "status": "absent", "detail": "Không duyệt Export Directory (0.0)."},
                {"step": "2. Hash loop trên tên API", "status": "absent", "detail": "Không có vòng lặp hash (hash_like_loops = 0)."},
                {"step": "3. So sánh hash mục tiêu", "status": "absent", "detail": "Không có phép so sánh hash (0.0)."},
                {"step": "4. Gọi GetProcAddress", "status": "partial", "detail": "Có GetProcAddress theo tên rõ (dynamic_name_calls = 3) -> chỉ là dynamic_resolution_observed."},
                {"step": "5. Gọi gián tiếp & Runtime", "status": "matched", "detail": "Ba lượt x64dbg cùng SHA-256 có phép đo đã đối soát."},
            ],
            "why_conclusion": "",
        },
        "P1": {
            "title": "P1 · PoC API Hashing dùng thuật toán DJB2",
            "subtitle": "Mẫu nền dương tính – đầy đủ chuỗi 6 bước export -> hash -> compare -> select -> resolve -> call",
            "mechanism_chain": [
                {"step": "1. Nạp thư viện", "detail": "Nạp KERNEL32.dll để truy cập cấu trúc PE Export Directory trong bộ nhớ."},
                {"step": "2. Đọc tên hàm", "detail": "Duyệt mảng AddressOfNames lấy từng tên hàm export của KERNEL32.dll."},
                {"step": "3. Tính & so hash", "detail": "Tính hash DJB2 (seed 5381, *33 + c) từng tên hàm và so khớp với hash mục tiêu nhúng sẵn."},
                {"step": "4. Tìm địa chỉ", "detail": "Khi khớp hash, truyền tên hàm tìm được cho GetProcAddress để lấy địa chỉ hàm."},
                {"step": "5. Gọi hàm", "detail": "Gọi CreateFileW / WriteFile / CloseHandle qua con trỏ hàm tạo D08 LAB MARKER."},
            ],
            "detector_chain": [
                {"step": "1. Export enumeration", "status": "matched", "detail": "Đọc PE Export Directory & AddressOfNames (export_names_enumerated = 1.0)."},
                {"step": "2. Hash loop trên tên API", "status": "matched", "detail": "Vòng trộn byte (imul 0x21 + add) nhận dữ liệu từ tên export (export_name_to_hash = 1.0)."},
                {"step": "3. So sánh hash mục tiêu", "status": "matched", "detail": "So khớp giá trị hash với hằng số mục tiêu (hash_to_compare = 1.0)."},
                {"step": "4. Chọn tên & GetProcAddress", "status": "matched", "detail": "Tên khớp hash được truyền vào GetProcAddress (selection_to_resolve = 1.0)."},
                {"step": "5. Gọi gián tiếp & Runtime", "status": "matched", "detail": "Ba lượt x64dbg cùng SHA-256 có phép đo đã đối soát."},
            ],
            "why_conclusion": "",
        },
        "B5": {
            "title": "B5 · Đối chứng khó (Hash dữ liệu + Resolve tên tách biệt)",
            "subtitle": "Ca kiểm chứng sự khác biệt cốt lõi giữa D0 (báo nhầm FP) và STATIC-ONLY (đúng TN)",
            "mechanism_chain": [
                {"step": "1. Nạp thư viện", "detail": "Nạp KERNEL32.dll ở nhánh riêng để gọi GetProcAddress theo tên rõ."},
                {"step": "2. Đọc tên hàm", "detail": "KHÔNG duyệt Export Directory của DLL."},
                {"step": "3. Tính & so hash", "detail": "Có vòng lặp hash DJB2 nhưng chỉ hash chuỗi dữ liệu cục bộ (không liên quan tên API)."},
                {"step": "4. Tìm địa chỉ", "detail": "Gọi GetProcAddress bằng tên chuỗi rõ ở hàm hoàn toàn tách biệt với vòng hash."},
                {"step": "5. Gọi hàm", "detail": "Gọi API tạo marker qua con trỏ hàm; hai khối hash dữ liệu và resolve API không nối với nhau."},
            ],
            "detector_chain": [
                {"step": "1. Export enumeration", "status": "absent", "detail": "SR-C1 trượt: không có thao tác duyệt PE Export Table."},
                {"step": "2. Hash loop (rời rạc)", "status": "partial", "detail": "D0-C2 kích hoạt vì thấy vòng hash, nhưng SR-C2 trượt vì đầu vào là dữ liệu cục bộ, không phải tên export."},
                {"step": "3. So sánh hash -> chọn tên", "status": "absent", "detail": "SR-C3/SR-C4 trượt: kết quả hash không điều khiển lựa chọn tên API."},
                {"step": "4. Gọi GetProcAddress", "status": "partial", "detail": "D0-C1 kích hoạt vì có import GetProcAddress (dùng tên rõ)."},
                {"step": "5. Gọi gián tiếp & Runtime", "status": "matched", "detail": "Ba lượt x64dbg cùng SHA-256 có phép đo đã đối soát."},
            ],
            "why_conclusion": "",
        },
    }

    scenarios: dict[str, Any] = {}
    for role in ("B1", "B2", "P1", "B5"):
        sample = by_role.get(role)
        if not sample:
            continue
        cfg = configs[role]
        gdir = ghidra_paths[role]
        gsummary = read_json_safe(gdir / "summary.json") or {}
        imports_count = len(read_csv_rows(gdir / "imports.csv"))
        indirect_count = len(read_csv_rows(gdir / "indirect-calls.csv"))
        role_debug = [d for d in debug_refs if (d.get("sample_id") or "").strip() == role]

        d0 = sample.get("d0") or {}
        st = sample.get("static_only") or {}

        conclusion = {
            "B1": "D0, SR-R1 và D1 đều loại trừ đúng B1 (TN).",
            "B2": "SR-R1 loại trừ API hashing. D1 xác nhận phân giải động theo tên và chấm TN.",
            "P1": "D0, SR-R1 và D1 cùng phát hiện P1 (TP).",
            "B5": "D0 báo nhầm B5 (FP). SR-R1 và D1 đều chấm TN.",
        }[role]
        cfg["why_conclusion"] = conclusion
        scenarios[role] = {
            "role": role,
            "sample_id": sample["sample_id"],
            "sha256": sample["sha256"],
            "split": sample["split"],
            "label": sample["label"],
            "title": cfg["title"],
            "subtitle": cfg["subtitle"],
            "mechanism_chain": cfg["mechanism_chain"],
            "detector_chain": cfg["detector_chain"],
            "why_conclusion": cfg["why_conclusion"],
            "verdicts": {
                "d0": {
                    "status": "api_hashing_detected" if d0.get("verdict") == "positive" else "not_detected",
                    "outcome": d0.get("outcome", "N/A"),
                    "reason": d0.get("reason", ""),
                    "evidence": d0.get("evidence", ""),
                    "analysis_ms": d0.get("analysis_ms"),
                },
                "static_only": {
                    "status": "api_hashing_detected"
                    if st.get("verdict") == "positive"
                    else "not_detected",
                    "outcome": st.get("outcome", "N/A"),
                    "reason": st.get("reason", ""),
                    "evidence": st.get("evidence", ""),
                    "analysis_ms": st.get("analysis_ms"),
                },
                "d1": sample["d1"],
            },
            "pipeline_steps": [
                {
                    "step": 1,
                    "name": "Đầu vào PE & Manifest",
                    "badge": f"SHA-256 {sample['sha256'][:12]}...",
                    "detail": f"Mẫu {role} ({sample['sample_id']}) thuộc tập {sample['split']}, biên dịch bằng {sample['compiler']} ({sample['architecture']}). Detector không đọc nhãn ground truth.",
                },
                {
                    "step": 2,
                    "name": "Phân tích tĩnh (Ghidra / Capstone)",
                    "badge": f"{imports_count} imports · {indirect_count} indirect calls",
                    "detail": f"Ghidra 12.2 phân tích {gsummary.get('function_count', 'N/A')} hàm. D0: {d0.get('reason', 'N/A')}. STATIC-ONLY: {st.get('reason', 'N/A')}.",
                },
                {
                    "step": 3,
                    "name": "Đối chiếu Telemetry Runtime (TV3)",
                    "badge": f"{len(sample['debugger_runs'])}/3 lượt x64dbg có phép đo",
                    "detail": "Ba lượt Procmon ghi vòng đời và ba lượt x64dbg đo phân giải API, có định danh riêng. Kết quả dùng review đã hiệu chỉnh từ log gốc.",
                },
                {
                    "step": 4,
                    "name": "Kết luận (Verdict)",
                    "badge": f"D0: {d0.get('outcome','N/A')} · Static: {st.get('outcome','N/A')} · D1: {sample['d1']['outcome']}",
                    "detail": cfg["why_conclusion"],
                },
            ],
            "ghidra_evidence": {
                "tool": gsummary.get("tool", "Ghidra 12.2"),
                "function_count": gsummary.get("function_count"),
                "imports_count": imports_count,
                "indirect_calls_count": indirect_count,
                "d0_evidence": d0.get("evidence", ""),
                "static_only_evidence": st.get("evidence", ""),
                "static_chain": (sample.get("static_chain") or {}).get("values"),
            },
            "runtime_evidence": {
                "tv3_runs": sample["debugger_runs"],
                "procmon_runs": sample["tv3_runs"],
                "debug_refs": role_debug,
            },
            "related_images": sample["related_images"],
        }

    return {
        "mode": "replay",
        "mode_notice": "Chế độ Replay từ dữ liệu thực nghiệm đã lưu (không phải phát hiện realtime).",
        "available_roles": [r for r in ("B1", "B2", "P1", "B5") if r in scenarios],
        "scenarios": scenarios,
    }


def collect_gallery_images() -> list[dict[str, str]]:
    """Quét các ảnh PNG minh chứng có sẵn trong evidence/ để trình chiếu demo."""
    images: list[dict[str, str]] = []
    ev_dir = REPO_ROOT / "evidence"
    if not ev_dir.exists():
        return images
    for png in sorted(ev_dir.rglob("*.png")):
        rel = png.relative_to(REPO_ROOT).as_posix()
        parts = rel.split("/")
        owner = parts[2] if len(parts) > 2 else "TEAM"
        task = parts[3] if len(parts) > 3 else ""
        images.append(
            {
                "path": rel,
                "url": "/evidence/" + urllib.parse.quote(rel.removeprefix("evidence/")),
                "name": png.name,
                "owner": owner,
                "task": task,
            }
        )
    return images


def build_dashboard_payload() -> dict[str, Any]:
    manifest_rows = read_csv_rows(REPO_ROOT / "evaluation/manifest.csv")
    gt_by_id = {
        r["sample_id"].strip(): r for r in read_csv_rows(REPO_ROOT / "evaluation/ground-truth.csv")
    }

    # TV1 correctness (27/27)
    tv1_csv = REPO_ROOT / "evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv"
    tv1_by_role: dict[str, list[dict[str, str]]] = {}
    for row in read_csv_rows(tv1_csv):
        role = (row.get("sample_id") or row.get("role") or "").strip()
        if role:
            tv1_by_role.setdefault(role, []).append(row)

    eval_dirs = {
        "dev": REPO_ROOT / "evidence/G2/TV4/G2-TV4-03/dev-eval",
        "test": REPO_ROOT / "evidence/G3/TV4/G3-TV4-01/test-eval",
        "diagnostic": REPO_ROOT / "evidence/G3/TV4/G3-TV4-01/diagnostic-eval",
    }
    official = {}
    for split, folder in eval_dirs.items():
        for row in read_csv_rows(folder / "per-sample.csv"):
            row["status"] = row["predicted_status"]
            row["verdict"] = row["predicted_binary"]
            row["analysis_status"] = "ok" if row["outcome"] in {"TP", "TN", "FP", "FN"} else "failed"
            row["analysis_ms"] = float(row["analysis_ms"]) if row["analysis_ms"] else None
            pred = read_json_safe(REPO_ROOT / row["evidence_ref"]) or {}
            row["reason"] = pred.get("reason", "")
            row["evidence"] = row["evidence_ref"]
            official[(row["mode"], row["sample_id"])] = row

    # TV2 static 6-step chain (d1-input-dev)
    static_chain_by_id: dict[str, dict[str, Any]] = {}
    d1_dev_dir = REPO_ROOT / "evidence/G2/TV2/G2-TV2-03/d1-input-dev"
    if d1_dev_dir.exists():
        for jf in sorted(d1_dev_dir.parent.glob("d1-input-*/*.json")):
            data = read_json_safe(jf)
            if data:
                static_chain_by_id[jf.stem] = data

    # TV3 PR #8: 39 common-13 runs + debug-reference
    tv3_common_rows = read_csv_rows(
        REPO_ROOT / "evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv"
    )
    tv3_by_sha: dict[str, list[dict[str, str]]] = {}
    for row in tv3_common_rows:
        sha = (row.get("sha256") or "").strip().upper()
        if sha:
            tv3_by_sha.setdefault(sha, []).append(row)

    debugger = read_csv_rows(REPO_ROOT / "evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv")
    for row in debugger:
        row["api_resolution_status"] = row["resolution_status"]
        row["pid"] = row["debug_pid"]
    debug_refs = read_csv_rows(REPO_ROOT / "evidence/G2/TV3/G2-TV3-03/debug-reference.csv")
    gallery = collect_gallery_images()

    samples: list[dict[str, Any]] = []
    for row in manifest_rows:
        sid = row["sample_id"].strip()
        role = row["role"].strip()
        sha = row["sha256"].strip().upper()
        gt = gt_by_id.get(sid, {})
        split = SPLIT_BY_ROLE.get(role, "unassigned")
        tv3_runs = tv3_by_sha.get(sha, [])
        tv1_runs = tv1_by_role.get(role, [])

        debugger_runs = [r for r in debugger if r["sha256"].upper() == sha]
        measured_api_runs = sum(
            1
            for r in debugger_runs
            if (r.get("api_resolution_status") or "").strip().lower() in {"observed", "not_observed"}
        )

        related_images = [
            img for img in gallery if role in img["name"] or f"/{role}_" in img["path"]
        ][:8]

        samples.append(
            {
                "sample_id": sid,
                "role": role,
                "variant": row.get("variant", "").strip(),
                "technique_label": row.get("technique_label", "").strip(),
                "label": gt.get("label", "").strip(),
                "split": split,
                "group": row.get("group", "").strip(),
                "build_id": row.get("build_id", "").strip(),
                "compiler": row.get("compiler", "").strip(),
                "architecture": row.get("architecture", "").strip(),
                "sha256": sha,
                "binary_path": row.get("binary_path", "").strip(),
                "handoff_path": row.get("handoff_path", "").strip(),
                "d0": official.get(("d0", sid)),
                "static_only": official.get(("static-only", sid)),
                "static_chain": static_chain_by_id.get(sid),
                "tv1_correctness_runs": len(tv1_runs),
                "tv3_runs": tv3_runs,
                "tv3_valid_api_res_runs": measured_api_runs,
                "d1_status": official[("d1", sid)]["status"],
                "d1": official[("d1", sid)],
                "dynamic_only": official[("dynamic-only", sid)],
                "debugger_runs": debugger_runs,
                "related_images": related_images,
            }
        )

    dev_samples = [s for s in samples if s["split"] == "dev"]
    test_samples = [s for s in samples if s["split"] == "test"]
    diag_samples = [s for s in samples if s["split"] == "diagnostic"]

    def make_split_metrics(subset: list[dict[str, Any]]) -> dict[str, Any]:
        split = subset[0]["split"]
        metrics = read_json_safe(eval_dirs[split] / "metrics.json")["modes"]
        result = {}
        for mode, m in metrics.items():
            result[mode.replace("-", "_")] = {
                "total": m["total_samples"], "scored": m["scored_samples"],
                "failed": m["analysis_failed_count"] + m["missing_prediction_count"],
                "coverage": m["coverage"], **{k.lower(): v for k, v in m["confusion_matrix"].items()},
                **{k: m[k] for k in ("precision", "recall", "f1", "fpr")},
                "mean_ms": m["mean_analysis_ms"],
            }
        return result

    return {
        "project": {
            "name": "API Hashing Lab (Đồ án D08)",
            "shared_build_id": "20261118-094956",
            "branch_base": "G3 replay with accepted TV3 evidence",
            "safety_notice": "API hashing là kỹ thuật che giấu tên API, không đồng nghĩa kết luận mã độc. Mọi mẫu PoC vô hại (chỉ ghi D08 LAB MARKER) và chỉ chạy trong Windows VM cô lập.",
        },
        "summary": {
            "total_samples": len(samples),
            "dev_count": len(dev_samples),
            "test_count": len(test_samples),
            "diagnostic_count": len(diag_samples),
            "tv1_correctness_total": sum(len(v) for v in tv1_by_role.values()),
            "tv3_common_runs": len(tv3_common_rows),
            "tv3_collector_success": sum(
                1 for r in tv3_common_rows if (r.get("collector_status") or "").lower() == "success"
            ),
            "tv3_api_res_measured": sum(r["resolution_status"] in {"observed", "not_observed"} for r in debugger),
            "tv3_debugger_runs": len(debugger),
            "gallery_count": len(gallery),
        },
        "metrics": {
            "dev": make_split_metrics(dev_samples),
            "test": make_split_metrics(test_samples),
            "diagnostic": make_split_metrics(diag_samples),
        },
        "samples": samples,
        "detector_demo": build_detector_demo_scenarios(samples, debug_refs),
        "tv3_common_runs": tv3_common_rows,
        "debug_references": debug_refs,
        "gallery": gallery,
    }


def lookup_sample(payload: dict[str, Any], query: str) -> dict[str, Any] | None:
    q = query.strip().lower()
    if not q:
        return None
    for s in payload["samples"]:
        if (
            s["sample_id"].lower() == q
            or s["role"].lower() == q
            or s["sha256"].lower().startswith(q)
        ):
            return s
        for r in s["tv3_runs"]:
            if (r.get("run_id") or "").lower() == q:
                return s
    return None


class DashboardHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def send_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def send_file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        mime, _ = mimetypes.guess_type(str(path))
        raw = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        req_path = urllib.parse.unquote(parsed.path)

        if req_path == "/api/dashboard":
            self.send_json(build_dashboard_payload())
            return

        if req_path.startswith("/api/sample/"):
            query = req_path.removeprefix("/api/sample/")
            payload = build_dashboard_payload()
            found = lookup_sample(payload, query)
            if found is None:
                self.send_json({"error": f"Không tìm thấy mẫu khớp '{query}'"}, HTTPStatus.NOT_FOUND)
            else:
                self.send_json(found)
            return

        if req_path.startswith("/evidence/"):
            rel = req_path.removeprefix("/evidence/")
            ev_root = (REPO_ROOT / "evidence").resolve()
            target = (ev_root / rel).resolve()
            if not str(target).startswith(str(ev_root)) or not target.is_file():
                self.send_error(HTTPStatus.FORBIDDEN, "Access denied")
                return
            self.send_file(target)
            return

        static_map = {
            "/": UI_DIR / "index.html",
            "/index.html": UI_DIR / "index.html",
            "/styles.css": UI_DIR / "styles.css",
            "/app.js": UI_DIR / "app.js",
        }
        if req_path in static_map:
            self.send_file(static_map[req_path])
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run API Hashing Lab Dashboard UI server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--no-open", action="store_true", help="Không tự mở trình duyệt.")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"API Hashing Lab UI đang chạy tại {url} (Ctrl+C để dừng)")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

