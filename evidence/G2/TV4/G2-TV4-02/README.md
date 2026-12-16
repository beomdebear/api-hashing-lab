# G2-TV4-02 – Tích hợp bộ phát hiện D1 và quy tắc đánh giá

- **Người làm:** TV4
- **Tuần:** 6 (`G2-TV4-02`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thành source D1 (`v1.3.0`), cấu hình tách rời (`v1.3.0`), schema prediction, schema input dynamic (`v1.1.0`), mẫu CSV hợp lệ, văn bản quy tắc đánh giá và **18/18 unit & CSV e2e regression tests PASS** (đã xử lý toàn bộ 7 lỗi từ re-review TV3 trên PR #16).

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

- **Kết quả kiểm tra:** Đạt **18/18 unit & CSV e2e regression tests PASS** (và **4/4 evaluator tests PASS**), bao gồm:
  - `not_observed` + `indirect_call_status` ngoài enum → `analysis_failed` (validate cả 2 enum trước khi phân loại).
  - Debugger thiếu `pid`/`batch_id` không được ghép với Procmon; cùng `(sha256, batch_id, pid)` đổi `run_id` bị chặn đếm đôi.
  - `binary_sha256_vm` mâu thuẫn `sha256` bị loại bỏ ở loader.
  - Đảo thứ tự 2 dòng mâu thuẫn hoặc 2 dòng `error`/`timeout` cùng `run_id` cho kết quả và `evidence[]` hoàn toàn giống nhau.
  - Evaluator: `F1=0.0` khi `TP=0, FP=1, FN=1`; prediction thiếu SHA, manifest lệch split và split trùng đều bị chặn.
