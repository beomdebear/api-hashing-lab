# Bộ thực hành TV1 cho đồ án API hashing

Đọc `docs/TV1-HUONG-DAN.md` để làm theo thứ tự. Bộ mã này dùng C, Windows x64 và MSVC.
Mọi mẫu chỉ tạo `marker.txt` trong thư mục làm việc. Script kiểm tra tạo thư mục riêng dưới
`artifacts/runs/tv1/` cho mỗi lần chạy; mẫu dùng CREATE_NEW để không ghi đè file có sẵn.

## Đưa vào repo đã có

Giải nén ở một thư mục tạm, mở bằng VS Code, rồi chép các file vào repo theo đường dẫn tương ứng.
Không ghi đè file nhóm đã làm mà chưa xem diff. Bộ này không thay README, .gitignore, manifest hay
runner chung của TV4. Những file tiện ích đều có tiền tố `tv1-`.

Có 9 mẫu: B1, B2, P1, P2, P3, P4, P5, E1, E2. B3–B6 thuộc phần phối hợp TV2/TV4 và không có trong gói này.

## Trạng thái xác minh (cập nhật sau kiểm thử trên Windows VM)

- Linux (2026-10-31): đã test vector/hash C/Python; `docs/TV1-VALIDATION.txt` phản ánh đúng phạm vi Linux lịch sử, không phải xác minh Windows.
- B1, B2, P1 của TV1 có mỗi mẫu một run lịch sử với exit 0 và marker đúng. Xem build ID, run ID và SHA-256 trong `evidence/G1/TV1/G1-TV1-02/README.md` và `evidence/G1/TV1/G1-TV1-03/README.md`.
- Manifest cục bộ của ba mẫu và audit ghi MSVC 19.51.36260.0, x64. Phiên bản Windows của VM, SDK và snapshot còn cần minh chứng.
- CSV audit DJB2 ghi ba dòng đúng tên và địa chỉ, mỗi dòng có một kết quả khớp. Mã thoát của tiến trình audit còn cần log riêng.
- Đã tìm thấy log dumpbin imports B1/B2, build log và run log cục bộ. Xem [phản hồi review](docs/TV1-REVIEW-RESPONSE.md) để biết đường dẫn và phần minh chứng còn thiếu.
- `collector_status=not_collected`: **chưa có dynamic API trace độc lập**, TV3 sẽ thực hiện.
- Binaries/manifest/log/marker gốc ở `artifacts/` (Git ignore); TV1 cần xác nhận còn file trên VM và đối chiếu nguồn commit tại thời điểm build.
- Theo phương án A ngày 07/12/2026, nhóm dùng build TV2 `20261118-094956`. TV1 đã nhận gói và [xác minh SHA-256](docs/TV1-COMMON-BINARY-CHECK.md). Cả hai batch correctness trên bộ chung đều đạt 27/27 PASS.

Đây là bộ mã hỗ trợ triển khai. Minh chứng phải là kết quả bạn thực sự chạy; không dùng tài liệu này
để thay thế ảnh, log hay kết quả đánh giá. Không tắt phần mềm bảo mật để ép mẫu chạy. Nếu bị chặn,
ghi nhận lần chạy bị chặn để điều tra, không xem đó là kết quả detector của nhóm.

## Các file chính

| File | Vai trò |
|---|---|
| `samples/*/*/main.c` | Điểm vào mỗi mẫu và cấu hình lúc build |
| `samples/common/tv1_program.h` | Luồng chương trình và marker dùng chung; chọn nhánh khi biên dịch |
| `samples/common/tv1_hash.h` | DJB2, FNV-1a, CRC32; chỉ biên dịch thuật toán được chọn |
| `samples/common/tv1_resolver.h` | Duyệt tên export của module đã nạp, kiểm tra collision, lấy địa chỉ |
| `scripts/tv1-build.ps1` | Build mẫu hoặc công cụ audit, lưu log và SHA-256 |
| `scripts/tv1-check.ps1` | Kiểm tra mã thoát và marker của từng mẫu; không thu API trace |
| `scripts/tv1-generate-hashes.py` | Tính hằng số hash trước build; không dùng trong detector |
| `tests/resolver/tv1-audit.c` | Kiểm tra tên tìm được và địa chỉ có đúng API mong đợi không |
| `configs/build/tv1-hash-values.csv` | Bảng hash phục vụ kiểm chứng của TV1 |

Việc dùng header chứa code giúp bộ mẫu ban đầu dễ build từ một `main.c`. Khi nhóm tách thành
`.c/.h` riêng, giữ các kiểm tra và tránh liên kết thêm nhánh/thuật toán không dùng vào mỗi mẫu.

## Theo dõi nghiệm thu

[Tracker TV1](docs/TV1-TASK-TRACKER.md) cập nhật chín nhiệm vụ. TV2 đồng ý đóng R8 với giới hạn và xác nhận R14/R15 đã xử lý. R9 chuyển sang `WAITING_REVIEW` sau khi đối chiếu chín ảnh, trong đó có hai ảnh đọc lại CSV. Hồ sơ chờ TV2 xem xét giới hạn về bằng chứng mạng lúc chạy. [Phản hồi R1–R15](docs/TV1-REVIEW-RESPONSE.md) · [Hồ sơ R9](evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md) · [Đối chiếu static checklist](evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md)

## Correctness trên bộ binary chung

Build chung `20261118-094956`, build con `20261118-094958-476`. Hai batch `20261209-091442-620` và `20261211-203259-830` đều đạt **27/27 PASS**, ba lượt mỗi mẫu. E1 exit 10 và E2 exit 20, đều vắng marker. Cả hai batch ghi collector `not_collected`. Telemetry TV3 cùng SHA-256 và kết quả evaluator vẫn chờ bàn giao. [Báo cáo và so sánh hai batch](evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
