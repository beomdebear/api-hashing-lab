#!/usr/bin/env python3
"""Ghép static, runtime trace và marker thành hồ sơ chạy theo run_id (G1-TV4-03).

Nguyên tắc ràng buộc:
- Chỉ ghép bằng chứng khi SHA-256 khớp 100% với evaluation/manifest.csv và lượt chạy.
- Nếu trace/static lệch SHA-256, ghi rõ trạng thái `sha256_mismatch_rejected`
  thay vì âm thầm ghép dữ liệu khác build.
- Không đọc ground-truth.csv để tránh rò rỉ nhãn vào luồng dữ liệu/detector.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path
from typing import Any


def normalize_sha(value: str | None) -> str:
    """Chuẩn hóa chuỗi SHA-256 sang chữ hoa không khoảng trắng."""
    if not value:
        return ""
    return value.strip().upper()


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


def parse_static_evidence(
    expected_sha: str,
    static_json_path: Path | None,
    static_ref: str | None,
) -> dict[str, Any]:
    """Kiểm tra và trích xuất bằng chứng tĩnh (TV2) theo ràng buộc SHA-256."""
    if static_json_path is None:
        return {
            "status": "missing",
            "sha256_match": False,
            "analysis_id": None,
            "analysis_status": None,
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
            "analysis_id": data.get("analysis_id"),
            "analysis_status": data.get("analysis_status"),
            "expected_sha256": expected_sha,
            "actual_sha256": actual_sha or "missing",
            "source_ref": ref_label,
            "summary": None,
        }

    return {
        "status": "matched",
        "sha256_match": True,
        "analysis_id": data.get("analysis_id"),
        "analysis_status": data.get("analysis_status"),
        "source_ref": ref_label,
        "summary": {
            "schema": data.get("schema"),
            "features_content_sha256": data.get("features_content_sha256"),
            "values": data.get("values"),
            "missing": data.get("missing", []),
        },
    }


def inspect_trace_csv(
    role: str,
    expected_sha: str,
    csv_path: Path,
    source_kind: str,
    source_ref: str | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Quét CSV runtime/debug của TV3, tách riêng bản ghi khớp SHA và lệch SHA."""
    matched: list[dict[str, Any]] = []
    mismatched: list[dict[str, Any]] = []
    ref_label = source_ref or str(csv_path)

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            row_sample = (row.get("sample_id") or "").strip()
            if row_sample != role:
                continue

            row_sha = normalize_sha(
                row.get("sha256")
                or row.get("binary_sha256_vm")
                or row.get("reported_host_sha256")
            )
            host_sha = normalize_sha(row.get("reported_host_sha256"))
            vm_sha = normalize_sha(row.get("binary_sha256_vm"))

            record_summary = {
                "source_kind": source_kind,
                "telemetry_source": row.get("telemetry_source") or source_kind,
                "run_id": row.get("run_id") or "missing",
                "pid": row.get("pid") or row.get("debug_pid") or "missing",
                "build_id": row.get("build_id") or "missing",
                "collector_status": row.get("collector_status") or row.get("resolution_status") or "unknown",
                "observed_sha256": row_sha or "not_verified",
                "reported_host_sha256": host_sha or None,
                "binary_sha256_vm": vm_sha or None,
                "source_ref": ref_label,
                "evidence_path": row.get("trace_path") or row.get("evidence_path") or None,
            }

            if row_sha == expected_sha and vm_sha not in {"NOT_VERIFIED", "MISSING"}:
                matched.append(record_summary)
            else:
                record_summary["rejection_reason"] = (
                    f"SHA-256 không khớp manifest (expected={expected_sha}, observed={row_sha or 'not_verified'})"
                )
                mismatched.append(record_summary)

    return matched, mismatched


