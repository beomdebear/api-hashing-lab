#!/usr/bin/env python3
"""TV4 Evaluator – Chấm kết luận của các bộ phát hiện theo split và ground truth (G2-TV4-01).

Quy tắc đánh giá:
- Chỉ evaluator được phép đọc `evaluation/ground-truth.csv`.
- Quy đổi trạng thái sang nhãn nhị phân:
    * `api_hashing_detected` -> positive
    * `dynamic_resolution_observed` / `dynamic_resolution_only` -> negative
    * `not_detected` -> negative
    * `analysis_failed` (hoặc thiếu prediction) -> báo riêng, KHÔNG tính negative.
- Nếu mẫu số bằng 0 khi tính Precision, Recall, F1, FPR -> ghi `null` (JSON) / `undefined`.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path
from typing import Any

DEFAULT_MODES = ("d0", "d1", "static-only", "dynamic-only")

STATUS_TO_BINARY: dict[str, str | None] = {
    "api_hashing_detected": "positive",
    "dynamic_resolution_observed": "negative",
    "dynamic_resolution_only": "negative",
    "not_detected": "negative",
    "analysis_failed": None,
}


def normalize_sha(value: str | None) -> str:
    return (value or "").strip().upper()


def is_valid_sha256(value: str) -> bool:
    return len(value) == 64 and all(ch in "0123456789ABCDEF" for ch in value)


def safe_div(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return round(numerator / denominator, 6)


def load_ground_truth(path: Path) -> dict[str, dict[str, str]]:
    """Đọc ground-truth.csv, lập chỉ mục theo sample_id."""
    gt: dict[str, dict[str, str]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sid = row["sample_id"].strip()
            gt[sid] = {
                "sample_id": sid,
                "sha256": normalize_sha(row["sha256"]),
                "label": row["label"].strip().lower(),
                "technique": row["technique"].strip(),
                "target_behavior_reached": row.get("target_behavior_reached", "").strip().lower(),
                "evaluation_role": row.get("evaluation_role", "main").strip().lower(),
            }
    return gt


def load_manifest_roles(path: Path) -> dict[str, dict[str, str]]:
    roles: dict[str, dict[str, str]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            roles[row["sample_id"].strip()] = {
                "role": row["role"].strip(),
                "variant": row["variant"].strip(),
                "group": row.get("group", "").strip(),
                "sha256": normalize_sha(row["sha256"]),
            }
    return roles


def load_split(path: Path, split_name: str) -> list[dict[str, str]]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    splits = data.get("splits", {})
    if split_name not in splits:
        raise ValueError(f"Split '{split_name}' không tồn tại trong {path}. Hợp lệ: {list(splits)}")
    return splits[split_name]


def load_predictions(path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    """Đọc predictions CSV theo khóa (mode, sample_id)."""
    preds: dict[tuple[str, str], dict[str, Any]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for line_no, row in enumerate(csv.DictReader(handle), start=2):
            mode = row["mode"].strip().lower()
            sid = row["sample_id"].strip()
            key = (mode, sid)
            if key in preds:
                raise ValueError(f"Trùng prediction cho ({mode}, {sid}) tại dòng {line_no}.")
            status = row["status"].strip().lower()
            if status not in STATUS_TO_BINARY:
                raise ValueError(
                    f"Trạng thái không hợp lệ '{status}' tại dòng {line_no}. "
                    f"Hợp lệ: {sorted(STATUS_TO_BINARY)}"
                )
            raw_ms = (row.get("analysis_ms") or "").strip()
            analysis_ms = float(raw_ms) if raw_ms else None
            preds[key] = {
                "mode": mode,
                "sample_id": sid,
                "sha256": normalize_sha(row.get("sha256")),
                "status": status,
                "analysis_ms": analysis_ms,
                "evidence_ref": (row.get("evidence_ref") or "").strip(),
            }
    return preds


def evaluate_predictions(
    split_name: str,
    split_entries: list[dict[str, str]],
    ground_truth: dict[str, dict[str, str]],
    manifest_roles: dict[str, dict[str, str]],
    predictions: dict[tuple[str, str], dict[str, Any]],
    modes: list[str],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Chấm toàn bộ các chế độ trên split chỉ định và trả về (metrics_report, per_sample_rows)."""
    per_sample_rows: list[dict[str, Any]] = []
    mode_metrics: dict[str, Any] = {}

    # Validate không trùng lặp trong split và khớp tuyệt đối SHA-256 giữa split.json, ground-truth.csv và manifest.csv
    seen_sids: set[str] = set()
    seen_shas: set[str] = set()
    for entry in split_entries:
        sid = entry["sample_id"].strip()
        expected_sha = normalize_sha(entry.get("sha256"))
        if not is_valid_sha256(expected_sha):
            raise ValueError(f"split.json có SHA-256 không hợp lệ cho {sid}: '{expected_sha}'.")
        if sid in seen_sids:
            raise ValueError(f"split.json bị trùng sample_id '{sid}' trong tập '{split_name}'.")
        if expected_sha in seen_shas:
            raise ValueError(f"split.json bị trùng sha256 '{expected_sha}' trong tập '{split_name}'.")
        seen_sids.add(sid)
        seen_shas.add(expected_sha)

        if sid not in ground_truth:
            raise ValueError(f"sample_id '{sid}' trong split.json không tồn tại trong ground-truth.csv.")
        if ground_truth[sid]["sha256"] != expected_sha:
            raise ValueError(f"SHA-256 giữa split.json và ground-truth.csv lệch nhau cho {sid}.")
        if sid not in manifest_roles:
            raise ValueError(f"sample_id '{sid}' trong split.json không tồn tại trong manifest.csv.")
        if manifest_roles[sid]["sha256"] != expected_sha:
            raise ValueError(f"SHA-256 giữa split.json và manifest.csv lệch nhau cho {sid}.")

    for mode in modes:
        tp = tn = fp = fn = 0
        failed_count = 0
        missing_count = 0
        sha_mismatch_count = 0
        latencies: list[float] = []

        for entry in split_entries:
            sid = entry["sample_id"].strip()
            expected_sha = normalize_sha(entry["sha256"])
            gt_row = ground_truth[sid]
            mf_row = manifest_roles[sid]
            role = mf_row.get("role", entry.get("role", ""))
            variant = mf_row.get("variant", entry.get("variant", ""))
            true_label = gt_row["label"]

            pred = predictions.get((mode, sid))
            if pred is None:
                missing_count += 1
                outcome = "missing_prediction"
                pred_status = "missing"
                pred_binary = None
                analysis_ms = None
                evidence_ref = ""
            elif not is_valid_sha256(pred["sha256"]) or pred["sha256"] != expected_sha:
                sha_mismatch_count += 1
                failed_count += 1
                outcome = "sha256_mismatch"
                pred_status = "analysis_failed"
                pred_binary = None
                analysis_ms = pred["analysis_ms"]
                evidence_ref = pred["evidence_ref"]
            else:
                pred_status = pred["status"]
                pred_binary = STATUS_TO_BINARY[pred_status]
                analysis_ms = pred["analysis_ms"]
                evidence_ref = pred["evidence_ref"]
                if analysis_ms is not None:
                    latencies.append(analysis_ms)

                if pred_binary is None:
                    failed_count += 1
                    outcome = "analysis_failed"
                elif true_label == "positive" and pred_binary == "positive":
                    tp += 1
                    outcome = "TP"
                elif true_label == "negative" and pred_binary == "negative":
                    tn += 1
                    outcome = "TN"
                elif true_label == "negative" and pred_binary == "positive":
                    fp += 1
                    outcome = "FP"
                elif true_label == "positive" and pred_binary == "negative":
                    fn += 1
                    outcome = "FN"
                else:
                    raise ValueError(f"Nhãn ground truth không hợp lệ cho {sid}: {true_label}")

            per_sample_rows.append(
                {
                    "split": split_name,
                    "mode": mode,
                    "sample_id": sid,
                    "role": role,
                    "variant": variant,
                    "sha256": expected_sha,
                    "ground_truth_label": true_label,
                    "target_behavior_reached": gt_row["target_behavior_reached"],
                    "predicted_status": pred_status,
                    "predicted_binary": pred_binary or "excluded",
                    "outcome": outcome,
                    "analysis_ms": "" if analysis_ms is None else analysis_ms,
                    "evidence_ref": evidence_ref,
                }
            )

        total_samples = len(split_entries)
        scored_samples = tp + tn + fp + fn
        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * tp, 2 * tp + fp + fn)
        fpr = safe_div(fp, fp + tn)
        coverage = safe_div(scored_samples, total_samples)
        mean_ms = round(sum(latencies) / len(latencies), 3) if latencies else None

        mode_metrics[mode] = {
            "total_samples": total_samples,
            "scored_samples": scored_samples,
            "analysis_failed_count": failed_count,
            "missing_prediction_count": missing_count,
            "sha256_mismatch_count": sha_mismatch_count,
            "coverage": coverage,
            "confusion_matrix": {"TP": tp, "TN": tn, "FP": fp, "FN": fn},
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "fpr": fpr,
            "mean_analysis_ms": mean_ms,
        }

    report = {
        "schema": "tv4-evaluation-metrics/1.0",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "split": split_name,
        "modes": mode_metrics,
        "scoring_policy": {
            "positive_statuses": ["api_hashing_detected"],
            "negative_statuses": ["dynamic_resolution_observed", "dynamic_resolution_only", "not_detected"],
            "excluded_from_binary_metrics": ["analysis_failed", "missing_prediction", "sha256_mismatch"],
            "zero_denominator_value": None,
        },
    }
    return report, per_sample_rows


