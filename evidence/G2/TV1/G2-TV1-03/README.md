# Minh chứng G2-TV1-03

**IN_PROGRESS.** Hai batch `20261209-091442-620` và `20261211-203259-830` đều đạt **27/27 PASS** trên build chung `20261118-094956`, build con `20261118-094958-476`. Mỗi batch có ba lượt mỗi mẫu, 0 timeout và 0 lỗi runner ghi nhận. [Báo cáo so sánh](CORRECTNESS-REPORT.md) · [CSV 11/12](correctness/20261211-203259-830/correctness-summary.csv) · [SHA-256 log 11/12](correctness/20261211-203259-830/log-sha256.csv)

Còn audit collision theo DLL/Windows build, kiểm tra không ghi đè chuyên biệt và xác nhận bàn giao. Phiên 11/12 có snapshot, ảnh mạng preflight và hai ảnh correctness đọc lại CSV. R9 ở `WAITING_REVIEW`, còn thiếu bằng chứng mạng gắn với lúc chạy. Collector ghi `not_collected` ở cả hai batch. Detection và D1 vẫn chờ dữ liệu từ nhóm. [Hồ sơ R9](../../../G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)

[Biên bản preflight](COMMON-BUILD-PREFLIGHT.md) · [B1/B2 lịch sử](../../../G1/TV1/G1-TV1-02/README.md) · [P1 lịch sử](../../../G1/TV1/G1-TV1-03/README.md)
