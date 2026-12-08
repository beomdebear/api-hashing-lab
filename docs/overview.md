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
- [Ground truth](../evaluation/ground-truth.csv) lưu nhãn theo `sample_id` và SHA-256. `technique` ghi có hay không có kỹ thuật API hashing. Cột `label` dùng `positive`, `negative` hoặc `diagnostic`. E1/E2 thuộc nhóm chẩn đoán riêng và đều có kỹ thuật trong mã. Evaluator là thành phần đọc nhãn.

## Căn cứ của manifest

[Manifest](../evaluation/manifest.csv) có 13 binary tham chiếu từ bộ build TV2 `20261118-094956`. Mỗi dòng có mã mẫu, nhãn kỹ thuật, biến thể, SHA-256, kiến trúc, compiler, flags và đường dẫn artifact được TV2 ghi. Nguồn đối chiếu gồm [build manifest](https://github.com/beomdebear/api-hashing-lab/blob/dc9887b/evidence/TV2-shared/build/20261118-094956/build-manifest.json), [danh mục đề xuất](https://github.com/beomdebear/api-hashing-lab/blob/dc9887b/configs/tv2/manifest-provisional.csv) và [nhãn đề xuất](https://github.com/beomdebear/api-hashing-lab/blob/dc9887b/configs/tv2/ground-truth-provisional.csv).

Build manifest gốc ghi working tree có thay đổi ở HEAD `7ee5880`. `source_commit` chỉ commit tham chiếu `dc9887b`, nơi các tệp đầu vào được kê trong build manifest khớp SHA-256 khi tính với kiểu xuống dòng của checkout Windows. `build_git_head` và `build_source_tree_dirty` lưu đúng thông tin tại thời điểm build.

SHA-256 của binary lấy từ hồ sơ đã commit. Các artifact `.exe` hiện cần nhận qua bộ bàn giao để tính lại SHA-256. TV1, TV2 và TV3 có các build B1/B2 khác nhau, nên dùng bộ này để tham chiếu dữ liệu tĩnh của TV2 cho đến khi nhóm chốt binary chung. Trạng thái đề xuất B3–B6 được ghi trong cả hai CSV. Split chính thức là đầu ra tuần 4–5.

## Tiến độ nhóm đến 06/12/2026

| Thành viên | Mốc đã có đầu ra | Việc còn mở |
| --- | --- | --- |
| TV1 | Week 2–3 có B1/B2/P1 correctness PASS mỗi mẫu một lần. Week 4–5 có source P2–P5 và E1/E2. | Hồ sơ môi trường Week 1 và log kiểm thử biến thể Week 4–5 chưa đủ. Week 6–7 còn chốt bộ binary và tái kiểm. [Hồ sơ TV1](https://github.com/beomdebear/api-hashing-lab/blob/c6c7a7a/README-TV1.md) |
| TV2 | Có đầu ra tĩnh đến Week 8, bản thảo báo cáo Week 9 và checklist/review Week 10. | Tracker còn thiếu ảnh Ghidra GUI, xác nhận B3–B6/nhãn/split, bảng D0/D1 và phản hồi review. [Tracker TV2](https://github.com/beomdebear/api-hashing-lab/blob/dc9887b/tv2/TASK-TRACKER.md) |
| TV3 | Week 1 có hồ sơ VM và ảnh thử công cụ. Week 2 có báo cáo B1/B2 và minh chứng B2 phân giải theo tên. | Week 2 còn dữ liệu gốc và ca cần xác minh. Chưa thấy trace P1 của Week 3 đã push. [Hồ sơ VM](https://github.com/beomdebear/api-hashing-lab/blob/7f03349/evidence/G1/TV3/G1-TV3-01/environment.md) · [Hồ sơ B1/B2](https://github.com/beomdebear/api-hashing-lab/blob/fc9e5b7/evidence/G1/TV3/README.md) |

Xem thời hạn, đầu ra và phụ thuộc từng tuần trong [tracker TV4](task-tracker.csv).