def write_per_sample_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = [
        "split",
        "mode",
        "sample_id",
        "role",
        "variant",
        "sha256",
        "ground_truth_label",
        "target_behavior_reached",
        "predicted_status",
        "predicted_binary",
        "outcome",
        "analysis_ms",
        "evidence_ref",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 Evaluator for API hashing detectors.")
    parser.add_argument("--split", required=True, choices=["dev", "test", "diagnostic"])
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--modes", nargs="+", default=list(DEFAULT_MODES))
    parser.add_argument("--split-file", type=Path, default=Path("evaluation/split.json"))
    parser.add_argument("--ground-truth", type=Path, default=Path("evaluation/ground-truth.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("evaluation/manifest.csv"))
    args = parser.parse_args()

    split_entries = load_split(args.split_file, args.split)
    ground_truth = load_ground_truth(args.ground_truth)
    manifest_roles = load_manifest_roles(args.manifest)
    predictions = load_predictions(args.predictions)

    modes = [m.strip().lower() for m in args.modes]
    report, per_sample_rows = evaluate_predictions(
        split_name=args.split,
        split_entries=split_entries,
        ground_truth=ground_truth,
        manifest_roles=manifest_roles,
        predictions=predictions,
        modes=modes,
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = args.out_dir / "metrics.json"
    per_sample_path = args.out_dir / "per-sample.csv"
    metrics_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_per_sample_csv(per_sample_path, per_sample_rows)
    print(f"Wrote {metrics_path} and {per_sample_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

