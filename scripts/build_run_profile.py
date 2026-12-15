#!/usr/bin/env python3
"""Ghép static, runtime trace và marker thành hồ sơ chạy theo run_id (G1-TV4-03).

Nguyên tắc ràng buộc (cập nhật theo review TV3 trên PR #15):
1. Phân biệt rõ `same_run_evidence` (khớp SHA-256 + `batch_id` + `run_id` + `PID >= 1`, không chấp nhận thiếu/placeholder) và `same_binary_evidence`
   (khớp SHA-256 nhưng khác hoặc thiếu `batch_id`/`run_id`/`PID`).
2. Tách rõ xác minh SHA-256 theo manifest với xác minh byte binary trên VM (`binary_sha256_vm`);
   nếu cột `binary_sha256_vm` tồn tại nhưng rỗng/`not_verified`/`missing` thì không nhận là khớp.
3. Kiểm tra chất lượng nguồn: static phải có `analysis_status=ok` và đủ 6 trường chuỗi quan hệ;
   dynamic muốn đạt `d1_runtime_ready` phải có `collector_status=success` và đã đo `api_resolution_status`
   + `indirect_call_status` (không `not_measured`).
4. TV4 xác minh độc lập nội dung/hash marker (`D08 LAB MARKER`), tách biệt với cờ correctness của TV1.
5. Không đọc `ground-truth.csv` để tránh rò rỉ nhãn vào luồng dữ liệu/detector.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_MARKER_TEXT = "D08 LAB MARKER"

REQUIRED_STATIC_CHAIN_FEATURES = (
    "export_names_enumerated",
    "export_name_to_hash",
    "hash_to_compare",
    "compare_to_name_selection",
    "selection_to_resolve",
    "resolve_to_pointer_use",
)

VALID_MEASURED_API_RESOLUTION = frozenset({"observed", "not_observed"})
VALID_MEASURED_INDIRECT_CALL = frozenset({"true", "false", "observed", "not_observed"})
INVALID_PLACEHOLDER_TOKENS = frozenset({"", "missing", "unknown", "none", "null", "n/a", "na", "tbd"})


def normalize_optional_token(value: str | None) -> str | None:
    text = (value or "").strip()
    return None if text.lower() in INVALID_PLACEHOLDER_TOKENS else text


def normalize_indirect_semantic(value: str) -> str:
    return "observed" if value in {"true", "observed"} else "not_observed"


def normalize_sha(value: str | None) -> str:
    """Chuẩn hóa chuỗi SHA-256 sang chữ hoa không khoảng trắng."""
    if not value:
        return ""
    return value.strip().upper()


def is_valid_sha256(value: str) -> bool:
    return len(value) == 64 and all(ch in "0123456789ABCDEF" for ch in value)


def parse_valid_pid(value: Any) -> int | None:
    """Chỉ chấp nhận PID là số nguyên dương (>= 1); giá trị <= 0 (0, -1) coi là không hợp lệ."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text or text.lower() in {"missing", "none", "null", "n/a"}:
        return None
    try:
        parsed = int(text)
    except ValueError:
        return None
    return parsed if parsed >= 1 else None


def load_manifest(manifest_path: Path) -> dict[str, dict[str, str]]:
    """Đọc manifest.csv và lập chỉ mục theo SHA-256."""
    by_sha: dict[str, dict[str, str]] = {}
    with manifest_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            sha = normalize_sha(row.get("sha256"))
            if sha:
                by_sha[sha] = row
    return by_sha


