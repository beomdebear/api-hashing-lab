# Phân tích lỗi phát hiện (Error Analysis – `G3-TV4-01`)

Tài liệu phân tích chi tiết các trường hợp báo động nhầm (`FP`), bỏ sót (`FN`) và phân tích lỗi (`analysis_failed`) trên tập `test` (6 mẫu) và `diagnostic` (2 mẫu) theo cấu hình đã khóa cuối Tuần 7 (`configs/tv4/experiment-freeze-week7.json`).

## 1. False Positive (FP) của `D0` trên `B5` (`S-EB8A4426E1`)

- **Mẫu:** `B5` (`TV2C-B5`, `data_hash_and_named_resolution`, nhãn `negative`).
- **Kết quả:** `D0` báo `api_hashing_detected` (**FP**); `STATIC-ONLY` báo `not_detected` (**TN**).
- **Nguyên nhân gốc:**
  - `D0` chỉ kiểm tra 3 điều kiện rời rạc trên toàn binary: (1) có import `GetProcAddress`, (2) có ít nhất 1 vòng lặp kiểu hash, (3) có ít nhất 1 lời gọi gián tiếp ngoài IAT.
  - Mẫu `B5` cố ý chứa một vòng hash dữ liệu cục bộ và một đoạn gọi `GetProcAddress` theo tên rõ ở **hai phần tách biệt**, không nối dữ liệu với nhau. `D0` thấy đủ 3 dấu hiệu rời nên kích hoạt `D0-R1` → báo nhầm.
  - Ngược lại, `STATIC-ONLY` kiểm tra chuỗi quan hệ liên kết `export -> hash -> compare -> select -> resolve -> indirect call` (`SR-C1..SR-C5`). Do `B5` không có luồng dữ liệu từ bảng export vào vòng hash hay từ kết quả hash sang `GetProcAddress`, cả 5 điều kiện quan hệ đều trượt → loại bỏ hoàn toàn FP.

## 2. Đánh giá riêng nhóm `diagnostic` (`E1`, `E2`)

- **`E1` (`S-2916E4F9E8`, hash mục tiêu sai):** Có đầy đủ cơ chế resolver API hashing trong mã nguồn nhưng thoát an toàn trước khi tạo marker (`target_behavior_reached = false`). Cả `D0` và `STATIC-ONLY` đều phát hiện được cơ chế tĩnh (`TP`).
- **`E2` (`S-F24E0C6E20`, dừng sớm trước đường thực thi):** Tương tự, nhánh tĩnh phát hiện được cơ chế (`TP`), nhưng theo thiết kế, phân tích động đơn lẻ sẽ gặp giới hạn bao phủ đường thực thi (không thấy lời gọi API marker lúc chạy).

## 3. Lỗi phân tích (`analysis_failed`) ở `dynamic-only` và `D1`

- **Hiện tượng:** Cả `dynamic-only` và `D1` đều ghi `analysis_failed` trên `6/6` mẫu `test` và `2/2` mẫu `diagnostic` (`coverage = 0.0`).
- **Nguyên nhân:** Toàn bộ telemetry TV3 hiện có trên remote (`origin/tv3/g2-tv3-03`) thuộc các bản build `20261206-*` khác SHA-256 với bộ binary chung `20261118-094956`, và batch Procmon chưa đo trường `api_resolution_status` (`not_measured`).
- **Xử lý theo quy tắc đã khóa:** Không âm thầm quy `analysis_failed` thành `negative` (tránh làm méo Recall/FPR) và không tự động fallback `D1` về `static-only`. Ngay khi TV3 bổ sung `dynamic-features.csv` trùng SHA-256 bộ chung, chỉ cần chạy lại `scripts/run_week8_eval.py` mà không sửa bất kỳ rule nào.

