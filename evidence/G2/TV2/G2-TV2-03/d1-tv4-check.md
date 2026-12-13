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

- Dev dùng `d1-input-dev/` của TV2 nên nhánh static có dữ liệu. Ở lượt TV4 đã commit, D1 vẫn `analysis_failed` vì bảng TV3 lúc đó không có SHA-256 nào khớp (mục 5.1).
- Test và diagnostic không có đầu vào static: TV2 mới giao bản ghi cho tập dev. Từ lượt này TV2 giao thêm `evidence/G2/TV2/G2-TV2-03/d1-input-test/` và `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`, sinh từ run chính thức với lock 1.0.1.

## 5. Telemetry của TV3

### 5.1. Bảng có trong nhánh `TV2`

| Tệp | Commit cuối | Dòng | Cột SHA-256 | SHA-256 trùng bộ chung | Build |
|---|---|---|---|---|---|
| `evidence/G2/TV3/G2-TV3-03/dynamic-features.csv` | db2e0d2 | 9 | `sha256` | 0/9 | `20261206-194137-497` |
| `evidence/G2/TV3/G2-TV3-03/debug-reference.csv` | db2e0d2 | 5 | `binary_sha256_vm`, `reported_host_sha256` | 0/3 | `20261122-173128-341`, `20261206-183911-669` |

Đây là các bảng lịch sử, thu trên binary khác bộ chung. Kết luận "0 SHA-256 trùng" chỉ đúng cho các bảng này.

### 5.2. Bảng 13 mẫu trong các PR của TV3

TV3 nêu PR #7 (`3e38ac8`) và PR #8 (`82b0509`) khi review PR #17 ngày 12/12/2026. TV2 không gộp riêng nhánh PR nào của TV3 vào `TV2`, để PR #17 không mang thêm tệp TV3 chưa được review. PR đã vào `dev` và `TV2` (qua merge `dev`) được đọc trong cây; PR còn mở được đọc tại head ghi dưới đây bằng `git show`. Trạng thái merge tính từ `origin/dev` và `HEAD` trên máy này.

| PR, nhánh | Trạng thái merge | Commit | Tệp đã đọc | Dòng | SHA-256 trùng bộ chung | Batch | Build | Trạng thái thu |
|---|---|---|---|---|---|---|---|---|
| PR #8 `tv3/g2-tv3-03` | đã vào `dev` ở `17882ae` và `TV2` ở `5e15a22` | `9bb7bdc` (blob giống `46634a2`, `82b0509`) | `evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv` (trong cây, giống blob ở `9bb7bdc`) | 39 | 13/13 | `batch-03`, `batch-04`, `batch-05` | `20261118-094956` | `collector_status`: `success` ×39; `api_resolution_status`: `not_measured` ×39; `indirect_call_status`: `not_measured` ×39; `module_map_status`: `not_measured` ×39; `memory_snapshot_status`: `not_measured` ×39 |
| PR #7 `tv3/g2-tv3-02` | đã vào `dev` ở `adc3261` và `TV2` ở `20ac7fb` | `3e38ac8` | `evidence/G2/TV3/G2-TV3-02/tv2-common-13/reconciled-runs.csv` (trong cây, giống blob ở `3e38ac8`) | 39 | 13/13 | `batch-03`, `batch-04`, `batch-05` | không ghi | `collector_status`: `lifecycle_verified` ×39 |

### 5.3. D1 chạy thử trên đầu vào mới

TV2 gọi các hàm của TV4 (`evaluate_static`, `aggregate_dynamic_runs`, `fuse_d1`) trong bộ nhớ với `configs/tv4/d1-config.json`, đầu vào static `d1-input-*` (cùng nội dung với bản ghi sinh từ run chính thức) và bảng dynamic 13 mẫu ở mục 5.2. Đây là lượt chạy thử của TV2, không thay lượt chạy tích hợp của TV4.

