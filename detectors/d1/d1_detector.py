#!/usr/bin/env python3
"""Bộ phát hiện D1 tích hợp static (TV2) + dynamic/memory (TV3) (G2-TV4-02).

Nguyên tắc thiết kế (cập nhật sau re-review TV3 trên PR #16):
- Độc lập hoàn toàn với ground truth: KHÔNG đọc `evaluation/ground-truth.csv`,
  `role`, `variant` hay log tự khai của PoC.
- Khớp dữ liệu giữa static JSON (TV2) và dynamic CSV (TV3) tuyệt đối theo `sha256`.
- Kiểm tra whitelist enum chặt cho `api_resolution_status` và `indirect_call_status`:
  trường hợp `api_resolution_status=observed` + `indirect_call_status=not_measured`
  trả `analysis_failed` (KHÔNG rơi xuống `not_detected`).
- Khử trùng lặp theo `run_id`: hai bản ghi cùng `(sha256, run_id)` (ví dụ Procmon +
  debugger của cùng một lượt, hoặc dòng bị lặp) được hợp nhất thành 1 lượt duy nhất;
  bản ghi thiếu `run_id` hợp lệ không được đếm vào đa số `>= 2/3`.
- Xuất một trong 4 trạng thái chuẩn: `api_hashing_detected`,
  `dynamic_resolution_observed`, `not_detected`, `analysis_failed`.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import time
from collections import Counter
from pathlib import Path
from typing import Any

STATUS_TO_BINARY: dict[str, str] = {
    "api_hashing_detected": "positive",
    "dynamic_resolution_observed": "negative",
    "not_detected": "negative",
    "analysis_failed": "excluded_failed",
}

VALID_API_RESOLUTION = frozenset({"observed", "not_observed"})
VALID_INDIRECT_CALL = frozenset({"true", "false", "observed", "not_observed"})
INVALID_RUN_ID_TOKENS = frozenset({"", "missing", "none", "null", "n/a", "unknown"})


def normalize_sha(value: str | None) -> str:
    return (value or "").strip().upper()


def is_valid_sha256(value: str) -> bool:
    return len(value) == 64 and all(ch in "0123456789ABCDEF" for ch in value)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_static_dir(
    static_dir: Path | None,
    ref_prefix: str | None = None,
) -> dict[str, tuple[dict[str, Any], str]]:
    """Đọc thư mục JSON static đầu vào của TV2, lập chỉ mục theo SHA-256."""
    by_sha: dict[str, tuple[dict[str, Any], str]] = {}
    if static_dir is None or not static_dir.exists():
        return by_sha
    for path in sorted(static_dir.glob("*.json")):
        data = load_json(path)
        sha = normalize_sha(data.get("sha256"))
        if is_valid_sha256(sha):
            ref = f"{ref_prefix.rstrip('/')}/{path.name}" if ref_prefix else str(path)
            by_sha[sha] = (data, ref)
    return by_sha


def load_dynamic_csv(
    dynamic_csv: Path | None,
    debug_csv: Path | None = None,
    dynamic_ref: str | None = None,
    debug_ref: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Đọc bảng dynamic features (và debug reference nếu có) của TV3, nhóm theo SHA-256."""
    by_sha: dict[str, list[dict[str, Any]]] = {}

    if dynamic_csv is not None and dynamic_csv.exists():
        with dynamic_csv.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            has_vm_sha_col = "binary_sha256_vm" in (reader.fieldnames or [])
            for row in reader:
                sha = normalize_sha(row.get("binary_sha256_vm") if has_vm_sha_col else row.get("sha256"))
                if not is_valid_sha256(sha):
                    continue
                by_sha.setdefault(sha, []).append(
                    {
                        "source": "dynamic",
                        "run_id": (row.get("run_id") or "").strip(),
                        "collector_status": (row.get("collector_status") or "").strip().lower(),
                        "api_resolution_status": (row.get("api_resolution_status") or "").strip().lower(),
                        "indirect_call_status": (row.get("indirect_call_status") or "").strip().lower(),
                        "module_map_status": (row.get("module_map_status") or "").strip().lower(),
                        "memory_snapshot_status": (row.get("memory_snapshot_status") or "").strip().lower(),
                        "ref": dynamic_ref or (row.get("trace_path") or str(dynamic_csv)).strip(),
                    }
                )

    if debug_csv is not None and debug_csv.exists():
        with debug_csv.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                vm_sha = normalize_sha(row.get("binary_sha256_vm"))
                if not is_valid_sha256(vm_sha):
                    continue
                res_st = (row.get("resolution_status") or row.get("api_resolution_status") or "").strip().lower()
                by_sha.setdefault(vm_sha, []).append(
                    {
                        "source": "memory",
                        "run_id": (row.get("run_id") or "").strip(),
                        "collector_status": "success" if res_st in VALID_API_RESOLUTION else "incomplete",
                        "api_resolution_status": res_st,
                        "indirect_call_status": (row.get("indirect_call_status") or "").strip().lower(),
                        "module_map_status": "observed" if row.get("module_base") else "missing",
                        "memory_snapshot_status": (row.get("memory_snapshot_status") or "not_measured").strip().lower(),
                        "ref": debug_ref or (row.get("evidence_path") or str(debug_csv)).strip(),
                    }
                )

    return by_sha


