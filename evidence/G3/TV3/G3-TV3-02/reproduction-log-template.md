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

## Kết luận phiên

- Kết quả đối soát và đường dẫn đến bảng verify — pending.
- Quan sát debugger cùng run ID/PID/SHA hoặc trạng thái phép đo — pending.
- Sai khác so với manifest, lỗi và thao tác thử lại — pending.
- Trạng thái nghiệm thu, người xác minh, URI bằng chứng và SHA — pending.
