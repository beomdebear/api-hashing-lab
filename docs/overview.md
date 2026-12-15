# G1-TV4-01 · Cấu trúc repo và danh mục mẫu

Tuần 1 của TV4 theo [phân công trong Google Docs](https://docs.google.com/document/d/1tkRTPk_QPlFpxAI160EoR-BDp145Ktho8-IvAUn3xUk/edit?tab=t.m57s57lww4v0).

## Cấu trúc repo

| Thư mục | Nội dung |
| --- | --- |
| `samples/` | Mã mẫu của các nhánh thành viên và quy ước mã mẫu |
| `scripts/` | Script build và runner theo kế hoạch |
| `schemas/` | Hợp đồng dữ liệu giữa bộ quan sát, detector và evaluator |
| `evaluation/` | Danh mục binary, ground truth, split và kết quả đánh giá |
| `evidence/` | Tham chiếu log, ảnh và dữ liệu gốc |
| `docs/` | Tracker và [sơ đồ luồng toàn hệ thống](architecture.md) |

## Quy ước mẫu và nhãn

- `role` là mã chức năng B1–B6, P1–P5 hoặc E1/E2. Nhãn kỹ thuật là api_hashing hoặc no_api_hashing. `build_key` giữ tên mẫu trong bộ build gốc. B3–B6 hiện ánh xạ tới `TV2C-B3`–`TV2C-B6` để rà với TV2.
- `sample_id` có dạng `S-` và 10 ký tự đầu của SHA-256 viết hoa, tương thích với prediction của TV2. Dùng đủ 64 ký tự SHA-256 để đối chiếu binary. Nếu hai SHA-256 trùng tiền tố, mở rộng mã của binary mới và ghi lại ánh xạ trước khi nối dữ liệu.
- `variant` mô tả biến thể cụ thể. `group` gom các bản gần nhau để tuần 4–5 cân nhắc khi chia dev/test. Các biến thể P1–P5 và E1/E2 dùng chung họ source `tv1-poc`.
- [Ground truth](../evaluation/ground-truth.csv) lưu nhãn nhị phân theo `sample_id` và SHA-256. `technique` ghi có hay không có kỹ thuật API hashing. E1/E2 đều mang nhãn `positive` vì có API hashing; tính chất ca chẩn đoán được ghi trong `variant` của manifest là `diagnostic_wrong_hash` và `diagnostic_early_exit`. Không đổi nhãn kỹ thuật chỉ vì mẫu không hoàn tất hành vi mục tiêu.
- Detector chỉ nhận feature suy ra từ binary và telemetry/memory của đúng binary. `sample_id`, SHA-256 và `run_id` chỉ dùng để nối và truy vết. Không đưa `label`, `label_status`, `technique_label`, `role`, `variant`, `group`, split, build/compiler metadata hoặc đường dẫn file làm feature đầu vào. Evaluator mới được đọc nhãn.

## Căn cứ của manifest

[Manifest](../evaluation/manifest.csv) có 13 binary của bộ chung TV2, build ID `20261118-094956`. Nhóm đã chọn phương án A; TV1 nhận ZIP và xác minh SHA-256 của gói cùng 13 binary vào ngày 08/12/2026. Báo cáo [TV1 xác minh bộ binary chung](https://github.com/beomdebear/api-hashing-lab/blob/cdca089/docs/TV1-COMMON-BINARY-CHECK.md) ghi kết quả và bố cục ZIP. `binary_path` giữ đường dẫn trong cây build gốc để truy provenance; `handoff_path` ánh xạ tới entry tương ứng trong ZIP. SHA-256 trong manifest khớp cả hai nguồn. Correctness trên bộ binary chung của chín mẫu TV1 vẫn chưa thực hiện.

Build manifest gốc ghi working tree có thay đổi ở HEAD `7ee5880`. `source_commit` chỉ commit tham chiếu `dc9887b`, nơi các tệp đầu vào được kê trong build manifest khớp SHA-256 khi tính với kiểu xuống dòng của checkout Windows. `build_git_head` và `build_source_tree_dirty` lưu đúng thông tin tại thời điểm build.

SHA-256 và kích thước 13 binary đã được TV1 đối chiếu trực tiếp với ZIP và manifest TV2. ZIP có SHA-256 `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Bộ chung đã được chọn; kết quả correctness runtime mới cho chín mẫu TV1 vẫn đang chờ chạy. Trạng thái B3–B6 còn là đối chứng đề xuất và cần TV2/TV4 review. Split chính thức là đầu ra tuần 4–5.

## Tiến độ nhóm đến 08/12/2026

| Thành viên | Mốc đã có đầu ra | Việc còn mở |
| --- | --- | --- |
| TV1 | Đã nhận và xác minh SHA-256 của 13 binary trong ZIP chung, đồng thời xác nhận sample/build IDs. | Correctness của chín mẫu TV1 trên bộ binary chung chưa thực hiện; các lần chạy cũ không thay thế kết quả này. [Hồ sơ xác minh bộ chung](https://github.com/beomdebear/api-hashing-lab/blob/cdca089/docs/TV1-COMMON-BINARY-CHECK.md) · [Hồ sơ TV1](https://github.com/beomdebear/api-hashing-lab/blob/c6c7a7a/README-TV1.md) |
| TV2 | Có đầu ra tĩnh đến Week 8, bản thảo báo cáo Week 9 và checklist/review Week 10. | Tracker còn thiếu ảnh Ghidra GUI, xác nhận B3–B6/nhãn/split, bảng D0/D1 và phản hồi review. [Tracker TV2](https://github.com/beomdebear/api-hashing-lab/blob/dc9887b/tv2/TASK-TRACKER.md) |
| TV3 | Week 1 có hồ sơ VM và ảnh thử công cụ. Week 2 có báo cáo B1/B2 và minh chứng B2 phân giải theo tên. | Week 2 còn dữ liệu gốc và ca cần xác minh. Chưa thấy trace P1 của Week 3 đã push. [Hồ sơ VM](https://github.com/beomdebear/api-hashing-lab/blob/7f03349/evidence/G1/TV3/G1-TV3-01/environment.md) · [Hồ sơ B1/B2](https://github.com/beomdebear/api-hashing-lab/blob/fc9e5b7/evidence/G1/TV3/README.md) |

Xem thời hạn, đầu ra và phụ thuộc từng tuần trong [tracker TV4](task-tracker.csv).
