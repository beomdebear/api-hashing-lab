# Kiểm tra trước thực nghiệm TV1 — 09/12/2026

| Hạng mục | Quan sát |
|---|---|
| Phiên Windows | Guest báo VMware. Adapter Ethernet hoạt động và có tuyến mặc định IPv4. Quy trình lab yêu cầu ngắt mạng và dùng snapshot sạch. Trạng thái snapshot của phiên này chưa được xác nhận. |
| Bộ mẫu | ZIP khớp SHA-256 `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. 13/13 EXE sau giải nén khớp CSV/JSON trong gói và manifest TV4 tại `2e04bbc`. Chín mẫu TV1 khớp CSV con. |
| Build | `20261118-094956`, sub-build TV1 `20261118-094958-476`. [CSV đối chiếu tĩnh](checksum-preflight.csv) |
| Correctness | Checker chưa khởi chạy. Đã chạy 0, có dữ liệu hợp lệ 0/27, PASS 0, FAIL 0, timeout 0, lỗi runner 0. Tỷ lệ PASS chưa tính được vì chưa có lượt hợp lệ. |

| Mẫu | Lượt đã chạy | Lượt hợp lệ / mục tiêu | PASS |
|---|---:|---:|---:|
| B1 | 0 | 0/3 | 0 |
| B2 | 0 | 0/3 | 0 |
| P1 | 0 | 0/3 | 0 |
| P2 | 0 | 0/3 | 0 |
| P3 | 0 | 0/3 | 0 |
| P4 | 0 | 0/3 | 0 |
| P5 | 0 | 0/3 | 0 |
| E1 | 0 | 0/3 | 0 |
| E2 | 0 | 0/3 | 0 |

Ba batch correctness cục bộ vẫn thuộc B1/B2/P1 lịch sử. Audit lịch sử có CSV DJB2 và build log, còn thiếu exit của tiến trình audit. Các executable audit FNV-1a, CRC32 và seed1337 hiện có là đầu ra build. Chưa tìm thấy log chạy tương ứng hoặc hồ sơ kiểm tra không ghi đè. [Audit lịch sử](../../../G1/TV1/G1-TV1-03/README.md)

Tại thời điểm preflight, R8 và R9 đều `pending`. Ảnh snapshot và minh chứng cách ly mạng được tạm hoãn. Batch thực nghiệm sau preflight đạt 27/27 PASS. R9 vẫn chờ hồ sơ môi trường gắn với phiên chạy. [Báo cáo correctness](CORRECTNESS-REPORT.md) · [Quy trình và dữ liệu cần lưu](../../../../docs/TV1-NEXT-STEPS.md)
