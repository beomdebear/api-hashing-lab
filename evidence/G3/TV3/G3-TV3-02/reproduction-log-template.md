# G3-TV3-02 · Nhật ký tái lập trên Windows VM

Sao chép mẫu cho mỗi phiên restore và điền theo thứ tự thực tế. [Phiên replay đã thực hiện trên VMware](tv4-g3-replay-9b7ac87.md#kết-quả-trên-vmware) có log và ZIP đầu ra riêng. Giữ cả bước lỗi và lần thử lại. `pending` là chưa thực hiện hoặc chưa xác minh, `missing` là trường dự kiến nhưng thiếu sau thu thập, `not_measured` là trường ngoài phạm vi phép đo của lượt.

| Thông tin phiên | Giá trị |
| --- | --- |
| Người thực hiện, phiên ID và timestamp có offset | pending |
| VM, hypervisor, snapshot ID, thời điểm restore | pending |
| Windows edition/build/UBR, kiến trúc, timezone | pending |
| vCPU, RAM, dung lượng trống, thư mục lưu evidence | pending |
| Git commit, trạng thái cây nguồn, build ID, toolchain | pending |
| Binary root, build manifest và SHA-256, kết quả kiểm hash | pending |
| Phiên bản và SHA của x64dbg, script collector, driver và exporter | pending |
| Gói runtime tham chiếu, đường dẫn/URI và SHA-256 | pending |
| PowerShell/Python, quyền chạy, biến môi trường, timeout | pending |

## Phiên bản bàn giao TV4

Mốc tái lập là [PR #22 tại 9b7ac87](https://github.com/beomdebear/api-hashing-lab/commit/9b7ac87e96de95e440a8d5f7053c01468ac6707b). [Biên bản host và lệnh VMware](tv4-g3-replay-9b7ac87.md) ghi kết quả chuẩn. Bảng dưới ghi bộ thực dùng cho phiên VM. Nếu thiếu README hoặc gói chính thức, ghi bước phụ thuộc là `blocked` và để giá trị chưa xác minh ở `pending`.

| Hạng mục | Path/URI và phiên bản/commit thực dùng | SHA-256 kỳ vọng / quan sát | Trạng thái, phụ thuộc và người phụ trách |
| --- | --- | --- | --- |
| README TV4 và mục hướng dẫn chạy | pending | pending | pending |
| Commit/tag bàn giao và trạng thái checkout TV4 | pending | pending | pending |
| Gói bàn giao TV4, biên bản và danh sách checksum | pending | pending | pending |
| ZIP TV3 TV4 đã nhận và bản export debugger/reconciliation thực dùng | pending | pending | pending |
| ZIP binary chung, manifest và bảng kiểm SHA-256 từng binary | pending | pending | pending |
| Ground truth, split và cấu hình khóa | pending | pending | pending |
| D1, schema prediction, run-profile, schema telemetry và cấu hình D1 | pending | pending | pending |
| Evaluator, runner sinh predictions và phiên bản Python | pending | pending | pending |
| Tệp predictions/per-sample/metrics kỳ vọng và nguồn TV4 | pending | pending | pending |

## Thao tác thực tế

| Giờ có offset | Thao tác và lệnh nguyên văn, kể cả args | Working directory | Kết quả/exit code | Log hoặc bằng chứng |
| --- | --- | --- | --- | --- |
| pending | Khôi phục snapshot | pending | pending | pending |
| pending | Ghi môi trường và kiểm byte binary | pending | pending | pending |
| pending | Xác minh cấu hình x64dbg, thu fixture và pilot | pending | pending | pending |
| pending | Ghi tham chiếu pilot đã xác nhận, thu dev còn lại và ghi freeze | pending | pending | pending |
| pending | Thu test và diagnostic, lưu log và metadata | pending | pending | pending |
| pending | Đối soát, export và kiểm kết quả | pending | pending | pending |

## Kết quả theo lượt

Thêm một dòng cho mỗi lượt. Đính kèm bảng có cấu trúc nếu cột đường dẫn hoặc log dài.

| Batch ID | Run ID | Sample | PID mẫu / PID debugger | Binary SHA-256 | Start/end có offset | Collector status | Exit code | Marker path/SHA hoặc tình trạng | Raw log, metadata, review và SHA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |

## Nhật ký Procmon theo điều kiện nghiệm thu

Nếu phạm vi đã thống nhất yêu cầu capture Procmon mới, ghi phiên bản và SHA-256 Procmon/runner, PMC path/SHA, preflight log, filter và backing file. Ghi lệnh capture/export, timestamp, batch ID và PML/CSV kèm SHA-256. Đính kèm đối soát Start/Exit, Exit Status, event count và marker theo run ID, PID và SHA-256. Ghi `not_applicable` khi phạm vi đã chốt chỉ yêu cầu runtime x64dbg và evaluator.

## Nhật ký evaluator

Ghi một dòng cho mỗi lần chạy hoặc thử lại. Liên kết ID lượt evaluator với nhật ký thao tác thực tế. Với bước `blocked`, ghi phụ thuộc cụ thể và để exit code cùng output ở `pending`.

| ID lượt, split/modes, giờ bắt đầu/kết thúc có offset | Lệnh, args, working directory và phiên bản công cụ | Input, path/URI và SHA-256 | Exit code, stdout/stderr | Output, path/URI và SHA-256 | Trạng thái và lý do |
| --- | --- | --- | --- | --- | --- |
| pending | Sinh hoặc tiếp nhận predictions | Manifest, config, schema, static/per-sample TV2, telemetry TV3 hoặc lý do vắng mặt — pending | pending | Predictions CSV và JSON D1 nếu có — pending | pending |
| pending | Chạy evaluator | Predictions, manifest, ground truth, split — pending | pending | Metrics JSON và per-sample CSV — pending | pending |

### Đối chiếu theo SHA-256

| ID lượt, split/mode | Sample ID và SHA-256 binary | Batch/run ID, PID, tình trạng và nguồn telemetry | Status/outcome kỳ vọng và nguồn | Status/outcome thực tế và bằng chứng | Khớp, sai khác hoặc lý do |
| --- | --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending | pending |

| ID lượt, split/mode | Số dòng thiếu/thừa/trùng | TP/TN/FP/FN, số `analysis_failed`, coverage và metrics kỳ vọng | Các giá trị thực tế | Sai khác, giải thích và URI bảng đối soát |
| --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending |

Ghi `analysis_failed` vào cột status theo SHA và đính kèm lý do D1 khi thiếu API-resolution telemetry đúng SHA. Ghi lỗi thực thi, thiếu output hoặc lệch baseline có cùng đầu vào vào trạng thái lượt và bảng đối soát. Tóm tắt kết quả chấm lại predictions và kết quả sinh lại predictions theo phạm vi thực hiện.

## Kết luận phiên

- Kết quả đối soát và đường dẫn đến bảng verify — pending.
- Quan sát debugger cùng run ID/PID/SHA hoặc trạng thái phép đo — pending.
- Sai khác so với manifest, lỗi và thao tác thử lại — pending.
- Trạng thái nghiệm thu, người xác minh, URI bằng chứng và SHA — pending.
- Phạm vi tái lập evaluator, đối chiếu theo SHA và metrics, lỗi thử lại hoặc phụ thuộc TV4 còn mở — pending.
