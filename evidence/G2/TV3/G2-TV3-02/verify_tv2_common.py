"""Reproduce the audit of the three TV2 common-binary captures without running samples."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import zipfile
import zlib

from reconcile_coverage import EXIT_STATUS, HERE, START_DETAIL, capture_clock, read_csv, runner_clock

BATCHES = ("batch-03", "batch-04", "batch-05")
ZIP_NAME = "TV3-13samples-3runs.zip"
ZIP_LOCAL_PATH = str(PureWindowsPath(r"D:\api-hashing-lab") / ZIP_NAME)
ZIP_SHA256 = "cc6619e910124e607dc27520af57357801385ec4972dda671c7ae1ef5ca21213"
BUILD_ID = "20261118-094956"
TV1_BUILD_ID = "20261118-094958-476"
SOURCE_REFERENCE = "0620b591b25397dc090c3506d4c381f3fc28145f"
PMC = "procmon-tv3-13.pmc"
PROC_COLUMNS = ("Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(archive, root):
    require(sha256(archive) == ZIP_SHA256, "ZIP SHA-256 differs from the audited package")
    files = []
    with zipfile.ZipFile(archive) as package:
        for member in sorted(package.infolist(), key=lambda entry: entry.filename):
            if member.is_dir():
                continue
            path = root / member.filename
            digest = hashlib.sha256()
            crc = 0
            with path.open("rb") as stream:
                while chunk := stream.read(1024 * 1024):
                    digest.update(chunk)
                    crc = zlib.crc32(chunk, crc)
            require(path.stat().st_size == member.file_size and crc == member.CRC,
                    f"Extracted file differs from ZIP member: {member.filename}")
            files.append({"path": member.filename, "bytes": member.file_size,
                          "sha256": digest.hexdigest(), "zip_crc32": f"{crc:08x}"})
    actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    require(actual == {row["path"] for row in files}, "Extracted filenames differ from ZIP inventory")
    return files


def unique_index(rows, key):
    index = {key(row): row for row in rows}
    require(len(index) == len(rows), "Duplicate records for the required key")
    return index


def load_build(root, binary_root):
    build = json.loads((root / "build-manifest.json").read_text(encoding="utf-8-sig"))
    require(build["build_id"] == BUILD_ID, "Unexpected common build")
    samples = read_csv(root / "SHA256SUMS.csv", ("sample", "sha256", "path"))
    manifest = unique_index(build["samples"], lambda row: row["build_key"])
    scope = unique_index(samples, lambda row: row["sample"])
    require(len(scope) == len({row["sha256"].lower() for row in samples}) == 13, "Expected 13 distinct binaries")
    for sample, row in scope.items():
        entry = manifest[sample]
        digest = row["sha256"].lower()
        path = PurePosixPath(row["path"])
        require(re.fullmatch(r"[0-9a-f]{64}", digest) and digest == entry["sha256"].lower()
                and not path.is_absolute() and ".." not in path.parts
                and path.name == PurePosixPath(entry["binary"]).name == f"{sample}.exe"
                and entry["sub_build_id"] == (TV1_BUILD_ID if path.parts[0] == "tv1" else BUILD_ID),
                f"Manifest conflict: {sample}")
        if binary_root is not None:
            require(sha256(binary_root / path) == digest, f"Binary bytes do not match: {sample}")
    return build, scope


def reconcile_batch(root, batch, scope):
    summary_path = f"{batch}/run-summary.csv"
    trace_path = f"{batch}/batch-procmon.CSV"
    summary = read_csv(root / summary_path, (
        "run_id", "sample_id", "sha256", "start_time", "end_time", "pid", "exit_code",
        "marker_created", "run_status", "collector_status", "run_directory",
    ))
    trace = read_csv(root / trace_path, PROC_COLUMNS)
    runs = unique_index(summary, lambda row: row["run_id"])
    by_pid = defaultdict(list)
    operations = Counter(event["Operation"] for event in trace)
    for row, event in enumerate(trace, 1):
        by_pid[event["PID"]].append((row, event))
    require(len(runs) == len(scope) == len(by_pid)
            and {run["sample_id"] for run in runs.values()} == scope.keys()
            and {run["pid"] for run in runs.values()} == by_pid.keys(), f"Run/PID scope mismatch: {batch}")
    results = []
    for run_id, run in runs.items():
        label = f"{batch}/{run_id}"
        sample = run["sample_id"]
        digest = run["sha256"].lower()
        pid = run["pid"]
        directory = PureWindowsPath(run["run_directory"])
        require(directory.name == run_id and directory.parent.name == batch
                and digest == scope[sample]["sha256"].lower()
                and re.fullmatch(r"[1-9][0-9]*", pid), f"Runner identity mismatch: {label}")
        events = by_pid[pid]
        starts = [(row, event) for row, event in events if event["Operation"] == "Process Start"]
        exits = [(row, event) for row, event in events if event["Operation"] == "Process Exit"]
        require(len(starts) == len(exits) == 1, f"Ambiguous or missing lifecycle: {label}")
        (first, start), (last, end) = starts[0], exits[0]
        detail = START_DETAIL.search(start["Detail"])
        status = EXIT_STATUS.match(end["Detail"])
        image = PureWindowsPath(sample + ".exe")
        expected_image_suffix = PureWindowsPath(f"tv2-binaries-{BUILD_ID}", scope[sample]["path"])
        require(detail and status and first < last
                and PureWindowsPath(detail["directory"].strip()) == directory
                and PureWindowsPath(detail["command"].strip('"')).parts[-len(expected_image_suffix.parts):]
                == expected_image_suffix.parts
                and all(PureWindowsPath(event["Process Name"]) == image and event["Result"] == "SUCCESS"
                        for event in (start, end)), f"Process identity or Exit Status mismatch: {label}")
        runner_start, first_tick = runner_clock(run["start_time"])
        runner_end, last_tick = runner_clock(run["end_time"])
        require(runner_start.date() == runner_end.date() and runner_start.utcoffset() == runner_end.utcoffset()
                and first_tick <= capture_clock(start["Time of Day"]) <= capture_clock(end["Time of Day"])
                <= last_tick, f"Lifecycle outside runner time window: {label}")
        require(run["exit_code"] == "" and run["run_status"] == "completed"
                and run["collector_status"] == "pending_verification", f"Unexpected runner status: {label}")
        marker = run["marker_created"].lower()
        require(marker in {"true", "false"} and (marker == "true") == (root / label / "marker.txt").is_file(),
                f"Runner marker flag disagrees with archived marker: {label}")
        lifetime = [event for row, event in events if first <= row <= last]
        marker_writes = sum(event["Operation"] == "WriteFile" and event["Result"] == "SUCCESS"
                            and PureWindowsPath(event["Path"]) == directory / "marker.txt" for event in lifetime)
        if operations["WriteFile"]:
            require(marker_writes == (marker == "true"), f"Marker write disagrees with runner: {label}")
        results.append({
            "batch_id": batch, "run_id": run_id, "sample_id": sample, "pid": pid, "sha256": digest,
            "binary_path": scope[sample]["path"], "start_time": run["start_time"], "end_time": run["end_time"],
            "procmon_start_clock": start["Time of Day"], "procmon_exit_clock": end["Time of Day"],
            "start_event_row": first, "exit_event_row": last, "start_count": len(starts), "exit_count": len(exits),
            "runner_exit_code": "missing", "trace_exit_code": int(status[1]), "runner_marker_created": marker,
            "runner_status": run["run_status"], "collector_status": "lifecycle_verified",
            "event_count_pid": len(events), "event_count_lifetime": len(lifetime),
            "marker_write_events": marker_writes if operations["WriteFile"] else "missing",
            "summary_path": summary_path, "csv_path": trace_path, "trace_path": f"{batch}/batch-procmon.PML",
        })
    return results, operations


def key(row):
    return row["batch_id"], row["run_id"], row["pid"], row["sha256"].lower()


def repeatability(runs):
    samples = defaultdict(list)
    for row in runs:
        samples[row["sample_id"], row["sha256"]].append(row)
    require(len(samples) == 13, "Unexpected number of sample/SHA pairs")
    result = []
    for (sample, digest), rows in samples.items():
        require(len(rows) == len(BATCHES) and {row["batch_id"] for row in rows} == set(BATCHES),
                f"Batch coverage mismatch for {sample}/{digest}")
        counts = [row["event_count_pid"] for row in rows]
        statuses = sorted({row["trace_exit_code"] for row in rows})
        result.append({
            "sample_id": sample, "sha256": digest, "runs": len(rows), "lifecycle_verified": len(rows),
            "success_rate_percent": 100, "sha_consistent": True, "exit_consistent": len(statuses) == 1,
            "exit_codes": "|".join(map(str, statuses)), "event_min": min(counts), "event_max": max(counts),
            "event_mean": round(sum(counts) / len(rows), 2),
            **{f"{row['batch_id']}_event_count": row["event_count_pid"] for row in rows},
        })
    return result


def check_vm_tables(root, runs, repeated):
    reference = read_csv(root / "verified-39-runs.csv", (
        "batch", "sample_id", "run_id", "sha256", "pid", "runner_exit_code", "trace_exit_code",
        "start_count", "exit_count", "event_count", "collector_status",
    ))
    expected = unique_index([row | {"batch_id": row["batch"]} for row in reference], key)
    actual = unique_index(runs, key)
    require(expected.keys() == actual.keys(), "Verified run keys differ from VM table")
    for identity, row in actual.items():
        for field in ("sample_id", "runner_exit_code", "trace_exit_code", "start_count", "exit_count",
                      "event_count", "collector_status"):
            actual_field = "event_count_pid" if field == "event_count" else field
            require(str(row[actual_field]) == expected[identity][field], f"VM comparison differs: {identity}/{field}")
    # The VM aggregate lacks SHA. Compare its metrics only after full-key run comparison.
    vm = unique_index(read_csv(root / "repeatability-report.csv", (
        "sample_id", "runs", "lifecycle_verified", "success_rate_percent", "sha_consistent", "exit_consistent",
        "exit_codes", "event_min", "event_max", "event_mean",
    )), lambda row: row["sample_id"])
    require(vm.keys() == {row["sample_id"] for row in repeated}, "VM repeatability scope differs")
    for row in repeated:
        for field, value in vm[row["sample_id"]].items():
            matches = float(value) == row[field] if field == "event_mean" else value == str(row[field])
            require(matches, f"VM repeatability differs: {row['sample_id']}/{field}")


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def json_bytes(value):
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def audit(archive, root, binary_root):
    files = inventory(archive, root)
    build, scope = load_build(root, binary_root)
    runs, coverage = [], []
    for batch in BATCHES:
        rows, operations = reconcile_batch(root, batch, scope)
        runs.extend(rows)
        coverage.append({
            "batch_id": batch, "runs": len(rows), "process_start_verified": len(rows),
            "process_exit_verified": len(rows), "procmon_exit_status_readable": len(rows),
            "manifest_sha_matched": len(rows), "runner_exit_code_missing": len(rows),
            "procmon_exit_zero": sum(row["trace_exit_code"] == 0 for row in rows),
            "procmon_exit_nonzero": sum(row["trace_exit_code"] != 0 for row in rows),
            "csv_event_count": sum(operations.values()), "csv_writefile_events": operations["WriteFile"],
            "csv_marker_write_events": sum(row["marker_write_events"] for row in rows) if operations["WriteFile"]
            else "missing",
        })
    repeated = repeatability(runs)
    check_vm_tables(root, runs, repeated)
    run_table = csv_bytes(runs)
    config = {
        "batches": list(BATCHES), "pmc_path": PMC, "pmc_sha256": sha256(root / PMC),
        "pmc_saved_at_stage": "after_capture", "collector_lock_status": "not_verified",
        "procmon_version": "missing", "procmon_binary_sha256": "missing",
        "runner_path": "run-13.ps1", "runner_sha256": sha256(root / "run-13.ps1"),
        "runner_exit_code": "missing", "csv_columns": list(PROC_COLUMNS),
        "csv_operation_counts": {batch["batch_id"]: {
            "all": batch["csv_event_count"], "WriteFile": batch["csv_writefile_events"],
        } for batch in coverage},
    }
    batch_03 = coverage[0]
    provenance = {
        "archive": {"name": ZIP_NAME, "local_path": ZIP_LOCAL_PATH, "status": "local_only",
                    "shared_uri": None, "bytes": archive.stat().st_size, "sha256": ZIP_SHA256,
                    "extracted_file_count": len(files), "extracted_bytes": sum(row["bytes"] for row in files)},
        "build_id": BUILD_ID, "tv1_build_id": TV1_BUILD_ID,
        "reported_source_reference": SOURCE_REFERENCE, "manifest_git_head": build["git_head"],
        "manifest_source_tree_dirty": build["source_tree_dirty"], "exact_build_commit": "missing",
        "batches": list(BATCHES), "manifest_sample_count": len(build["samples"]),
        "scope_sample_count": len(scope), "run_count": len(runs),
        "binary_bytes_in_archive": sum(row["path"].lower().endswith(".exe") for row in files),
        "binary_bytes_locally_checked": len(scope) if binary_root is not None else 0,
        "vm_reported_matching_binary_count": 13,
        "pml_validation": "file_integrity_only",
        "original_pml": {
            "committed": False,
            "handed_off_to_shared_storage": False,
        },
        "collector_lock_status": config["collector_lock_status"],
        "pmc_saved_at_stage": config["pmc_saved_at_stage"],
        "batch_03_writefile": {
            "csv_event_count": batch_03["csv_writefile_events"],
            "marker_write_events": batch_03["csv_marker_write_events"],
            "writefile_behavior_verified": False,
        },
        "vm_cross_check": {"verified_runs": len(runs), "repeatability_rows": len(repeated)},
        "reconciled_runs_sha256": hashlib.sha256(run_table).hexdigest(),
    }
    return {
        "archive-inventory.csv": csv_bytes(files), "coverage.csv": csv_bytes(coverage),
        "reconciled-runs.csv": run_table, "repeatability.csv": csv_bytes(repeated),
        "provenance.json": json_bytes(provenance), "collector-config.json": json_bytes(config),
        PMC: (root / PMC).read_bytes(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("extracted", type=Path, help="Directory containing only the unpacked ZIP")
    parser.add_argument("--binary-root", type=Path, help="Optional TV2 common build for byte hashing only")
    parser.add_argument("--output-dir", type=Path, default=HERE / "tv2-common-13")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if output.is_relative_to(args.extracted.resolve()) or output == HERE:
        parser.error("Choose an output directory separate from the source evidence and historical capture")
    try:
        rendered = audit(args.zip, args.extracted, args.binary_root)
        if not args.check:
            output.mkdir(parents=True, exist_ok=True)
        for name, data in rendered.items():
            path = output / name
            if args.check:
                require(path.read_bytes() == data, f"Generated output differs: {path}")
            else:
                path.write_bytes(data)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, csv.Error) as error:
        parser.exit(1, f"FAIL {error}\n")
    print("PASS 39 run keys, 13 sample/SHA pairs, and 3 batch captures")


if __name__ == "__main__":
    main()
