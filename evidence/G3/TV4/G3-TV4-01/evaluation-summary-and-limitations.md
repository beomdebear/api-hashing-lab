# G3-TV4-01 · So sánh bốn chế độ

D1 v1.3.0 và SR-R1 đều chấm đúng sáu mẫu test. Khác biệt rõ nhất ở B5 là D0 báo nhầm, còn D1 ghi nhận phân giải động và phân loại đúng mẫu âm. Trên bộ này, bổ sung runtime giúp giải thích kết quả nhưng chưa cho thấy D1 tăng F1 so với SR-R1.

## Kết quả chạy lại ngày 17/12/2026

[Tải bảng metric 12 dòng](metrics.csv). Ô trống trong CSV tương ứng với `null` trong JSON.

[Dev](../../../G2/TV4/G2-TV4-03/dev-eval/metrics.json) · [Test](test-eval/metrics.json) · [Diagnostic](diagnostic-eval/metrics.json) · [Đối soát đầu vào](README.md)

| Tập | Chế độ | Chấm | TP | TN | FP | FN | Precision | Recall | F1 | FPR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | D0 | 5/5 | 1 | 4 | 0 | 0 | 1 | 1 | 1 | 0 |
| dev | SR-R1 | 5/5 | 1 | 4 | 0 | 0 | 1 | 1 | 1 | 0 |
| dev | D1 | 5/5 | 1 | 4 | 0 | 0 | 1 | 1 | 1 | 0 |
| dev | dynamic-only | 5/5 | 0 | 4 | 0 | 1 | — | 0 | 0 | 0 |
| test | D0 | 6/6 | 4 | 1 | 1 | 0 | 0.800 | 1 | 0.889 | 0.500 |
| test | SR-R1 | 6/6 | 4 | 2 | 0 | 0 | 1 | 1 | 1 | 0 |
| test | D1 | 6/6 | 4 | 2 | 0 | 0 | 1 | 1 | 1 | 0 |
| test | dynamic-only | 6/6 | 0 | 2 | 0 | 4 | — | 0 | 0 | 0 |
| diagnostic | D0 | 2/2 | 2 | 0 | 0 | 0 | 1 | 1 | 1 | — |
| diagnostic | SR-R1 | 2/2 | 2 | 0 | 0 | 0 | 1 | 1 | 1 | — |
| diagnostic | D1 | 2/2 | 2 | 0 | 0 | 0 | 1 | 1 | 1 | — |
| diagnostic | dynamic-only | 2/2 | 0 | 0 | 0 | 2 | — | 0 | 0 | — |

Mỗi dòng có coverage 1, không có `analysis_failed`, thiếu dự đoán hoặc sai SHA-256. Dấu — là `null` khi mẫu số bằng 0. Dynamic-only không đưa ra dự đoán dương nên precision không xác định. F1 bằng 0 do có FN. Diagnostic không có mẫu âm để tính FPR.

![Coverage, precision, recall và F1 trên test](mode-comparison.svg)

## Kết quả theo biến thể

| Mẫu | Biến thể | D0 | SR-R1 | D1 | Dynamic-only |
|---|---|---|---|---|---|
| B1, B4 | Import tĩnh, hash dữ liệu | TN | TN | TN | TN |
| B2, B3 | Phân giải theo tên, bảng tên | TN | TN | TN | TN |
| P1 | DJB2 | TP | TP | TP | FN |
| B5 | Hash dữ liệu và phân giải tên độc lập | FP | TN | TN | TN |
| B6 | So sánh tên export | TN | TN | TN | TN |
| P2, P3, P4, P5 | FNV-1a, CRC32, đổi seed, đổi thứ tự | TP | TP | TP | FN |
| E1, E2 | Hash sai, dừng sớm | TP | TP | TP | FN |

Dữ liệu chi tiết cho TV2 nằm ở [dev](../../../G2/TV4/G2-TV4-03/dev-eval/per-sample.csv), [test](test-eval/per-sample.csv) và [diagnostic](diagnostic-eval/per-sample.csv). Cột `evidence_ref` trỏ đến từng JSON từ gốc repo.

## Giới hạn

- Test chỉ có hai mẫu âm B5, B6. FPR 0.50 của D0 là 1/2, FPR 0 của SR-R1 và D1 là 0/2. Người viết rule biết mã nguồn. D1 được hoàn thiện ngày 13–15/12 sau lượt test 11/12. Lần chấm lại này không độc lập với quá trình phát triển.
- TV2 xác minh được chuỗi ở P1 và P3 trên MSVC `/O2`. Hai probe GCC `-O2` trả `partial` do hết ngân sách phân tích. Xem [mục 9 báo cáo TV2](../../../../tv2/G3-TV2-02/static-detector-report.md). Các probe ở ngoài 13 mẫu.
- Mỗi mẫu có ba lượt x64dbg hợp lệ. 39 lượt Procmon chỉ ghi nhận vòng đời. Thu được một liên kết lúc chạy chưa chứng minh có hashing. Diagnostic được báo riêng vì E1/E2 dừng trước hành vi đích.
- `mean_analysis_ms` trong JSON của TV2 và thời gian áp dụng quy tắc D1 trên dữ liệu có sẵn đo các công đoạn khác nhau. Không dùng để so sánh tốc độ toàn quy trình hay suy rộng sang phần mềm ngoài lab.

D1 chấm đủ 13/13 mẫu sau khi 18 lượt x64dbg được hiệu chỉnh trạng thái qua đối soát raw log và được operator TV3 xác nhận. Nếu giữ bảng review ban đầu (21 success, 18 incomplete), D1 trả analysis_failed ở 7/13 mẫu. Đây là hiệu chỉnh cách diễn giải evidence đã có, không phải 18 lượt chạy mới. Các bản review gốc vẫn nằm trong review-history để truy vết.
