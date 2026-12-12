# Đối chiếu D1 của TV4 với đầu vào static của TV2

TV2 chỉ đọc mã, cấu hình và kết quả TV4 đã commit, và chỉ chạy hàm `evaluate_static` của TV4 trong bộ nhớ trên đầu vào của TV2. Không tệp nào của TV4 bị sửa.

## 1. Tệp đã đọc

| Tệp | Commit cuối | SHA-256 working tree |
|---|---|---|
| `detectors/d1/d1_detector.py` | 637c2c1 | FC089A366A43D1B2… |
| `configs/tv4/d1-config.json` | 637c2c1 | 94A52062A3332647… |
| `configs/tv4/experiment-freeze-week7.json` | 4130b20 | B74F2C96BB0DC734… |
| `evaluation/split.json` | 7953377 | 78A2B845D2F65C5C… |
| `evaluation/ground-truth.csv` | 7953377 | EA58B540BC095CF4… |

## 2. Các câu hỏi trong `tv2/G2-TV2-03/D1-HANDOFF.md`

| Câu hỏi | TV4 chốt | Đối chiếu |
|---|---|---|
| 1. D1 nhận JSON từng mẫu hay bảng gộp | `static_format`: per-sample JSON directory (tv2-d1-static-input/1.0); khóa ghép `sha256` | Khớp `schemas/tv2/d1-static-input-1.0.schema.json`. Dynamic của TV3 vẫn là CSV gộp |
| 2. Xử lý `null` | Giá trị null hoặc trường nằm trong danh sách missing không được tự coi là benign (0.0); nếu rơi vào trường bắt buộc thì đánh dấu nguồn tương ứng là analysis_failed. | Khớp đề xuất: không coi là benign. TV4 thêm: `null` ở trường bắt buộc làm nhánh static thành `analysis_failed` |
| 3. Static-only có phải SR-R1 | Đánh giá tuần 8 (`scripts/run_week8_eval.py`) lấy kết luận STATIC-ONLY từ `per-sample.csv` của TV2. Nhánh static bên trong D1 (`static_rules`) là rule riêng của TV4 | Chế độ static-only của nhóm là SR-R1. Nhánh static trong D1 khác SR-R1 ở hai điểm, xem mục 3 |
| 4. Split chính thức | `evaluation/split.json`, trạng thái `approved_pre_d1_tuning` | Đã công bố, xem `evidence/G3/TV2/G3-TV2-01/official-split-results.md` |

## 3. Nhánh static của D1 chạy trên đầu vào TV2

SR-R1 của TV2 bắt buộc 5 quan hệ ở mức `verified`: `export_names_enumerated`, `export_name_to_hash`, `hash_to_compare`, `compare_to_name_selection`, `selection_to_resolve`. Nhánh static của D1 bắt buộc 6 trường ≥ 0.5, thêm `resolve_to_pointer_use`, và chỉ đòi 1.0 ở `export_name_to_hash`, `hash_to_compare`, `selection_to_resolve`. Vì vậy một mẫu resolve xong mà không dùng con trỏ sẽ dương theo SR-R1 nhưng âm theo D1, còn mức `heuristic` (0.5) được D1 chấp nhận ở các trường không thuộc lõi.

| Mẫu | Tập | SR-R1 (TV2) | Nhánh static D1 | → dùng con trỏ | Duyệt export | → chọn tên | Cùng kết luận |
|---|---|---|---|---|---|---|---|
| P1 | dev | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |
| B1 | dev | negative | `not_detected` (negative) | 0.0 | 0.0 | 0.0 | có |
| B2 | dev | negative | `dynamic_resolution_observed` (negative) | 0.0 | 0.0 | 0.0 | có |
| TV2C-B3 | dev | negative | `dynamic_resolution_observed` (negative) | 0.0 | 0.0 | 0.0 | có |
| TV2C-B4 | dev | negative | `not_detected` (negative) | 0.0 | 0.0 | 0.0 | có |
| P5 | test | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |
| TV2C-B6 | test | negative | `dynamic_resolution_observed` (negative) | 0.0 | 1.0 | 0.0 | có |
| P4 | test | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |
| P3 | test | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |
| P2 | test | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |
| TV2C-B5 | test | negative | `dynamic_resolution_observed` (negative) | 0.0 | 0.0 | 0.0 | có |
| E1 | diagnostic | positive | `api_hashing_detected` (positive) | 0.5 | 1.0 | 1.0 | có |
| E2 | diagnostic | positive | `api_hashing_detected` (positive) | 1.0 | 1.0 | 1.0 | có |

