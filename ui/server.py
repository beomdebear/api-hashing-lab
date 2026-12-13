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
    tv1_csv = REPO_ROOT / "evidence/G2/TV1/G2-TV1-03/correctness/20261209-091442-620/correctness-summary.csv"
    tv1_by_role: dict[str, list[dict[str, str]]] = {}
    for row in read_csv_rows(tv1_csv):
        role = (row.get("sample_id") or row.get("role") or "").strip()
        if role:
            tv1_by_role.setdefault(role, []).append(row)

    # TV2 dev & test per-sample predictions
    tv2_preds: dict[tuple[str, str], dict[str, Any]] = {}
    tv2_sources = [
        REPO_ROOT / "evidence/G2/TV2/G2-TV2-01/runs/R-20261118T031326Z-dev-1.0.1/per-sample.csv",
        REPO_ROOT / "evidence/G3/TV2/G3-TV2-01/runs/R-20261118T031327Z-test-1.0.1/per-sample.csv",
    ]
    for src in tv2_sources:
        for row in read_csv_rows(src):
            det = row["detector"].strip().upper()
            sid = row["sample_id"].strip()
            raw_ms = (row.get("analysis_ms") or "").strip()
            tv2_preds[(det, sid)] = {
                "run_id": row.get("run_id", ""),
                "detector": det,
                "verdict": row.get("verdict", ""),
                "outcome": row.get("outcome", ""),
                "analysis_status": row.get("analysis_status", ""),
                "analysis_ms": float(raw_ms) if raw_ms else None,
                "reason": row.get("reason", ""),
                "evidence": row.get("evidence", ""),
            }

    # TV2 static 6-step chain (d1-input-dev)
    static_chain_by_id: dict[str, dict[str, Any]] = {}
    d1_dev_dir = REPO_ROOT / "evidence/G2/TV2/G2-TV2-03/d1-input-dev"
    if d1_dev_dir.exists():
        for jf in sorted(d1_dev_dir.glob("*.json")):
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

        measured_api_runs = sum(
            1
            for r in tv3_runs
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
                "d0": tv2_preds.get(("D0", sid)),
                "static_only": tv2_preds.get(("STATIC-ONLY", sid)),
                "static_chain": static_chain_by_id.get(sid),
                "tv1_correctness_runs": len(tv1_runs),
                "tv3_runs": tv3_runs,
                "tv3_valid_api_res_runs": measured_api_runs,
                "d1_status": "analysis_failed" if measured_api_runs < 2 else "ready",
                "related_images": related_images,
            }
        )

    dev_samples = [s for s in samples if s["split"] == "dev"]
    test_samples = [s for s in samples if s["split"] == "test"]
    diag_samples = [s for s in samples if s["split"] == "diagnostic"]

    def make_split_metrics(subset: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "d0": compute_binary_metrics(subset, "d0"),
            "static_only": compute_binary_metrics(subset, "static_only"),
            "d1": {
                "total": len(subset),
                "scored": 0,
                "failed": len(subset),
                "coverage": 0.0,
                "tp": 0,
                "tn": 0,
                "fp": 0,
                "fn": 0,
                "precision": None,
                "recall": None,
                "f1": None,
                "fpr": None,
                "note": "Thiếu phép đo api_resolution_status (0/3 lượt hợp lệ trên bộ chung).",
            },
            "dynamic_only": {
                "total": len(subset),
                "scored": 0,
                "failed": len(subset),
                "coverage": 0.0,
                "tp": 0,
                "tn": 0,
                "fp": 0,
                "fn": 0,
                "precision": None,
                "recall": None,
                "f1": None,
                "fpr": None,
                "note": "Procmon 39/39 lượt mới đo vòng đời, chưa đo api_resolution_status.",
            },
        }

    return {
        "project": {
            "name": "API Hashing Lab (Đồ án D08)",
            "shared_build_id": "20261118-094956",
            "branch_base": "dev (post-PR #8)",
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
            "tv3_api_res_measured": sum(
                1
                for r in tv3_common_rows
                if (r.get("api_resolution_status") or "").lower() in {"observed", "not_observed"}
            ),
            "gallery_count": len(gallery),
        },
        "metrics": {
            "dev": make_split_metrics(dev_samples),
            "test": make_split_metrics(test_samples),
            "diagnostic": make_split_metrics(diag_samples),
        },
        "samples": samples,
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

