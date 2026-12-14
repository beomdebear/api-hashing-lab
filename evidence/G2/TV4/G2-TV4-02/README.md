# G2-TV4-02 – Tích hợp bộ phát hiện D1 và quy tắc đánh giá

- **Người làm:** TV4
- **Tuần:** 6 (`G2-TV4-02`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thành source D1 (`v1.2.0`), cấu hình tách rời (`v1.2.0`), schema prediction, schema input dynamic (`v1.0.0`), mẫu CSV hợp lệ, văn bản quy tắc đánh giá và **14/14 unit & CSV e2e regression tests PASS** (đã xử lý đủ 4 lỗi blocking từ re-review TV3 trên PR #16).

## Đường dẫn minh chứng

- Source bộ phát hiện D1 (`d1`, `static-only`, `dynamic-only`): `detectors/d1/d1_detector.py`
- Cấu hình D1 (`v1.1.0`): `configs/tv4/d1-config.json`
- Schema prediction chuẩn: `schemas/prediction.schema.json`
- Schema input dynamic chính thức (`v1.0.0`): `schemas/d1-dynamic-input.schema.json`
- Mẫu CSV hợp lệ (minh họa ghép Procmon + debugger cùng `run_id`): `configs/tv4/sample-valid-dynamic-input.csv`
- Unit test (5 positive/core + 4 negative/dedup tests): `detectors/d1/test_d1_detector.py`
- Quy tắc đánh giá & hướng dẫn phối hợp TV3: `evidence/G2/TV4/G2-TV4-02/scoring-rules.md`

## Lệnh kiểm tra

```powershell
python -m unittest discover -s detectors/d1 -p "test_*.py" -v
```

## Kết quả kiểm tra

- **Kết quả kiểm tra:** Đạt **14/14 unit & CSV e2e regression tests PASS**, bao gồm:
  - Đảo thứ tự 2 dòng mâu thuẫn (`observed,true` vs `not_observed,false`) cùng `run_id` qua `load_dynamic_csv()` đều trả `analysis_failed` (`conflicting_measurements_same_run`, bất biến thứ tự dòng).
  - Debugger `collector_status=error` hoặc thiếu cột `collector_status` không được suy diễn `success` và không cấp field khi ghép với Procmon `success`.
  - Trùng `run_id` nhưng khác `pid` hoặc khác `batch_id` trả `analysis_failed` (`conflicting_capture_identity_same_run`).
  - Giá trị ngoài enum qua CSV loader trả `analysis_failed`.
