# Gói bàn giao static features cho D1

D1 do TV4 tích hợp (nhóm đồng ý ngày 2026-12-07). Ngày 11/12/2026, TV4 đưa D1 vào repo (`detectors/d1/d1_detector.py`, `configs/tv4/d1-config.json`) và dùng đúng định dạng dưới đây. Kết quả đối chiếu ở `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`.

## Thành phần

| Thành phần | Đường dẫn |
|---|---|
| Features đầy đủ | `schemas/tv2/static-features-1.0.schema.json` |
| Bản ghi phẳng cho D1 | `schemas/tv2/d1-static-input-1.0.schema.json` |
| Adapter | `detectors/tv2/tv2d1adapter.py` |
| Bản ghi tập phát triển | `evidence/G2/TV2/G2-TV2-03/d1-input-dev/` |
| Bản ghi tập test, diagnostic (split chính thức) | `evidence/G2/TV2/G2-TV2-03/d1-input-test/`, `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/` |
| Phiên bản khóa | `configs/tv2/locks/rule-lock-1.0.1.json` |

## Quy ước giá trị

- Quan hệ: `verified = 1.0`, `heuristic = 0.5`, `absent = 0.0`.
- `unknown` và `analysis_error` thành `null`, đồng thời tên trường nằm trong `missing`.
- Giá trị `0.5` chỉ là mã hóa thứ bậc do TV2 đề xuất, không phải xác suất.
- Mọi bản ghi có `sha256`, `analysis_id` và `features_content_sha256` để truy về features gốc.

## Cách tạo

```powershell
artifacts\tools\venv\Scripts\python.exe detectors\tv2\tv2d1adapter.py <features.json> --out-dir <thư mục>
```

Khi TV3 có telemetry trên SHA-256 bộ chung, TV4 chạy D1 với `--static-dir` trỏ vào thư mục bản ghi của tập tương ứng.

## Các câu hỏi đã chốt với TV4

Nguồn: `configs/tv4/d1-config.json`, `evaluation/split.json`, `scripts/run_week8_eval.py` (TV4, 11/12/2026).

1. D1 nhận JSON từng mẫu hay một bảng gộp? **Đã chốt:** static là thư mục JSON từng mẫu theo `tv2-d1-static-input/1.0`, ghép theo `sha256`. Dynamic của TV3 là CSV gộp.
2. D1 xử lý `null` thế nào? **Đã chốt:** không coi là benign. `null` ở trường bắt buộc làm nhánh static thành `analysis_failed`.
3. Static-only trong đánh giá nhóm có đúng là rule `SR-R1` không? **Đúng:** đánh giá tuần 8 lấy kết luận STATIC-ONLY từ `per-sample.csv` của TV2. Nhánh static bên trong D1 là rule riêng của TV4: bắt buộc thêm `resolve_to_pointer_use` và chấp nhận mức `heuristic` ở các trường ngoài lõi. Trên 13 mẫu bộ chung, hai rule cho cùng kết luận.
4. Split chính thức do TV4 công bố ở đâu? **Đã công bố** ở `evaluation/split.json`: giống split TV2 đề xuất, trừ E1, E2 tách thành nhóm `diagnostic`. Kết quả TV2 theo split này ở `evidence/G3/TV2/G3-TV2-01/official-split-results.md`.
