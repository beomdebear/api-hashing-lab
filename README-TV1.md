# TV1 — Mẫu Windows x64 và hồ sơ nghiệm thu

TV1 phụ trách chín mẫu B1, B2, P1–P5, E1 và E2. Bộ dùng chung là build `20261118-094956`, build con TV1 `20261118-094958-476`. [SHA-256 và nguồn của bộ chung](docs/TV1-COMMON-BINARY-CHECK.md)

## Minh chứng nghiệm thu

| Phạm vi sử dụng | Hồ sơ | Kết quả hoặc trạng thái |
|---|---|---|
| **Minh chứng chính đề nghị nghiệm thu** | [Correctness 11/12](evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) · [SHA-256 log](evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/log-sha256.csv) | Batch `20261211-203259-830` đạt **27/27 PASS**, ba lượt mỗi mẫu. |
| **Chờ nghiệm thu** | [Hồ sơ R9 và chín ảnh](evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md) | `WAITING_REVIEW`. Có ảnh snapshot và mạng preflight. Chờ TV2 xem xét thiếu hụt bằng chứng mạng tại thời điểm chạy. |
| **Minh chứng lịch sử** | [Correctness 09/12](evidence/G2/TV1/G2-TV1-03/correctness/20261209-091442-620/correctness-summary.csv) · [SHA-256 log](evidence/G2/TV1/G2-TV1-03/correctness/20261209-091442-620/log-sha256.csv) · [Biên bản preflight 09/12](evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md) | Batch `20261209-091442-620` đạt **27/27 PASS**. Biên bản ghi Ethernet còn kết nối và có tuyến mặc định ở lần preflight. |
| **Hồ sơ review và R8** | [Phản hồi R1–R15](docs/TV1-REVIEW-RESPONSE.md) · [B1/B2 lịch sử](evidence/G1/TV1/G1-TV1-02/README.md) · [P1 và audit DJB2 lịch sử](evidence/G1/TV1/G1-TV1-03/README.md) | R8 đã đóng với giới hạn. Các mục lịch sử chưa tìm được vẫn ghi `missing`. |

Hai batch có log và checksum riêng. Correctness xác nhận exit code và marker của từng lượt. Cả hai batch ghi `collector_status=not_collected`. [Báo cáo correctness](evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

## Theo dõi công việc

- [Tracker TV1](docs/TV1-TASK-TRACKER.md) là nơi cập nhật trạng thái của chín nhiệm vụ và các phụ thuộc.
- [Việc còn lại](docs/TV1-NEXT-STEPS.md) tóm tắt các đầu việc cần xử lý.
- [Hướng dẫn TV1](docs/TV1-HUONG-DAN.md) và [tiêu chí nghiệm thu](docs/TV1-CHECKLIST.md) dùng để tra quy trình, yêu cầu và cách ghi minh chứng.
- [Bàn giao TV1–TV4](docs/TV1-TV3-HANDOFF.md) và [đối chiếu static checklist](evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md) ghi phạm vi sử dụng kết quả theo SHA-256.

Mã mẫu nằm trong [samples](samples/), công cụ build/check trong [scripts](scripts/) và hồ sơ bàn giao trong [evidence](evidence/). Tệp gốc của các phiên nằm trong `artifacts/` cục bộ. Minh chứng Git dùng các bản công bố đã kiểm tra. [Kiểm thử vector/hash trên Linux ngày 31/10](docs/TV1-VALIDATION.txt) là hồ sơ lịch sử riêng với correctness Windows.
