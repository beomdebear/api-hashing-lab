# G3-TV4-01 – Đánh giá chính thức 4 chế độ trên tập test và diagnostic

- **Người làm:** TV4
- **Tuần:** 8 (`G3-TV4-01`)
- **Công cụ / phiên bản:** Python `3.12.6`, `evaluation/evaluate.py` (khóa `v0.7-g2-freeze`), `detectors/d1/d1_detector.py` (khóa `v0.7-g2-freeze`)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Đã chạy đánh giá nguyên bản cấu hình khóa Tuần 7 trên 6 mẫu `test` và 2 mẫu `diagnostic`, xuất đầy đủ CSV/JSON, biểu đồ SVG, phân tích lỗi và báo cáo giới hạn.

## Đường dẫn minh chứng

- Script đánh giá Tuần 8: `scripts/run_week8_eval.py`
- Kết quả tập `test`:
  - `evidence/G3/TV4/G3-TV4-01/test-eval/predictions-test.csv`
  - `evidence/G3/TV4/G3-TV4-01/test-eval/metrics.json`
  - `evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv`
- Kết quả tập `diagnostic`:
  - `evidence/G3/TV4/G3-TV4-01/diagnostic-eval/predictions-diagnostic.csv`
  - `evidence/G3/TV4/G3-TV4-01/diagnostic-eval/metrics.json`
  - `evidence/G3/TV4/G3-TV4-01/diagnostic-eval/per-sample.csv`
- Biểu đồ so sánh 4 chế độ: `evidence/G3/TV4/G3-TV4-01/mode-comparison.svg`
- Báo cáo tổng hợp theo biến thể & giới hạn: `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md`
- Phân tích lỗi chi tiết: `evaluation/error-analysis.md`

