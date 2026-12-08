# Luồng dữ liệu dự kiến

```mermaid
flowchart LR
    A["Binary và manifest"] --> B["Đặc trưng tĩnh của TV2"]
    A --> C["Runner trong VM"]
    C --> D["Telemetry độc lập của TV3"]
    C --> E["Log, exit code, marker"]
    B --> F["Dự đoán từng chế độ"]
    D --> F
    F --> G["Evaluator TV4"]
    H["Nhãn và split"] --> G
    G --> I["Kết quả từng mẫu và metrics"]
    B --> J["Evidence index"]
    D --> J
    E --> J
```

`sample_id` định danh một binary trong [manifest](../evaluation/manifest.csv) và được đối chiếu với SHA-256. `run_id` định danh một lượt chạy. Khi ghép hồ sơ, dùng SHA-256 để nối đầu ra tĩnh với binary và dùng thêm `run_id` cho log động và marker.


## Ranh giới đầu vào detector

Detector chỉ được nhận feature quan sát được từ nội dung binary (ví dụ PE/import/export/string/cấu trúc mã đã trích) và telemetry hoặc memory do collector thu từ đúng binary. Chỉ ghép các nguồn khi SHA-256 trùng; dùng `sample_id`, SHA-256 và `run_id` làm khóa truy vết, không đưa các khóa này vào vector feature.

Các trường metadata trong manifest và ground truth không phải feature: `label`, `label_status`, `technique_label`, `role`, `variant`, `group`, tập split, source/build IDs, compiler, build flags, `binary_path` và `handoff_path`. Evaluator đọc label sau khi detector xuất dự đoán. Quy tắc này ngăn nhãn, cách đặt tên mẫu, nhóm biến thể và provenance build tiết lộ đáp án cho detector.

D0 và static-only dùng đầu vào tĩnh. Dynamic/memory-only dùng dữ liệu của collector. D1 ghép hai nguồn. Evaluator ghép dự đoán với nhãn tách riêng và báo kết quả theo mẫu.