def evaluate_static(
    static_record: tuple[dict[str, Any], str] | None,
    config: dict[str, Any],
) -> tuple[str, str, list[dict[str, Any]]]:
    """Đánh giá nhánh static-only từ đầu vào TV2."""
    if static_record is None:
        return (
            "analysis_failed",
            "Không tìm thấy bản ghi static features khớp SHA-256.",
            [{"source": "static", "signal": "missing_static_input", "detail": "Chưa có static JSON khớp SHA-256.", "ref": None}],
        )

    data, ref = static_record
    if data.get("analysis_status") != "ok":
        return (
            "analysis_failed",
            f"Trạng thái phân tích tĩnh không đạt ok ({data.get('analysis_status')}).",
            [{"source": "static", "signal": "static_analysis_error", "detail": str(data.get("analysis_status")), "ref": ref}],
        )

    values = data.get("values") or {}
    missing_fields = set(data.get("missing") or [])
    rules = config["static_rules"]
    chain_fields: list[str] = rules["required_chain_fields"]
    core_fields: list[str] = rules["strict_core_fields"]

    missing_required = [
        f for f in chain_fields if f in missing_fields or values.get(f) is None
    ]
    if missing_required:
        return (
            "analysis_failed",
            f"Thiếu hoặc null ở các trường quan hệ tĩnh bắt buộc: {', '.join(missing_required)}.",
            [
                {
                    "source": "static",
                    "signal": "null_required_static_fields",
                    "detail": f"missing={missing_required}",
                    "ref": ref,
                }
            ],
        )

    chain_scores = {f: float(values[f]) for f in chain_fields}
    min_chain = float(rules["min_chain_score"])
    min_core = float(rules["min_strict_core_score"])

    full_chain_ok = all(chain_scores[f] >= min_chain for f in chain_fields)
    core_ok = all(chain_scores[f] >= min_core for f in core_fields)

    if full_chain_ok and core_ok:
        return (
            "api_hashing_detected",
            "Phát hiện đủ chuỗi quan hệ tĩnh export -> hash -> compare -> select -> resolve -> indirect call.",
            [
                {
                    "source": "static",
                    "signal": "full_api_hashing_chain",
                    "detail": json.dumps(chain_scores, ensure_ascii=False),
                    "ref": ref,
                }
            ],
        )

    imports_gpa = float(values.get("imports_get_proc_address") or 0)
    gpa_calls = float(values.get("get_proc_address_calls") or 0)
    dyn_name_calls = float(values.get("dynamic_name_calls") or 0)
    if imports_gpa >= 1 and (gpa_calls >= 1 or dyn_name_calls >= 1):
        return (
            "dynamic_resolution_observed",
            "Thấy lời gọi GetProcAddress nhưng không có đủ chuỗi quan hệ API hashing.",
            [
                {
                    "source": "static",
                    "signal": "get_proc_address_without_hash_chain",
                    "detail": f"imports_get_proc_address={imports_gpa}, get_proc_address_calls={gpa_calls}, chain={chain_scores}",
                    "ref": ref,
                }
            ],
        )

    return (
        "not_detected",
        "Không phát hiện chuỗi API hashing hay phân giải API động qua GetProcAddress.",
        [
            {
                "source": "static",
                "signal": "no_api_hashing_static_evidence",
                "detail": f"hash_like_loops={values.get('hash_like_loops')}, get_proc_address_calls={gpa_calls}",
                "ref": ref,
            }
        ],
    )


