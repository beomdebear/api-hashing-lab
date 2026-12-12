# Biên bản khóa cấu hình thí nghiệm cuối Tuần 7 (`G2-TV4-03`)

- **Ngày khóa:** 2026-12-11
- **Người lập:** TV4 (Kiểm tra chéo: TV3)
- **Tag đề xuất sau khi commit:** `v0.7-g2-freeze`
- **Phạm vi khóa:** `evaluation/manifest.csv`, `evaluation/ground-truth.csv`, `evaluation/split.json`, `evaluation/evaluate.py`, `detectors/d1/d1_detector.py`, `configs/tv4/d1-config.json`, `schemas/prediction.schema.json`.

## 1. Các tham số và quy tắc đã chốt trước khi mở tập `test`

1. **Tập đánh giá (`evaluation/split.json`):**
   - `dev` (5 mẫu): `B1`, `B2`, `B3`, `B4`, `P1`.
   - `test` (6 mẫu giữ lại): `B5`, `B6`, `P2`, `P3`, `P4`, `P5`.
   - `diagnostic` (2 mẫu tách riêng): `E1`, `E2`.
2. **Ngưỡng D1 (`configs/tv4/d1-config.json`):**
   - Chuỗi 6 bước quan hệ tĩnh `>= 0.5`, trong đó 3 bước cốt lõi (`export_name_to_hash`, `hash_to_compare`, `selection_to_resolve`) `>= 1.0`.
   - Trường `null`/thiếu không quy về `0.0` (benign), chuyển thành `analysis_failed`.
   - `allow_static_fallback_when_dynamic_missing = false`: không ngụy trang `static-only` thành `D1`.
3. **Quy tắc gộp 3 lượt chạy:**
   - Lấy đa số tối thiểu `2/3` lượt chạy hợp lệ (`collector_status = success` và có đo `api_resolution_status`).
   - Không tính 3 lượt chạy của cùng 1 binary thành 3 mẫu độc lập.
4. **Quy tắc chấm (`evaluation/evaluate.py`):**
   - `api_hashing_detected` → `positive`; `dynamic_resolution_observed` và `not_detected` → `negative`; `analysis_failed` và dòng thiếu báo riêng.
   - Mẫu số bằng 0 ghi `null` (không xác định).
5. **Cam kết không sửa rule theo tập `test`:**
   - Sau mốc khóa này, mọi đánh giá trên `test` chạy nguyên bản cấu hình trong `configs/tv4/experiment-freeze-week7.json`. Nếu phát sinh sửa lỗi code sau khi đã xem `test`, phải tạo phiên bản/tag mới và ghi chú đầy đủ trong báo cáo.

## 2. Minh chứng khóa đính kèm

- Cấu hình khóa JSON: `configs/tv4/experiment-freeze-week7.json`
- Danh sách SHA-256 các tệp khóa và 13 binary chung: `evidence/G2/TV4/G2-TV4-03/sha256-freeze-list.txt`
- Kết quả chạy `dev` trước khi khóa: `evidence/G2/TV4/G2-TV4-03/dev-eval/metrics.json`, `per-sample.csv`
- Tổng hợp FP/FN tập `dev` và bảng lỗi còn biết: `evidence/G2/TV4/G2-TV4-03/dev-fp-fn-and-known-issues.md`

