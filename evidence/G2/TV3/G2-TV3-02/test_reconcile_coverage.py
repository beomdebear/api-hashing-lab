import csv
from pathlib import Path, PureWindowsPath
import subprocess
import sys
import tempfile
import unittest

from reconcile_coverage import HERE, read_csv, reconcile, reconcile_run


class CoverageTests(unittest.TestCase):
    def test_historical_batch(self):
        rows = reconcile(HERE)
        historical = read_csv(HERE / "coverage.csv", ("run_id", "pid"))
        self.assertEqual(len(rows), 9)
        self.assertEqual({row["collector_status_before"] for row in rows}, {"pending_verification"})
        self.assertEqual({row["collector_status"] for row in rows}, {"success"})
        self.assertEqual(sum(row["event_count_pid"] for row in rows), 831)
        self.assertEqual(sum(row["event_count_lifetime"] for row in rows), 768)
        self.assertEqual(sum(row["post_exit_event_count"] for row in rows), 63)
        self.assertEqual(sum(row["marker_write_events"] for row in rows), 7)
        self.assertEqual([(row["sample_id"], row["trace_exit_code"]) for row in rows],
                         [(sample, 0) for sample in ("B1", "B2", "P1", "P2", "P3", "P4", "P5")]
                         + [("E1", 10), ("E2", 20)])
        coverage = {row["run_id"]: row for row in historical}
        self.assertEqual(set(coverage), {row["run_id"] for row in rows})
        for row in rows:
            with self.subTest(run_id=row["run_id"]):
                old = coverage[row["run_id"]]
                for new, old_key in (("pid", "pid"), ("event_count_pid", "event_count"),
                                     ("marker_write_events", "marker_write_events"),
                                     ("trace_exit_code", "exit_code"), ("sha256", "sha256"),
                                     ("collector_status", "collector_status")):
                    self.assertEqual(str(row[new]), old[old_key])

    def test_unmatched_and_ambiguous_starts(self):
        self.assertEqual(reconcile_run({}, None, [], {})["collector_status"], "incomplete")
        self.assertEqual(reconcile_run({}, None, [object(), object()], {})["collector_status"], "analysis_failed")

    def test_lifecycle_exit_and_identity_failures(self):
        run = {"sample_id": "B1", "pid": "42", "exit_code": "0",
               "start_time": "2026-12-06T05:00:15.1010000-08:00",
               "end_time": "2026-12-06T05:00:15.2000000-08:00"}
        directory = PureWindowsPath(r"C:\runs\one")
        start = {"PID": "42", "Operation": "Process Start", "Process Name": "B1.exe",
                 "Result": "SUCCESS", "Time of Day": "5:00:15.1010001 AM"}
        end = {"Operation": "Process Exit", "Process Name": "B1.exe", "Result": "SUCCESS",
               "Detail": "Exit Status: 10, User Time: 0"}
        links = [(1, start, r'"C:\lab\B1.exe"')]
        self.assertEqual(reconcile_run(run, directory, links, {42: [(1, start)]})["collector_reason"],
                         "process_exit_missing")
        wrong_pid = reconcile_run(run | {"pid": "43"}, directory, links, {42: [(1, start)]})
        self.assertEqual(wrong_pid["collector_reason"], "start_identity_conflict")
        wrong_exit = reconcile_run(run, directory, links, {42: [(1, start), (2, end)]})
        self.assertEqual(wrong_exit["collector_reason"], "exit_conflict")
        self.assertEqual(wrong_exit["collector_status"], "analysis_failed")

    def test_launch_error_and_timeout_keep_exit_provenance_separate(self):
        directory = PureWindowsPath("C:/runs/one")
        failed = {"run_status": "launch_error", "pid": "missing", "exit_code": "missing"}
        result = reconcile_run(failed, directory, [], {})
        self.assertEqual(result, {"collector_status": "incomplete", "collector_reason": "runner_launch_error"})

        timeout = {"sample_id": "B1", "pid": "42", "exit_code": "missing", "run_status": "timeout",
                   "start_time": "2026-12-06T05:00:15.1000000-08:00",
                   "end_time": "2026-12-06T05:00:17.0000000-08:00"}
        start = {"PID": "42", "Operation": "Process Start", "Process Name": "B1.exe",
                 "Result": "SUCCESS", "Time of Day": "5:00:15.1300000 AM"}
        end = {"Operation": "Process Exit", "Process Name": "B1.exe", "Result": "SUCCESS",
               "Detail": "Exit Status: -1, User Time: 0"}
        starts = [(1, start, '"C:/lab/B1.exe"')]
        by_pid = {42: [(1, start), (2, end)]}
        result = reconcile_run(timeout, directory, starts, by_pid)
        self.assertEqual(result["collector_status"], "incomplete")
        self.assertEqual(result["collector_reason"], "runner_timeout")
        self.assertEqual(result["trace_exit_code"], -1)
        self.assertEqual(result["event_count_lifetime"], 2)
        self.assertEqual(timeout["exit_code"], "missing")
        cleanup_failed = reconcile_run(timeout | {"cleanup_status": "failed"}, directory, starts, by_pid)
        self.assertEqual(cleanup_failed["collector_status"], "analysis_failed")
        self.assertEqual(reconcile_run(failed, directory, starts, by_pid)["collector_status"], "analysis_failed")

    def test_deterministic_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "verified.csv"
            command = [sys.executable, "-B", str(HERE / "reconcile_coverage.py"), "--output", str(out)]
            subprocess.run(command, check=True)
            first = out.read_bytes()
            self.assertEqual(first, (HERE / "verified-run-summary.csv").read_bytes())
            subprocess.run(command, check=True)
            self.assertEqual(first, out.read_bytes())
            self.assertFalse(first.startswith(b"\xef\xbb\xbf"))
            with out.open(encoding="utf-8", newline="") as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), 9)


if __name__ == "__main__":
    unittest.main()