def load_json_file(path: Path) -> dict[str, Any]:
    """Đọc tệp JSON (hỗ trợ cả UTF-8 có BOM)."""
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def verify_marker_independently(
    run_meta: dict[str, Any],
    marker_file: Path | None,
    marker_text: str | None,
) -> dict[str, Any]:
    """Tách biệt cờ correctness của TV1 với xác minh độc lập nội dung/hash marker bởi TV4."""
    upstream_claimed: bool | None = None
    if "correctness_pass" in run_meta or "marker_content_ok" in run_meta:
        upstream_claimed = bool(run_meta.get("marker_exists") and run_meta.get("marker_content_ok"))

    meta_marker_sha = normalize_sha(run_meta.get("marker_sha256")) or None
    observed_text: str | None = None
    computed_sha: str | None = None
    method = "not_independently_verified"
    tv4_verified = False

    if marker_file is not None and marker_file.exists():
        raw_bytes = marker_file.read_bytes()
        computed_sha = hashlib.sha256(raw_bytes).hexdigest().upper()
        observed_text = raw_bytes.decode("utf-8-sig", errors="replace").strip()
        content_ok = observed_text == EXPECTED_MARKER_TEXT
        sha_ok = meta_marker_sha is None or computed_sha == meta_marker_sha
        tv4_verified = content_ok and sha_ok
        method = "tv4_marker_file_content_and_sha256" if tv4_verified else "tv4_marker_file_mismatch"
    elif marker_text is not None:
        observed_text = marker_text.strip()
        tv4_verified = False
        method = (
            "marker_text_only_no_file"
            if observed_text == EXPECTED_MARKER_TEXT
            else "tv4_marker_text_mismatch"
        )

    return {
        "upstream_correctness_claimed": upstream_claimed,
        "tv4_marker_verified": tv4_verified,
        "marker_verification_method": method,
        "marker_content": observed_text,
        "marker_sha256": computed_sha or meta_marker_sha,
    }


def parse_static_evidence(
    expected_sha: str,
    static_json_path: Path | None,
    static_ref: str | None,
) -> dict[str, Any]:
    """Kiểm tra SHA-256 và độ đầy đủ 6 đặc trưng chuỗi quan hệ tĩnh (TV2)."""
    if static_json_path is None:
        return {
            "status": "missing",
            "sha256_match": False,
            "quality_ok": False,
            "analysis_id": None,
            "analysis_status": None,
            "missing_required_features": list(REQUIRED_STATIC_CHAIN_FEATURES),
            "source_ref": static_ref,
            "summary": None,
        }

    data = load_json_file(static_json_path)
    actual_sha = normalize_sha(data.get("sha256"))
    ref_label = static_ref or str(static_json_path)

    if actual_sha != expected_sha:
        return {
            "status": "sha256_mismatch_rejected",
            "sha256_match": False,
            "quality_ok": False,
            "analysis_id": data.get("analysis_id"),
            "analysis_status": data.get("analysis_status"),
            "missing_required_features": list(REQUIRED_STATIC_CHAIN_FEATURES),
            "expected_sha256": expected_sha,
            "actual_sha256": actual_sha or "missing",
            "source_ref": ref_label,
            "summary": None,
        }

    values = data.get("values") or {}
    declared_missing = set(data.get("missing") or [])
    missing_req = [
        f for f in REQUIRED_STATIC_CHAIN_FEATURES if f in declared_missing or values.get(f) is None
    ]
    analysis_ok = data.get("analysis_status") == "ok"
    quality_ok = analysis_ok and len(missing_req) == 0

    return {
        "status": "matched_complete" if quality_ok else "incomplete_or_failed",
        "sha256_match": True,
        "quality_ok": quality_ok,
        "analysis_id": data.get("analysis_id"),
        "analysis_status": data.get("analysis_status"),
        "missing_required_features": missing_req,
        "source_ref": ref_label,
        "summary": {
            "schema": data.get("schema"),
            "features_content_sha256": data.get("features_content_sha256"),
            "values": values,
            "missing": data.get("missing", []),
        },
    }


def is_record_d1_runtime_ready(record: dict[str, Any]) -> bool:
    """Bản ghi runtime chỉ đủ cho D1 khi collector=success và status nằm trong whitelist enum đã đo."""
    collector_ok = str(record.get("collector_status") or "").lower() == "success"
    api_res = str(record.get("api_resolution_status") or "").lower()
    ind_call = str(record.get("indirect_call_status") or "").lower()
    return (
        collector_ok
        and api_res in VALID_MEASURED_API_RESOLUTION
        and ind_call in VALID_MEASURED_INDIRECT_CALL
    )


