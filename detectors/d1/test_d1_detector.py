#!/usr/bin/env python3
"""Unit tests (positive + negative) cho detectors/d1/d1_detector.py (G2-TV4-02)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from d1_detector import predict_sample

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
                {"source": "dynamic", "run_id": "r1", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
                {"source": "dynamic", "run_id": "r3", "collector_status": "error", "api_resolution_status": "missing", "indirect_call_status": "missing", "module_map_status": "missing", "ref": "t3"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "api_hashing_detected")
        self.assertEqual(pred["binary_verdict"], "positive")
        self.assertTrue(len(pred["evidence"]) >= 2)

    def test_d1_dynamic_resolution_observed_for_b2(self) -> None:
        dynamic_map = {
            B2_SHA: [
                {"source": "dynamic", "run_id": "r1", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-4332381DAC", B2_SHA, "d1", {B2_SHA: self.b2_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "dynamic_resolution_observed")
        self.assertEqual(pred["binary_verdict"], "negative")

    def test_d1_not_detected_for_b1(self) -> None:
        dynamic_map = {
            B1_SHA: [
                {"source": "dynamic", "run_id": "r1", "collector_status": "success", "api_resolution_status": "not_observed", "indirect_call_status": "false", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "collector_status": "success", "api_resolution_status": "not_observed", "indirect_call_status": "false", "module_map_status": "observed", "ref": "t2"},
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
        self.assertEqual(pred["binary_verdict"], "excluded_failed")

    def test_d1_reports_analysis_failed_when_dynamic_missing(self) -> None:
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, {}, self.config)
        self.assertEqual(pred["status"], "analysis_failed")
        self.assertEqual(pred["binary_verdict"], "excluded_failed")

    def test_negative_observed_resolve_with_unmeasured_indirect_is_analysis_failed(self) -> None:
        """Blocking #1: api_resolution=observed + indirect_call=not_measured KHÔNG được trả not_detected."""
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "r1", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "t1"},
                {"source": "dynamic", "run_id": "r2", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")
        self.assertEqual(pred["binary_verdict"], "excluded_failed")

    def test_negative_duplicate_run_id_not_counted_as_two_independent_runs(self) -> None:
        """Blocking #2: hai dòng trùng run_id chỉ tính là 1 lượt, không đủ ngưỡng đa số 2/3."""
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "dup-run-1", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "memory", "run_id": "dup-run-1", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1-dbg"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")
        self.assertEqual(pred["aggregation"]["raw_records_considered"], 2)
        self.assertEqual(pred["aggregation"]["total_runs_considered"], 1)
        self.assertEqual(pred["aggregation"]["valid_runs"], 1)

    def test_procmon_and_debugger_same_run_id_merged_for_two_distinct_runs(self) -> None:
        """Hợp nhất Procmon (not_measured) + debugger (observed/true) cùng run_id trên 2 lượt độc lập."""
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "run-A", "collector_status": "success", "api_resolution_status": "not_measured", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "pm-A"},
                {"source": "memory", "run_id": "run-A", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "dbg-A"},
                {"source": "dynamic", "run_id": "run-B", "collector_status": "success", "api_resolution_status": "not_measured", "indirect_call_status": "not_measured", "module_map_status": "not_measured", "ref": "pm-B"},
                {"source": "memory", "run_id": "run-B", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "dbg-B"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "d1", {P1_SHA: self.p1_static}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "api_hashing_detected")
        self.assertEqual(pred["aggregation"]["raw_records_considered"], 4)
        self.assertEqual(pred["aggregation"]["total_runs_considered"], 2)
        self.assertEqual(pred["aggregation"]["valid_runs"], 2)

    def test_negative_missing_run_id_rejected_from_majority(self) -> None:
        dynamic_map = {
            P1_SHA: [
                {"source": "dynamic", "run_id": "missing", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t1"},
                {"source": "dynamic", "run_id": "", "collector_status": "success", "api_resolution_status": "observed", "indirect_call_status": "true", "module_map_status": "observed", "ref": "t2"},
            ]
        }
        pred = predict_sample("S-0277D53B11", P1_SHA, "dynamic-only", {}, dynamic_map, self.config)
        self.assertEqual(pred["status"], "analysis_failed")
        self.assertEqual(pred["aggregation"]["valid_runs"], 0)


if __name__ == "__main__":
    unittest.main()
