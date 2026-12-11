"""Reconcile one Procmon capture with its runner summary."""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
from pathlib import Path, PureWindowsPath
import re

HERE = Path(__file__).resolve().parent
TRACE_PREFIX = "evidence/G2/TV3/G2-TV3-02"
START_DETAIL = re.compile(r'Command line: (?P<command>.*?), Current directory: (?P<directory>.*?), Environment:', re.S)
EXIT_STATUS = re.compile(r"^Exit Status: (-?\d+)(?:,|$)")
RESULT_FIELDS = (
    "pid", "start_event_row", "exit_event_row", "trace_exit_code",
    "event_count_pid", "event_count_lifetime", "post_exit_event_count",
    "marker_write_events", "collector_status", "collector_reason",
)


def read_csv(path, required, *, allow_empty=False):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        columns = reader.fieldnames or []
        if not set(required) <= set(columns) or len(columns) != len(set(columns)):
            raise ValueError(f"Unexpected columns in {path}")
        rows = list(reader)
    if (not rows and not allow_empty) or any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Empty or malformed records in {path}")
    return rows


def capture_clock(value):
    # Procmon's English CSV keeps time of day with up to seven decimal digits.
    clock, period = value.split()
    whole, _, fraction = clock.partition(".")
    time = datetime.strptime(f"{whole} {period}", "%I:%M:%S %p").time()
    seconds = time.hour * 3600 + time.minute * 60 + time.second
    return seconds * 10_000_000 + int(fraction.ljust(7, "0"))


def runner_clock(value):
    match = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,7}))?(Z|[+-]\d\d:\d\d)", value)
    if match is None:
        raise ValueError(f"Invalid runner timestamp: {value}")
    date = datetime.fromisoformat(match[1] + match[3])
    seconds = date.hour * 3600 + date.minute * 60 + date.second
    return date, seconds * 10_000_000 + int((match[2] or "").ljust(7, "0"))


def reconcile(source_dir, trace_prefix=TRACE_PREFIX):
    runs = read_csv(source_dir / "run-summary.csv", (
        "run_id", "sample_id", "sha256", "start_time", "end_time", "exit_code",
        "marker_created", "run_status", "collector_status", "run_directory",
    ))
    trace = read_csv(source_dir / "batch-procmon.CSV", (
        "Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail",
    ), allow_empty=True)
    by_pid = defaultdict(list)
    starts = defaultdict(list)
    for line, event in enumerate(trace, start=1):
        pid = int(event["PID"])
        by_pid[pid].append((line, event))
        if event["Operation"] == "Process Start":
            detail = START_DETAIL.search(event["Detail"])
            if detail:
                directory = PureWindowsPath(detail["directory"].strip())
                starts[directory].append((line, event, detail["command"]))

    used_runs = set()
    results = []
    for run in runs:
        run_id = run["run_id"]
        directory = PureWindowsPath(run["run_directory"])
        if not run_id or run_id in used_runs or directory.name != run_id:
            raise ValueError(f"Invalid or duplicate run ID: {run_id}")
        used_runs.add(run_id)
        if not re.fullmatch(r"[0-9a-fA-F]{64}", run["sha256"]):
            raise ValueError(f"Invalid SHA-256 for {run_id}")
        result = {key: "missing" for key in RESULT_FIELDS}
        result.update(reconcile_run(run, directory, starts[directory], by_pid))
        results.append({
            "run_id": run_id, "sample_id": run["sample_id"], "sha256": run["sha256"],
            "start_time": run["start_time"], "end_time": run["end_time"],
            "run_directory": run["run_directory"], "runner_exit_code": run["exit_code"],
            "runner_marker_created": run["marker_created"], "run_status": run["run_status"],
            "collector_status_before": run["collector_status"], **result,
            "csv_path": f"{trace_prefix}/batch-procmon.CSV",
            "trace_path": f"{trace_prefix}/batch-procmon.PML",
        })
    return results


