# Đối chiếu D1 của TV4 với đầu vào static của TV2

TV2 chỉ đọc mã, cấu hình và kết quả TV4 đã commit, và chỉ chạy các hàm D1 của TV4 trong bộ nhớ trên đầu vào của TV2 và các bảng dynamic đã commit. Không tệp nào của TV4 bị sửa.

## 1. Tệp đã đọc

| Tệp | Commit cuối | SHA-256 working tree |
|---|---|---|
| `detectors/d1/d1_detector.py` | 537a497 | 01A4BCB1231ED82B… |
| `configs/tv4/d1-config.json` | 537a497 | 8E7103C9ED88D9EE… |
| `configs/tv4/experiment-freeze-week7.json` | 4564010 | 0D56CEF434E0955B… |
| `evaluation/split.json` | 7953377 | 78A2B845D2F65C5C… |
| `evaluation/ground-truth.csv` | 7953377 | EA58B540BC095CF4… |

`detectors/d1/d1_detector.py` và `configs/tv4/d1-config.json` trong `HEAD` giống bản ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`). Kết quả D1 ở mục 4 và bảng x64dbg ở mục 5.3 được đọc tại `5db1504` bằng `git show`.

## 2. Các câu hỏi trong `tv2/G2-TV2-03/D1-HANDOFF.md`

| Câu hỏi | TV4 chốt | Đối chiếu |
|---|---|---|
| 1. D1 nhận JSON từng mẫu hay bảng gộp | `static_format`: per-sample JSON directory (tv2-d1-static-input/1.0); khóa ghép `sha256` | Khớp `schemas/tv2/d1-static-input-1.0.schema.json`. Dynamic của TV3 vẫn là CSV gộp |
| 2. Xử lý `null` | Giá trị null, trường missing hoặc giá trị ngoài whitelist enum không được quy về benign (0.0/not_detected); chuyển sang analysis_failed. | Khớp đề xuất: không coi là benign. TV4 thêm: `null` ở trường bắt buộc làm nhánh static thành `analysis_failed` |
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

Nguồn: lượt chấm lại G3 của TV4 ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`), đọc tại `5db1504` bằng `git show`: `5db1504:evidence/G2/TV4/G2-TV4-03/dev-eval/d1-out/d1/`, `5db1504:evidence/G3/TV4/G3-TV4-01/test-eval/d1-out/d1/`, `5db1504:evidence/G3/TV4/G3-TV4-01/diagnostic-eval/d1-out/d1/`.

| Tập | Trạng thái D1 | Số mẫu | Tín hiệu |
|---|---|---|---|
| dev | `api_hashing_detected` | 1 | aggregator: `majority_vote_passed` ×1; dynamic: `api_resolution_not_measured_or_invalid` ×3; dynamic: `runtime_resolve_and_indirect_call` ×3; static: `full_api_hashing_chain` ×1 |
| dev | `dynamic_resolution_observed` | 2 | aggregator: `majority_vote_passed` ×2; dynamic: `api_resolution_not_measured_or_invalid` ×6; dynamic: `runtime_resolve_and_indirect_call` ×6; static: `get_proc_address_without_hash_chain` ×2 |
| dev | `not_detected` | 2 | aggregator: `majority_vote_passed` ×2; dynamic: `api_resolution_not_measured_or_invalid` ×6; dynamic: `measured_no_runtime_dynamic_resolution` ×6; static: `no_api_hashing_static_evidence` ×2 |
| test | `api_hashing_detected` | 4 | aggregator: `majority_vote_passed` ×4; dynamic: `api_resolution_not_measured_or_invalid` ×12; dynamic: `runtime_resolve_and_indirect_call` ×12; static: `full_api_hashing_chain` ×4 |
| test | `dynamic_resolution_observed` | 2 | aggregator: `majority_vote_passed` ×2; dynamic: `api_resolution_not_measured_or_invalid` ×6; dynamic: `runtime_resolve_and_indirect_call` ×6; static: `get_proc_address_without_hash_chain` ×2 |
| diagnostic | `api_hashing_detected` | 2 | aggregator: `majority_vote_passed` ×2; dynamic: `api_resolution_not_measured_or_invalid` ×6; dynamic: `measured_no_runtime_dynamic_resolution` ×6; static: `full_api_hashing_chain` ×2 |

