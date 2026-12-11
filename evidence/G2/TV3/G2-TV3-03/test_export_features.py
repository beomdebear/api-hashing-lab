import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from export_features import HERE, read_json, rows_from_git

REVIEWED = "048923450931be9b6e7150a27416bec6c87f9055"
ROOT_PATH = "evidence/G2/TV3/G2-TV3-03"


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


class FeatureExportTests(unittest.TestCase):
    def test_historical_batch_and_provenance(self):
        rows = csv_rows(HERE / "dynamic-features.csv")
        refs = read_json("source-references.json")
        upstream = refs["batch"]
        reviewed = {row["run_id"]: row for row in rows_from_git(REVIEWED, f"{ROOT_PATH}/dynamic-features.csv")}
        summary = {row["run_id"]: row for row in rows_from_git(upstream["commit"], upstream["summary"])}
        self.assertEqual(len(rows), 9)
        self.assertEqual({row["run_id"] for row in rows}, reviewed.keys())
        for row in rows:
            with self.subTest(run_id=row["run_id"]):
                prior = reviewed[row["run_id"]]
                original = summary[row["run_id"]]
                for key in ("sample_id", "sha256", "pid", "exit_code", "event_count", "marker_write_events", "collector_status"):
                    self.assertEqual(row[key], prior[key])
                self.assertEqual(row["marker_created"], prior["marker_created"].lower())
                for key in ("sha256", "start_time", "end_time"):
                    self.assertEqual(row[key], original[key])
                self.assertEqual(row["trace_path"], upstream["trace"])
                self.assertEqual(row["trace_csv_path"], upstream["trace_csv"])
                self.assertEqual(row["source_commit"], upstream["commit"])
                for key in ("api_resolution_status", "indirect_call_status", "module_map_status", "memory_snapshot_status"):
                    self.assertEqual(row[key], "not_measured")

    def test_debug_resolution_and_call_evidence(self):
        rows = csv_rows(HERE / "debug-reference.csv")
        self.assertEqual(len(rows), 5)
        indexed = {(r["sample_id"], r["debug_pid"], r["api"]): r for r in rows}
        prior = rows_from_git(REVIEWED, f"{ROOT_PATH}/debug-reference.csv")
        for row in prior:
            key = (row["sample_id"], row["debug_pid"], row["api"])
            self.assertEqual(indexed[key]["returned_address"], row["api_address"])
            self.assertEqual(indexed[key]["rva"], row["rva"])
            self.assertEqual(indexed[key]["indirect_call_status"], row["indirect_call_verified"])
        separate = indexed["B2", "8088", "CreateFileW"]
        self.assertEqual(separate["returned_address"], "not_verified")
        self.assertEqual(separate["call_target_address"], "0x00007FF8253170B0")
        self.assertEqual(separate["indirect_call_status"], "true")
        self.assertTrue(all(row["binary_sha256_vm"] == "not_verified" for row in rows))
        self.assertTrue(all(row["run_id"] == "missing" for row in rows))

    def test_deterministic_utf8_export(self):
        script = [sys.executable, "-B", str(HERE / "export_features.py")]
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([*script, "--output-dir", tmp], check=True)
            subprocess.run([*script, "--output-dir", tmp, "--check"], check=True)
            for filename in ("dynamic-features.csv", "debug-reference.csv"):
                data = (Path(tmp) / filename).read_bytes()
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
                self.assertEqual(data, (HERE / filename).read_bytes())


if __name__ == "__main__":
    unittest.main()
