# Hồ sơ đề nghị nghiệm thu R9 — Phiên 11/12/2026

**R9 và G1-TV1-01: `WAITING_REVIEW`.** Hồ sơ đủ để TV2 xem xét yêu cầu về snapshot, ngắt adapter, ảnh mạng preflight và batch correctness mới. Chín ảnh đã được rà soát, trong đó hai ảnh correctness khớp CSV theo batch/run ID. TV2 quyết định nghiệm thu hoặc chấp thuận giới hạn về bằng chứng mạng lúc chạy. [Review PR #11](https://github.com/beomdebear/api-hashing-lab/pull/11#pullrequestreview-6299323538)

## Kiểm kê ảnh

Giờ sửa tệp gốc bên dưới là metadata hệ thống tệp theo UTC+7, làm tròn đến giây. Các mốc hiển thị trong ảnh được ghi riêng.

| Bản công bố | Giờ sửa tệp | Kết luận |
|---|---|---|
| [01-vmware-cpu.png](publication-redacted/01-vmware-cpu.png) | 20:23:46 | VMware đặt 2 processor × 2 core mỗi processor, tổng 4 lõi ảo. |
| [02-vmware-memory.png](publication-redacted/02-vmware-memory.png) | 20:23:54 | VMware cấp 4096 MB (4 GiB) RAM. |
| [03-vmware-network.png](publication-redacted/03-vmware-network.png) | 20:24:09 | NAT được chọn. Hai ô `Connected` và `Connect at power on` bỏ chọn. |
| [04-snapshot-manager.png](publication-redacted/04-snapshot-manager.png) | 20:25:01 | Snapshot `TV1-R9-Preflight-20261211` tạo lúc 20:24:24 theo Snapshot Manager. Mô tả ghi preflight R9, build `20261118-094956` và adapter đã ngắt. Ảnh có vị trí `You Are Here`. Chưa có batch ID trong ảnh hoặc bản ghi thao tác khôi phục. |
| [05-network-isolation.png](publication-redacted/05-network-isolation.png) | 20:26:24 | Đồng hồ guest ghi `2026-12-11T20:26:15.9861958+07:00`. `Ethernet0` ở trạng thái `Disconnected`, 0 bps. Hai truy vấn tuyến mặc định IPv4 `0.0.0.0/0` và IPv6 `::/0` hiện trong ảnh. Khung ảnh không có dòng kết quả tuyến và kết thúc ngay sau dòng adapter, thiếu dấu nhắc để xác nhận đầu ra đầy đủ. |
| [06-windows-cpu-information.png](publication-redacted/06-windows-cpu-information.png) | 20:26:50 | Guest báo Windows 10 Home, version `10.0.19045`, build `19045`, 64-bit. Guest thấy 1 processor, 2 core, 2 logical processors, AMD Ryzen 9 8945HX with Radeon Graphics và 4.293.971.968 byte RAM (xấp xỉ 4 GiB). |
| [07-runtime-information.png](publication-redacted/07-runtime-information.png) | 20:27:10 | PowerShell Desktop `5.1.19041.6456`, CLR `4.0.30319.42000`. Tệp `System32/vcruntime140.dll` hiện diện, version `14.51.36247.0`. Chưa thu danh sách module thực tế đã nạp trong từng tiến trình. |
| [08-correctness-summary.png](publication-redacted/08-correctness-summary.png) | 20:42:08 | PowerShell chọn thư mục batch `20261211-203259-830`, đọc `correctness-summary.csv`, rồi đếm nhóm. Khớp CSV: 27 lượt, chín mẫu × ba lượt, 27 `correctness_pass=True`, 27 `timeout=False`. |
| [09-correctness-details.png](publication-redacted/09-correctness-details.png) | 20:47:49 | PowerShell hiển thị bảng từ biến `$csv`. Cả 27 dòng khớp năm cột `sample_id`, `run_id`, `exit_code`, `marker_exists` và `correctness_pass`. B1/B2/P1–P5 exit 0 và có marker. E1/E2 exit 10/20 và vắng marker. |

VMware chia 4 lõi thành hai socket ảo, mỗi socket 2 lõi. Windows 10 Home x64 hỗ trợ một socket. Giới hạn này phù hợp với số liệu guest thấy 1 processor, 2 core và 2 logical processors. Hồ sơ chưa có kết quả kiểm chứng với topology khác. [Windows Internals, bảng giới hạn theo edition](https://api.pageplace.de/preview/DT0400.9780133986440_A29779167/preview-9780133986440_A29779167.pdf#page=72)

Ảnh `winver` ngày 07/12 ghi 22H2 và bản vá `19045.6456`. Phiên 11/12 trực tiếp xác nhận build cơ sở `19045`. Bản vá đầy đủ và phiên bản ứng dụng VMware chưa có ảnh cùng phiên. MSVC `19.44.35221.0` x64 thuộc máy build TV2 theo manifest. MSVC/SDK trong guest TV1 chưa được xác minh.

## Liên kết với phiên chạy

Batch chính đề nghị nghiệm thu `20261211-203259-830` chạy từ 20:32:59.9239236 đến 20:33:01.5178802 UTC+7. Snapshot ghi cùng ngày và build chung. Ảnh mạng có mốc guest trước batch khoảng 6 phút 44 giây. Chuỗi thời gian và thông tin TV1 cung cấp gắn các ảnh với đợt chuẩn bị phiên 11/12. CSV/JSON ghi run ID, SHA-256 và build con `20261118-094958-476`. Metadata checker không thu snapshot, adapter hay tuyến mạng. [Hai batch correctness](../../../../../G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

Ảnh 08–09 là console PowerShell **đọc lại CSV sau phiên**. Trong ảnh 08 có lệnh `Import-Csv`. Ảnh 09 chạy `Format-Table` trên biến `$csv`. Ảnh 09 xác nhận các cờ marker hiển thị theo run ID. Nội dung marker được kiểm từ tệp gốc. Chưa có ảnh hoặc transcript của console khi checker trực tiếp thực thi, hay ảnh mở nội dung từng marker. [CSV 27 lượt](../../../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) · [Metadata B1-1](../../../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/20261211-203259-830-B1-1/run-metadata.json) · [Marker B1-1](../../../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/20261211-203259-830-B1-1/marker.txt)

Giới hạn chính còn lại là thiếu đầu ra đầy đủ của hai truy vấn tuyến mặc định và thiếu bản ghi mạng tại hoặc bao quanh thời điểm chạy, gắn với batch. Ảnh preflight và hai ảnh đọc lại CSV ghi các thời điểm khác nhau. Quyết định nghiệm thu R9 thuộc TV2.

Ảnh gốc giữ cục bộ tại `artifacts/r9-evidence/20261211/`. Bản công bố che bằng vùng đen cố định đường dẫn ISO (01–03), đường dẫn hồ sơ người dùng (05–07) và tiền tố đường dẫn workspace cá nhân trong dấu nhắc hoặc dòng kết quả (08–09). Batch ID, run ID và giá trị dùng để đối chiếu vẫn đọc được. Ảnh 04 được mã hóa lại để bỏ metadata thừa. [SHA-256 của chín ảnh gốc và chín bản công bố](image-sha256.csv)
