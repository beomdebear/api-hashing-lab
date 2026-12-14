# Quy tắc trạng thái kết luận và đánh giá nhị phân (`G2-TV4-02`)

Tài liệu chốt giao diện đầu vào, 4 trạng thái kết luận của `D1` (`detectors/d1/d1_detector.py`), cách xử lý `null`, cách gộp 3 lượt chạy và quy tắc chuyển sang nhãn nhị phân cho `evaluation/evaluate.py`.

## 1. Giao diện đầu vào của D1 (chốt các câu hỏi mở từ TV2/TV3)

1. **Định dạng đầu vào:**
   - Nhánh tĩnh (TV2): thư mục chứa các file JSON từng mẫu theo schema `tv2-d1-static-input/1.0`.
   - Nhánh động/bộ nhớ (TV3): bảng gộp CSV theo schema `dynamic-features.csv` (và tùy chọn `debug-reference.csv`).
   - Khóa ghép duy nhất: `sha256` (64 ký tự hex chữ hoa). Mọi bản ghi lệch SHA-256 bị từ chối.
2. **Xử lý `null` và trường thiếu (`missing`):**
   - Giá trị `null` hoặc tên trường nằm trong `missing` **không bao giờ được quy về `0.0` (benign)**.
   - Nếu bất kỳ trường nào trong chuỗi quan hệ 6 bước (`export_names_enumerated` → `resolve_to_pointer_use`) là `null`/`missing` hoặc `analysis_status != "ok"`, nhánh tĩnh trả `analysis_failed`.
3. **Độc lập với ground truth:**
   - D1 chỉ đọc `sample_id` và `sha256` từ `evaluation/manifest.csv` cùng đầu vào static/dynamic; tuyệt đối không đọc `evaluation/ground-truth.csv`, `role`, `variant` hay log tự khai của PoC.

## 2. Bốn trạng thái kết luận và quy tắc chuyển nhị phân

| Trạng thái (`status`) | Nhãn nhị phân (`binary_verdict`) | Ý nghĩa & điều kiện |
|---|---|---|
| `api_hashing_detected` | `positive` | Đủ bằng chứng chuỗi API hashing (`export -> hash -> compare -> select -> resolve -> indirect call`). |
| `dynamic_resolution_observed` | `negative` | Thấy phân giải API động (`GetProcAddress` / gọi gián tiếp) nhưng không có chuỗi API hashing. |
| `not_detected` | `negative` | Đã phân tích đầy đủ và không thấy cả API hashing lẫn phân giải API động. |
| `analysis_failed` | `excluded_failed` | Lỗi collector/extractor, thiếu trường `null`, thiếu dữ liệu khớp SHA-256 hoặc không đủ đa số lượt chạy hợp lệ. **Báo riêng trong `analysis_failed_count`, không tính vào `TN`/`FN`.** |

## 3. Quy tắc gộp 3 lượt chạy runtime

- Mỗi binary được chạy 3 lượt độc lập trong VM để kiểm tra độ ổn định telemetry. Ba lượt chạy **không** được tính là 3 mẫu độc lập khi tính metric.
- Yêu cầu tối thiểu **2/3 lượt hợp lệ** (`collector_status == "success"` và `api_resolution_status` được đo đầy đủ) đồng thuận cùng một trạng thái để chốt kết luận nhánh động.
- Nếu có dưới 2 lượt hợp lệ hoặc không đạt đa số, nhánh động trả `analysis_failed` kèm lý do cụ thể.
- `D1` mặc định đặt `allow_static_fallback_when_dynamic_missing = false`: khi nhánh động bị `analysis_failed` (ví dụ thiếu trace khớp SHA-256), `D1` báo `analysis_failed` thay vì ngụy trang `static-only` thành `D1`.

