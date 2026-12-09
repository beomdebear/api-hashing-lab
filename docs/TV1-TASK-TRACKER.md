# Tracker TV1 — D08 API Hashing Lab

TV1 phụ trách chín nhiệm vụ. Vai trò review theo từng phần cần xác nhận trong hồ sơ ký nhận. Xem [checklist nghiệm thu](TV1-CHECKLIST.md), [hướng dẫn TV1](TV1-HUONG-DAN.md) và [các bước còn lại](TV1-NEXT-STEPS.md).

Batch `20261209-091442-620` đạt **27/27 PASS** trên build chung `20261118-094956`, build con TV1 `20261118-094958-476`. Các nhiệm vụ đã có kết quả checker chuyển sang hoàn thiện minh chứng còn thiếu. R8/R9 vẫn `pending`. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

| Nhiệm vụ | Trạng thái | Minh chứng đã có | Còn thiếu để nghiệm thu |
|---|---|---|---|
| [G1-TV1-01](../evidence/G1/TV1/G1-TV1-01/README.md) | BLOCKED | Có bốn ảnh môi trường và batch checker trên bộ chung. | Hồ sơ cùng phiên về snapshot, cách ly mạng, CPU và SDK/toolchain hoặc runtime. R9 chờ TV2 review. |
| [G1-TV1-02](../evidence/G1/TV1/G1-TV1-02/README.md) | IN_PROGRESS | B1/B2 6/6 PASS. Có SHA-256, log và marker. Hồ sơ lịch sử có log imports công bố. | Strings B1/B2, commit lịch sử theo R8, ảnh marker và review TV2. |
| [G1-TV1-03](../evidence/G1/TV1/G1-TV1-03/README.md) | IN_PROGRESS | P1 3/3 PASS. CSV audit DJB2 lịch sử có ba dòng kết quả. | Exit gốc của tiến trình audit, hồ sơ kiểm tra đường lỗi, review TV2. Trace cùng SHA-256 nếu dùng minh họa. |
| [G2-TV1-01](../evidence/G2/TV1/G2-TV1-01/README.md) | IN_PROGRESS | P2/P3 6/6 PASS. Có nguồn/cấu hình, bảng hash và đầu ra build audit lịch sử. | Log chạy audit FNV-1a/CRC32, phạm vi DLL/Windows build và review TV2. |
| [G2-TV1-02](../evidence/G2/TV1/G2-TV1-02/README.md) | IN_PROGRESS | P4/P5/E1/E2 12/12 PASS. P4/P5 exit 0, marker đúng. E1/E2 exit 10/20, vắng marker. | Ảnh và review. Trace cùng SHA-256 từ TV3 nếu trình bày thứ tự resolve P5 theo quan sát. |
| [G2-TV1-03](../evidence/G2/TV1/G2-TV1-03/README.md) | IN_PROGRESS | 27/27 PASS, đủ ba lượt mỗi mẫu. Đã đối chiếu hai build ID và SHA-256. | Audit collision, kiểm tra không ghi đè riêng, hồ sơ VM và ký nhận bàn giao với TV2/TV4. |
| [G3-TV1-01](../evidence/G3/TV1/G3-TV1-01/README.md) | IN_PROGRESS | Đã cập nhật bảng bất thường theo batch. 0 FAIL, 0 timeout, 0 lỗi runner ghi nhận. | Trace/collector TV3 cùng SHA-256, prediction và kết quả D1 của TV2/TV4 khi có. |
| [G3-TV1-02](../evidence/G3/TV1/G3-TV1-02/README.md) | IN_PROGRESS | Bản thảo báo cáo và demo đã dùng kết quả 27/27. | Ảnh, video thử đúng SHA-256, review và số liệu detector được duyệt nếu trình bày. |
| [G3-TV1-03](../evidence/G3/TV1/G3-TV1-03/README.md) | IN_PROGRESS | Checklist ký nhận đã bổ sung 27 lượt, checksum và nguồn/cấu hình đã xác minh. | R8/R9, ngoại lệ build lại nếu áp dụng, manifest/split/evaluator, runtime cùng SHA-256 và review ký nhận. |

TV3 cần cung cấp telemetry và trạng thái collector trên đúng SHA-256 bộ chung. TV4 cần chốt manifest, nhãn, split và evaluator. Phạm vi review PR #11 hiện là hồ sơ TV1 và các minh chứng đính kèm.
