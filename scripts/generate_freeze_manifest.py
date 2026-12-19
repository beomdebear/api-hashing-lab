#!/usr/bin/env python3
"""Sinh và xác minh bản bàn giao G3 theo canonical LF Git bytes.

Chính sách newline/bytes:
- Chuẩn hóa CRLF (`\r\n`) sang LF (`\n`) trước khi tính SHA-256 (`canonical_lf_git_bytes`)
  để checksum khớp 100% giữa Windows checkout (CRLF) và Git blob / Linux / CI (LF).
"""

from __future__ import annotations

import argparse
import csv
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
    "scripts/run_week8_eval.py",
    "scripts/generate_freeze_manifest.py",
    "configs/tv2/locks/rule-lock-1.0.1.json",
    "configs/tv2/static-only.json",
    "evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv",
    "evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv",
    "evidence/G3/TV4/G3-TV4-01/tv3-input/log-review.csv",
    "evidence/G3/TV4/G3-TV4-01/inputs.json",
]

FREEZE = Path("configs/tv4/experiment-freeze-g3-final.json")
FINAL_LIST = Path("evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt")
G3 = Path("evidence/G3/TV4/G3-TV4-01")
DEV = Path("evidence/G2/TV4/G2-TV4-03/dev-eval")


def sha256_canonical_lf(path: Path) -> str:
    """Tính SHA-256 trên canonical LF bytes (khớp Git blob bytes bất kể CRLF trên Windows)."""
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest().upper()


def artifact_digest(path: Path) -> str:
    """ZIP evidence uses raw bytes, while text uses the canonical LF policy."""
    if path.suffix.lower() == ".zip":
        return hashlib.sha256(path.read_bytes()).hexdigest().upper()
    return sha256_canonical_lf(path)


def frozen_paths() -> list[str]:
    paths = list(FROZEN_FILES)
    runs = json.loads((G3 / "inputs.json").read_text(encoding="utf-8"))["tv2_runs"]
    for split, folder in runs.items():
        paths.append(f"{folder}/per-sample.csv")
        paths.extend(p.as_posix() for p in sorted(Path(folder).glob("predictions/*/*.json")))
        directory = Path("evidence/G2/TV2/G2-TV2-03") / f"d1-input-{split}"
        paths.extend(p.as_posix() for p in sorted(directory.glob("*.json")))
    return paths


def shared_binaries() -> dict[str, dict[str, str]]:
    with Path("evaluation/manifest.csv").open(encoding="utf-8-sig", newline="") as handle:
        return {
            row["role"]: {k: row[k] for k in ("sample_id", "sha256", "binary_path")}
            for row in csv.DictReader(handle)
        }


def handover_list(freeze: dict) -> str:
    paths = set(freeze["frozen_artifacts_sha256"])
    paths.update([
        FREEZE.as_posix(), "configs/tv4/experiment-freeze-week7.json",
        "README.md", "evaluation/error-analysis.md", "evidence/evidence-index.csv",
        "docs/final-report-draft.md", "docs/demo-script-10min.md", "docs/presentation-slides-outline.md",
        "docs/task-tracker.csv", "scripts/test_run_week8_eval.py",
        "evidence/G2/TV4/G2-TV4-03/README.md",
        "evidence/G2/TV4/G2-TV4-03/dev-fp-fn-and-known-issues.md",
        "evidence/G3/TV4/G3-TV4-02/README.md",
        "evidence/G3/TV4/G3-TV4-03/README.md",
        "evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md",
    ])
    paths.update(p.as_posix() for p in Path("ui").glob("*")
                 if p.is_file() and p.suffix in {".py", ".js", ".html", ".css", ".md"})
    paths.update(p.as_posix() for p in Path("evidence/G3/TV3").rglob("*")
                 if p.is_file() and p.suffix in {".md", ".csv", ".json", ".zip", ".sha256", ".txt", ".gitattributes"})
    for folder in (DEV, G3):
        paths.update(p.as_posix() for p in folder.rglob("*")
                     if p.is_file() and p != FINAL_LIST and p.suffix in {".json", ".md", ".csv", ".svg"})
    lines = ["# G3 TV4 - text canonical_lf_git_bytes; ZIP raw bytes", ""]
    for rel in sorted(paths):
        lines.append(f"{artifact_digest(Path(rel))}  {rel}")
    lines.extend(["", "# Shared binaries (reference hashes from manifest, not checked on disk)", ""])
    for role, info in freeze["shared_binaries_sha256"].items():
        lines.append(f"{info['sha256']}  {role} ({info['sample_id']}) {info['binary_path']}")
    return "\n".join(lines) + "\n"


def verify_freeze() -> int:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    expected = data["frozen_artifacts_sha256"]
    paths = frozen_paths()
    mismatches = [rel for rel in paths if not Path(rel).is_file() or expected.get(rel) != sha256_canonical_lf(Path(rel))]
    mismatches.extend(sorted(set(expected) - set(paths)))
    if data["shared_binaries_sha256"] != shared_binaries():
        mismatches.append("shared_binaries_sha256")
    if mismatches:
        print("FREEZE VERIFY FAILED:", ", ".join(mismatches))
        return 1
    actual = FINAL_LIST.read_text(encoding="utf-8").splitlines()
    wanted = handover_list(data).splitlines()
    if actual != wanted:
        print("HANDOVER VERIFY FAILED:", sorted(set(wanted) ^ set(actual)) or "line order")
        return 1
    total = sum(bool(line) and not line.startswith("#") for line in wanted) - len(shared_binaries())
    print(f"G3 FREEZE OK: {len(expected)}/{len(expected)}. Handover OK: {total} files (ZIP raw, text LF) + 13 binary references.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="TV4 G3 freeze and handover checksums (canonical LF)")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--verify", action="store_true", help="Check G3 freeze and final list without writing")
    action.add_argument("--g3", action="store_true", help="Regenerate G3 snapshot, preserving the Week 7 files")
    args = parser.parse_args()
    if args.g3:
        inputs = json.loads((G3 / "inputs.json").read_text(encoding="utf-8"))
        freeze = {
            "schema": "tv4-experiment-freeze/g3-final",
            "evaluation_date": "2026-12-17",
            "base_commit": "27f74c5bf529f4a211961092485b0a52f52abd13",
            "integrated_dev_commit": "44a8f5d005ffb8e7ef2d1ab571e06901de929f01",
            "tv3_review_commit": "8b300914783d5b8843cf0dc158270526f3535698",
            "tv2_cross_review_commit": "ca2c7bd",
            "runtime_review_policy": "39 valid after 18 offline corrections; original review yields 7 analysis_failed samples",
            "newline_policy": "canonical_lf_git_bytes",
            "shared_build_id": inputs["build_id"],
            "tv2_lock_ref": "1befa67:configs/tv2/locks/rule-lock-1.0.1.json",
            "timeline": "First test 2026-12-11. D1 revised 2026-12-13 to 2026-12-15. G3 is a post-test replay.",
            "d1_version": "1.3.0",
            "d1_fallback_policy": "strict_no_static_fallback_when_dynamic_missing",
            "tv3_archive_sha256_raw": "64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d",
            "frozen_artifacts_sha256": {rel: sha256_canonical_lf(Path(rel)) for rel in frozen_paths()},
            "shared_binaries_sha256": shared_binaries(),
        }
        FREEZE.write_bytes((json.dumps(freeze, indent=2, ensure_ascii=False) + "\n").encode())
        FINAL_LIST.write_bytes(handover_list(freeze).encode())
    return verify_freeze()


if __name__ == "__main__":
    raise SystemExit(main())
