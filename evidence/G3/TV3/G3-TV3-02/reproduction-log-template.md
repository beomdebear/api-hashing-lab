# G3-TV3-02 · Nhật ký tái lập trên Windows VM

Sao chép mẫu cho mỗi phiên restore và điền theo thứ tự thực tế. Giữ cả bước lỗi và lần thử lại. `pending` là chưa thực hiện hoặc chưa xác minh, `missing` là trường dự kiến nhưng thiếu sau thu thập, `not_measured` là trường ngoài phạm vi phép đo của lượt.

| Thông tin phiên | Giá trị |
| --- | --- |
| Người thực hiện, phiên ID và timestamp có offset | pending |
| VM, hypervisor, snapshot ID, thời điểm restore | pending |
| Windows edition/build/UBR, kiến trúc, timezone | pending |
| vCPU, RAM, dung lượng trống, thư mục lưu evidence | pending |
| Git commit, trạng thái cây nguồn, build ID, toolchain | pending |
| Binary root, build manifest và SHA-256, kết quả kiểm hash | pending |
| Phiên bản và SHA của Procmon, x64dbg, runner và exporter | pending |
| PMC path/SHA, preflight log, filter, backing file | pending |
| PowerShell/Python, quyền chạy, biến môi trường, timeout | pending |

## Phiên bản bàn giao TV4

Tra cứu bản trước review tại commit `e6675234e102d45c9f0c34bca0523160958341e4` theo [checklist tái lập](reproducibility-checklist.md#phiên-bản-tv4-để-tái-lập). Bảng dưới ghi bộ thực dùng cho phiên. Nếu thiếu README hoặc gói chính thức, ghi bước phụ thuộc là `blocked` và để giá trị chưa xác minh ở `pending`.

| Hạng mục | Path/URI và phiên bản/commit thực dùng | SHA-256 kỳ vọng / quan sát | Trạng thái, phụ thuộc và người phụ trách |
| --- | --- | --- | --- |
| README TV4 và mục hướng dẫn chạy | pending | pending | pending |
| Commit/tag bàn giao và trạng thái checkout TV4 | pending | pending | pending |
| Gói bàn giao TV4, biên bản và danh sách checksum | pending | pending | pending |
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
| pending | Preflight, nạp PMC, kiểm filter và backing file | pending | pending | pending |
| pending | Bắt đầu capture và gọi runner | pending | pending | pending |
| pending | Dừng capture và lưu PML/CSV | pending | pending | pending |
| pending | Đối soát, export và kiểm kết quả | pending | pending | pending |

## Kết quả theo lượt

Thêm một dòng cho mỗi lượt. Đính kèm bảng có cấu trúc nếu cột đường dẫn hoặc log dài.

| Batch ID | Run ID | Sample | PID | Binary SHA-256 | Start/end có offset | Collector status | Run status | Runner exit code | Procmon Exit Status | Marker path/SHA hoặc tình trạng | WriteFile marker theo PID | PML/CSV/log và SHA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |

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
