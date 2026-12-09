# Minh chứng G2-TV1-03

**BLOCKED.** Đã bàn giao danh tính bộ 13 binary theo SHA-256. Tìm thấy ba batch cục bộ trong `artifacts/runs/tv1/`, mỗi batch là một run lịch sử B1, B2 hoặc P1. Cả ba ghi exit 0, marker đúng, timeout False, correctness True và collector `not_collected`. [Run B1/B2](../../../G1/TV1/G1-TV1-02/README.md) · [Run P1](../../../G1/TV1/G1-TV1-03/README.md)

| Mẫu | Lượt bộ chung đã xác minh / cần | Exit dự kiến |
|---|---:|---:|
| B1 | 0/3 | 0 |
| B2 | 0/3 | 0 |
| P1 | 0/3 | 0 |
| P2 | 0/3 | 0 |
| P3 | 0/3 | 0 |
| P4 | 0/3 | 0 |
| P5 | 0/3 | 0 |
| E1 | 0/3 | 10 |
| E2 | 0/3 | 20 |

Tổng **0/27**. Run ID, exit code thực tế, marker, stdout/stderr, timeout và correctness đều chưa có cho bộ chung. TV3 có telemetry độc lập trên build khác. Khi có batch VM hợp lệ, lưu CSV tổng hợp, JSON từng run, stdout/stderr và marker nếu có, ghi build chung `20261118-094956` bên cạnh build con `20261118-094958-476`. Còn thiếu kiểm tra không ghi đè, audit collision theo DLL/Windows build và xác nhận bàn giao. [Danh tính từng mẫu](../../../../docs/TV1-COMMON-BINARY-CHECK.md) · [Quy trình VM](../../../../docs/TV1-NEXT-STEPS.md)