Trên bộ chung, 13/13 mẫu cùng kết luận nhị phân. E1 qua được nhánh static của D1 vì `resolve_to_pointer_use` = 0.5 (heuristic), đúng bằng ngưỡng.

## 4. Kết quả D1 TV4 đã commit

| Tập | Trạng thái D1 | Số mẫu | Tín hiệu |
|---|---|---|---|
| dev | analysis_failed | 5 | dynamic: `missing_matching_dynamic_telemetry` ×5; static: `full_api_hashing_chain` ×1; static: `get_proc_address_without_hash_chain` ×2; static: `no_api_hashing_static_evidence` ×2 |
| diagnostic | analysis_failed | 2 | dynamic: `missing_matching_dynamic_telemetry` ×2; static: `missing_static_input` ×2 |
| test | analysis_failed | 6 | dynamic: `missing_matching_dynamic_telemetry` ×6; static: `missing_static_input` ×6 |

- Dev dùng `d1-input-dev/` của TV2 nên nhánh static có dữ liệu; D1 vẫn `analysis_failed` vì thiếu telemetry khớp SHA-256.
- Test và diagnostic không có đầu vào static: TV2 mới giao bản ghi cho tập dev. Từ lượt này TV2 giao thêm `evidence/G2/TV2/G2-TV2-03/d1-input-test/` và `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`, sinh từ run chính thức với lock 1.0.1.

## 5. Telemetry của TV3

| Tệp | Commit cuối | Dòng | Cột SHA-256 | SHA-256 trùng bộ chung | Build |
|---|---|---|---|---|---|
| `evidence/G2/TV3/G2-TV3-03/dynamic-features.csv` | db2e0d2 | 9 | `sha256` | 0/9 | `20261206-194137-497` |
| `evidence/G2/TV3/G2-TV3-03/debug-reference.csv` | db2e0d2 | 5 | `binary_sha256_vm`, `reported_host_sha256` | 0/3 | `20261122-173128-341`, `20261206-183911-669` |

D1 ghép theo SHA-256, nên chưa thể có kết luận D1 nào cho tới khi TV3 thu telemetry trên đúng 13 binary của build `20261118-094956`.

## 6. Bản freeze tuần 7 của TV4

- `tv2_lock_ref` = `origin/TV2@3c87301:configs/tv2/locks/rule-lock-1.0.1.json`: giống `configs/tv2/locks/rule-lock-1.0.1.json` hiện tại.
- `shared_binaries_sha256`: 13/13 SHA-256 khớp manifest của TV2.
- `frozen_artifacts_sha256`: 4/11 tệp khớp nội dung trong repo (thử working tree, bản commit LF và bản CRLF). Không khớp: `evaluation/split.json`, `evaluation/evaluate.py`, `detectors/d1/d1_detector.py`, `configs/tv4/d1-config.json`, `schemas/prediction.schema.json`, `scripts/run-experiment.ps1`, `scripts/run-week2.ps1`. 7/7 tệp không khớp không đổi kể từ commit freeze `4130b20`, nên hash có thể đã được tính trên một nội dung khác bản đã commit. TV2 không kết luận nội dung nào đúng; cần TV4 giải thích hoặc tính lại.

## 7. Việc còn lại

- TV3: thu telemetry trên đúng 13 SHA-256 của bộ chung.
- TV4: chạy lại D1 với `--static-dir` trỏ vào `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` khi có telemetry; ghi rõ nhánh static của D1 khác SR-R1; giải thích các hash freeze không khớp.
