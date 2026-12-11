# Minh chứng G2-TV1-01

**IN_PROGRESS.** Đã xác minh SHA-256 cho P2 (FNV-1a) và P3 (CRC32) trong build chung `20261118-094956`, sub-build `20261118-094958-476`, MSVC `19.44.35221.0` x64. Nguồn TV1 tham chiếu `0620b59`. [SHA-256](../../../../docs/TV1-COMMON-BINARY-CHECK.md) · [Bảng hash](../../../../configs/build/tv1-hash-values.csv) · [Script build](../../../../scripts/tv1-build.ps1)

Audit DJB2 thuộc hồ sơ G1 lịch sử. Audit FNV-1a/CRC32 còn chờ minh chứng chạy. [Audit lịch sử](../../../G1/TV1/G1-TV1-03/README.md)

## Kết quả bộ chung

Hai batch `20261209-091442-620` và `20261211-203259-830` đều ghi P2 và P3 mỗi mẫu **3/3 PASS**, exit 0 và marker đúng. Đã tìm thấy đầu ra build audit FNV-1a/CRC32 lịch sử. Còn thiếu log chạy và phạm vi module/Windows build để nghiệm thu audit. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
