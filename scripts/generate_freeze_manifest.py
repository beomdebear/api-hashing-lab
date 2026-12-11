#!/usr/bin/env python3
"""Sinh cấu hình khóa thí nghiệm cuối Tuần 7 và danh sách SHA-256 (G2-TV4-03)."""

from __future__ import annotations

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
    "schemas/run-profile.schema.json",
    "scripts/run-experiment.ps1",
    "scripts/run-week2.ps1",
    "scripts/build_run_profile.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main() -> int:
    hashes = {f: sha256_file(Path(f)) for f in FROZEN_FILES}
    binaries: dict[str, dict[str, str]] = {}
    with Path("evaluation/manifest.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            binaries[row["role"].strip()] = {
                "sample_id": row["sample_id"].strip(),
                "sha256": row["sha256"].strip().upper(),
                "binary_path": row["binary_path"].strip(),
            }

    freeze = {
        "schema": "tv4-experiment-freeze/1.0",
        "freeze_tag_suggested": "v0.7-g2-freeze",
        "frozen_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "shared_build_id": "20261118-094956",
        "tv2_lock_ref": "origin/TV2@3c87301:configs/tv2/locks/rule-lock-1.0.1.json",
        "tv3_schema_ref": "origin/tv3/g2-tv3-03@db2e0d2:evidence/G2/TV3/G2-TV3-03/dynamic-features-schema.json",
        "run_aggregation_rule": "majority_of_3_runs_min_2_valid",
        "d1_fallback_policy": "strict_no_static_fallback_when_dynamic_missing",
        "frozen_artifacts_sha256": hashes,
        "shared_binaries_sha256": binaries,
    }

    freeze_json = Path("configs/tv4/experiment-freeze-week7.json")
    freeze_json.write_text(json.dumps(freeze, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = ["# Frozen artifacts SHA-256 (Week 7 Freeze)", ""]
    for rel, digest in hashes.items():
        lines.append(f"{digest}  {rel}")
    lines.extend(["", "# Shared 13 binaries SHA-256 (build 20261118-094956)", ""])
    for role, info in binaries.items():
        lines.append(f"{info['sha256']}  {role} ({info['sample_id']}) {info['binary_path']}")

    sha_txt = Path("evidence/G2/TV4/G2-TV4-03/sha256-freeze-list.txt")
    sha_txt.parent.mkdir(parents=True, exist_ok=True)
    sha_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Wrote {freeze_json} and {sha_txt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