- Lượt G3 dùng `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` của TV2, bảng Procmon 13 mẫu của TV3 (mục 5.2) và bảng x64dbg (mục 5.3): 13/13 mẫu có kết luận, 0 mẫu `analysis_failed`.
- Các lượt D1 trước đó đều trả `analysis_failed` 13/13: lượt dev đầu vì bảng TV3 khi đó không có SHA-256 trùng bộ chung (mục 5.1); lượt dev ở PR #16 vì Procmon chỉ ghi `api_resolution_status=not_measured`; lượt test, diagnostic ngày 11/12/2026 vì còn thiếu đầu vào static (`missing_static_input` 8/8). Các lượt đó còn trong lịch sử Git của các thư mục `d1-out/`.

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
| PR #8 `tv3/g2-tv3-03` | đã vào `dev` và `TV2` ở `17882ae` | `9bb7bdc` (blob giống `46634a2`, `82b0509`) | `evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv` (trong cây, giống blob ở `9bb7bdc`) | 39 | 13/13 | `batch-03`, `batch-04`, `batch-05` | `20261118-094956` | `collector_status`: `success` ×39; `api_resolution_status`: `not_measured` ×39; `indirect_call_status`: `not_measured` ×39; `module_map_status`: `not_measured` ×39; `memory_snapshot_status`: `not_measured` ×39 |
| PR #7 `tv3/g2-tv3-02` | đã vào `dev` và `TV2` ở `adc3261` | `3e38ac8` | `evidence/G2/TV3/G2-TV3-02/tv2-common-13/reconciled-runs.csv` (trong cây, giống blob ở `3e38ac8`) | 39 | 13/13 | `batch-03`, `batch-04`, `batch-05` | không ghi | `collector_status`: `lifecycle_verified` ×39 |

### 5.3. Bảng x64dbg D1 dùng

