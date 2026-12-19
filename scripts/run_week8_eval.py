#!/usr/bin/env python3
"""Chấm G3 từ ba bộ đầu vào TV2 riêng biệt hoặc chạy lại CLI tuần 8.

Đọc đầu ra D0 và STATIC-ONLY của TV2 (`per-sample.csv`), chạy `d1_detector.py` (cấu hình khóa
`configs/tv4/d1-config.json`) cho `d1` và `dynamic-only`, gọi `evaluation/evaluate.py`
cho cả `test` và `diagnostic`, rồi sinh biểu đồ SVG so sánh 4 chế độ.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path("detectors/d1").resolve()))
from d1_detector import (  # noqa: E402
    load_dynamic_csv, load_json, load_static_dir, normalize_optional_token,
    parse_valid_pid, predict_sample,
)

G3 = Path("evidence/G3/TV4/G3-TV4-01")
DEBUGGER = G3 / "tv3-input/debugger.csv"
DEV = Path("evidence/G2/TV4/G2-TV4-03/dev-eval")
PROCMON = Path("evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv")
STATIC = Path("evidence/G2/TV2/G2-TV2-03")
TV2_RUNS = {
    "dev": Path("evidence/G2/TV2/G2-TV2-01/runs/R-20261211T135522Z-dev-1.0.1-tv4split"),
    "test": Path("evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135522Z-test-1.0.1-tv4split"),
    "diagnostic": Path("evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135524Z-diagnostic-1.0.1-tv4split"),
}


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
        '<text x="380" y="47" text-anchor="middle" font-family="Segoe UI, Arial" font-size="11" fill="#4b5563">Static-only = SR-R1 của TV2 · N/A = mẫu số bằng 0 · Coverage tính trên cả 6 mẫu</text>',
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
                bh = float(val) * chart_h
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

    d1_rows = []
    for mode in ("d1", "static-only", "dynamic-only"):
        pred_dir = out_dir / "d1-out" / mode
        pred_dir.mkdir(parents=True, exist_ok=True)
        for e in split_entries:
            sid = e["sample_id"]
            sha = e["sha256"]
            pred = predict_sample(sid, sha, mode, static_map, dynamic_map, config)
            pred_path = pred_dir / f"{sid}.json"
            pred_path.write_text(json.dumps(pred, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            d1_rows.append(
                {
                    "mode": mode,
                    "sample_id": sid,
                    "sha256": sha,
                    "status": pred["status"],
                    "analysis_ms": pred["analysis_ms"],
                    "evidence_ref": pred_path.as_posix(),
                }
            )

    # Keep the D1 static ablation separate. Only TV2 SR-R1 is scored as static-only.
    merged_rows.extend(row for row in d1_rows if row["mode"] != "static-only")
    pred_csv = out_dir / f"predictions-{split_name}.csv"
    for path, rows in [(pred_csv, merged_rows), (out_dir / "d1-out/predictions.csv", d1_rows)]:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(d1_rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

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


def validate_captures(path: Path, entries: list[dict[str, str]], *, debugger: bool) -> None:
    """Check the identity and completeness of the shared three-run batch, never its verdicts."""
    samples = {e["sha256"]: e for e in entries}
    counts: Counter[str] = Counter()
    runs, captures = set(), set()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"batch_id", "run_id", "sample_id", "sha256", "collector_status", "indirect_call_status"}
        required |= ({"debug_pid", "binary_sha256_vm", "resolution_status", "evidence_path"}
                     if debugger else {"pid", "api_resolution_status"})
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        for line, row in enumerate(reader, 2):
            if None in row or any(row[column] is None for column in required):
                raise ValueError(f"{path}:{line}: malformed capture row")
            sha = row["sha256"].strip().upper()
            entry = samples.get(sha)
            aliases = {entry["sample_id"], entry["role"]} if entry else set()
            if entry and entry["role"] in {"B3", "B4", "B5", "B6"}:
                aliases.add("TV2C-" + entry["role"])
            if row["sample_id"].strip() not in aliases or (debugger and row["binary_sha256_vm"].strip().upper() != sha):
                raise ValueError(f"{path}:{line}: sample or SHA-256 mismatch")
            run = normalize_optional_token(row["run_id"])
            batch = normalize_optional_token(row["batch_id"])
            pid = parse_valid_pid(row["debug_pid" if debugger else "pid"])
            identity = (sha, batch, pid)
            if not run or not batch or not pid or run in runs or identity in captures:
                raise ValueError(f"{path}:{line}: invalid or duplicate run/capture")
            runs.add(run)
            captures.add(identity)
            counts[sha] += 1
    if counts != Counter({sha: 3 for sha in samples}):
        raise ValueError(f"{path}: expected three captures per sample")


def run_g3(debug_csv: Path | None, out: Path | None) -> None:
    splits = load_json(Path("evaluation/split.json"))["splits"]
    config = load_json(Path("configs/tv4/d1-config.json"))
    entries = [e for name in TV2_RUNS for e in splits[name]]
    validate_captures(PROCMON, entries, debugger=False)
    if debug_csv is not None:
        validate_captures(debug_csv, entries, debugger=True)
    dynamic = load_dynamic_csv(PROCMON, debug_csv, dynamic_ref=PROCMON.as_posix())
    inputs = {}
    for name, folder in TV2_RUNS.items():
        rows = load_tv2_per_sample(folder / "per-sample.csv", folder.as_posix())
        expected = {(mode, e["sample_id"], e["sha256"]) for e in splits[name]
                    for mode in ("d0", "static-only")}
        actual = {(r["mode"], r["sample_id"], r["sha256"]) for r in rows}
        if actual != expected or len(rows) != len(expected):
            raise ValueError(f"{name}: incomplete, mismatched or duplicate TV2 predictions")
        static_dir = STATIC / f"d1-input-{name}"
        static = load_static_dir(static_dir, static_dir.as_posix())
        if (set(static) != {e["sha256"] for e in splits[name]}
                or len(list(static_dir.glob("*.json"))) != len(static)):
            raise ValueError(f"{name}: incorrect static input SHA-256 set")
        inputs[name] = rows, static

    root = out if out is not None else G3
    provenance = {
        "build_id": "20261118-094956",
        "procmon": PROCMON.as_posix(),
        "debugger_csv": DEBUGGER.as_posix() if debug_csv == DEBUGGER else (debug_csv.name if debug_csv else None),
        "debugger_csv_sha256_lf": (
            hashlib.sha256(debug_csv.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if debug_csv else None
        ),
        "tv2_runs": {name: folder.as_posix() for name, folder in TV2_RUNS.items()},
    }
    summary = []
    for name, (rows, static) in inputs.items():
        dest = DEV if name == "dev" and out is None else root / f"{name}-eval"
        metrics = run_split_eval(name, splits[name], rows, static, dynamic, config, dest)
        if name == "test":
            render_comparison_svg(metrics, root / "mode-comparison.svg")
        for mode, values in metrics["modes"].items():
            record = {"split": name, "mode": mode, **values}
            record.update(record.pop("confusion_matrix"))
            summary.append(record)
        print(name, {k: v["scored_samples"] for k, v in metrics["modes"].items()})
    with (root / "metrics.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
    (root / "inputs.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 Week 8 official test & diagnostic evaluation runner.")
    parser.add_argument("--g3", action="store_true", help="Replay dev, test and diagnostic with TV2 and TV3 inputs")
    parser.add_argument("--procmon-only", action="store_true", help="Explicitly replay without debugger evidence")
    parser.add_argument("--write-evidence", action="store_true", help="Update the tracked G2/G3 evaluation files")
    parser.add_argument("--tv2-per-sample", type=Path)
    parser.add_argument("--tv2-evidence-prefix", type=str)
    parser.add_argument("--dynamic-csv", type=Path, default=None)
    parser.add_argument("--debug-csv", type=Path, default=None)
    parser.add_argument("--static-dir", type=Path, default=None)
    parser.add_argument("--out-root", type=Path)
    args = parser.parse_args()

    if args.out_root:
        output = args.out_root.resolve()
        if any(output.is_relative_to(folder.resolve()) or folder.resolve().is_relative_to(output)
               for folder in (DEV, G3)):
            parser.error("choose a replay directory outside the tracked evaluations, or use --g3 --write-evidence")

    if args.g3:
        if args.procmon_only and args.debug_csv:
            parser.error("--procmon-only and --debug-csv are mutually exclusive")
        if args.tv2_per_sample or args.tv2_evidence_prefix or args.static_dir or args.dynamic_csv:
            parser.error("--g3 uses the shared TV2 and Procmon inputs")
        if args.write_evidence and (args.out_root or args.procmon_only or args.debug_csv):
            parser.error("--write-evidence requires the shared G3 inputs and output paths")
        debugger = None if args.procmon_only else args.debug_csv or DEBUGGER
        run_g3(debugger, None if args.write_evidence else args.out_root or Path("artifacts/g3-replay"))
        return 0
    if args.write_evidence or args.procmon_only or not args.tv2_per_sample or not args.tv2_evidence_prefix:
        parser.error("use --g3 or supply --tv2-per-sample and --tv2-evidence-prefix")
    args.out_root = args.out_root or Path("artifacts/week8-replay")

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

