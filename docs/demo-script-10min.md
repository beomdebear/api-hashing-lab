# Kịch bản demo 10 phút

Chuẩn bị sẵn [bảng test](../evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv), [biểu đồ](../evidence/G3/TV4/G3-TV4-01/mode-comparison.svg) và log gốc trong ZIP TV3. Có thể trình bày từ minh chứng có sẵn khi VM không khả dụng.

| Thời gian | Người | Thao tác và lời dẫn |
|---|---|---|
| 00:00–02:00 | TV1 | Mở [correctness R9](../evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv), lọc B1, B2 và P1. Cả ba tạo cùng marker. [Bảng import P1](../evidence/G2/TV2/G2-TV2-01/images/P1-D0-C1-imports.png) không có ba API ghi file. |
| 02:00–03:30 | TV2 | Mở [P1 trên Ghidra](../evidence/G1/TV2/G1-TV2-03/images/P1-2-export-hash-compare.png). Giải thích năm quan hệ SR-R1. Riêng P1 có thêm bước dùng con trỏ. |
| 03:30–05:00 | TV3 | Đối chiếu `20261211-203259-830-P1-1` với `P1_20261215-121351-772_f7a59a96` theo SHA, khác phiên chạy. Mở [bảng đối soát](../evidence/G3/TV4/G3-TV4-01/tv3-input/log-review.csv). Procmon ghi nhận vòng đời, debugger cho thấy phân giải động. |
| 05:00–08:00 | TV4 | Chạy hai lệnh dưới đây. Mở biểu đồ test. F1 của D0 là 0.889, D1 và SR-R1 cùng đạt 1. FPR giảm từ 1/2 xuống 0/2 trên hai mẫu âm B5 và B6. Tập nhỏ, người viết rule biết mã nguồn. |
| 08:00–10:00 | TV4 và TV2 | Đối chiếu [B5](../evaluation/error-analysis.md) với E2. B5 là FP của D0. E2 dừng sớm nhưng D0, SR-R1 và D1 vẫn là TP. Dynamic-only trả `not_detected` vì đường chạy không chạm đích. Phân biệt với `analysis_failed` khi phép đo thiếu. Kết luận chỉ áp dụng cho kỹ thuật trong lab. |

```powershell
python scripts/run_week8_eval.py --g3
Import-Csv artifacts/g3-replay/test-eval/per-sample.csv | Format-Table role,mode,predicted_status,outcome
```

**Video dự phòng đang chờ quay.** TV1 và TV3 ghi phần VM cô lập, TV4 ghép phần đánh giá. Kiểm tra phát ngoại tuyến, tổng thời lượng tối đa 10 phút, lưu video và SHA-256 ngoài Git.
