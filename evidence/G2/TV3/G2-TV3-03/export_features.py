"""Export the draft TV3 feature tables from their declared evidence."""
import argparse
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess

HERE = Path(__file__).resolve().parent


def read_json(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def git_file(commit, path, read=False):
    mode = "show" if read else "cat-file"
    flags = [] if read else ["-e"]
    return subprocess.check_output(["git", "-C", str(HERE), mode, *flags, f"{commit}:{path}"])


def rows_from_git(commit, path):
    with io.StringIO(git_file(commit, path, read=True).decode("utf-8-sig"), newline="") as stream:
        yield from csv.DictReader(stream, strict=True)


def index_runs(rows):
    by_run = {}
    for row in rows:
        if None in row or None in row.values():
            raise ValueError("Malformed CSV run record")
        run_id = row["run_id"]
        if not run_id or run_id in by_run:
            raise ValueError(f"Missing or repeated run ID: {run_id}")
        by_run[run_id] = row
    if not by_run:
        raise ValueError("No runs to export")
    return by_run


def read_verified_summary(path, batch_id):
    if path.parent.name != batch_id:
        raise ValueError("The verified summary must be in the directory named by --batch-id")
    filenames = {entry.name for entry in path.parent.iterdir() if entry.is_file()}
    for name in (path.name, "batch-procmon.PML", "batch-procmon.CSV"):
        if name not in filenames:
            raise ValueError(f"Missing batch input with exact filename: {name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return index_runs(csv.DictReader(stream, strict=True))


def make_dynamic_rows(batch, version, verified_summary=None):
    if verified_summary is None:
        commit = batch["commit"]
        runs = index_runs(rows_from_git(commit, batch["summary"]))
        coverage = index_runs(rows_from_git(commit, batch["coverage"]))
        if runs.keys() != coverage.keys():
            raise ValueError("Runner and coverage run IDs differ")
        git_file(commit, batch["trace"])
        git_file(commit, batch["trace_csv"])
        for run_id, run in runs.items():
            observed = coverage[run_id]
            for key in ("sample_id", "sha256", "exit_code", "marker_created"):
                if observed[key] != run[key]:
                    raise ValueError(f"{key} differs for {run_id}")
            yield dynamic_row(run, observed, batch, version)
        return

    batch_id = batch["batch_id"]
    verified = read_verified_summary(verified_summary, batch_id)
    trace = f"{batch_id}/batch-procmon.PML"
    trace_csv = f"{batch_id}/batch-procmon.CSV"
    provenance = batch | {"trace": trace, "trace_csv": trace_csv}
    for row in verified.values():
        directory = PureWindowsPath(row["run_directory"])
        if (directory.name != row["run_id"] or directory.parent.name != batch_id
                or row["trace_path"] != trace or row["csv_path"] != trace_csv):
            raise ValueError(f"Evidence paths disagree with batch {batch_id}: {row['run_id']}")
        run = row | {"exit_code": row["runner_exit_code"], "marker_created": row["runner_marker_created"]}
        observed = row | {"event_count": row["event_count_pid"]}
        yield dynamic_row(run, observed, provenance, version)


def dynamic_row(run, observed, batch, version):
    boolean = run["marker_created"].casefold()
    return {
        "schema_version": version, "batch_id": batch["batch_id"],
        "run_id": run["run_id"], "sample_id": run["sample_id"], "sha256": run["sha256"],
        "pid": observed["pid"], "start_time": run["start_time"], "end_time": run["end_time"],
        "exit_code": run["exit_code"], "marker_created": boolean, "run_status": run["run_status"],
        "event_count": observed["event_count"], "marker_write_events": observed["marker_write_events"],
        "collector_status": observed["collector_status"], "telemetry_source": "procmon",
        "api_resolution_status": "not_measured", "indirect_call_status": "not_measured",
        "module_map_status": "not_measured", "memory_snapshot_status": "not_measured",
        "build_id": batch["build_id"], "build_commit": batch["build_commit"],
        "source_commit": batch["commit"], "source_path": batch["summary"],
        "trace_path": batch["trace"], "trace_csv_path": batch["trace_csv"],
    }


def make_common_rows(source_dir, version):
    provenance = json.loads((source_dir / "provenance.json").read_text(encoding="utf-8"))
    content = (source_dir / "reconciled-runs.csv").read_bytes()
    if hashlib.sha256(content).hexdigest() != provenance["reconciled_runs_sha256"]:
        raise ValueError("Reconciled runs differ from PR #7 provenance")
    by_batch = {}
    reader = csv.DictReader(io.StringIO(content.decode("utf-8"), newline=""), strict=True)
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Malformed reconciled CSV record")
        by_batch.setdefault(row["batch_id"], []).append(row)
    batches = provenance["batches"]
    if (batches != ["batch-03", "batch-04", "batch-05"] or set(by_batch) != set(batches)
            or provenance["run_count"] != 39 or provenance["scope_sample_count"] != 13):
        raise ValueError("Expected the three TV2 common-binary batches")
    scope = None
    for batch_id in batches:
        runs = index_runs(by_batch[batch_id]).values()
        sample_hashes = {(row["sample_id"], row["sha256"].lower()) for row in runs}
        if len(runs) != 13 or len(sample_hashes) != 13 or len({row["pid"] for row in runs}) != 13:
            raise ValueError(f"Expected 13 sample/SHA pairs and PIDs for {batch_id}")
        if scope is not None and sample_hashes != scope:
            raise ValueError(f"Sample/SHA scope differs for {batch_id}")
        scope = sample_hashes
        batch = {
            "batch_id": batch_id, "build_id": provenance["build_id"],
            "build_commit": provenance["exact_build_commit"], "commit": "missing",
            "summary": f"{batch_id}/run-summary.csv", "trace": f"{batch_id}/batch-procmon.PML",
            "trace_csv": f"{batch_id}/batch-procmon.CSV",
        }
        for row in runs:
            if (row["summary_path"] != batch["summary"] or row["trace_path"] != batch["trace"]
                    or row["csv_path"] != batch["trace_csv"] or row["runner_status"] != "completed"
                    or row["runner_exit_code"] != "missing" or row["collector_status"] != "lifecycle_verified"
                    or row["start_count"] != "1" or row["exit_count"] != "1"):
                raise ValueError(f"Unexpected capture evidence for {batch_id}/{row['run_id']}")
            # The draft enum has no runner 'completed'. Classify by Procmon
            # Exit Status while keeping the missing runner exit_code unchanged.
            run = row | {"exit_code": row["runner_exit_code"], "marker_created": row["runner_marker_created"],
                         "run_status": "exit_zero" if int(row["trace_exit_code"]) == 0 else "exit_nonzero"}
            observed = row | {"event_count": row["event_count_pid"], "collector_status": "success"}
            yield dynamic_row(run, observed, batch, version)


def make_debug_rows(references, version):
    for sample_id, ref in references.items():
        grouped = {}
        for data in rows_from_git(ref["commit"], ref["csv"]):
            grouped.setdefault(data["pid"], []).append(data)
        for pid, session in ref["sessions"].items():
            records = grouped.get(pid, ())
            if "api" in session:
                if records:
                    raise ValueError(f"Duplicate resolution for standalone call observation {pid}")
                yield debug_row(sample_id, pid, ref, session, session, version)
                continue
            if {data["api"] for data in records} != session["observations"].keys():
                raise ValueError(f"Debugger observation mismatch for {sample_id} PID {pid}")
            for data in records:
                yield debug_row(sample_id, pid, ref, session, data, version)


def debug_row(sample_id, pid, ref, session, data, version):
    api = data["api"]
    returned = data.get("returned_address", "not_verified")
    target = data.get("call_target_address", "not_verified")
    status = "true" if target != "not_verified" or data.get("call_target_verified") == "true" else "not_verified"
    if status == "true" and target == "not_verified":
        target = returned
    address = target if returned == "not_verified" else returned
    rva = hex(int(address, 16) - int(data["module_base"], 16)).upper().replace("0X", "0x")
    if "rva" in data and data["rva"] != rva:
        raise ValueError(f"Debugger RVA mismatch for {sample_id} PID {pid} {api}")
    path = ref["evidence_dir"] + session["evidence_path"]
    observation = ref["evidence_dir"] + session.get("observations", {}).get(api, session["evidence_path"])
    call = ref["evidence_dir"] + session["indirect_call_evidence"] if status == "true" else "missing"
    for evidence in {path, observation, call} - {"missing"}:
        git_file(ref["commit"], evidence)
    timestamp_commit = session.get("timestamp_commit", ref["commit"])
    timestamp_path = session.get("timestamp_path", path)
    git_file(timestamp_commit, timestamp_path)
    process_created = session.get("process_created_utc", "missing")
    process_commit = session.get("process_metadata_commit", "missing")
    process_path = session.get("process_metadata_path", "missing")
    if process_created != "missing":
        git_file(process_commit, process_path)
    return {
        "schema_version": version, "telemetry_source": "x64dbg", "sample_id": sample_id,
        "run_id": ref["run_id"], "debug_pid": pid, "observed_at": session["observed_at"],
        "time_kind": session["time_kind"], "binary_sha256_vm": ref["binary_sha256_vm"],
        "reported_host_sha256": ref["reported_host_sha256"],
        "build_id": ref["build_id"], "build_commit": ref["build_commit"],
        "api": api, "module": data["module"], "module_base": data["module_base"],
        "returned_address": returned, "call_target_address": target, "rva": rva,
        "resolution_status": "not_verified" if returned == "not_verified" else "observed",
        "indirect_call_status": status, "source_commit": ref["commit"],
        "evidence_path": path, "observation_path": observation, "call_evidence_path": call,
        "timestamp_commit": timestamp_commit, "timestamp_path": timestamp_path,
        "process_created_utc": process_created, "process_metadata_commit": process_commit,
        "process_metadata_path": process_path,
    }


def validate_row(row, columns):
    if row.keys() != columns.keys():
        raise ValueError("Export fields differ from schema")
    for field, rule in columns.items():
        value = str(row[field])
        if value == rule.get("null_token"):
            continue
        if not value or ("enum" in rule and value not in rule["enum"]):
            raise ValueError(f"Invalid {field}: {value}")
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            raise ValueError(f"Invalid {field}: {value}")
        if rule["type"] == "integer":
            number = int(value)
            if number < rule.get("minimum", number):
                raise ValueError(f"Invalid {field}: {value}")
        if rule["type"] == "boolean" and value not in {"true", "false"}:
            raise ValueError(f"Invalid {field}: {value}")
        if rule.get("format") == "date-time" and datetime.fromisoformat(value).utcoffset() is None:
            raise ValueError(f"Timestamp requires an offset: {value}")
        if field.endswith("_path") and value != "missing":
            path = PurePosixPath(value)
            if path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
                raise ValueError(f"Expected a relative POSIX evidence path: {value}")


def render_csv(rows, columns):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        validate_row(row, columns)
        writer.writerow(row)
    return stream.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--verified-summary", type=Path)
    source.add_argument("--tv2-common", type=Path, help="PR #7 tv2-common-13 audit output directory")
    parser.add_argument("--batch-id")
    parser.add_argument("--build-id")
    parser.add_argument("--build-commit", default="missing")
    args = parser.parse_args()
    if args.verified_summary and not (args.build_id and args.batch_id):
        parser.error("--verified-summary requires --build-id and --batch-id")
    if args.verified_summary and args.output_dir.resolve() == HERE:
        parser.error("Set --output-dir to the new batch directory for a new capture")
    schema = read_json("dynamic-features-schema.json")
    version = schema["schema_version"]
    if args.tv2_common:
        if args.batch_id or args.build_id or args.build_commit != "missing":
            parser.error("--tv2-common reads batch and build metadata from provenance.json")
        exports = [("dynamic-features-tv2-common-13.csv", make_common_rows(args.tv2_common, version),
                    "dynamic_features")]
    elif args.verified_summary:
        if any(path.name.casefold() == "debug-reference.csv" for path in args.output_dir.iterdir()):
            parser.error("The batch output directory already contains a debug reference. Choose a separate output directory.")
        batch = {"batch_id": args.batch_id, "build_id": args.build_id, "build_commit": args.build_commit,
                 "commit": "missing", "summary": f"{args.batch_id}/{args.verified_summary.name}"}
        exports = [
            ("dynamic-features.csv", make_dynamic_rows(batch, version, args.verified_summary), "dynamic_features")
        ]
    else:
        inputs = read_json("source-references.json")
        exports = [
            ("dynamic-features.csv", make_dynamic_rows(inputs["batch"], version), "dynamic_features"),
            ("debug-reference.csv", make_debug_rows(inputs["debug"], version), "debug_reference"),
        ]
    rendered = {filename: render_csv(rows, schema[key]) for filename, rows, key in exports}
    for filename, content in rendered.items():
        path = args.output_dir / filename
        if args.check:
            if path.read_bytes() != content:
                parser.error(f"Generated output differs: {path}")
        else:
            path.write_bytes(content)


if __name__ == "__main__":
    main()
