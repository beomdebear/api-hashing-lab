# Dev · Kết quả cập nhật trong lần chấm lại G3

[Bảng theo mẫu](dev-eval/per-sample.csv) và [metric](dev-eval/metrics.json) lấy từ lần chạy G3 với TV2 `R-20261211T135522Z-dev-1.0.1-tv4split`, 15 lượt Procmon và 15 lượt x64dbg trên đúng năm SHA của dev.

| Chế độ | TP | TN | FP | FN | Chấm được |
|---|---:|---:|---:|---:|---:|
| D0 | 1 | 4 | 0 | 0 | 5/5 |
| SR-R1 (static-only) | 1 | 4 | 0 | 0 | 5/5 |
| D1 | 1 | 4 | 0 | 0 | 5/5 |
| Dynamic-only | 0 | 4 | 0 | 1 | 5/5 |

D1 ghi nhận phân giải động theo tên ở B2/B3 và trả `not_detected` ở B1/B4. P1 là TP của cả ba chế độ có bằng chứng tĩnh. Dynamic-only chỉ xác nhận phân giải động ở P1 nên bị tính FN. Không có `analysis_failed`. Thời gian trong JSON chỉ đo công đoạn tương ứng của từng công cụ.

Mốc tuần 7 được giữ để truy vết. Bản G3 sửa tình trạng thiếu 5 dự đoán D0 trong metrics cũ, tách SR-R1 khỏi nhánh static của D1 và bổ sung debugger. [Giới hạn và đối chứng](../../../G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md) áp dụng cho lần chạy này.
