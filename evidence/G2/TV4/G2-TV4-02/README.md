# G2-TV4-02 – Tích hợp bộ phát hiện D1 và quy tắc đánh giá

- **Người làm:** TV4
- **Tuần:** 6 (`G2-TV4-02`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thành source D1 (`v1.1.0`), cấu hình tách rời (`v1.1.0`), schema prediction, schema input dynamic (`v1.0.0`), mẫu CSV hợp lệ, văn bản quy tắc đánh giá và **9/9 unit test PASS** (đã sửa đủ 2 lỗi blocking từ re-review TV3 trên PR #16).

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

- Đạt **9/9 unit test PASS**, bao gồm các negative tests cho review PR #16:
  - `api_resolution_status=observed` + `indirect_call_status=not_measured` → `analysis_failed` (không rơi xuống `not_detected`).
  - Hai dòng trùng `run_id` chỉ tính 1 lượt duy nhất → không vượt ngưỡng đa số `2/3`.
  - Hợp nhất Procmon (`not_measured`) + debugger (`observed`/`true`) cùng `run_id` trên 2 lượt độc lập → đạt `api_hashing_detected`.
  - Bản ghi thiếu `run_id` (`missing` / rỗng) bị loại khỏi bộ đếm đa số.
