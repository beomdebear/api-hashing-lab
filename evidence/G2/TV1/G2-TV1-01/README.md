# Minh chứng G2-TV1-01

**BLOCKED.** Đã xác minh tĩnh P2 (FNV-1a) và P3 (CRC32) trong build chung `20261118-094956`, sub-build `20261118-094958-476`, MSVC `19.44.35221.0` x64. Nguồn TV1 tham chiếu `0620b59`. [SHA-256](../../../../docs/TV1-COMMON-BINARY-CHECK.md) · [Bảng hash](../../../../configs/build/tv1-hash-values.csv) · [Script build](../../../../scripts/tv1-build.ps1)

P2/P3 dự kiến exit 0 và tạo marker đúng nội dung. Cả hai hiện có 0 lượt bộ chung được xác minh. Audit DJB2 thuộc G1 lịch sử. Hồ sơ audit FNV-1a/CRC32 và log/marker mỗi run còn thiếu. [Audit lịch sử](../../../G1/TV1/G1-TV1-03/README.md)
