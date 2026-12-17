#!/usr/bin/env python3
"""Unit tests (positive + negative) cho scripts/build_run_profile.py (G1-TV4-03)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from build_run_profile import build_profile, lookup_profile

P1_SHA = "0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787"
WRONG_SHA = "76FB3C5E20FFA228071FE49365C90B39FF80D4ECB924F85687A7C4B6C794075F"

FULL_STATIC_VALUES = {
    "export_names_enumerated": 1.0,
    "export_name_to_hash": 1.0,
    "hash_to_compare": 1.0,
    "compare_to_name_selection": 1.0,
    "selection_to_resolve": 1.0,
    "resolve_to_pointer_use": 1.0,
}


class BuildRunProfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.manifest = Path("evaluation/manifest.csv")

        self.run_meta = self.root / "run-metadata.json"
        self.run_meta.write_text(
            json.dumps(
                {
                    "batch_id": "batch-03",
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

        self.marker_ok = self.root / "marker-ok.txt"
        self.marker_ok.write_text("D08 LAB MARKER\n", encoding="utf-8")

        self.static_ok = self.root / "static-ok.json"
        self.static_ok.write_text(
            json.dumps(
                {
                    "schema": "tv2-d1-static-input/1.0",
                    "sha256": P1_SHA,
                    "analysis_id": "A-TEST-P1",
                    "analysis_status": "ok",
                    "values": FULL_STATIC_VALUES,
                    "missing": [],
                }
            ),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_complete_same_run_profile_and_lookup(self) -> None:
        trace_ok = self.root / "trace-same-run.csv"
        trace_ok.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,debugger,observed,true,p1.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_ok, "trace-same-run.csv")],
        )
        self.assertTrue(profile["integrity_summary"]["same_run_linked"])
        self.assertTrue(profile["integrity_summary"]["d1_evidence_complete"])
        self.assertTrue(profile["integrity_summary"]["profile_complete"])

        profiles_dir = self.root / "profiles"
        profiles_dir.mkdir()
        (profiles_dir / "TEST-P1-RUN-001.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
        found = lookup_profile(profiles_dir, "TEST-P1-RUN-001")
        self.assertEqual(found["sample_id"], "S-0277D53B11")
        self.assertTrue(found["d1_evidence_complete"])

    def test_rejects_mismatched_trace_sha256(self) -> None:
        trace_bad = self.root / "trace-bad-sha.csv"
        trace_bad.write_text(
            "run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"TEST-P1-RUN-001,P1,{WRONG_SHA},4242,20261206-194137-497,success,procmon,observed,true,old.PML\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_bad, "trace-bad-sha.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "sha256_mismatch_rejected")
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_same_sha_different_run_id_or_pid_is_same_binary_only(self) -> None:
        trace_other_run = self.root / "trace-other-run.csv"
        trace_other_run.write_text(
            "run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"P1_20261211-053207-714,P1,{P1_SHA},7252,20261118-094956,success,procmon,not_measured,not_measured,batch.PML\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_other_run, "trace-other-run.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "same_binary_only")
        self.assertEqual(len(profile["runtime_trace"]["same_run_evidence"]), 0)
        self.assertEqual(len(profile["runtime_trace"]["same_binary_evidence"]), 1)
        self.assertTrue(profile["integrity_summary"]["same_binary_linked"])
        self.assertFalse(profile["integrity_summary"]["same_run_linked"])
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_unverified_vm_binary_sha256_is_rejected(self) -> None:
        debug_unverified = self.root / "debug-unverified.csv"
        debug_unverified.write_text(
            "run_id,sample_id,sha256,binary_sha256_vm,debug_pid,resolution_status,indirect_call_status,evidence_path\n"
            f"TEST-P1-RUN-001,P1,{P1_SHA},,4242,observed,true,dbg.png\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            debug_csv_paths=[(debug_unverified, "debug-unverified.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "sha256_mismatch_rejected")
        self.assertEqual(len(profile["runtime_trace"]["same_run_evidence"]), 0)
        self.assertEqual(len(profile["runtime_trace"]["mismatched_references"]), 1)
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_static_failed_or_incomplete_features_blocks_completion(self) -> None:
        static_incomplete = self.root / "static-incomplete.json"
        static_incomplete.write_text(
            json.dumps(
                {
                    "schema": "tv2-d1-static-input/1.0",
                    "sha256": P1_SHA,
                    "analysis_id": "A-INC",
                    "analysis_status": "ok",
                    "values": {"export_names_enumerated": 1.0},
                    "missing": ["export_name_to_hash"],
                }
            ),
            encoding="utf-8",
        )
        trace_ok = self.root / "trace-ok.csv"
        trace_ok.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,debugger,observed,true,p1.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=static_incomplete,
            trace_csv_paths=[(trace_ok, "trace-ok.csv")],
        )
        self.assertEqual(profile["static_evidence"]["status"], "incomplete_or_failed")
        self.assertFalse(profile["static_evidence"]["quality_ok"])
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_collector_failed_or_not_measured_blocks_d1_ready(self) -> None:
        trace_not_measured = self.root / "trace-not-measured.csv"
        trace_not_measured.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,procmon,not_measured,not_measured,p1.PML\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_not_measured, "trace-not-measured.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "same_run_incomplete")
        self.assertTrue(profile["integrity_summary"]["same_run_linked"])
        self.assertFalse(profile["runtime_trace"]["d1_runtime_ready"])
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_marker_content_mismatch_fails_independent_verification(self) -> None:
        bad_marker = self.root / "marker-bad.txt"
        bad_marker.write_text("WRONG MARKER CONTENT\n", encoding="utf-8")
        trace_ok = self.root / "trace-ok.csv"
        trace_ok.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,debugger,observed,true,p1.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=bad_marker,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_ok, "trace-ok.csv")],
        )
        self.assertTrue(profile["execution_and_marker"]["upstream_correctness_claimed"])
        self.assertFalse(profile["execution_and_marker"]["tv4_marker_verified"])
        self.assertEqual(profile["execution_and_marker"]["marker_verification_method"], "tv4_marker_file_mismatch")
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_unknown_runtime_enum_rejected_for_d1_ready(self) -> None:
        trace_unknown_enum = self.root / "trace-unknown-enum.csv"
        trace_unknown_enum.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,debugger,unexpected_status,maybe_true,p1.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_unknown_enum, "trace-unknown-enum.csv")],
        )
        self.assertFalse(profile["runtime_trace"]["d1_runtime_ready"])
        self.assertEqual(profile["runtime_trace"]["status"], "same_run_incomplete")
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_marker_text_only_does_not_count_as_file_verified(self) -> None:
        trace_ok = self.root / "trace-ok.csv"
        trace_ok.write_text(
            "batch_id,run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,20261118-094956,success,debugger,observed,true,p1.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_text="D08 LAB MARKER",
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_ok, "trace-ok.csv")],
        )
        self.assertFalse(profile["execution_and_marker"]["tv4_marker_verified"])
        self.assertEqual(profile["execution_and_marker"]["marker_verification_method"], "marker_text_only_no_file")
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_debugger_missing_collector_status_blocks_d1_ready(self) -> None:
        debug_no_collector = self.root / "debug-no-collector.csv"
        debug_no_collector.write_text(
            "batch_id,run_id,sample_id,binary_sha256_vm,debug_pid,resolution_status,indirect_call_status,evidence_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,observed,true,dbg.png\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            debug_csv_paths=[(debug_no_collector, "debug-no-collector.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "same_run_incomplete")
        self.assertFalse(profile["runtime_trace"]["d1_runtime_ready"])
        self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_invalid_pid_zero_or_negative_not_same_run(self) -> None:
        for bad_pid in (0, -1):
            bad_meta = self.root / f"run-meta-pid-{bad_pid}.json"
            bad_meta.write_text(
                json.dumps(
                    {
                        "run_id": "TEST-P1-RUN-BADPID",
                        "sample_id": "P1",
                        "sha256": P1_SHA,
                        "pid": bad_pid,
                        "exit_code": 0,
                        "timeout": False,
                        "marker_exists": True,
                        "marker_content_ok": True,
                        "correctness_pass": True,
                    }
                ),
                encoding="utf-8",
            )
            trace_bad_pid = self.root / f"trace-pid-{bad_pid}.csv"
            trace_bad_pid.write_text(
                "run_id,sample_id,sha256,pid,build_id,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
                f"TEST-P1-RUN-BADPID,P1,{P1_SHA},{bad_pid},20261118-094956,success,debugger,observed,true,p1.trace\n",
                encoding="utf-8",
            )
            profile = build_profile(
                manifest_path=self.manifest,
                run_metadata_path=bad_meta,
                marker_file=self.marker_ok,
                static_json_path=self.static_ok,
                trace_csv_paths=[(trace_bad_pid, "trace-bad-pid.csv")],
            )
            self.assertFalse(profile["integrity_summary"]["same_run_linked"])
            self.assertEqual(profile["runtime_trace"]["status"], "same_binary_only")
            self.assertFalse(profile["integrity_summary"]["profile_complete"])

    def test_negative_debugger_csv_missing_vm_sha_column_rejected(self) -> None:
        """PR #15 #1: --debug-csv thiếu cột binary_sha256_vm không được đạt same_run_d1_ready."""
        debug_no_vm_col = self.root / "debug-no-vm-col.csv"
        debug_no_vm_col.write_text(
            "batch_id,run_id,sample_id,sha256,debug_pid,collector_status,resolution_status,indirect_call_status,evidence_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,success,observed,true,dbg.png\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            debug_csv_paths=[(debug_no_vm_col, "debug-no-vm-col.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "sha256_mismatch_rejected")
        self.assertFalse(profile["runtime_trace"]["d1_runtime_ready"])
        self.assertFalse(profile["integrity_summary"]["d1_evidence_complete"])

    def test_negative_placeholder_run_id_and_different_batch_rejected(self) -> None:
        """PR #15 #2: run_id=unknown phải bị chặn; cùng run_id & PID nhưng khác batch phải báo conflict."""
        bad_run_meta = self.root / "meta-unknown.json"
        bad_run_meta.write_text(
            json.dumps({"run_id": "unknown", "sample_id": "P1", "sha256": P1_SHA, "pid": 4242}),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            build_profile(manifest_path=self.manifest, run_metadata_path=bad_run_meta)

        trace_diff_batch = self.root / "trace-diff-batch.csv"
        trace_diff_batch.write_text(
            "batch_id,run_id,sample_id,sha256,pid,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-04,TEST-P1-RUN-001,P1,{P1_SHA},4242,success,debugger,observed,true,p1-b.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_diff_batch, "trace-diff-batch.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "same_binary_only")
        self.assertFalse(profile["integrity_summary"]["same_run_linked"])
        self.assertFalse(profile["integrity_summary"]["d1_evidence_complete"])

    def test_negative_missing_batch_id_in_metadata_or_csv_blocks_same_run(self) -> None:
        """PR #15 sync PR #16: expected_batch_id hoặc row_batch_id là None/placeholder không được ghép same_run."""
        meta_no_batch = self.root / "meta-no-batch.json"
        meta_no_batch.write_text(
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
                }
            ),
            encoding="utf-8",
        )
        trace_with_batch = self.root / "trace-with-batch.csv"
        trace_with_batch.write_text(
            "batch_id,run_id,sample_id,sha256,pid,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,success,debugger,observed,true,a.trace\n",
            encoding="utf-8",
        )
        p_meta_missing = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=meta_no_batch,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_with_batch, "trace-with-batch.csv")],
        )
        self.assertEqual(p_meta_missing["runtime_trace"]["status"], "same_binary_only")
        self.assertFalse(p_meta_missing["integrity_summary"]["same_run_linked"])
        self.assertFalse(p_meta_missing["integrity_summary"]["d1_evidence_complete"])

        for bad_batch in ("", "unknown", "missing"):
            trace_no_batch = self.root / f"trace-bad-batch-{bad_batch or 'empty'}.csv"
            trace_no_batch.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
                f"{bad_batch},TEST-P1-RUN-001,P1,{P1_SHA},4242,success,debugger,observed,true,b.trace\n",
                encoding="utf-8",
            )
            p_row_missing = build_profile(
                manifest_path=self.manifest,
                run_metadata_path=self.run_meta,
                marker_file=self.marker_ok,
                static_json_path=self.static_ok,
                trace_csv_paths=[(trace_no_batch, "trace-bad-batch.csv")],
            )
            self.assertEqual(p_row_missing["runtime_trace"]["status"], "same_binary_only")
            self.assertFalse(p_row_missing["integrity_summary"]["same_run_linked"])
            self.assertFalse(p_row_missing["integrity_summary"]["d1_evidence_complete"])

    def test_negative_conflicting_same_run_records_block_completion(self) -> None:
        """PR #15 #3: Hai bản ghi cùng phiên mâu thuẫn observed,true vs not_observed,false -> d1_evidence_complete=False."""
        trace_conflict = self.root / "trace-conflict.csv"
        trace_conflict.write_text(
            "batch_id,run_id,sample_id,sha256,pid,collector_status,telemetry_source,api_resolution_status,indirect_call_status,trace_path\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,success,debugger,observed,true,a.trace\n"
            f"batch-03,TEST-P1-RUN-001,P1,{P1_SHA},4242,success,debugger,not_observed,false,b.trace\n",
            encoding="utf-8",
        )
        profile = build_profile(
            manifest_path=self.manifest,
            run_metadata_path=self.run_meta,
            marker_file=self.marker_ok,
            static_json_path=self.static_ok,
            trace_csv_paths=[(trace_conflict, "trace-conflict.csv")],
        )
        self.assertEqual(profile["runtime_trace"]["status"], "same_run_conflict")
        self.assertFalse(profile["runtime_trace"]["d1_runtime_ready"])
        self.assertFalse(profile["integrity_summary"]["d1_evidence_complete"])


if __name__ == "__main__":
    unittest.main()
