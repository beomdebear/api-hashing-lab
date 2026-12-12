#!/usr/bin/env python3
"""Creates the TV2 manifests for the runner.

Default: the PROVISIONAL TV2 manifest and the separate ground-truth file (a TV2
proposal, kept unchanged because rule lock 1.0.1 covers both files).

``--official-from-tv4``: the manifest for the split that TV4 published in
``evaluation/split.json``. Only sample ID, SHA-256, split and binary path are taken
from TV4; no label column is copied. The evaluator reads TV4's
``evaluation/ground-truth.csv`` directly. Only the runner reads the manifest and
only the evaluator reads the ground truth.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TV4_MANIFEST = "evaluation/manifest.csv"
TV4_SPLIT = "evaluation/split.json"
OFFICIAL = "manifest-official-tv4.csv"
FIELDS = ["sample_id", "sha256", "split", "role", "group", "build_id", "binary"]
SPLIT = {
    "B1": "dev", "B2": "dev", "P1": "dev", "TV2C-B3": "dev", "TV2C-B4": "dev",
    "P2": "test", "P3": "test", "P4": "test", "P5": "test", "E1": "test", "E2": "test",
    "TV2C-B5": "test", "TV2C-B6": "test",
    "VAR-P1-MSVC-O2": "probe", "VAR-P3-MSVC-O2": "probe", "VAR-B6-MSVC-O2": "probe",
    "VAR-P1-GCC-O2": "probe", "VAR-B6-GCC-O2": "probe",
}
LABEL_SOURCE = {
    "B": "TV1 guide: benign sample without API hashing",
    "P": "TV1 guide: API hashing PoC",
    "E": "TV1 guide section 6: E1/E2 still contain API hashing code",
    "C": "TV2 proposed control: source uses no hash to find an API",
}


def label_for(key):
    core = key.split("-")[1] if key.startswith("VAR-") else key
    if core.startswith("TV2C-") or core.startswith("B"):
        return "negative", LABEL_SOURCE["C" if key.startswith("TV2C-") or key.startswith("VAR-B") else "B"]
    return "positive", LABEL_SOURCE["E" if core.startswith("E") else "P"]


def write_csv(path, rows):
    with open(path, "w", newline="\n", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def source_record(rel):
    """SHA-256 of the working-tree file and of the committed (LF) blob, plus the last commit."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True).stdout
    return {"path": rel,
            "sha256_worktree": hashlib.sha256((ROOT / rel).read_bytes()).hexdigest().upper(),
            "sha256_git_head": hashlib.sha256(git("show", f"HEAD:{rel}")).hexdigest().upper(),
            "last_commit": git("log", "-1", "--format=%H", "--", rel).decode().strip()}


def official(out_dir):
    out_dir = Path(out_dir)
    with open(out_dir / "manifest-provisional.csv", newline="", encoding="utf-8") as handle:
        provisional = {r["sha256"].upper(): r for r in csv.DictReader(handle)}
    with open(ROOT / TV4_MANIFEST, newline="", encoding="utf-8-sig") as handle:
        tv4 = {r["sample_id"]: r for r in csv.DictReader(handle)}
    split_doc = json.loads((ROOT / TV4_SPLIT).read_text(encoding="utf-8-sig"))
    rows, changes = [], []
    for split, items in split_doc["splits"].items():
        for item in items:
            sha = item["sha256"].upper()
            base, entry = provisional.get(sha), tv4.get(item["sample_id"])
            if base is None or entry is None or entry["sha256"].upper() != sha or base["sample_id"] != item["sample_id"] \
                    or entry["binary_path"] != base["binary"]:
                raise SystemExit(f"TV4 split, TV4 manifest and TV2 manifest disagree on {item['sample_id']}")
            rows.append({k: (split if k == "split" else base[k]) for k in FIELDS})
            if base["split"] != split:
                changes.append({"sample_id": item["sample_id"], "role": base["role"],
                                "provisional_split": base["split"], "official_split": split})
    if len({r["sha256"] for r in rows}) != len(rows) or len(rows) != len(tv4):
        raise SystemExit("the TV4 split does not list every TV4 sample exactly once")
    write_csv(out_dir / OFFICIAL, rows)
    now = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")
    source = {"schema": "tv2-official-manifest-source/1", "created_at": now, "manifest": f"configs/tv2/{OFFICIAL}",
              "split_schema": split_doc.get("schema"), "split_version": split_doc.get("version"),
              "split_status": split_doc.get("status"), "split_approved_date": split_doc.get("approved_date"),
              "labels_copied": False, "sources": [source_record(TV4_MANIFEST), source_record(TV4_SPLIT)],
              "samples_by_split": {s: [r["role"] for r in rows if r["split"] == s] for s in split_doc["splits"]},
              "differences_from_provisional": changes}
    (out_dir / "manifest-official-tv4.source.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"samples={len(rows)} changed_split={len(changes)} out={out_dir / OFFICIAL}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--build-manifest")
    group.add_argument("--official-from-tv4", action="store_true")
    parser.add_argument("--out-dir", default=str(ROOT / "configs" / "tv2"))
    args = parser.parse_args()
    if args.official_from_tv4:
        official(args.out_dir)
        return
    build = json.loads(Path(args.build_manifest).read_text(encoding="utf-8-sig"))
    manifest, truth = [], []
    for row in build["samples"]:
        key = row["build_key"]
        sample_id = f"S-{row['sha256'][:10]}"
        manifest.append({"sample_id": sample_id, "sha256": row["sha256"], "split": SPLIT[key],
                         "role": key, "group": row["group"], "build_id": build["build_id"],
                         "binary": row["binary"]})
        label, source = label_for(key)
        truth.append({"sample_id": sample_id, "sha256": row["sha256"], "label": label,
                      "label_status": "provisional_tv2_not_approved_by_tv4", "label_source": source})
    out = Path(args.out_dir)
    for name, rows in (("manifest-provisional.csv", manifest), ("ground-truth-provisional.csv", truth)):
        write_csv(out / name, rows)
    print(f"samples={len(manifest)} out={out}")


if __name__ == "__main__":
    main()
