# G2-TV4-02 – Tích hợp bộ phát hiện D1 và quy tắc đánh giá

- **Người làm:** TV4
- **Tuần:** 6 (`G2-TV4-02`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thành source D1, cấu hình tách rời, schema prediction, quy tắc đánh giá bằng văn bản và 5/5 unit test PASS.

## Đường dẫn minh chứng

- Source bộ phát hiện D1 (`d1`, `static-only`, `dynamic-only`): `detectors/d1/d1_detector.py`
- Cấu hình D1: `configs/tv4/d1-config.json`
- Schema prediction chuẩn: `schemas/prediction.schema.json`
- Unit test kiểm chứng 4 trạng thái, xử lý `null` và gộp đa số: `detectors/d1/test_d1_detector.py`
- Quy tắc đánh giá bằng văn bản: `evidence/G2/TV4/G2-TV4-02/scoring-rules.md`

## Lệnh kiểm tra

```powershell
python -m unittest discover -s detectors/d1 -p "test_*.py" -v
```

## Kết quả kiểm tra

- Đạt **5/5 unit test PASS**:
  1. `test_d1_api_hashing_detected_with_majority_dynamic`: gộp 2/3 lượt dynamic hợp lệ + static P1 → `api_hashing_detected` (`positive`).
  2. `test_d1_dynamic_resolution_observed_for_b2`: static B2 + dynamic observe → `dynamic_resolution_observed` (`negative`).
  3. `test_d1_not_detected_for_b1`: static B1 + dynamic clean → `not_detected` (`negative`).
  4. `test_null_static_field_is_analysis_failed_not_benign`: trường tĩnh `null` bị báo `analysis_failed` (`excluded_failed`), không tự coi là benign.
  5. `test_d1_reports_analysis_failed_when_dynamic_missing`: thiếu dynamic khớp SHA-256 → D1 báo `analysis_failed`, không âm thầm fallback thành `static-only`.

