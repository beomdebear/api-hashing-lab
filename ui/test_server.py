#!/usr/bin/env python3
"""Unit tests cho ui/server.py (kiểm tra live data từ dev post-PR #8 và chặn path traversal)."""

from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from server import DashboardHandler, build_dashboard_payload, lookup_sample


class DashboardServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), DashboardHandler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_payload_loads_13_samples_and_39_tv3_runs(self) -> None:
        payload = build_dashboard_payload()
        self.assertEqual(payload["summary"]["total_samples"], 13)
        self.assertEqual(payload["summary"]["tv3_common_runs"], 39)
        self.assertEqual(payload["metrics"]["test"]["d0"]["fp"], 1)
        self.assertEqual(payload["metrics"]["test"]["static_only"]["fp"], 0)
        self.assertEqual(payload["metrics"]["test"]["static_only"]["f1"], 1.0)

    def test_lookup_by_role_and_tv3_run_id(self) -> None:
        payload = build_dashboard_payload()
        p1 = lookup_sample(payload, "P1")
        self.assertIsNotNone(p1)
        assert p1 is not None
        self.assertEqual(p1["sample_id"], "S-0277D53B11")
        self.assertEqual(len(p1["tv3_runs"]), 3)

        by_run = lookup_sample(payload, p1["tv3_runs"][0]["run_id"])
        self.assertIsNotNone(by_run)
        assert by_run is not None
        self.assertEqual(by_run["role"], "P1")

    def test_http_api_and_path_traversal_blocked(self) -> None:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/dashboard") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["summary"]["total_samples"], 13)

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"http://127.0.0.1:{self.port}/evidence/../../README.md")
        self.assertIn(ctx.exception.code, (403, 404))

    def test_detector_demo_replay_scenarios_b1_b2_p1_b5(self) -> None:
        payload = build_dashboard_payload()
        demo = payload["detector_demo"]
        self.assertEqual(demo["mode"], "replay")
        self.assertEqual(demo["available_roles"], ["B1", "B2", "P1", "B5"])
        self.assertEqual(demo["scenarios"]["B5"]["verdicts"]["d0"]["outcome"], "FP")
        self.assertEqual(demo["scenarios"]["B5"]["verdicts"]["static_only"]["outcome"], "TN")
        self.assertEqual(demo["scenarios"]["P1"]["verdicts"]["d1"]["status"], "api_hashing_detected")
        self.assertEqual(len(demo["scenarios"]["P1"]["pipeline_steps"]), 4)

    def test_all_official_metrics_and_runtime(self):
        payload = build_dashboard_payload()
        self.assertEqual(payload["summary"]["tv3_api_res_measured"], 39)
        self.assertEqual(payload["summary"]["tv3_debugger_runs"], 39)
        for split, size in (("dev", 5), ("test", 6), ("diagnostic", 2)):
            for mode in ("d0", "static_only", "d1", "dynamic_only"):
                m = payload["metrics"][split][mode]
                self.assertEqual(m["scored"], size)
                self.assertEqual(m["failed"], 0)
        self.assertEqual(payload["metrics"]["test"]["dynamic_only"]["f1"], 0)
        self.assertIsNone(payload["metrics"]["test"]["dynamic_only"]["precision"])
        self.assertIsNone(payload["metrics"]["diagnostic"]["d1"]["fpr"])
        self.assertEqual(payload["metrics"]["test"]["d1"]["tp"], 4)
        self.assertEqual(payload["metrics"]["test"]["d1"]["tn"], 2)
        for role, scenario in payload["detector_demo"]["scenarios"].items():
            self.assertEqual(len(scenario["runtime_evidence"]["tv3_runs"]), 3)
            self.assertNotIn("analysis_failed", scenario["why_conclusion"])
        self.assertEqual(payload["detector_demo"]["scenarios"]["B5"]["verdicts"]["d1"]["outcome"], "TN")

    def test_presentation_mode_html_structure(self) -> None:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn('id="demo-stepper"', html)
            self.assertIn('id="demo-stage"', html)
            self.assertIn('id="demo-evidence-btn"', html)
            self.assertIn('id="demo-evidence-panel" hidden', html)
            self.assertIn('id="demo-tech-details"', html)
            self.assertNotIn('id="demo-tech-details" open', html)


if __name__ == "__main__":
    unittest.main()