def merge_records_same_run(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Hợp nhất nhiều bản ghi cùng run_id (ví dụ Procmon + debugger) thành 1 lượt chạy duy nhất."""
    merged = dict(records[0])
    refs: list[str] = []
    for rec in records:
        if rec.get("ref") and rec["ref"] not in refs:
            refs.append(str(rec["ref"]))
        # Nếu bất kỳ nguồn nào của cùng run_id đã đo được trường hợp lệ trong whitelist, ưu tiên giá trị đã đo
        if rec.get("collector_status") == "success":
            merged["collector_status"] = "success"
        if rec.get("api_resolution_status") in VALID_API_RESOLUTION:
            merged["api_resolution_status"] = rec["api_resolution_status"]
        if rec.get("indirect_call_status") in VALID_INDIRECT_CALL:
            merged["indirect_call_status"] = rec["indirect_call_status"]
        if rec.get("module_map_status") == "observed":
            merged["module_map_status"] = "observed"
    merged["ref"] = " | ".join(refs) if refs else None
    merged["merged_record_count"] = len(records)
    return merged


def evaluate_dynamic_single_run(row: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Quy đổi một lượt chạy dynamic (đã khử trùng run_id) theo whitelist enum nghiêm ngặt."""
    run_id = (row.get("run_id") or "").strip()
    if run_id.lower() in INVALID_RUN_ID_TOKENS:
        return (
            "analysis_failed",
            {
                "source": row["source"],
                "signal": "missing_run_id_cannot_deduplicate",
                "detail": f"Bản ghi thiếu run_id hợp lệ ('{run_id}'), không thể khử trùng lặp lượt chạy.",
                "ref": row.get("ref"),
            },
        )

    if row.get("collector_status") != "success":
        return (
            "analysis_failed",
            {
                "source": row["source"],
                "signal": "collector_not_success",
                "detail": f"run_id={run_id} collector_status={row.get('collector_status')}",
                "ref": row.get("ref"),
            },
        )

    res_status = (row.get("api_resolution_status") or "").strip().lower()
    ind_status = (row.get("indirect_call_status") or "").strip().lower()

    if res_status not in VALID_API_RESOLUTION:
        return (
            "analysis_failed",
            {
                "source": row["source"],
                "signal": "api_resolution_not_measured_or_invalid",
                "detail": f"run_id={run_id} api_resolution_status={res_status}",
                "ref": row.get("ref"),
            },
        )

    if res_status == "not_observed":
        return (
            "not_detected",
            {
                "source": row["source"],
                "signal": "measured_no_runtime_dynamic_resolution",
                "detail": f"run_id={run_id} api_resolution={res_status}, indirect_call={ind_status}",
                "ref": row.get("ref"),
            },
        )

    # res_status == "observed": bắt buộc indirect_call_status phải nằm trong whitelist đã đo
    if ind_status not in VALID_INDIRECT_CALL:
        return (
            "analysis_failed",
            {
                "source": row["source"],
                "signal": "indirect_call_not_measured_after_observed_resolve",
                "detail": f"run_id={run_id} api_resolution=observed nhưng indirect_call_status={ind_status} (không quy về not_detected).",
                "ref": row.get("ref"),
            },
        )

    if ind_status in {"true", "observed"}:
        return (
            "dynamic_resolution_observed",
            {
                "source": row["source"],
                "signal": "runtime_resolve_and_indirect_call",
                "detail": f"run_id={run_id} api_resolution={res_status}, indirect_call={ind_status}",
                "ref": row.get("ref"),
            },
        )

    return (
        "dynamic_resolution_observed",
        {
            "source": row["source"],
            "signal": "runtime_resolve_observed_without_indirect_call",
            "detail": f"run_id={run_id} api_resolution={res_status}, indirect_call={ind_status}",
            "ref": row.get("ref"),
        },
    )


def aggregate_dynamic_runs(
    runs: list[dict[str, Any]],
    config: dict[str, Any],
) -> tuple[str, str, list[dict[str, Any]], dict[str, Any]]:
    """Khử trùng lặp theo run_id rồi gộp đa số (>= min_valid_runs_for_majority)."""
    dyn_cfg = config["dynamic_rules"]
    min_valid = 1 if dyn_cfg.get("allow_single_run_in_dev") else int(dyn_cfg["min_valid_runs_for_majority"])

    if not runs:
        agg = {
            "raw_records_considered": 0,
            "total_runs_considered": 0,
            "valid_runs": 0,
            "min_valid_runs_required": min_valid,
            "rule": f"dedup_by_run_id_then_majority>={min_valid}",
        }
        return (
            "analysis_failed",
            "Không có bản ghi telemetry dynamic/memory nào khớp SHA-256.",
            [{"source": "dynamic", "signal": "missing_matching_dynamic_telemetry", "detail": "0 runs matched SHA-256", "ref": None}],
            agg,
        )

    grouped_by_run_id: dict[str, list[dict[str, Any]]] = {}
    invalid_run_id_records: list[dict[str, Any]] = []
    for row in runs:
        rid = (row.get("run_id") or "").strip()
        if rid.lower() in INVALID_RUN_ID_TOKENS:
            invalid_run_id_records.append(row)
        else:
            grouped_by_run_id.setdefault(rid, []).append(row)

    dedup_runs = [merge_records_same_run(group) for group in grouped_by_run_id.values()]

    run_statuses: list[str] = []
    evidences: list[dict[str, Any]] = []
    for row in dedup_runs:
        st, ev = evaluate_dynamic_single_run(row)
        run_statuses.append(st)
        evidences.append(ev)
    for bad_row in invalid_run_id_records:
        st, ev = evaluate_dynamic_single_run(bad_row)
        run_statuses.append(st)
        evidences.append(ev)

    valid_statuses = [s for s in run_statuses if s != "analysis_failed"]
    agg = {
        "raw_records_considered": len(runs),
        "total_runs_considered": len(dedup_runs),
        "invalid_run_id_records": len(invalid_run_id_records),
        "valid_runs": len(valid_statuses),
        "min_valid_runs_required": min_valid,
        "rule": f"dedup_by_run_id_then_majority>={min_valid}",
    }

    if len(valid_statuses) < min_valid:
        return (
            "analysis_failed",
            f"Chỉ có {len(valid_statuses)}/{len(dedup_runs)} lượt dynamic độc lập hợp lệ (yêu cầu tối thiểu {min_valid}).",
            evidences,
            agg,
        )

    counts = Counter(valid_statuses)
    top_status, top_count = counts.most_common(1)[0]
    if top_count < min_valid:
        return (
            "analysis_failed",
            f"Các lượt dynamic không đạt đa số tối thiểu {min_valid}: {dict(counts)}.",
            evidences,
            agg,
        )

    evidences.append(
        {
            "source": "aggregator",
            "signal": "majority_vote_passed",
            "detail": f"status={top_status} ({top_count}/{len(valid_statuses)} valid deduplicated runs)",
            "ref": None,
        }
    )
    return (
        top_status,
        f"Gộp đa số {top_count}/{len(valid_statuses)} lượt dynamic hợp lệ -> {top_status}.",
        evidences,
        agg,
    )


def fuse_d1(
    static_result: tuple[str, str, list[dict[str, Any]]],
    dynamic_result: tuple[str, str, list[dict[str, Any]], dict[str, Any]],
    config: dict[str, Any],
) -> tuple[str, str, list[dict[str, Any]], dict[str, Any]]:
    """Ghép kết luận static và dynamic thành D1 theo cấu hình đã chốt."""
    s_status, s_reason, s_ev = static_result
    d_status, d_reason, d_ev, d_agg = dynamic_result
    combined_ev = s_ev + d_ev
    allow_fallback = bool(config["fusion_rules"].get("allow_static_fallback_when_dynamic_missing", False))

    if s_status == "analysis_failed":
        return ("analysis_failed", f"Static thất bại: {s_reason}", combined_ev, d_agg)

    if d_status == "analysis_failed":
        if allow_fallback:
            return (s_status, f"Fallback static do thiếu dynamic ({d_reason}); static -> {s_status}.", combined_ev, d_agg)
        return (
            "analysis_failed",
            f"Thiếu hoặc lỗi telemetry dynamic khớp SHA-256 ({d_reason}); D1 không tự coi là negative hay fallback static-only.",
            combined_ev,
            d_agg,
        )

    if s_status == "api_hashing_detected" and d_status == "dynamic_resolution_observed":
        return (
            "api_hashing_detected",
            "Bằng chứng kép: static xác nhận chuỗi API hashing và runtime xác nhận resolve động.",
            combined_ev,
            d_agg,
        )

    if s_status == "api_hashing_detected" and d_status == "not_detected":
        return (
            "api_hashing_detected",
            "Static xác nhận đủ chuỗi API hashing; đường thực thi động không kích hoạt resolve (giới hạn bao phủ runtime).",
            combined_ev,
            d_agg,
        )

    if s_status == "dynamic_resolution_observed" or d_status == "dynamic_resolution_observed":
        return (
            "dynamic_resolution_observed",
            "Quan sát được phân giải API động nhưng không có đủ chuỗi bằng chứng API hashing.",
            combined_ev,
            d_agg,
        )

    return (
        "not_detected",
        "Cả static và dynamic đều không ghi nhận bằng chứng API hashing hay phân giải động.",
        combined_ev,
        d_agg,
    )


def predict_sample(
    sample_id: str,
    sha256: str,
    mode: str,
    static_map: dict[str, tuple[dict[str, Any], str]],
    dynamic_map: dict[str, list[dict[str, Any]]],
    config: dict[str, Any],
) -> dict[str, Any]:
    """Chạy dự đoán cho 1 mẫu theo chế độ (`d1`, `static-only`, `dynamic-only`)."""
    t0 = time.perf_counter()
    norm_sha = normalize_sha(sha256)
    static_res = evaluate_static(static_map.get(norm_sha), config)
    dynamic_res = aggregate_dynamic_runs(dynamic_map.get(norm_sha, []), config)

    if mode == "static-only":
        status, reason, evidence = static_res
        aggregation = None
    elif mode == "dynamic-only":
        status, reason, evidence, aggregation = dynamic_res
    elif mode == "d1":
        status, reason, evidence, aggregation = fuse_d1(static_res, dynamic_res, config)
    else:
        raise ValueError(f"Chế độ không được hỗ trợ bởi d1_detector: {mode}")

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return {
        "schema": "tv4-prediction/1.0",
        "detector": {
            "name": config.get("detector_name", "D1"),
            "version": "1.1.0",
            "config_version": config.get("version", "1.1.0"),
        },
        "mode": mode,
        "sample_id": sample_id,
        "sha256": norm_sha,
        "status": status,
        "binary_verdict": STATUS_TO_BINARY[status],
        "reason": reason,
        "evidence": evidence,
        "aggregation": aggregation,
        "analysis_ms": elapsed_ms,
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    }


def load_target_samples(manifest_path: Path, sample_ids: list[str] | None) -> list[tuple[str, str]]:
    """Chỉ đọc cặp (sample_id, sha256) từ manifest; tuyệt đối không đọc nhãn/role/variant."""
    selected = set(sample_ids) if sample_ids else None
    targets: list[tuple[str, str]] = []
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sid = row["sample_id"].strip()
            if selected is not None and sid not in selected:
                continue
            targets.append((sid, normalize_sha(row["sha256"])))
    return targets


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 D1 Detector (static + dynamic fusion).")
    parser.add_argument("--manifest", type=Path, default=Path("evaluation/manifest.csv"))
    parser.add_argument("--config", type=Path, default=Path("configs/tv4/d1-config.json"))
    parser.add_argument("--static-dir", type=Path, default=None)
    parser.add_argument("--static-ref-prefix", type=str, default=None)
    parser.add_argument("--dynamic-csv", type=Path, default=None)
    parser.add_argument("--dynamic-ref", type=str, default=None)
    parser.add_argument("--debug-csv", type=Path, default=None)
    parser.add_argument("--debug-ref", type=str, default=None)
    parser.add_argument("--modes", nargs="+", default=["d1", "static-only", "dynamic-only"])
    parser.add_argument("--sample-ids", nargs="+", default=None)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    config = load_json(args.config)
    static_map = load_static_dir(args.static_dir, args.static_ref_prefix)
    dynamic_map = load_dynamic_csv(args.dynamic_csv, args.debug_csv, args.dynamic_ref, args.debug_ref)
    targets = load_target_samples(args.manifest, args.sample_ids)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    csv_rows: list[dict[str, Any]] = []

    for mode in args.modes:
        mode_dir = args.out_dir / mode
        mode_dir.mkdir(parents=True, exist_ok=True)
        for sid, sha in targets:
            pred = predict_sample(sid, sha, mode, static_map, dynamic_map, config)
            pred_path = mode_dir / f"{sid}.json"
            pred_path.write_text(json.dumps(pred, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            csv_rows.append(
                {
                    "mode": mode,
                    "sample_id": sid,
                    "sha256": sha,
                    "status": pred["status"],
                    "analysis_ms": pred["analysis_ms"],
                    "evidence_ref": pred_path.as_posix(),
                }
            )

    csv_path = args.out_dir / "predictions.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["mode", "sample_id", "sha256", "status", "analysis_ms", "evidence_ref"],
        )
        writer.writeheader()
        writer.writerows(csv_rows)

    print(f"Wrote {len(csv_rows)} predictions to {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
