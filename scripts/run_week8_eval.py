#!/usr/bin/env python3
"""Chạy đánh giá chính thức Tuần 8 (G3-TV4-01) trên tập test và diagnostic bằng cấu hình đã khóa.

Đọc đầu ra D0 và STATIC-ONLY của TV2 (`per-sample.csv`), chạy `d1_detector.py` (cấu hình khóa
`configs/tv4/d1-config.json`) cho `d1` và `dynamic-only`, gọi `evaluation/evaluate.py`
cho cả `test` và `diagnostic`, rồi sinh biểu đồ SVG so sánh 4 chế độ.
"""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path("detectors/d1").resolve()))
from d1_detector import load_dynamic_csv, load_json, load_static_dir, predict_sample  # noqa: E402


def load_tv2_per_sample(
    tv2_csv: Path,
    evidence_prefix: str,
) -> list[dict[str, Any]]:
    """Chuyển đổi bảng per-sample.csv của TV2 (D0, STATIC-ONLY) sang định dạng chuẩn evaluator."""
    verdict_map = {
        "positive": "api_hashing_detected",
        "negative": "not_detected",
    }
    mode_map = {
        "D0": "d0",
        "STATIC-ONLY": "static-only",
    }
    rows: list[dict[str, Any]] = []
    with tv2_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            det = row["detector"].strip().upper()
            if det not in mode_map:
                continue
            mode = mode_map[det]
            sid = row["sample_id"].strip()
            sha = row["sha256"].strip().upper()
            astatus = row["analysis_status"].strip().lower()
            verdict = row["verdict"].strip().lower()
            status = "analysis_failed" if astatus != "ok" else verdict_map.get(verdict, "analysis_failed")
            rows.append(
                {
                    "mode": mode,
                    "sample_id": sid,
                    "sha256": sha,
                    "status": status,
                    "analysis_ms": row.get("analysis_ms", "").strip(),
                    "evidence_ref": f"{evidence_prefix}/predictions/{mode}/{sid}.json",
                }
            )
    return rows


