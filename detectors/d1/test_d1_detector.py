#!/usr/bin/env python3
"""Unit tests + CSV end-to-end regression tests cho detectors/d1/d1_detector.py (G2-TV4-02)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from d1_detector import load_dynamic_csv, predict_sample

P1_SHA = "0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787"
B2_SHA = "4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE"
B1_SHA = "1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8"


class D1DetectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = json.loads(Path("configs/tv4/d1-config.json").read_text(encoding="utf-8"))
        self.p1_static = (
            {
                "schema": "tv2-d1-static-input/1.0",
                "sha256": P1_SHA,
                "analysis_id": "A-P1",
                "analysis_status": "ok",
                "values": {
                    "imports_get_proc_address": 1,
                    "hash_like_loops": 1,
                    "non_import_indirect_calls": 6,
                    "get_proc_address_calls": 1,
                    "dynamic_name_calls": 1,
                    "export_names_enumerated": 1.0,
                    "export_name_to_hash": 1.0,
                    "hash_to_compare": 1.0,
                    "compare_to_name_selection": 1.0,
                    "selection_to_resolve": 1.0,
                    "resolve_to_pointer_use": 1.0,
                },
                "missing": [],
            },
            "static/P1.json",
        )
        self.b2_static = (
            {
                "schema": "tv2-d1-static-input/1.0",
                "sha256": B2_SHA,
                "analysis_id": "A-B2",
                "analysis_status": "ok",
                "values": {
                    "imports_get_proc_address": 1,
                    "hash_like_loops": 0,
                    "non_import_indirect_calls": 3,
                    "get_proc_address_calls": 3,
                    "dynamic_name_calls": 3,
                    "export_names_enumerated": 0.0,
                    "export_name_to_hash": 0.0,
                    "hash_to_compare": 0.0,
                    "compare_to_name_selection": 0.0,
                    "selection_to_resolve": 0.0,
                    "resolve_to_pointer_use": 1.0,
                },
                "missing": [],
            },
            "static/B2.json",
        )
        self.b1_static = (
            {
                "schema": "tv2-d1-static-input/1.0",
                "sha256": B1_SHA,
                "analysis_id": "A-B1",
                "analysis_status": "ok",
                "values": {
                    "imports_get_proc_address": 0,
                    "hash_like_loops": 0,
                    "non_import_indirect_calls": 0,
                    "get_proc_address_calls": 0,
                    "dynamic_name_calls": 0,
                    "export_names_enumerated": 0.0,
                    "export_name_to_hash": 0.0,
                    "hash_to_compare": 0.0,
                    "compare_to_name_selection": 0.0,
                    "selection_to_resolve": 0.0,
                    "resolve_to_pointer_use": 0.0,
                },
                "missing": [],
            },
            "static/B1.json",
        )

    def test_d1_api_hashing_detected_with_majority_dynamic(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "r1", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "batch_id": "b2", "pid": 1002, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
                {"source": "dynamic", "run_id": "r3", "batch_id": "b3", "pid": 1003, "collector_status": "error", "api_resolution_status": "missing", "indirect_call_status": "missing", "module_map_status": "missing", "ref": "t3"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "api_hashing_detected")
        self.assertEqual(pred["binary_verdict"], "positive")

    def test_d1_dynamic_resolution_observed_for_b2(self) -> None:
        dynamic_map = {
            B2_SHA: [
                {"source": "dynamic", "run_id": "r1", "batch_id": "b1", "pid": 2001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "batch_id": "b2", "pid": 2002, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-4332381DAC", B2_SHA, "d1", {B2_SHA: self.b2_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "dynamic_resolution_observed")
        self.assertEqual(pred["binary_verdict"], "negative")

    def test_d1_not_detected_for_b1(self) -> None:
        dynamic_map = {
            B1_SHA: [
                {"source": "dynamic", "run_id": "r1", "batch_id": "b1", "pid": 3001, "collector_status": "success", "api_resolution_status": "not_observed", "indirect_call_status": "false", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "batch_id": "b2", "pid": 3002, "collector_status": "success", "api_resolution_status": "not_observed", "indirect_call_status": "false", "module_map_status": "observed", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-1B52E1BC5C", B1_SHA, "d1", {B1_SHA: self.b1_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "not_detected")
        self.assertEqual(pred["binary_verdict"], "negative")

    def test_null_static_field_is_analysis_failed_not_benign(self) -> None:
        bad_static = (
            {
                "schema": "tv2-d1-static-input/1.0",
                "sha256": P1_SHA,
                "analysis_id": "A-BAD",
                "analysis_status": "ok",
                "values": {
                    "export_names_enumerated": 1.0,
                    "export_name_to_hash": None,
                    "hash_to_compare": 1.0,
                    "compare_to_name_selection": 1.0,
                    "selection_to_resolve": 1.0,
                    "resolve_to_pointer_use": 1.0,
                },
                "missing": ["export_name_to_hash"],
            },
            "static/bad.json",
        )
        pred = predict_sample("S-0277D53B11", P1_SHA, "static-only", {P1_SHA: bad_static}, {}, self.config)
        self.assertEqual(pred["status"], "analysis_failed")

    def test_d1_reports_analysis_failed_when_dynamic_missing(self) -> None:
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, {}, self.config)
        self.assertEqual(pred["status"], "analysis_failed")

    def test_negative_observed_resolve_with_unmeasured_indirect_is_analysis_failed(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "r1", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "batch_id": "b2", "pid": 1002, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")

    def test_negative_duplicate_run_id_not_counted_as_two_independent_runs(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "dup-run-1", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "memory", "run_id": "dup-run-1", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1-dbg"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")
        self.assertEqual(pred["aggregation"]["total_runs_considered"], 1)

    def test_procmon_and_debugger_same_run_id_merged_for_two_distinct_runs(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "run-A", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "not_measured", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "pm-A"},
                {"source": "memory", "run_id": "run-A", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "dbg-A"},
                {"source": "dynamic", "run_id": "run-B", "batch_id": "b2", "pid": 1002, "collector_status": "success", "api_resolution_status": "not_measured", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "pm-B"},
                {"source": "memory", "run_id": "run-B", "batch_id": "b2", "pid": 1002, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "dbg-B"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "api_hashing_detected")
        self.assertEqual(pred["aggregation"]["valid_runs"], 2)

    def test_negative_missing_run_id_rejected_from_majority(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "missing", "batch_id": "b1", "pid": 1001, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "", "batch_id": "b2", "pid": 1002, "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")

    # === End-to-End CSV Loader Regression Tests (PR #16 re-review) ===

    def test_csv_e2e_conflict_is_order_independent(self) -> None:
        """Blocking #1: Đảo thứ tự 2 dòng mâu thuẫn cùng run_id đều phải trả analysis_failed."""
        header = "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,module_map_status,trace_path\n"
        row_a = f"b1,r1,P1,{P1_SHA},7001,success,observed,true,observed,a.log\n"
        row_b = f"b1,r1,P1,{P1_SHA},7001,success,not_observed,false,observed,b.log\n"
        row_ok2 = f"b2,r2,P1,{P1_SHA},7002,success,observed,true,observed,c.log\n"

        with tempfile.TemporaryDirectory() as tmp:
            csv_ab = Path(tmp) / "ab.csv"
            csv_ba = Path(tmp) / "ba.csv"
            csv_ab.write_text(header + row_a + row_b + row_ok2, encoding="utf-8")
            csv_ba.write_text(header + row_b + row_a + row_ok2, encoding="utf-8")

            pred_ab = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_ab), self.config)
            pred_ba = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_ba), self.config)

            self.assertEqual(pred_ab["status"], "analysis_failed")
            self.assertEqual(pred_ba["status"], "analysis_failed")
            self.assertTrue(any(e["signal"] == "conflicting_measurements_same_run" for e in pred_ab["evidence"]))
            self.assertTrue(any(e["signal"] == "conflicting_measurements_same_run" for e in pred_ba["evidence"]))

    def test_csv_e2e_debugger_collector_error_cannot_supply_fields(self) -> None:
        """Blocking #2: Debugger collector_status=error KHÔNG được cấp field khi ghép với Procmon success."""
        with tempfile.TemporaryDirectory() as tmp:
            pm = Path(tmp) / "procmon.csv"
            dbg = Path(tmp) / "debug.csv"
            pm.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,module_map_status,trace_path\n"
                f"b1,r1,P1,{P1_SHA},7001,success,not_measured,not_measured,not_measured,pm1.PML\n"
                f"b2,r2,P1,{P1_SHA},7002,success,not_measured,not_measured,not_measured,pm2.PML\n",
                encoding="utf-8",
            )
            dbg.write_text(
                "batch_id,run_id,sample_id,binary_sha256_vm,debug_pid,collector_status,resolution_status,indirect_call_status,module_base,evidence_path\n"
                f"b1,r1,P1,{P1_SHA},7001,error,observed,true,0x7ff00000,dbg1.png\n"
                f"b2,r2,P1,{P1_SHA},7002,error,observed,true,0x7ff00000,dbg2.png\n",
                encoding="utf-8",
            )
            dyn_map = load_dynamic_csv(pm, dbg)
            pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, dyn_map, self.config)
            self.assertEqual(pred["status"], "analysis_failed")
            self.assertEqual(pred["aggregation"]["valid_runs"], 0)

    def test_csv_e2e_debugger_missing_collector_status_not_assumed_success(self) -> None:
        """Blocking #2b: --debug-csv thiếu cột collector_status không được suy diễn là success."""
        with tempfile.TemporaryDirectory() as tmp:
            dbg = Path(tmp) / "debug-no-col.csv"
            dbg.write_text(
                "batch_id,run_id,sample_id,binary_sha256_vm,debug_pid,resolution_status,indirect_call_status,evidence_path\n"
                f"b1,r1,P1,{P1_SHA},7001,observed,true,dbg1.png\n"
                f"b2,r2,P1,{P1_SHA},7002,observed,true,dbg2.png\n",
                encoding="utf-8",
            )
            pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(None, dbg), self.config)
            self.assertEqual(pred["status"], "analysis_failed")

    def test_csv_e2e_same_run_id_different_pid_or_batch_rejected(self) -> None:
        """Blocking #3: Cùng SHA & run_id nhưng khác PID hoặc khác batch_id phải báo conflict."""
        with tempfile.TemporaryDirectory() as tmp:
            csv_pid = Path(tmp) / "diff-pid.csv"
            csv_pid.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"b1,r1,P1,{P1_SHA},7001,success,not_measured,not_measured,pm1.PML\n"
                f"b1,r1,P1,{P1_SHA},9999,success,observed,true,dbg1.log\n"
                f"b2,r2,P1,{P1_SHA},7002,success,observed,true,dbg2.log\n",
                encoding="utf-8",
            )
            pred_pid = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_pid), self.config)
            self.assertEqual(pred_pid["status"], "analysis_failed")
            self.assertTrue(any(e["signal"] == "conflicting_capture_identity_same_run" for e in pred_pid["evidence"]))

            csv_batch = Path(tmp) / "diff-batch.csv"
            csv_batch.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"batch-03,r1,P1,{P1_SHA},7001,success,not_measured,not_measured,pm1.PML\n"
                f"batch-04,r1,P1,{P1_SHA},7001,success,observed,true,dbg1.log\n"
                f"batch-05,r2,P1,{P1_SHA},7002,success,observed,true,dbg2.log\n",
                encoding="utf-8",
            )
            pred_batch = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_batch), self.config)
            self.assertEqual(pred_batch["status"], "analysis_failed")
            self.assertTrue(any(e["signal"] == "conflicting_capture_identity_same_run" for e in pred_batch["evidence"]))

    def test_csv_e2e_out_of_enum_values_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_bad = Path(tmp) / "bad-enum.csv"
            csv_bad.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"b1,r1,P1,{P1_SHA},7001,success,maybe_observed,kind_of_true,a.log\n"
                f"b2,r2,P1,{P1_SHA},7002,success,observed,unknown_flag,b.log\n",
                encoding="utf-8",
            )
            pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_bad), self.config)
            self.assertEqual(pred["status"], "analysis_failed")
            self.assertEqual(pred["aggregation"]["valid_runs"], 0)

    def test_csv_e2e_not_observed_with_invalid_indirect_enum_is_analysis_failed(self) -> None:
        """PR #16 #1: not_observed + indirect_call_status ngoài enum phải trả analysis_failed, không phải not_detected."""
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "not-obs-bad-ind.csv"
            csv_path.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"b1,r1,B1,{B1_SHA},4001,success,not_observed,not_measured,a.log\n"
                f"b2,r2,B1,{B1_SHA},4002,success,not_observed,garbage_enum,b.log\n",
                encoding="utf-8",
            )
            pred = predict_sample("S-1B52E1BC5C", B1_SHA, "dynamic-only", {}, load_dynamic_csv(csv_path), self.config)
            self.assertEqual(pred["status"], "analysis_failed")
            self.assertEqual(pred["aggregation"]["valid_runs"], 0)

    def test_csv_e2e_debugger_missing_pid_or_batch_cannot_merge_and_same_capture_different_run_id_rejected(self) -> None:
        """PR #16 #2: Debugger thiếu PID/batch không được ghép với Procmon; cùng (batch, pid) đổi run_id không tính 2 lượt."""
        with tempfile.TemporaryDirectory() as tmp:
            pm = Path(tmp) / "pm.csv"
            dbg = Path(tmp) / "dbg-no-pid.csv"
            pm.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"b1,r1,P1,{P1_SHA},7001,success,not_measured,not_measured,pm1.PML\n"
                f"b2,r2,P1,{P1_SHA},7002,success,not_measured,not_measured,pm2.PML\n",
                encoding="utf-8",
            )
            dbg.write_text(
                "batch_id,run_id,sample_id,binary_sha256_vm,debug_pid,collector_status,resolution_status,indirect_call_status,evidence_path\n"
                f",r1,P1,{P1_SHA},,success,observed,true,dbg1.png\n"
                f",r2,P1,{P1_SHA},,success,observed,true,dbg2.png\n",
                encoding="utf-8",
            )
            pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(pm, dbg), self.config)
            self.assertEqual(pred["status"], "analysis_failed")

            # Cùng SHA, batch, PID nhưng đổi run_id -> không được tính thành 2 lượt độc lập
            dup_cap = Path(tmp) / "dup-capture.csv"
            dup_cap.write_text(
                "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"batch-03,run-alias-1,P1,{P1_SHA},7252,success,observed,true,a.log\n"
                f"batch-03,run-alias-2,P1,{P1_SHA},7252,success,observed,true,b.log\n",
                encoding="utf-8",
            )
            pred_dup = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(dup_cap), self.config)
            self.assertEqual(pred_dup["status"], "analysis_failed")
            self.assertEqual(pred_dup["aggregation"]["valid_runs"], 0)

    def test_csv_e2e_conflicting_vm_sha_and_sha256_dropped(self) -> None:
        """PR #16 #3: Bản ghi có binary_sha256_vm mâu thuẫn sha256 phải bị loại bỏ."""
        with tempfile.TemporaryDirectory() as tmp:
            bad_sha = Path(tmp) / "conflict-sha.csv"
            bad_sha.write_text(
                "batch_id,run_id,sample_id,sha256,binary_sha256_vm,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
                f"b1,r1,P1,{B1_SHA},{P1_SHA},7001,success,observed,true,a.log\n"
                f"b2,r2,P1,{B1_SHA},{P1_SHA},7002,success,observed,true,b.log\n",
                encoding="utf-8",
            )
            dyn_map = load_dynamic_csv(bad_sha)
            self.assertEqual(dyn_map.get(P1_SHA, []), [])
            self.assertEqual(dyn_map.get(B1_SHA, []), [])

    def test_csv_e2e_error_and_timeout_order_independent_evidence(self) -> None:
        """PR #16 #6: Đảo thứ tự 2 dòng error/timeout cùng run_id phải cho evidence hoàn toàn giống nhau."""
        header = "batch_id,run_id,sample_id,sha256,pid,collector_status,api_resolution_status,indirect_call_status,trace_path\n"
        r_err = f"b1,r1,P1,{P1_SHA},7001,error,not_measured,not_measured,err.log\n"
        r_to = f"b1,r1,P1,{P1_SHA},7001,timeout,not_measured,not_measured,to.log\n"
        with tempfile.TemporaryDirectory() as tmp:
            p1 = Path(tmp) / "et.csv"
            p2 = Path(tmp) / "te.csv"
            p1.write_text(header + r_err + r_to, encoding="utf-8")
            p2.write_text(header + r_to + r_err, encoding="utf-8")
            ev1 = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(p1), self.config)["evidence"]
            ev2 = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, load_dynamic_csv(p2), self.config)["evidence"]
            self.assertEqual(ev1, ev2)


if __name__ == "__main__":
    unittest.main()