`5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv` ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`), đọc tại `5db1504` bằng `git show`. TV4 lập bảng này từ 39 log x64dbg của TV3 và ghi phần đối soát ở `5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/log-review.csv`. Đường dẫn `runs/...` trong bảng trỏ vào gói của TV3 ngoài Git; TV2 không đọc log gốc, các số dưới đây chỉ là đọc bảng.

| Mục | Giá trị |
|---|---|
| Số lượt | 39; SHA-256 trùng bộ chung 13/13; `binary_sha256_vm` = `sha256` ở 39/39 lượt |
| `collector_status` | `success` 39 |
| `resolution_status` | `not_observed` 12, `observed` 27. Không quan sát được ở: B1 ×3, B4 ×3, E1 ×3, E2 ×3 |
| `indirect_call_status` | `false` 12, `true` 27 |
| Đối soát log của TV4 (`5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/log-review.csv`) | 18/39 lượt đổi trạng thái thu: `incomplete` → `success` ×18. Trước đối soát, 7 mẫu có ít hơn 2 lượt `success`: B3, B4, B5, E1, E2, P3, P5 |
| Bản của TV3 (`evidence/G3/TV3/G3-TV3-01/runtime-full/debugger.csv`) | trùng nội dung 39 dòng, so từng ô sau khi bỏ dấu ngoặc kép, khoảng trắng và chữ hoa/thường |
| Xác nhận của TV3 | `evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md` ghi operator TV3 xác nhận 18/18 hiệu chỉnh, kèm dòng log gốc từng lượt |

### 5.4. D1 chạy thử trên cùng đầu vào

TV2 gọi các hàm của TV4 (`evaluate_static`, `aggregate_dynamic_runs`, `fuse_d1`) trong bộ nhớ với `configs/tv4/d1-config.json`, đầu vào static `d1-input-*` (cùng nội dung với bản ghi sinh từ run chính thức) và ba bộ dữ liệu động: (a) chỉ bảng Procmon ở mục 5.2; (b) Procmon và bảng x64dbg ở mục 5.3, như lượt G3 của TV4; (c) như (b), nhưng các lượt TV4 đổi trạng thái sau khi đối soát log giữ trạng thái thu ban đầu. Đây là lượt chạy thử của TV2, không thay lượt chạy tích hợp của TV4.

| Mẫu | Tập | SHA-256 | Lượt Procmon / x64dbg | Nhánh static D1 | Nhánh dynamic D1 (b) | D1 (b) | D1 TV4 đã commit | Trùng | D1 (a) | D1 (c) |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | dev | `0277D53B1124978B…` | 3 / 3 | `api_hashing_detected` | `dynamic_resolution_observed` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `api_hashing_detected` |
| B1 | dev | `1B52E1BC5C2CA66B…` | 3 / 3 | `not_detected` | `not_detected` | `not_detected` | `not_detected` | có | `analysis_failed` | `not_detected` |
| B2 | dev | `4332381DAC194876…` | 3 / 3 | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | có | `analysis_failed` | `dynamic_resolution_observed` |
| TV2C-B3 | dev | `DAA4113A94D76812…` | 3 / 3 | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | có | `analysis_failed` | `analysis_failed` |
| TV2C-B4 | dev | `DCD2080F7D406A4D…` | 3 / 3 | `not_detected` | `not_detected` | `not_detected` | `not_detected` | có | `analysis_failed` | `analysis_failed` |
| P5 | test | `0ABF1577D295D3B1…` | 3 / 3 | `api_hashing_detected` | `dynamic_resolution_observed` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `analysis_failed` |
| TV2C-B6 | test | `6E7DCBA2D1CAAA8E…` | 3 / 3 | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | có | `analysis_failed` | `dynamic_resolution_observed` |
| P4 | test | `9750799FF7B91A59…` | 3 / 3 | `api_hashing_detected` | `dynamic_resolution_observed` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `api_hashing_detected` |
| P3 | test | `9D9F49C84A60E629…` | 3 / 3 | `api_hashing_detected` | `dynamic_resolution_observed` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `analysis_failed` |
| P2 | test | `C0A9BE62C1B2B7EF…` | 3 / 3 | `api_hashing_detected` | `dynamic_resolution_observed` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `api_hashing_detected` |
| TV2C-B5 | test | `EB8A4426E124E966…` | 3 / 3 | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | `dynamic_resolution_observed` | có | `analysis_failed` | `analysis_failed` |
| E1 | diagnostic | `2916E4F9E886E863…` | 3 / 3 | `api_hashing_detected` | `not_detected` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `analysis_failed` |
| E2 | diagnostic | `F24E0C6E2066452C…` | 3 / 3 | `api_hashing_detected` | `not_detected` | `api_hashing_detected` | `api_hashing_detected` | có | `analysis_failed` | `analysis_failed` |

Kết quả: (b) `api_hashing_detected` 7, `dynamic_resolution_observed` 4, `not_detected` 2; trùng D1 TV4 đã commit ở 13/13 mẫu. (a) `analysis_failed` 13. (c) `analysis_failed` 7, `api_hashing_detected` 3, `dynamic_resolution_observed` 2, `not_detected` 1; `analysis_failed` ở E1, E2, P3, P5, TV2C-B3, TV2C-B4, TV2C-B5.

### 5.5. Kết luận về telemetry

- Procmon: telemetry lifecycle của TV3 đã có trên 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` và `TV2` ở `adc3261`; PR #8 đã vào `dev` và `TV2` ở `17882ae`), nhưng 39/39 lượt chưa đo API-resolution, gọi gián tiếp, module map và memory (`not_measured`).
- x64dbg: bảng x64dbg 39 lượt TV4 dùng cho D1 (`5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv`; PR #22, chưa vào `dev`) trùng 13/13 SHA-256 bộ chung và đo API-resolution: `not_observed` 12, `observed` 27.
- D1 cần ít nhất 2 lượt hợp lệ cho mỗi mẫu, và `allow_static_fallback_when_dynamic_missing` = `false` nên không quay về kết luận static khi thiếu dữ liệu động. Khi dữ liệu động hợp lệ nhưng không thấy resolve (E1, E2), D1 kết luận theo nhánh static.
- Độ phủ của D1 phụ thuộc đợt đối soát log: nếu 18 lượt giữ trạng thái ban đầu, D1 trả `analysis_failed` ở 7/13 mẫu (cột (c)).
- `analysis_failed` nghĩa là thiếu dữ liệu, không phải âm tính. Không tính các mẫu này là `not_detected` hay TN.

## 6. Freeze của TV4

### 6.1. Bản tuần 7 (`configs/tv4/experiment-freeze-week7.json`, trong cây)

- `tv2_lock_ref` = `origin/TV2@b37c064:configs/tv2/locks/rule-lock-1.0.1.json`: giống `configs/tv2/locks/rule-lock-1.0.1.json` hiện tại.
- `shared_binaries_sha256`: 13/13 SHA-256 khớp manifest của TV2.
- `frozen_artifacts_sha256`: 12/12 tệp khớp nội dung trong repo (bản ở commit `4564010`). `frozen_at_utc` = `2026-12-16T14:45:54.516576+00:00`, sau lượt test ngày 11/12/2026, nên bản này không chứng minh cấu hình được khóa trước test.

### 6.2. Freeze G3 (`5db1504:configs/tv4/experiment-freeze-g3-final.json`)

- `5db1504:configs/tv4/experiment-freeze-g3-final.json` ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`): `newline_policy` = `canonical_lf_git_bytes`, `evaluation_date` = 2026-12-17, `timeline`: "First test 2026-12-11. D1 revised 2026-12-13 to 2026-12-15. G3 is a post-test replay."
- `frozen_artifacts_sha256`: 62/62 tệp khớp byte Git lưu ở cùng commit (LF).
- `shared_binaries_sha256`: 13/13 SHA-256 khớp manifest của TV2. `tv2_lock_ref` = `1befa67:configs/tv2/locks/rule-lock-1.0.1.json`: giống `configs/tv2/locks/rule-lock-1.0.1.json` hiện tại.
- Freeze G3 ghi lại lượt chấm lại sau khi đã xem test, không phải bằng chứng khóa trước test. Bằng chứng khóa trước test của phần tĩnh là lock 1.0.1 của TV2 (commit `1befa67`).

## 7. Việc còn lại

- TV4: đưa PR #22 vào `dev`. Thử merge head `5db1504` với `origin/dev` hiện tại: conflict ở `docs/final-report-draft.md`, `evidence/evidence-index.csv`. Sau khi giải, nội dung các tệp này đổi nên cần sinh lại `final-sha256-list.txt` và freeze G3, rồi báo head mới.
- TV3: bảng x64dbg của TV3 (`evidence/G3/TV3/G3-TV3-01/runtime-full/debugger.csv`) đã có trong `TV2` và trùng bảng D1 dùng (mục 5.3); không còn dữ liệu TV3 nào chặn bảng D0/D1.
- TV2: khi PR #22 có head mới, cập nhật `rev` trong `TV4_G3`, chạy lại `python scripts/run_week8_eval.py --g3 --out-root <thư mục tạm>` của TV4 trong worktree tách tại head đó, cập nhật `TV4_G3_REPLAY`, rồi chạy generator. Khi PR vào `dev` và `TV2` merge `dev`, generator tự đọc bản trong cây.