def render_comparison_svg(test_metrics: dict[str, Any], out_svg: Path) -> None:
    """Sinh biểu đồ SVG thuần (không cần thư viện ngoài) so sánh Precision, Recall, F1, Coverage."""
    modes = ["d0", "static-only", "d1", "dynamic-only"]
    metrics_keys = [
        ("coverage", "Coverage", "#2563eb"),
        ("precision", "Precision", "#16a34a"),
        ("recall", "Recall", "#d97706"),
        ("f1", "F1-Score", "#7c3aed"),
    ]
    width, height = 760, 360
    chart_left, chart_top, chart_w, chart_h = 70, 65, 650, 210
    group_w = chart_w / len(modes)
    bar_w = 28

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="380" y="28" text-anchor="middle" font-family="Segoe UI, Arial" font-size="16" font-weight="bold" fill="#111827">So sánh 4 chế độ trên tập Test (6 mẫu: B5, B6, P2-P5)</text>',
        '<text x="380" y="47" text-anchor="middle" font-family="Segoe UI, Arial" font-size="11" fill="#4b5563">Giá trị null (d1 / dynamic-only thiếu telemetry TV3 khớp SHA-256) hiển thị N/A</text>',
    ]

    # Grid lines 0.0 to 1.0
    for step in range(6):
        val = step * 0.2
        y = chart_top + chart_h - val * chart_h
        lines.append(f'<line x1="{chart_left}" y1="{y:.1f}" x2="{chart_left + chart_w}" y2="{y:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'<text x="{chart_left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="Segoe UI, Arial" font-size="11" fill="#374151">{val:.1f}</text>')

    lines.append(f'<line x1="{chart_left}" y1="{chart_top}" x2="{chart_left}" y2="{chart_top + chart_h}" stroke="#374151" stroke-width="1.5"/>')
    lines.append(f'<line x1="{chart_left}" y1="{chart_top + chart_h}" x2="{chart_left + chart_w}" y2="{chart_top + chart_h}" stroke="#374151" stroke-width="1.5"/>')

    for i, mode in enumerate(modes):
        mdata = test_metrics["modes"].get(mode, {})
        gx = chart_left + i * group_w + 18
        lines.append(
            f'<text x="{chart_left + (i + 0.5) * group_w:.1f}" y="{chart_top + chart_h + 22}" '
            f'text-anchor="middle" font-family="Segoe UI, Arial" font-size="12" font-weight="bold" fill="#111827">{mode}</text>'
        )
        for j, (k, _, color) in enumerate(metrics_keys):
            val = mdata.get(k)
            bx = gx + j * (bar_w + 6)
            if val is None:
                lines.append(
                    f'<text x="{bx + bar_w / 2:.1f}" y="{chart_top + chart_h - 6}" text-anchor="middle" '
                    f'font-family="Segoe UI, Arial" font-size="9" fill="#9ca3af">N/A</text>'
                )
            else:
                bh = max(2.0, float(val) * chart_h)
                by = chart_top + chart_h - bh
                lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" fill="{color}" rx="2"/>')
                lines.append(
                    f'<text x="{bx + bar_w / 2:.1f}" y="{by - 4:.1f}" text-anchor="middle" '
                    f'font-family="Segoe UI, Arial" font-size="9" fill="#111827">{float(val):.2f}</text>'
                )

    # Legend
    lx = 190
    ly = 328
    for k, label, color in metrics_keys:
        lines.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="{color}" rx="2"/>')
        lines.append(f'<text x="{lx + 18}" y="{ly}" font-family="Segoe UI, Arial" font-size="11" fill="#111827">{label}</text>')
        lx += 105

    lines.append("</svg>")
    out_svg.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_split_eval(
    split_name: str,
    split_entries: list[dict[str, str]],
    tv2_rows: list[dict[str, Any]],
    static_map: dict[str, tuple[dict[str, Any], str]],
    dynamic_map: dict[str, list[dict[str, Any]]],
    config: dict[str, Any],
    out_dir: Path,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    split_ids = {e["sample_id"] for e in split_entries}
    merged_rows = [r for r in tv2_rows if r["sample_id"] in split_ids]

    for mode in ("d1", "dynamic-only"):
        pred_dir = out_dir / "d1-out" / mode
        pred_dir.mkdir(parents=True, exist_ok=True)
        for e in split_entries:
            sid = e["sample_id"]
            sha = e["sha256"]
            pred = predict_sample(sid, sha, mode, static_map, dynamic_map, config)
            pred_path = pred_dir / f"{sid}.json"
            pred_path.write_text(json.dumps(pred, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            merged_rows.append(
                {
                    "mode": mode,
                    "sample_id": sid,
                    "sha256": sha,
                    "status": pred["status"],
                    "analysis_ms": pred["analysis_ms"],
                    "evidence_ref": str(pred_path),
                }
            )

    pred_csv = out_dir / f"predictions-{split_name}.csv"
    with pred_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["mode", "sample_id", "sha256", "status", "analysis_ms", "evidence_ref"],
        )
        writer.writeheader()
        writer.writerows(merged_rows)

    subprocess.run(
        [
            sys.executable,
            "evaluation/evaluate.py",
            "--split",
            split_name,
            "--predictions",
            str(pred_csv),
            "--out-dir",
            str(out_dir),
        ],
        check=True,
    )
    return load_json(out_dir / "metrics.json")


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 Week 8 official test & diagnostic evaluation runner.")
    parser.add_argument("--tv2-per-sample", type=Path, required=True)
    parser.add_argument("--tv2-evidence-prefix", type=str, required=True)
    parser.add_argument("--dynamic-csv", type=Path, default=None)
    parser.add_argument("--debug-csv", type=Path, default=None)
    parser.add_argument("--static-dir", type=Path, default=None)
    parser.add_argument("--out-root", type=Path, default=Path("evidence/G3/TV4/G3-TV4-01"))
    args = parser.parse_args()

    split_data = load_json(Path("evaluation/split.json"))["splits"]
    config = load_json(Path("configs/tv4/d1-config.json"))
    static_map = load_static_dir(args.static_dir)
    dynamic_map = load_dynamic_csv(args.dynamic_csv, args.debug_csv)
    tv2_rows = load_tv2_per_sample(args.tv2_per_sample, args.tv2_evidence_prefix)

    test_metrics = run_split_eval(
        "test", split_data["test"], tv2_rows, static_map, dynamic_map, config, args.out_root / "test-eval"
    )
    run_split_eval(
        "diagnostic",
        split_data["diagnostic"],
        tv2_rows,
        static_map,
        dynamic_map,
        config,
        args.out_root / "diagnostic-eval",
    )
    render_comparison_svg(test_metrics, args.out_root / "mode-comparison.svg")
    print(f"Completed Week 8 evaluation under {args.out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

