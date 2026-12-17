#!/usr/bin/env python3
"""Sinh và xác minh cấu hình khóa thí nghiệm cuối Tuần 7 theo canonical LF Git bytes (G2-TV4-03).

Chính sách newline/bytes:
- Chuẩn hóa CRLF (`\r\n`) sang LF (`\n`) trước khi tính SHA-256 (`canonical_lf_git_bytes`)
  để checksum khớp 100% giữa Windows checkout (CRLF) và Git blob / Linux / CI (LF).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

FROZEN_FILES = [
    "evaluation/manifest.csv",
    "evaluation/ground-truth.csv",
    "evaluation/split.json",
    "evaluation/evaluate.py",
    "detectors/d1/d1_detector.py",
    "configs/tv4/d1-config.json",
    "schemas/prediction.schema.json",
    "schemas/d1-dynamic-input.schema.json",
    "schemas/run-profile.schema.json",
    "scripts/run-experiment.ps1",
    "scripts/run-week2.ps1",
    "scripts/build_run_profile.py",
]


def sha256_canonical_lf(path: Path) -> str:
    """Tính SHA-256 trên canonical LF bytes (khớp Git blob bytes bất kể CRLF trên Windows)."""
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest().upper()


def verify_freeze(freeze_json: Path) -> int:
    data = json.loads(freeze_json.read_text(encoding="utf-8"))
    expected: dict[str, str] = data.get("frozen_artifacts_sha256", {})
    mismatches: list[str] = []
    for rel, exp_hash in expected.items():
        actual = sha256_canonical_lf(Path(rel))
        if actual != exp_hash:
            mismatches.append(f"{rel}: expected={exp_hash} actual={actual}")
    if mismatches:
        print(f"FREEZE VERIFY FAILED ({len(mismatches)}/{len(expected)} mismatches):")
        for item in mismatches:
            print(f"  - {item}")
        return 1
    print(f"FREEZE VERIFY OK (canonical_lf_git_bytes): {len(expected)}/{len(expected)} files matched SHA-256.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or verify Week 7 freeze manifest (canonical LF).")
    parser.add_argument("--verify", action="store_true", help="Kiểm tra SHA-256 (canonical LF) khớp file khóa.")
    args = parser.parse_args()

    freeze_json = Path("configs/tv4/experiment-freeze-week7.json")
    if args.verify:
        return verify_freeze(freeze_json)

    hashes = {f: sha256_canonical_lf(Path(f)) for f in FROZEN_FILES}
    binaries: dict[str, dict[str, str]] = {}
    with Path("evaluation/manifest.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            binaries[row["role"].strip()] = {
                "sample_id": row["sample_id"].strip(),
                "sha256": row["sha256"].strip().upper(),
                "binary_path": row["binary_path"].strip(),
            }

    freeze = {
        "schema": "tv4-experiment-freeze/1.1",
        "freeze_tag_suggested": "v0.7-g2-freeze",
        "frozen_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "newline_policy": "canonical_lf_git_bytes",
        "shared_build_id": "20261118-094956",
        "tv2_lock_ref": "origin/TV2@b37c064:configs/tv2/locks/rule-lock-1.0.1.json",
        "tv3_schema_ref": "origin/tv3/g2-tv3-03@9bb7bdc:evidence/G2/TV3/G2-TV3-03/dynamic-features-schema.json",
        "d1_dynamic_input_schema": "schemas/d1-dynamic-input.schema.json",
        "run_aggregation_rule": "dedup_by_run_id_with_capture_identity_check_then_majority_of_3_runs_min_2_valid",
        "d1_fallback_policy": "strict_no_static_fallback_when_dynamic_missing",
        "frozen_artifacts_sha256": hashes,
        "shared_binaries_sha256": binaries,
    }

    freeze_json.write_bytes((json.dumps(freeze, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))

    lines = ["# Frozen artifacts SHA-256 (Week 7 Freeze · canonical_lf_git_bytes)", ""]
    for rel, digest in hashes.items():
        lines.append(f"{digest}  {rel}")
    lines.extend(["", "# Shared 13 binaries SHA-256 (build 20261118-094956)", ""])
    for role, info in binaries.items():
        lines.append(f"{info['sha256']}  {role} ({info['sample_id']}) {info['binary_path']}")

    sha_txt = Path("evidence/G2/TV4/G2-TV4-03/sha256-freeze-list.txt")
    sha_txt.parent.mkdir(parents=True, exist_ok=True)
    sha_txt.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    print(f"Wrote {freeze_json} and {sha_txt}")
    return verify_freeze(freeze_json)


if __name__ == "__main__":
    raise SystemExit(main())