def reconcile_run(run, directory, starts, by_pid):
    run_status = run.get("run_status")
    interrupted = run_status in {"timeout", "runner_error"}
    if run.get("cleanup_status") == "failed":
        return {"collector_status": "analysis_failed", "collector_reason": "runner_cleanup_failed"}
    if run_status == "launch_error":
        if starts:
            return {"collector_status": "analysis_failed", "collector_reason": "unexpected_start_after_launch_error"}
        return {"collector_status": "incomplete", "collector_reason": "runner_launch_error"}
    if not starts:
        return {"collector_status": "incomplete", "collector_reason": "process_start_unmatched"}
    if len(starts) != 1:
        return {"collector_status": "analysis_failed", "collector_reason": "ambiguous_process_start"}
    start_number, start, command = starts[0]
    pid = int(start["PID"])
    summary = {"pid": pid, "start_event_row": start_number, "event_count_pid": len(by_pid[pid])}
    expected_image = f"{run['sample_id']}.exe".casefold()
    command_image = re.match(r'^\s*(?:"(?P<quoted>[^"]+)"|(?P<plain>\S+))', command)
    executable = ""
    if command_image:
        executable = command_image["quoted"] or command_image["plain"]
    image = PureWindowsPath(executable).name.casefold()
    runner_start, min_clock = runner_clock(run["start_time"])
    runner_end, max_clock = runner_clock(run["end_time"])
    clock = capture_clock(start["Time of Day"])
    in_window = runner_start.date() == runner_end.date() and min_clock <= clock <= max_clock
    if (start["Result"] != "SUCCESS" or start["Process Name"].casefold() != expected_image
            or image != expected_image or run.get("pid", str(pid)) != str(pid) or not in_window):
        return summary | {"collector_status": "analysis_failed", "collector_reason": "start_identity_conflict"}
    pid_rows = by_pid[pid]
    pid_starts = [line for line, row in pid_rows if row["Operation"] == "Process Start"]
    exits = [(line, row) for line, row in pid_rows if row["Operation"] == "Process Exit"]
    if len(pid_starts) != 1 or len(exits) > 1:
        return summary | {"collector_status": "analysis_failed", "collector_reason": "ambiguous_pid_lifetime"}
    if not exits:
        return summary | {"collector_status": "incomplete", "collector_reason": "process_exit_missing"}
    exit_number, end = exits[0]
    status = EXIT_STATUS.match(end["Detail"])
    if (exit_number <= start_number or end["Process Name"].casefold() != expected_image
            or end["Result"] != "SUCCESS" or status is None
            or (not interrupted and int(status[1]) != int(run["exit_code"]))):
        return summary | {"collector_status": "analysis_failed", "collector_reason": "exit_conflict"}
    lifetime = [row for line, row in pid_rows if start_number <= line <= exit_number]
    marker = directory / "marker.txt"
    marker_writes = sum(row["Operation"] == "WriteFile" and row["Result"] == "SUCCESS"
                        and PureWindowsPath(row["Path"]) == marker for row in lifetime)
    return summary | {
        "exit_event_row": exit_number, "trace_exit_code": int(status[1]),
        "event_count_lifetime": len(lifetime),
        "post_exit_event_count": sum(line > exit_number for line, _ in pid_rows),
        "marker_write_events": marker_writes,
        "collector_status": "incomplete" if interrupted else "success",
        "collector_reason": f"runner_{run_status}" if interrupted else "start_and_exit_verified",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=HERE)
    parser.add_argument("--trace-prefix", default=TRACE_PREFIX)
    parser.add_argument("--output", type=Path, default=HERE / "verified-run-summary.csv")
    args = parser.parse_args()
    rows = reconcile(args.source_dir, args.trace_prefix)
    if args.output.resolve() in {(args.source_dir / name).resolve() for name in
                                ("run-summary.csv", "coverage.csv", "batch-procmon.CSV", "batch-procmon.PML")}:
        parser.error("Output must differ from the input evidence files")
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
