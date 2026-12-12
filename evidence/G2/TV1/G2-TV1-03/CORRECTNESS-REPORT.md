# Báo cáo correctness TV1 — Batch đề nghị nghiệm thu 11/12

Build chung `20261118-094956`, build con TV1 `20261118-094958-476`. Batch `20261211-203259-830` là minh chứng chính đề nghị nghiệm thu. Batch `20261209-091442-620` được giữ để đối chiếu lịch sử. Hai batch dùng cùng SHA-256 theo từng mẫu. Mỗi batch có ba lượt cho từng mẫu, 0 FAIL, 0 timeout, 0 `runner-error.txt` và 27 stderr rỗng.

| Vai trò | Batch | Ngày và khoảng thời gian UTC | PASS | Marker và collector | CSV / checksum log |
|---|---|---|---:|---|---|
| Chính | `20261211-203259-830` | 11/12/2026, 13:32:59.9239236–13:33:01.5178802 | 27/27 | 21 marker đúng, 6 lượt vắng theo kỳ vọng. 27 `not_collected`. | [CSV](correctness/20261211-203259-830/correctness-summary.csv) · [SHA-256](correctness/20261211-203259-830/log-sha256.csv) |
| Lịch sử | `20261209-091442-620` | 09/12/2026, 02:14:42.6832835–02:14:44.6833291 | 27/27 | 21 marker đúng, 6 lượt vắng theo kỳ vọng. 27 `not_collected`. | [CSV](correctness/20261209-091442-620/correctness-summary.csv) · [SHA-256](correctness/20261209-091442-620/log-sha256.csv) |

## Kết quả từng mẫu

| Mẫu | PASS / đã kiểm mỗi batch | Exit dự kiến và thực tế | Marker thực tế |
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

## Đối chiếu log và binary

- Với từng batch, kiểm đủ 27 thư mục run và đúng một dòng CSV cho mỗi ID `<batch>-<mẫu>-<1..3>`. Tất cả 14 trường của từng dòng CSV khớp JSON. PID dương, mốc UTC hợp lệ và kết thúc từ thời điểm bắt đầu trở đi. Build ID trong cả 27 dòng là build con TV1. Build chung được truy theo manifest gói.
- Tính SHA-256 13 EXE của gói đã giải nén. Kết quả khớp `SHA256SUMS.csv`, manifest JSON trong gói, manifest JSON từ `origin/TV2` tại `3c87301` và manifest đối chiếu TV4 tại `2e04bbc`. Chín mẫu TV1 còn khớp `tv1/build-manifest.csv`, SHA-256 và build con trong tất cả các lượt. Năm dòng compiler probe trong JSON nằm ngoài gói 13 EXE. [Checksum bộ giải nén](checksum-preflight.csv) · [Provenance](../../../../docs/TV1-COMMON-BINARY-CHECK.md)
- B1/B2/P1–P5 có stdout `Marker task exit: 0` và marker 16 byte ASCII `D08 LAB MARKER` + CRLF. Stdout E1 ghi `Wrong hash not found.`, E2 ghi `Stopped before target behavior.`. Sáu lượt E1/E2 không có tệp marker. Toàn bộ exit, timeout, cờ marker và correctness khớp kỳ vọng.
- Mỗi batch có 103 tệp gốc gồm CSV, 27 JSON, 27 stdout, 27 stderr và 21 marker. Bản công bố có cùng byte và danh mục SHA-256 riêng. Hai thư mục nguồn trong `artifacts/runs/tv1/` và bản công bố batch 09/12 được giữ nguyên.

## Ảnh đối chiếu batch 11/12

- Ảnh 08 ghi thao tác `Import-Csv` từ thư mục `20261211-203259-830`. Kiểm lại CSV cho cùng tổng 27 lượt, ba lượt mỗi mẫu, 27 giá trị PASS và 27 giá trị timeout `False`. [Ảnh tổng hợp](../../../G1/TV1/G1-TV1-01/r9/20261211/publication-redacted/08-correctness-summary.png)
- Ảnh 09 ghi thao tác `Format-Table` trên dữ liệu CSV. Cả 27 dòng hiển thị khớp mã mẫu, run ID, exit code, cờ tồn tại marker và PASS. Hai ảnh là bản đọc lại sau phiên. Log từng run và byte marker là bằng chứng gốc về kết quả. [Ảnh chi tiết](../../../G1/TV1/G1-TV1-01/r9/20261211/publication-redacted/09-correctness-details.png)

## Phạm vi xác nhận

Correctness xác nhận exit và tác vụ marker theo kịch bản từng mẫu. Cả hai batch thiếu dữ liệu collector để đánh giá runtime/detector. Audit collision, kiểm tra không ghi đè chuyên biệt và ký nhận vẫn mở.

TV2 đã đối chiếu batch 09/12. Biên bản preflight của batch đó ghi Ethernet còn kết nối và có tuyến mặc định. Phiên 11/12 có ảnh snapshot, VMware, mạng preflight và hai ảnh đọc lại correctness theo batch/run ID. R9 ở `WAITING_REVIEW`. Hồ sơ vẫn thiếu bằng chứng mạng gắn trực tiếp với lúc chạy và đầu ra đầy đủ về tuyến mặc định. [Preflight 09/12](COMMON-BUILD-PREFLIGHT.md) · [Hồ sơ R9](../../../G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)
