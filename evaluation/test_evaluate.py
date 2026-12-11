#!/usr/bin/env python3
"""Kiểm tra metric của evaluation/evaluate.py bằng bảng đáp án nhỏ tính tay (G2-TV4-01)."""

from __future__ import annotations

import unittest

from evaluate import evaluate_predictions


class EvaluateMetricTests(unittest.TestCase):
    def setUp(self) -> None:
        self.split_entries = [
            {"sample_id": "S1", "role": "P1", "variant": "djb2", "sha256": "A" * 64},
            {"sample_id": "S2", "role": "P2", "variant": "fnv1a", "sha256": "B" * 64},
            {"sample_id": "S3", "role": "B1", "variant": "static_import", "sha256": "C" * 64},
            {"sample_id": "S4", "role": "B2", "variant": "dynamic_name", "sha256": "D" * 64},
            {"sample_id": "S5", "role": "B4", "variant": "data_hash", "sha256": "E" * 64},
        ]
        self.gt = {
            "S1": {"sample_id": "S1", "sha256": "A" * 64, "label": "positive", "technique": "api_hashing", "target_behavior_reached": "true", "evaluation_role": "main"},
            "S2": {"sample_id": "S2", "sha256": "B" * 64, "label": "positive", "technique": "api_hashing", "target_behavior_reached": "true", "evaluation_role": "main"},
            "S3": {"sample_id": "S3", "sha256": "C" * 64, "label": "negative", "technique": "no_api_hashing", "target_behavior_reached": "true", "evaluation_role": "main"},
            "S4": {"sample_id": "S4", "sha256": "D" * 64, "label": "negative", "technique": "no_api_hashing", "target_behavior_reached": "true", "evaluation_role": "main"},
            "S5": {"sample_id": "S5", "sha256": "E" * 64, "label": "negative", "technique": "no_api_hashing", "target_behavior_reached": "true", "evaluation_role": "main"},
        }
        self.manifest = {e["sample_id"]: e for e in self.split_entries}

    def test_hand_calculated_confusion_matrix_and_metrics(self) -> None:
        """Bảng đáp án nhỏ: TP=1 (S1), FN=1 (S2), TN=1 (S3), FP=1 (S4), analysis_failed=1 (S5)."""
        preds = {
            ("d1", "S1"): {"mode": "d1", "sample_id": "S1", "sha256": "A" * 64, "status": "api_hashing_detected", "analysis_ms": 100.0, "evidence_ref": "e1"},
            ("d1", "S2"): {"mode": "d1", "sample_id": "S2", "sha256": "B" * 64, "status": "not_detected", "analysis_ms": 120.0, "evidence_ref": "e2"},
            ("d1", "S3"): {"mode": "d1", "sample_id": "S3", "sha256": "C" * 64, "status": "not_detected", "analysis_ms": 80.0, "evidence_ref": "e3"},
            ("d1", "S4"): {"mode": "d1", "sample_id": "S4", "sha256": "D" * 64, "status": "api_hashing_detected", "analysis_ms": 90.0, "evidence_ref": "e4"},
            ("d1", "S5"): {"mode": "d1", "sample_id": "S5", "sha256": "E" * 64, "status": "analysis_failed", "analysis_ms": 10.0, "evidence_ref": "e5"},
        }
        report, rows = evaluate_predictions("dev", self.split_entries, self.gt, self.manifest, preds, ["d1"])
        m = report["modes"]["d1"]

        self.assertEqual(m["confusion_matrix"], {"TP": 1, "TN": 1, "FP": 1, "FN": 1})
        self.assertEqual(m["scored_samples"], 4)
        self.assertEqual(m["analysis_failed_count"], 1)
        self.assertEqual(m["coverage"], 0.8)
        self.assertEqual(m["precision"], 0.5)
        self.assertEqual(m["recall"], 0.5)
        self.assertEqual(m["f1"], 0.5)
        self.assertEqual(m["fpr"], 0.5)
        self.assertEqual(m["mean_analysis_ms"], 80.0)
        s5_row = [r for r in rows if r["sample_id"] == "S5"][0]
        self.assertEqual(s5_row["outcome"], "analysis_failed")
        self.assertEqual(s5_row["predicted_binary"], "excluded")

    def test_zero_denominator_returns_none_and_missing_not_counted_negative(self) -> None:
        """Khi không có cảnh báo dương (TP=0, FP=0), precision và F1 phải là None (không chia 0)."""
        preds = {
            ("d0", "S1"): {"mode": "d0", "sample_id": "S1", "sha256": "A" * 64, "status": "dynamic_resolution_observed", "analysis_ms": 50.0, "evidence_ref": "e1"},
            ("d0", "S3"): {"mode": "d0", "sample_id": "S3", "sha256": "C" * 64, "status": "not_detected", "analysis_ms": 50.0, "evidence_ref": "e3"},
        }
        report, _ = evaluate_predictions("dev", self.split_entries, self.gt, self.manifest, preds, ["d0"])
        m = report["modes"]["d0"]

        self.assertEqual(m["confusion_matrix"], {"TP": 0, "TN": 1, "FP": 0, "FN": 1})
        self.assertEqual(m["missing_prediction_count"], 3)
        self.assertIsNone(m["precision"])
        self.assertEqual(m["recall"], 0.0)
        self.assertIsNone(m["f1"])
        self.assertEqual(m["fpr"], 0.0)


if __name__ == "__main__":
    unittest.main()

