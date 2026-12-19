"""G3 integration checks against the shared TV2/TV3 evidence, without executing samples."""

import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_week8_eval as runner
from generate_freeze_manifest import sha256_canonical_lf


class TestG3(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def test_replay_three_splits(self):
        runner.run_g3(runner.DEBUGGER, self.out)
        for name, size in (("dev", 5), ("test", 6), ("diagnostic", 2)):
            folder = self.out / f"{name}-eval"
            metrics = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))["modes"]
            self.assertEqual(set(metrics), {"d0", "static-only", "d1", "dynamic-only"})
            for m in metrics.values():
                self.assertEqual(m["scored_samples"], size)
                self.assertEqual(m["analysis_failed_count"], 0)
            with (folder / "per-sample.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 4 * size)
            for row in rows:
                self.assertTrue(Path(row["evidence_ref"]).is_file())
                if row["mode"] == "static-only":
                    self.assertIn("/TV2/", row["evidence_ref"])
                if row["mode"] == "d1":
                    pred = runner.load_json(Path(row["evidence_ref"]))
                    self.assertEqual(pred["aggregation"]["valid_runs"], 3)
            if name == "test":
                self.assertEqual(metrics["d0"]["confusion_matrix"]["FP"], 1)
                self.assertEqual(metrics["d1"]["confusion_matrix"], {"TP": 4, "TN": 2, "FP": 0, "FN": 0})
                self.assertIsNone(metrics["dynamic-only"]["precision"])
                self.assertEqual(metrics["dynamic-only"]["f1"], 0)
            if name == "diagnostic":
                self.assertIsNone(metrics["d1"]["fpr"])
                self.assertEqual(metrics["dynamic-only"]["confusion_matrix"]["FN"], 2)

    def test_procmon_alone_does_not_score_d1(self):
        runner.run_g3(None, self.out)
        for name, size in (("dev", 5), ("test", 6), ("diagnostic", 2)):
            modes = runner.load_json(self.out / f"{name}-eval/metrics.json")["modes"]
            self.assertEqual(modes["d1"]["analysis_failed_count"], size)
            self.assertEqual(modes["static-only"]["scored_samples"], size)

    def test_invalid_capture_rejected_before_writing(self):
        with runner.DEBUGGER.open(encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        for changes in ({"binary_sha256_vm": "0" * 64}, {"run_id": rows[1]["run_id"]},
                        {"debug_pid": rows[1]["debug_pid"]}, {"sample_id": "wrong"},
                        {"sample_id": "TV2C-B1"}):
            with self.subTest(changes=changes):
                path = self.out / "bad.csv"
                with path.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows([rows[0] | changes, *rows[1:]])
                with self.assertRaises(ValueError):
                    runner.run_g3(path, self.out)
                self.assertFalse((self.out / "dev-eval").exists())

    def test_replay_cannot_overwrite_tracked_evidence(self):
        for args in (["--g3", "--procmon-only", "--out-root", str(runner.G3)],
                     ["--g3", "--out-root", str(runner.DEV.parent)],
                     ["--g3", "--procmon-only", "--write-evidence"]):
            with self.subTest(args=args), patch("sys.argv", ["runner", *args]), patch("sys.stderr"), \
                    patch.object(runner, "run_g3") as execute:
                with self.assertRaises(SystemExit) as error:
                    runner.main()
                self.assertEqual(error.exception.code, 2)
                execute.assert_not_called()

    def test_canonical_lf(self):
        path = self.out / "file.txt"
        path.write_bytes(b"a\r\nb\r\n")
        digest = sha256_canonical_lf(path)
        path.write_bytes(b"a\nb\n")
        self.assertEqual(digest, sha256_canonical_lf(path))
        path.write_bytes(b"a\nc\n")
        self.assertNotEqual(digest, sha256_canonical_lf(path))
