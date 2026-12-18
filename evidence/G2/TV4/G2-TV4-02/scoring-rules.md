# Quy tắc trạng thái kết luận, giao diện D1 và đánh giá nhị phân (`G2-TV4-02`)

Tài liệu chốt giao diện đầu vào chính thức cho `D1` (`detectors/d1/d1_detector.py`, config `configs/tv4/d1-config.json` v1.1.0), 4 trạng thái kết luận, cách xử lý `null`/enum, cách ghép Procmon + debugger theo `run_id`, và quy tắc đánh giá nhị phân cho `evaluation/evaluate.py`.

## 1. Giao diện đầu vào chính thức của D1

1. **Nhánh tĩnh (TV2):** Thư mục chứa file JSON từng mẫu theo `tv2-d1-static-input/1.0`.
2. **Nhánh động/bộ nhớ (TV3):** Bảng gộp CSV theo schema `schemas/d1-dynamic-input.schema.json` (`v1.0.0`) và mẫu hợp lệ `configs/tv4/sample-valid-dynamic-input.csv` (kèm tùy chọn `--debug-csv`).
   - Khóa ghép mẫu: `sha256` (64 ký tự hex). Với file từ debugger có cột `binary_sha256_vm`, bắt buộc `binary_sha256_vm` là SHA-256 hợp lệ khớp manifest.
   - Khóa khử trùng lặp lượt chạy: `run_id`. Hai bản ghi cùng `(sha256, run_id)` (ví dụ 1 dòng Procmon + 1 dòng debugger của cùng một lượt) được hợp nhất thành **1 lượt duy nhất**; bản ghi có `run_id` rỗng hoặc `missing` không được tính vào đa số `>= 2/3`.
3. **Chính sách `null` và whitelist enum:**
   - **Static:** Giá trị `null` hoặc tên trường nằm trong `missing` ở 6 trường chuỗi bắt buộc → `analysis_failed` (không quy về `0.0`).
   - **Dynamic:** Chỉ chấp nhận whitelist:
     - `collector_status == "success"`
     - `api_resolution_status in {"observed", "not_observed"}`
     - Khi `api_resolution_status == "observed"`, bắt buộc `indirect_call_status in {"true", "false", "observed", "not_observed"}`. Nếu `indirect_call_status == "not_measured"` (hoặc ngoài enum) → trả **`analysis_failed`**, tuyệt đối **không** quy về `not_detected`.
     - Chỉ khi `api_resolution_status == "not_observed"` (đã đo và không thấy resolve động) mới trả `not_detected`.

## 2. Hướng dẫn phối hợp cho TV3 (bộ 39 dòng hiện có & thu bổ sung)

1. **Bộ 39 dòng Procmon hiện tại (`dynamic-features-tv2-common-13.csv`):** Dùng để đối soát vòng đời tiến trình, Exit Status ổn định giữa 3 lượt và liên kết mức `same_binary_evidence` (như ở PR #15). Vì cả 39 dòng đều ghi `api_resolution_status=not_measured`, chúng trả `analysis_failed` ở nhánh `dynamic-only`/`d1` (không bị suy diễn thành âm tính).
2. **Các trường tối thiểu TV3 cần bổ sung để D1 ra kết luận hợp lệ:**
   - `run_id` duy nhất cho từng lượt (tối thiểu 2 lượt độc lập/mẫu, khuyến nghị 3 lượt).
   - `sha256` (hoặc `binary_sha256_vm` nếu xuất từ debugger) khớp 64-hex của bộ chung `20261118-094956`.
   - `collector_status = success`, `api_resolution_status in {observed, not_observed}`, và `indirect_call_status in {true, false, observed, not_observed}`.
   - `module_map_status` và `memory_snapshot_status` được ghi nhận thêm làm bằng chứng bổ trợ (không chặn nếu `api_resolution_status` + `indirect_call_status` đã đo hợp lệ).
3. **Phương án collector khuyến nghị:** Không cần chạy lại 39 lượt Procmon. TV3 có thể dùng script debugger nhẹ (x64dbg / WinDbg / Frida / API Monitor) chạy 2–3 lượt/mẫu trên bộ chung để ghi nhận `GetProcAddress` + đích gọi gián tiếp với `run_id` rõ ràng; nếu chạy cùng phiên với Procmon thì dùng chung `run_id` để D1 tự hợp nhất như minh họa trong `configs/tv4/sample-valid-dynamic-input.csv`.

## 3. Bốn trạng thái kết luận và quy tắc chuyển nhị phân

| Trạng thái (`status`) | Nhãn nhị phân (`binary_verdict`) | Ý nghĩa |
|---|---|---|
| `api_hashing_detected` | `positive` | Đủ bằng chứng chuỗi API hashing (`export -> hash -> compare -> select -> resolve -> indirect call`). |
| `dynamic_resolution_observed` | `negative` | Thấy phân giải API động nhưng không có chuỗi API hashing. |
| `not_detected` | `negative` | Đã đo/phân tích đầy đủ và không thấy API hashing hay phân giải API động. |
| `analysis_failed` | `excluded_failed` | Lỗi collector/extractor, thiếu `run_id`, trường `null`/`not_measured`, hoặc không đạt đa số `>= 2/3` lượt độc lập. **Báo riêng, không tính vào `TN`/`FN`.** |
