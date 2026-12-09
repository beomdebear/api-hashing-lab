# Minh chứng G1-TV1-01

Trạng thái: R9 `pending`, hồ sơ môi trường chưa nghiệm thu. Đã xem bốn ảnh VM hiện tại. Theo xác nhận của TV1, snapshot chưa được tạo. Hồ sơ chưa xác nhận cách ly mạng của phiên chạy. Correctness trên bộ chung đạt 27/27 PASS. [Báo cáo correctness](../../../G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

## Môi trường lịch sử

- Manifest build B1, B2, P1 và audit DJB2 ghi MSVC `19.51.36260.0`, kiến trúc đích x64. Bản sao manifest mẫu nằm tại [B1/B2](../G1-TV1-02/historical/) và [P1](../G1-TV1-03/historical/). Manifest audit đã lưu trong [G1-TV1-03](../G1-TV1-03/audit-build-manifest.csv).
- Metadata run ghi các mốc UTC của B1 ngày 02/11/2026 và B2/P1 ngày 03/11/2026. Các tệp này không ghi edition, full build Windows, Windows SDK, hypervisor hay snapshot. Kiến trúc đích x64 là metadata build.
- Windows 10 từng được nêu trong README TV1. Trạng thái là chưa xác minh vì chưa có ảnh hoặc hồ sơ VM gắn với các run đó. Chỉ điền nếu phục hồi được chứng cứ gốc như ảnh, export cấu hình hoặc snapshot có liên hệ rõ với build/run ID. Nếu thiếu, ghi `missing`.

## Môi trường Windows VM hiện tại

| Hạng mục | Quan sát từ ảnh | Nguồn cục bộ |
|---|---|---|
| Windows và kiến trúc | Windows 10 Home 22H2, OS build `19045.6456`, x64/64-bit. | `01-winver.png`, `02-msinfo32.png`, `04-powershell.png` |
| Nền tảng và dung lượng | Guest báo VMware, Inc., model `VMware20,1`, 4 GB RAM. Cấu hình hypervisor hiển thị 4 GB RAM và đĩa NVMe 60 GB. Phiên bản ứng dụng hypervisor chưa có ảnh. | `02-msinfo32.png`, `03-vm-settings.png`, `04-powershell.png` |
| CPU | Cài đặt hypervisor hiển thị `Processors: 4`. Guest hiển thị 2 core và 2 logical processors. Cần ảnh đối chiếu từ cùng phiên và snapshot để chốt cấu hình. | `02-msinfo32.png`, `03-vm-settings.png` |
| PowerShell | Windows PowerShell Desktop `5.1.19041.6456`. | `04-powershell.png` |
| Mạng | Adapter hiển thị NAT. Chưa có minh chứng adapter đã disconnect hoặc guest mất kết nối trong phiên dự kiến chạy bộ chung. | `03-vm-settings.png` |
| Snapshot | Chưa được tạo theo xác nhận của TV1. TV1 chưa có điểm khôi phục để quay về cùng trạng thái VM, nên khả năng khôi phục và tái lập môi trường của riêng TV1 còn hạn chế. | Xác nhận của TV1 |
| Toolchain và runtime | `missing`: ảnh hiện tại chưa xác nhận MSVC, SDK hay Visual C++ runtime của guest. | — |

Tệp ảnh gốc nằm trong `current-vm/` và được lưu cục bộ vì có thông tin nhận diện. Bảng trên ghi lại các trường liên quan đến môi trường. Các ảnh thuộc VM hiện tại. Hồ sơ các run lịch sử ở mục riêng.

TV1 cần bổ sung ảnh Snapshot Manager và trạng thái adapter đã ngắt, xác nhận số CPU từ cùng phiên guest và hypervisor, ghi ngày giờ thu ảnh, và xác nhận toolchain/SDK hoặc runtime nếu có. Khi có run bộ chung, ghi build ID, SHA-256, run ID và hồ sơ mạng của chính phiên đó. Nếu cần đưa ảnh vào PR, dùng bản che thông tin riêng và giữ ảnh gốc cục bộ.

## Biểu mẫu ghi nhận lần thực nghiệm

- Người làm / review:
- Ngày:
- Source commit:
- Sample ID / SHA-256:
- Build ID / Run ID:
- Lệnh hoặc thao tác:
- Kết quả mong đợi:
- Kết quả thực tế:
- File log / ảnh / marker:
- Giải thích minh chứng:
- Lỗi hoặc giới hạn:
- Kết luận review:

## Trạng thái nghiệm thu

**BLOCKED.** Bốn ảnh cục bộ đã được tóm tắt ở trên. Còn thiếu đối chiếu CPU, xác nhận toolchain/runtime và hồ sơ môi trường gắn với batch checker đã xác minh. Hoãn bổ sung minh chứng snapshot và cách ly mạng theo yêu cầu TV1. R9 chờ TV2 chấp thuận ngoại lệ nếu dùng hồ sơ hiện tại để nghiệm thu. Điều kiện vận hành VM cô lập áp dụng cho mọi lượt thực nghiệm.