def build_profile(
    manifest_path: Path,
    run_metadata_path: Path,
    run_metadata_ref: str | None = None,
    marker_text: str | None = None,
    static_json_path: Path | None = None,
    static_ref: str | None = None,
    trace_csv_path: Path | None = None,
    trace_ref: str | None = None,
    debug_csv_path: Path | None = None,
    debug_ref: str | None = None,
) -> dict[str, Any]:
    """Tạo hồ sơ chạy thống nhất cho một run_id."""
    manifest_by_sha = load_manifest(manifest_path)
    run_meta = load_json_file(run_metadata_path)

    run_id = str(run_meta.get("run_id") or "").strip()
    if not run_id:
        raise ValueError("run_metadata thiếu trường run_id.")

    run_sha = normalize_sha(run_meta.get("sha256"))
    if run_sha not in manifest_by_sha:
        raise ValueError(
            f"SHA-256 của lượt chạy ({run_sha}) không tồn tại trong {manifest_path}."
        )

    manifest_row = manifest_by_sha[run_sha]
    role = manifest_row["role"].strip()

    # Chuẩn hóa trạng thái chạy & marker từ cả schema TV4 (run.json) và TV1 (run-metadata.json)
    if "correctness_pass" in run_meta:
        exec_status = "exited" if not run_meta.get("timeout") else "timed_out"
        marker_verified = bool(run_meta.get("marker_exists") and run_meta.get("marker_content_ok"))
    else:
        exec_status = str(run_meta.get("status") or "unknown")
        marker_verified = bool(run_meta.get("marker_sha256"))

    static_block = parse_static_evidence(run_sha, static_json_path, static_ref)

    matched_traces: list[dict[str, Any]] = []
    mismatched_traces: list[dict[str, Any]] = []
    if trace_csv_path is not None:
        m_rows, mm_rows = inspect_trace_csv(role, run_sha, trace_csv_path, "procmon_batch", trace_ref)
        matched_traces.extend(m_rows)
        mismatched_traces.extend(mm_rows)
    if debug_csv_path is not None:
        m_rows, mm_rows = inspect_trace_csv(role, run_sha, debug_csv_path, "debugger_reference", debug_ref)
        matched_traces.extend(m_rows)
        mismatched_traces.extend(mm_rows)

    if matched_traces:
        trace_status = "matched"
        trace_sha_match = True
    elif mismatched_traces:
        trace_status = "sha256_mismatch_rejected"
        trace_sha_match = False
    else:
        trace_status = "missing"
        trace_sha_match = False

    blocking_gaps: list[str] = []
    if not marker_verified:
        blocking_gaps.append("Chưa xác nhận marker hợp lệ cho lượt chạy.")
    if static_block["status"] != "matched":
        blocking_gaps.append(f"Bằng chứng tĩnh chưa khớp SHA-256 ({static_block['status']}).")
    if trace_status != "matched":
        blocking_gaps.append(
            f"Chưa có runtime trace TV3 khớp SHA-256 {run_sha} ({trace_status})."
        )

    return {
        "schema": "tv4-run-profile/1.0",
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
            "pid": run_meta.get("pid"),
            "exit_code": run_meta.get("exit_code"),
            "timeout": bool(run_meta.get("timeout", exec_status == "timed_out")),
            "started_at_utc": run_meta.get("started_at_utc") or run_meta.get("started_utc"),
            "finished_at_utc": run_meta.get("finished_utc"),
            "marker_verified": marker_verified,
            "marker_content": marker_text,
            "marker_sha256": run_meta.get("marker_sha256"),
            "collector_status": run_meta.get("collector_status"),
            "source_ref": run_metadata_ref or str(run_metadata_path),
        },
        "static_evidence": static_block,
        "runtime_trace": {
            "status": trace_status,
            "sha256_match": trace_sha_match,
            "matched_records": matched_traces,
            "mismatched_references": mismatched_traces,
        },
        "integrity_summary": {
            "manifest_sha256_match": True,
            "profile_complete": len(blocking_gaps) == 0,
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
                "marker_verified": data["execution_and_marker"]["marker_verified"],
                "static_status": data["static_evidence"]["status"],
                "trace_status": data["runtime_trace"]["status"],
                "profile_complete": data["integrity_summary"]["profile_complete"],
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
    build_cmd.add_argument("--marker-text", type=str, default=None)
    build_cmd.add_argument("--static-json", type=Path, default=None)
    build_cmd.add_argument("--static-ref", type=str, default=None)
    build_cmd.add_argument("--trace-csv", type=Path, default=None)
    build_cmd.add_argument("--trace-ref", type=str, default=None)
    build_cmd.add_argument("--debug-csv", type=Path, default=None)
    build_cmd.add_argument("--debug-ref", type=str, default=None)
    build_cmd.add_argument("--out", type=Path, required=True)

    lookup_cmd = subparsers.add_parser("lookup", help="Truy xuất binary và minh chứng từ run_id.")
    lookup_cmd.add_argument("--profile-dir", type=Path, required=True)
    lookup_cmd.add_argument("--run-id", type=str, required=True)

    args = parser.parse_args()

    if args.command == "build":
        profile = build_profile(
            manifest_path=args.manifest,
            run_metadata_path=args.run_metadata,
            run_metadata_ref=args.run_metadata_ref,
            marker_text=args.marker_text,
            static_json_path=args.static_json,
            static_ref=args.static_ref,
            trace_csv_path=args.trace_csv,
            trace_ref=args.trace_ref,
            debug_csv_path=args.debug_csv,
            debug_ref=args.debug_ref,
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

