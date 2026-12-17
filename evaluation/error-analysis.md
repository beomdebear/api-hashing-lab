# Phân tích lỗi G3-TV4-01

## B5 là báo động nhầm duy nhất của D0

Trong [bảng test](../evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv), `S-EB8A4426E1` chứa vòng hash dữ liệu và phân giải hàm theo tên ở hai phần độc lập. D0 thấy đủ các dấu hiệu rời nên trả `api_hashing_detected`. SR-R1 thiếu quan hệ từ tên export qua hash và so sánh đến chọn tên để resolve nên trả `not_detected`. D1 trả `dynamic_resolution_observed`. Hai kết luận sau đều là TN với nhãn API hashing.

![B5 phân giải theo tên trên Ghidra](../evidence/G3/TV2/G3-TV2-01/images/B5-FP-D0-resolve-by-name.png)

## Dynamic-only bỏ sót bốn mẫu dương trên test

P2–P5 đều có phân giải động. Chế độ này chỉ xác nhận sự kiện quan sát được, không đủ bằng chứng về cách chọn tên hàm. Evaluator chấm `dynamic_resolution_observed` là âm với API hashing. Vì vậy có 4 FN, recall và F1 bằng 0, precision không xác định. Đây là bốn dự đoán hợp lệ.

## E1 và E2 được chấm riêng

E1 sai hash và thoát mã 10. E2 dừng sớm và thoát mã 20. Cả hai đều không tạo marker. [Bảng diagnostic](../evidence/G3/TV4/G3-TV4-01/diagnostic-eval/per-sample.csv) ghi D0, SR-R1 và D1 đều TP nhờ bằng chứng tĩnh. Ba lượt debugger mỗi mẫu đều hợp lệ nhưng không thấy phân giải từ mẫu trong phạm vi theo dõi. Dynamic-only trả `not_detected` (FN).

## Phân biệt lỗi dữ liệu và kết quả âm

Lượt lịch sử thiếu phép đo API của Procmon và thiếu cả JSON tĩnh trên test/diagnostic. Khi chỉ dùng Procmon, D1 trả `analysis_failed` dù SHA-256 khớp. Lần chạy G3 ghép đủ 13 JSON tĩnh và 39 lượt debugger nên không còn lỗi phân tích. Không đổi cấu hình fallback hay quy lỗi thành âm tính.