def inspect_trace_csv(
    role: str,
    expected_sha: str,
    expected_run_id: str,
    expected_pid: int | None,
    expected_batch_id: str | None,
    csv_path: Path,
    source_kind: str,
    source_ref: str | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Quét CSV runtime/debug của TV3, phân loại thành (same_run, same_binary, mismatched)."""
    same_run: list[dict[str, Any]] = []
    same_binary: list[dict[str, Any]] = []
    mismatched: list[dict[str, Any]] = []
    ref_label = source_ref or str(csv_path)

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        has_vm_sha_col = "binary_sha256_vm" in fieldnames
        require_vm_sha = has_vm_sha_col or source_kind == "debugger_reference"

        for row in reader:
            row_sample = (row.get("sample_id") or "").strip()
            if row_sample != role:
                continue

            row_run_id_raw = (row.get("run_id") or "").strip()
            row_run_id = row_run_id_raw or "missing"
            row_batch_id = normalize_optional_token(row.get("batch_id"))
            row_pid = parse_valid_pid(row.get("pid") or row.get("debug_pid"))
            manifest_sha_col = normalize_sha(row.get("sha256"))
            vm_sha = normalize_sha(row.get("binary_sha256_vm")) if has_vm_sha_col else ""
            host_sha = normalize_sha(row.get("reported_host_sha256"))

            collector_status = (row.get("collector_status") or "").strip().lower() or "missing"
            api_res_status = (
                row.get("api_resolution_status") or row.get("resolution_status") or ""
            ).strip().lower()
            ind_call_status = (row.get("indirect_call_status") or "").strip().lower()

            record: dict[str, Any] = {
                "source_kind": source_kind,
                "telemetry_source": (row.get("telemetry_source") or source_kind).strip(),
                "batch_id": row_batch_id,
                "run_id": row_run_id,
                "pid": row_pid,
                "build_id": (row.get("build_id") or "missing").strip(),
                "collector_status": collector_status or "unknown",
                "api_resolution_status": api_res_status or "missing",
                "indirect_call_status": ind_call_status or "missing",
                "module_map_status": (row.get("module_map_status") or "").strip().lower() or None,
                "memory_snapshot_status": (row.get("memory_snapshot_status") or "").strip().lower() or None,
                "manifest_sha256_observed": manifest_sha_col or None,
                "vm_binary_sha256": vm_sha or None,
                "reported_host_sha256": host_sha or None,
                "source_ref": ref_label,
                "evidence_path": (row.get("trace_path") or row.get("evidence_path") or "").strip() or None,
            }

            # Bắt buộc binary_sha256_vm đối với debugger_reference hoặc khi cột có mặt; kiểm tra nhất quán với sha256
            if require_vm_sha:
                vm_verified = is_valid_sha256(vm_sha) and vm_sha == expected_sha
                sha_consistent = (not manifest_sha_col) or (manifest_sha_col == vm_sha)
                record["vm_binary_sha256_verified"] = vm_verified and sha_consistent
                record["hash_verification_level"] = (
                    "vm_sha256_verified" if (vm_verified and sha_consistent) else "vm_sha256_unverified"
                )
                if not vm_verified or not sha_consistent:
                    record["rejection_reason"] = (
                        f"binary_sha256_vm thiếu, chưa xác minh hoặc mâu thuẫn với sha256 (expected={expected_sha}, vm={vm_sha or 'missing'}, sha256={manifest_sha_col or 'none'})"
                    )
                    mismatched.append(record)
                    continue
            else:
                manifest_match = is_valid_sha256(manifest_sha_col) and manifest_sha_col == expected_sha
                record["vm_binary_sha256_verified"] = False
                record["hash_verification_level"] = (
                    "manifest_sha256_match_only" if manifest_match else "sha256_mismatch"
                )
                if not manifest_match:
                    record["rejection_reason"] = (
                        f"SHA-256 lệch manifest (expected={expected_sha}, observed={manifest_sha_col or 'missing'})"
                    )
                    mismatched.append(record)
                    continue

            record["d1_runtime_ready"] = is_record_d1_runtime_ready(record)

            # Phân biệt same_run_evidence vs same_binary_evidence: chặn placeholder run_id và kiểm tra batch_id
            run_id_valid = row_run_id.lower() not in INVALID_PLACEHOLDER_TOKENS
            run_id_matches = run_id_valid and row_run_id == expected_run_id
            pid_matches = (
                expected_pid is not None
                and expected_pid >= 1
                and row_pid is not None
                and row_pid >= 1
                and row_pid == expected_pid
            )
            batch_matches = (
                expected_batch_id is not None
                and row_batch_id is not None
                and row_batch_id == expected_batch_id
            )
            if run_id_matches and pid_matches and batch_matches:
                record["link_scope"] = "same_run_evidence"
                same_run.append(record)
            else:
                record["link_scope"] = "same_binary_evidence"
                record["same_run_mismatch_reason"] = (
                    f"Cùng SHA-256 nhưng khác lượt/batch hoặc run_id không hợp lệ "
                    f"(expected run_id={expected_run_id}, pid={expected_pid}, batch={expected_batch_id}; "
                    f"observed run_id={row_run_id}, pid={row_pid}, batch={row_batch_id})"
                )
                same_binary.append(record)

    return same_run, same_binary, mismatched


def build_profile(
    manifest_path: Path,
    run_metadata_path: Path,
    run_metadata_ref: str | None = None,
    marker_file: Path | None = None,
    marker_text: str | None = None,
    static_json_path: Path | None = None,
    static_ref: str | None = None,
    trace_csv_paths: list[tuple[Path, str | None]] | None = None,
    debug_csv_paths: list[tuple[Path, str | None]] | None = None,
) -> dict[str, Any]:
    """Tạo hồ sơ chạy thống nhất cho một run_id với kiểm tra chất lượng và phạm vi liên kết."""
    manifest_by_sha = load_manifest(manifest_path)
    run_meta = load_json_file(run_metadata_path)

    run_id = str(run_meta.get("run_id") or "").strip()
    if run_id.lower() in INVALID_PLACEHOLDER_TOKENS:
        raise ValueError(f"run_metadata có run_id không hợp lệ hoặc placeholder ('{run_id}').")

    run_sha = normalize_sha(run_meta.get("sha256"))
    if run_sha not in manifest_by_sha:
        raise ValueError(
            f"SHA-256 của lượt chạy ({run_sha}) không tồn tại trong {manifest_path}."
        )

    manifest_row = manifest_by_sha[run_sha]
    role = manifest_row["role"].strip()
    run_pid = parse_valid_pid(run_meta.get("pid"))
    run_batch_id = normalize_optional_token(run_meta.get("batch_id"))

    if "correctness_pass" in run_meta:
        exec_status = "exited" if not run_meta.get("timeout") else "timed_out"
    else:
        exec_status = str(run_meta.get("status") or "unknown")

    marker_info = verify_marker_independently(run_meta, marker_file, marker_text)
    static_block = parse_static_evidence(run_sha, static_json_path, static_ref)

    same_run_records: list[dict[str, Any]] = []
    same_binary_records: list[dict[str, Any]] = []
    mismatched_records: list[dict[str, Any]] = []

    for path, ref in trace_csv_paths or []:
        sr, sb, mm = inspect_trace_csv(role, run_sha, run_id, run_pid, run_batch_id, path, "procmon_batch", ref)
        same_run_records.extend(sr)
        same_binary_records.extend(sb)
        mismatched_records.extend(mm)

    for path, ref in debug_csv_paths or []:
        sr, sb, mm = inspect_trace_csv(role, run_sha, run_id, run_pid, run_batch_id, path, "debugger_reference", ref)
        same_run_records.extend(sr)
        same_binary_records.extend(sb)
        mismatched_records.extend(mm)

    same_run_linked = len(same_run_records) > 0
    same_binary_linked = same_run_linked or len(same_binary_records) > 0

    # Phát hiện xung đột batch_id hoặc mâu thuẫn trạng thái giữa các bản ghi cùng phiên
    same_run_batches = sorted({r["batch_id"] for r in same_run_records if r.get("batch_id")})
    batch_conflict = len(same_run_batches) > 1

    ready_records = [r for r in same_run_records if r.get("d1_runtime_ready")]
    ready_api_vals = sorted({r["api_resolution_status"] for r in ready_records})
    ready_ind_vals = sorted({normalize_indirect_semantic(r["indirect_call_status"]) for r in ready_records})
    measurement_conflict = len(ready_api_vals) > 1 or len(ready_ind_vals) > 1
    has_same_run_conflict = batch_conflict or measurement_conflict

    d1_runtime_ready = len(ready_records) > 0 and not has_same_run_conflict

    if has_same_run_conflict:
        trace_status = "same_run_conflict"
    elif d1_runtime_ready:
        trace_status = "same_run_d1_ready"
    elif same_run_linked:
        trace_status = "same_run_incomplete"
    elif same_binary_linked:
        trace_status = "same_binary_only"
    elif mismatched_records:
        trace_status = "sha256_mismatch_rejected"
    else:
        trace_status = "missing"

    blocking_gaps: list[str] = []
    if not marker_info["tv4_marker_verified"]:
        blocking_gaps.append(
            f"TV4 chưa xác minh độc lập được marker '{EXPECTED_MARKER_TEXT}' ({marker_info['marker_verification_method']})."
        )
    if not static_block["quality_ok"]:
        blocking_gaps.append(
            f"Bằng chứng tĩnh chưa đạt chất lượng ({static_block['status']}, missing={static_block['missing_required_features']})."
        )
    if batch_conflict:
        blocking_gaps.append(f"Xung đột batch_id giữa các bản ghi cùng run_id: {same_run_batches}.")
    if measurement_conflict:
        blocking_gaps.append(
            f"Xung đột trạng thái đo giữa các bản ghi cùng run_id (api_resolution={ready_api_vals}, indirect_call={ready_ind_vals})."
        )
    if not same_run_linked:
        if same_binary_linked:
            blocking_gaps.append(
                f"Đã liên kết {len(same_binary_records)} bản ghi TV3 cùng SHA-256 ở mức same_binary_evidence, "
                f"nhưng chưa có bản ghi khớp cùng batch_id={run_batch_id}, run_id={run_id} và pid={run_pid}."
            )
        else:
            blocking_gaps.append(f"Chưa có runtime trace TV3 khớp SHA-256 {run_sha} ({trace_status}).")
    if not d1_runtime_ready and not has_same_run_conflict:
        blocking_gaps.append(
            "Thiếu bằng chứng runtime mức D1 (yêu cầu collector_status=success và đã đo api_resolution_status + indirect_call_status)."
        )

    d1_complete = (
        marker_info["tv4_marker_verified"]
        and static_block["quality_ok"]
        and same_run_linked
        and d1_runtime_ready
    )

    return {
        "schema": "tv4-run-profile/1.1",
        "run_id": run_id,
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sample": {
            "sample_id": manifest_row["sample_id"],
            "role": role,
            "variant": manifest_row["variant"],
            "sha256": run_sha,
            "binary_path": manifest_row["binary_path"],
            "build_id": manifest_row["build_id"],
            "source_commit": manifest_row["source_commit"],
        },
        "execution_and_marker": {
            "status": exec_status,
            "pid": run_pid,
            "exit_code": run_meta.get("exit_code"),
            "timeout": bool(run_meta.get("timeout", exec_status == "timed_out")),
            "started_at_utc": run_meta.get("started_at_utc") or run_meta.get("started_utc"),
            "finished_at_utc": run_meta.get("finished_utc"),
            "upstream_correctness_claimed": marker_info["upstream_correctness_claimed"],
            "tv4_marker_verified": marker_info["tv4_marker_verified"],
            "marker_verification_method": marker_info["marker_verification_method"],
            "marker_content": marker_info["marker_content"],
            "marker_sha256": marker_info["marker_sha256"],
            "collector_status": run_meta.get("collector_status"),
            "source_ref": run_metadata_ref or str(run_metadata_path),
        },
        "static_evidence": static_block,
        "runtime_trace": {
            "status": trace_status,
            "same_run_linked": same_run_linked,
            "same_binary_linked": same_binary_linked,
            "d1_runtime_ready": d1_runtime_ready,
            "same_run_evidence": same_run_records,
            "same_binary_evidence": same_binary_records,
            "mismatched_references": mismatched_records,
        },
        "integrity_summary": {
            "manifest_sha256_match": True,
            "same_binary_linked": static_block["sha256_match"] and same_binary_linked,
            "same_run_linked": same_run_linked,
            "d1_evidence_complete": d1_complete,
            "profile_complete": d1_complete,
            "blocking_gaps": blocking_gaps,
        },
    }


def lookup_profile(profile_dir: Path, run_id: str) -> dict[str, Any]:
    """Truy xuất hồ sơ chạy từ run_id trong thư mục profiles."""
    for path in sorted(profile_dir.glob("*.json")):
        data = load_json_file(path)
        if data.get("run_id") == run_id:
            return {
                "profile_path": str(path),
                "run_id": run_id,
                "sample_id": data["sample"]["sample_id"],
                "role": data["sample"]["role"],
                "sha256": data["sample"]["sha256"],
                "binary_path": data["sample"]["binary_path"],
                "tv4_marker_verified": data["execution_and_marker"]["tv4_marker_verified"],
                "static_status": data["static_evidence"]["status"],
                "trace_status": data["runtime_trace"]["status"],
                "same_binary_linked": data["integrity_summary"]["same_binary_linked"],
                "same_run_linked": data["integrity_summary"]["same_run_linked"],
                "d1_evidence_complete": data["integrity_summary"]["d1_evidence_complete"],
                "blocking_gaps": data["integrity_summary"]["blocking_gaps"],
            }
    raise FileNotFoundError(f"Không tìm thấy hồ sơ cho run_id='{run_id}' trong {profile_dir}")


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 Week 3 run profile builder & lookup tool.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_cmd = subparsers.add_parser("build", help="Ghép hồ sơ chạy cho một run_id.")
    build_cmd.add_argument("--manifest", type=Path, default=Path("evaluation/manifest.csv"))
    build_cmd.add_argument("--run-metadata", type=Path, required=True)
    build_cmd.add_argument("--run-metadata-ref", type=str, default=None)
    build_cmd.add_argument("--marker-file", type=Path, default=None)
    build_cmd.add_argument("--marker-text", type=str, default=None)
    build_cmd.add_argument("--static-json", type=Path, default=None)
    build_cmd.add_argument("--static-ref", type=str, default=None)
    build_cmd.add_argument("--trace-csv", action="append", type=Path, default=[])
    build_cmd.add_argument("--trace-ref", action="append", type=str, default=[])
    build_cmd.add_argument("--debug-csv", action="append", type=Path, default=[])
    build_cmd.add_argument("--debug-ref", action="append", type=str, default=[])
    build_cmd.add_argument("--out", type=Path, required=True)

    lookup_cmd = subparsers.add_parser("lookup", help="Truy xuất binary và minh chứng từ run_id.")
    lookup_cmd.add_argument("--profile-dir", type=Path, required=True)
    lookup_cmd.add_argument("--run-id", type=str, required=True)

    args = parser.parse_args()

    if args.command == "build":
        trace_pairs = [
            (p, args.trace_ref[i] if i < len(args.trace_ref) else None)
            for i, p in enumerate(args.trace_csv)
        ]
        debug_pairs = [
            (p, args.debug_ref[i] if i < len(args.debug_ref) else None)
            for i, p in enumerate(args.debug_csv)
        ]
        profile = build_profile(
            manifest_path=args.manifest,
            run_metadata_path=args.run_metadata,
            run_metadata_ref=args.run_metadata_ref,
            marker_file=args.marker_file,
            marker_text=args.marker_text,
            static_json_path=args.static_json,
            static_ref=args.static_ref,
            trace_csv_paths=trace_pairs,
            debug_csv_paths=debug_pairs,
        )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote run profile: {args.out}")
        return 0

    result = lookup_profile(args.profile_dir, args.run_id)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