| Mẫu | Tập | SHA-256 | Lượt TV3 khớp | Nhánh static D1 | Nhánh dynamic D1 | Tín hiệu dynamic | D1 |
|---|---|---|---|---|---|---|---|
| P1 | dev | `0277D53B1124978B…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| B1 | dev | `1B52E1BC5C2CA66B…` | 3 | `not_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| B2 | dev | `4332381DAC194876…` | 3 | `dynamic_resolution_observed` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| TV2C-B3 | dev | `DAA4113A94D76812…` | 3 | `dynamic_resolution_observed` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| TV2C-B4 | dev | `DCD2080F7D406A4D…` | 3 | `not_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| P5 | test | `0ABF1577D295D3B1…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| TV2C-B6 | test | `6E7DCBA2D1CAAA8E…` | 3 | `dynamic_resolution_observed` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| P4 | test | `9750799FF7B91A59…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| P3 | test | `9D9F49C84A60E629…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| P2 | test | `C0A9BE62C1B2B7EF…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| TV2C-B5 | test | `EB8A4426E124E966…` | 3 | `dynamic_resolution_observed` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| E1 | diagnostic | `2916E4F9E886E863…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |
| E2 | diagnostic | `F24E0C6E2066452C…` | 3 | `api_hashing_detected` | `analysis_failed` | `api_resolution_not_measured` ×3 | `analysis_failed` |

Kết quả: `analysis_failed` 13/13.

### 5.4. Kết luận về telemetry

- Đã có: telemetry lifecycle của TV3 đã có trên 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` ở `adc3261` và `TV2` ở `20ac7fb`; PR #8 đã vào `dev` ở `17882ae` và `TV2` ở `5e15a22`), nhưng 39/39 lượt chưa đo API-resolution, gọi gián tiếp, module map và memory (`not_measured`).
- Chưa có: telemetry API-resolution và memory đủ điều kiện cho D1. D1 coi mỗi lượt có `api_resolution_status` = `not_measured` là `analysis_failed`, cần ít nhất 2 lượt hợp lệ, và `allow_static_fallback_when_dynamic_missing` = `false` nên không quay về kết luận static.
- `analysis_failed` nghĩa là thiếu dữ liệu, không phải âm tính. Không tính các mẫu này là `not_detected` hay TN.

## 6. Bản freeze tuần 7 của TV4

- `tv2_lock_ref` = `origin/TV2@3c87301:configs/tv2/locks/rule-lock-1.0.1.json`: giống `configs/tv2/locks/rule-lock-1.0.1.json` hiện tại.
- `shared_binaries_sha256`: 13/13 SHA-256 khớp manifest của TV2.
- `frozen_artifacts_sha256`: 4/11 tệp khớp nội dung trong repo (thử working tree, bản commit LF và bản CRLF). Không khớp: `evaluation/split.json`, `evaluation/evaluate.py`, `detectors/d1/d1_detector.py`, `configs/tv4/d1-config.json`, `schemas/prediction.schema.json`, `scripts/run-experiment.ps1`, `scripts/run-week2.ps1`. 7/7 tệp không khớp không đổi kể từ commit freeze `4130b20`, nên hash có thể đã được tính trên một nội dung khác bản đã commit. TV2 không kết luận nội dung nào đúng; cần TV4 giải thích hoặc tính lại.
- Chưa coi freeze tuần 7 là đã xác minh cho tới khi TV4 nêu danh sách tệp, commit nguồn, chính xác byte đã hash (LF hay CRLF, working tree hay bản commit) và lệnh tái lập.

## 7. Việc còn lại

- TV3: telemetry lifecycle trên 13 SHA-256 đã có (mục 5.2; PR #7 đã vào `dev` ở `adc3261` và `TV2` ở `20ac7fb`; PR #8 đã vào `dev` ở `17882ae` và `TV2` ở `5e15a22`). Còn thiếu `api_resolution_status`, `indirect_call_status` đo được trên cùng 13 SHA-256 (và module map, memory nếu dùng). Nếu không đo được, ghi rõ để nhóm chốt D1 chỉ báo `analysis_failed`.
- TV4: sau khi nhận dữ liệu mới, chạy test tích hợp D1 với `--static-dir` trỏ vào `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` và `--dynamic-csv` trỏ vào bảng 13 mẫu của TV3; ghi trạng thái từng SHA-256 và nguyên nhân `analysis_failed` (thiếu API-resolution). Ghi rõ nhánh static của D1 khác SR-R1. Giải thích các hash freeze không khớp (mục 6).
- TV2: generator tự đọc bản trong cây khi một PR của TV3 đã vào `TV2` qua merge `dev`. Nếu TV3 đẩy commit mới lên PR còn mở, cập nhật `rev` trong `TV3_PR_TABLES` của `detectors/tv2/tv2report.py` rồi chạy lại generator.
