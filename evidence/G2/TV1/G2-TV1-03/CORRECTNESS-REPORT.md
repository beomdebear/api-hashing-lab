# Báo cáo correctness TV1 — 09/12/2026

TV1 hoàn thành **27/27 lượt PASS (100%)** trên bộ binary chung trong Windows VM, với ba lượt cho từng mẫu. Batch `20261209-091442-620` ghi thời gian từ 02:14:42.6832835 đến 02:14:44.6833291 UTC ngày 09/12/2026. Tổng cộng 0 FAIL, 0 timeout và 0 lỗi runner ghi nhận.

## Kết quả từng mẫu

| Mẫu | Lượt PASS / đã kiểm | Exit dự kiến và thực tế | Marker thực tế |
|---|---:|---:|---|
| B1 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| B2 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| P1 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| P2 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| P3 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| P4 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| P5 | 3/3 | 0 | Đúng nội dung cả ba lượt |
| E1 | 3/3 | 10 | Vắng mặt cả ba lượt |
| E2 | 3/3 | 20 | Vắng mặt cả ba lượt |

## Đối chiếu batch và binary

- Đã đọc toàn bộ CSV, 27 JSON metadata, 27 stdout, 27 stderr và 21 marker. Đúng 27 thư mục run, đủ hậu tố 1–3 cho mỗi mẫu. Mỗi run ID xuất hiện đúng một lần trong CSV. Cả 14 trường CSV/JSON khớp từng lượt, PID dương, timestamp UTC hợp lệ và thời điểm kết thúc từ thời điểm bắt đầu trở đi. [CSV tổng hợp](correctness/20261209-091442-620/correctness-summary.csv)
- Build chung `20261118-094956` khớp manifest JSON trong gói và manifest TV4 tại `2e04bbc`. Build con TV1 `20261118-094958-476` khớp manifest gói, `tv1/build-manifest.csv`, manifest TV4 và cả 27 bản ghi checker. Đã tính lại SHA-256 của 13 EXE trong bản giải nén và đối chiếu manifest gói cùng TV4. SHA-256 từng lượt khớp EXE tương ứng, CSV build, manifest JSON, `SHA256SUMS.csv` và manifest TV4. [Checksum bản giải nén](checksum-preflight.csv)
- Các lượt exit 0 có stdout ghi tác vụ marker thoát mã 0 và file marker đúng 16 byte ASCII gồm `D08 LAB MARKER` và CRLF. Stdout E1/E2 khớp trạng thái dừng tương ứng và cả sáu thư mục đều vắng marker. Cả 27 stderr đều rỗng. Không có `runner-error.txt` hay tệp ngoài danh mục dự kiến.
- 103 tệp log gốc được giữ tại `artifacts/runs/tv1/20261209-091442-620`. Bản công bố giữ nguyên byte, gồm CSV tổng hợp, JSON, stdout, stderr và marker theo cấu trúc từng run. [SHA-256 của 103 tệp](correctness/20261209-091442-620/log-sha256.csv)

## Phạm vi xác nhận

Thống kê dùng riêng batch mới. Ba lượt B1/B2/P1 lịch sử thuộc hồ sơ trước. Cả 27 bản ghi có `collector_status=not_collected`. Báo cáo xác nhận hành vi theo tiêu chí checker. Đánh giá detector và D1 chờ dữ liệu cùng SHA-256 và kết quả evaluator.

Metadata batch xác nhận kết quả checker. Hồ sơ snapshot, cách ly mạng, CPU và runtime gắn với phiên chạy còn thiếu. Biên bản preflight ghi tình trạng Ethernet và tuyến mặc định của lần kiểm tra trước batch. Audit collision, kiểm tra không ghi đè chuyên biệt và ký nhận vẫn mở. R8 và R9 giữ `pending`. [Biên bản preflight](COMMON-BUILD-PREFLIGHT.md) · [Tracker](../../../../docs/TV1-TASK-TRACKER.md)
