# G3-TV3-02 · Kiểm SHA binary và marker B1/B2 trên VMware

Phiên `g3-tv3-02-20261217-215233-a3eebedf` trên snapshot `clean-api-hashing-lab`, tham chiếu `9b7ac87e96de95e440a8d5f7053c01468ac6707b`. Windows 11 build 26300 x64, Python 3.12.10, PowerShell 5.1.26100.9444. Khoảng chạy ghi trong `batch.json` là `2026-12-17T21:52:35.455-08:00` đến `2026-12-17T21:53:01.187-08:00`.

- [ZIP evidence nguyên byte](g3-tv3-02-20261217-215233-a3eebedf.zip) khớp [SHA-256 sidecar](g3-tv3-02-20261217-215233-a3eebedf.zip.sha256) `52eff6c67dd088fd3229b20082bff27d1970673b8472796abadd3fb37055920a`. CRC toàn gói hợp lệ và 17/17 SHA-256 thành viên khớp danh sách.
- CSV `binary-hashes.csv` ghi đã băm trực tiếp 13/13 binary trong VM, khớp role, sample ID, đường dẫn và SHA-256 của manifest tại `9b7ac87`. Năm tệp đầu vào lưu trong ZIP khớp byte Git của mốc tham chiếu. `batch.json` ghi đúng digest ZIP binary nguồn `9b3e511707870102a36c5562c5cb185318b1c665b673e382e48593e798f19769`.
- Runner exit 0. Hai thư mục run có đầy đủ `run.json`, stdout, stderr và marker. Đối chiếu trực tiếp byte marker với nội dung chuẩn R9, kiểm SHA marker và SHA binary trong metadata. Cả hai lượt xác minh cây tiến trình thành công, stdout ghi `Marker task exit: 0`, stderr trống.

| Mẫu | Run ID | PID | Exit | Marker |
| --- | --- | ---: | ---: | --- |
| B1 | `20261218T055253402Z-d0da21eb67d740eab102cb0adbc06276` | 2900 | 0 | Khớp R9 |
| B2 | `20261218T055258980Z-1393fa0656b84d6091d52af74d549601` | 7316 | 0 | Khớp R9 |

Đây là hai lượt thực thi kiểm chứng marker ngoài debugger. Tái thu trace x64dbg trên snapshot sạch còn mở theo phạm vi nhóm thống nhất. [Replay evaluator](tv4-g3-replay-9b7ac87.md#kết-quả-trên-vmware) dùng telemetry đã lưu và có ZIP riêng. [Danh sách 18 hiệu chỉnh](../G3-TV3-01/runtime-full/operator-confirmation.md) thuộc phiên x64dbg lịch sử.
