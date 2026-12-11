# Checklist nghiệm thu gói bàn giao cuối (`G3-TV4-03`)

Trạng thái cập nhật trước phiên review PR chung của 4 thành viên:

| Hạng mục | Đầu ra bắt buộc | Trạng thái | Ghi chú / Hành động tiếp theo |
|---|---|---|---|
| Chương trình mẫu (TV1 + TV2) | Source, 13 binary chuẩn (`20261118-094956`), bảng biến thể, SHA-256, correctness 27/27 PASS | Đạt | Đã có trên `origin/tv1` & `origin/TV2`; gói ZIP lưu ngoài Git (`artifacts/handoff/`). |
| Phân tích tĩnh & D0 (TV2) | Ảnh Ghidra, script trích xuất, `D0`, `static-only`, lock `1.0.1`, kết quả `dev` và `test` | Đạt | Đã có trên `origin/TV2@3c87301`. |
| Runner & hồ sơ chạy (TV4) | `run-experiment.ps1`, `run-week2.ps1` (PS 5.1/7+), `test-week2-runner.ps1`, log timeout, `build_run_profile.py`, hồ sơ P1 | Đạt (chờ log VM B1/B2) | Bổ sung log chạy thật B1/B2 trong VM sau khi giải nén ZIP chung. |
| Quan sát runtime (TV3) | Collector, module map/RVA, `dynamic-features.csv` trùng SHA-256 bộ chung | Chờ cập nhật | Trace hiện có thuộc build `20261206-*` khác SHA-256; cần TV3 chạy lại trên bộ chung `20261118-094956`. |
| Bộ phát hiện D1 & Evaluator (TV4) | `d1_detector.py`, `d1-config.json`, `evaluate.py`, `split.json`, `ground-truth.csv`, 9/9 unit test PASS | Đạt | Chờ teammate review PR trước khi merge vào `main`. |
| Đánh giá định lượng (TV4) | `metrics.json`, `per-sample.csv` (`dev`, `test`, `diagnostic`), biểu đồ `mode-comparison.svg`, `error-analysis.md` | Đạt (nhánh tĩnh) | Chạy lại `scripts/run_week8_eval.py` khi TV3 bổ sung CSV trùng SHA-256 để điền số liệu `d1`/`dynamic-only`. |
| Tài liệu & tái lập (TV4 + TV3) | `README.md`, `final-report-draft.md`, `evidence-index.csv`, `demo-script-10min.md`, `presentation-slides-outline.md` | Đạt (chờ TV3 tái lập & video) | TV3 chạy tái lập theo `README.md` trên snapshot sạch; nhóm ghép ảnh vào báo cáo và quay video dự phòng. |

