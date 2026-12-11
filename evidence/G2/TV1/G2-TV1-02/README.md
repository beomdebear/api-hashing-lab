# Minh chứng G2-TV1-02

**IN_PROGRESS.** Đã xác minh tĩnh P4/P5/E1/E2 ở build chung `20261118-094956`, sub-build `20261118-094958-476`, nguồn TV1 `0620b59`. Cả bốn mẫu đạt 3/3 PASS mỗi mẫu trong từng batch. [SHA-256 và provenance](../../../../docs/TV1-COMMON-BINARY-CHECK.md)

| Mẫu | Biến thể | Exit dự kiến và thực tế | Marker thực tế |
|---|---|---:|---|
| P4 | Đổi seed | 0 | Đúng nội dung |
| P5 | Đổi thứ tự resolve | 0 | Đúng nội dung |
| E1 | Hash mục tiêu sai có chủ đích | 10 | Vắng mặt |
| E2 | Dừng sớm mặc định | 20 | Vắng mặt |

TV2 ghi C4702 trong build log E1. Đây là cảnh báo biên dịch. Còn thiếu ảnh thực nghiệm, cùng trace nếu trình bày thứ tự resolve P5 như quan sát runtime. [Build log E1](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/TV2-shared/build/20261118-094956/E1.build.log)

## Kết quả bộ chung

Hai batch `20261209-091442-620` và `20261211-203259-830` đều có 12/12 PASS cho P4/P5/E1/E2. P4/P5 có exit 0 và marker đúng. E1 exit 10, E2 exit 20, cả hai vắng marker ở mọi lượt. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
