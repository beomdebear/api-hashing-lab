#!/usr/bin/env python3
"""Unit tests cho scripts/build_run_profile.py (G1-TV4-03)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from build_run_profile import build_profile, lookup_profile

P1_SHA = "0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787"
WRONG_SHA = "76FB3C5E20FFA228071FE49365C90B39FF80D4ECB924F85687A7C4B6C794075F"


class BuildRunProfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.manifest = Path("evaluation/manifest.csv")

        self.run_meta = self.root / "run-metadata.json"
        self.run_meta.write_text(
            json.dumps(
                {
                    "run_id": "TEST-P1-RUN-001",
                    "sample_id": "P1",
                    "sha256": P1_SHA,
                    "pid": 4242,
                    "exit_code": 0,
                    "timeout": False,
                    "marker_exists": True,
                    "marker_content_ok": True,
                    "correctness_pass": True,
                    "collector_status": "not_collected",
                }
            ),
            encoding="utf-8",
        )

        self.static_ok = self.root / "static-ok.json"
        self.static_ok.write_text(
            json.dumps(
                {
                    "schema": "tv2-d1-static-input/1.0",
                    "sha256": P1_SHA,
                    "analysis_id": "A-TEST-P1",
                    "analysis_status": "ok",
                    "values": {"export_names_enumerated": 1.0},
                    "missing": [],
                }
            ),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_rejects_mismatched_trace_sha256(self) -> None:
        trace_bad = self.root / "trace-bad.csv"
        trace_bad.write_text(
            "run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,trace_path\n"
            f"P1_OLD,P1,{WRONG_SHA},8100,20261206-194137-497,success,procmon,old.PML\n",
            encoding="utf-8",
        )

        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_text="D08 LAB MARKER",
            static_json_path=self.static_ok,
            trace_csv_path=trace_bad,
        )
        self.assertEqual(profile["static_evidence"]["status"], "matched")
        self.assertEqual(profile["runtime_trace"]["status"], "sha256_mismatch_rejected")
        self.assertFalse(profile["integrity_summary"]["profile_complete"])
        self.assertEqual(len(profile["runtime_trace"]["mismatched_references"]), 1)

    def test_complete_profile_and_lookup_by_run_id(self) -> None:
        trace_ok = self.root / "trace-ok.csv"
        trace_ok.write_text(
            "run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,trace_path\n"
            f"TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,procmon,p1.PML\n",
            encoding="utf-8",
        )

        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_text="D08 LAB MARKER",
            static_json_path=self.static_ok,
            trace_csv_path=trace_ok,
        )
        self.assertTrue(profile["integrity_summary"]["profile_complete"])

        profiles_dir = self.root / "profiles"
        profiles_dir.mkdir()
        (profiles_dir / "TEST-P1-RUN-001.json").write_text(
            json.dumps(profile, indent=2), encoding="utf-8"
        )

        found = lookup_profile(profiles_dir, "TEST-P1-RUN-001")
        self.assertEqual(found["sample_id"], "S-0277D53B11")
        self.assertEqual(found["sha256"], P1_SHA)
        self.assertTrue(found["profile_complete"])


if __name__ == "__main__":
    unittest.main()

