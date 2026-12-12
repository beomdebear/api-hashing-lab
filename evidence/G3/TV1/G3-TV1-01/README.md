# Minh chứng G3-TV1-01

**IN_PROGRESS.** Đã rà batch correctness bộ chung. Bảng dưới ghi kết quả kiểm tra và các mục còn chờ dữ liệu.

- Người làm / review:
- Ngày:
- Source commit:
- Sample ID / SHA-256:
- Build ID / Run ID:
- Lệnh hoặc thao tác:
- Kết quả mong đợi:
- Kết quả thực tế:
- File log / ảnh / marker:
- Giải thích minh chứng:
- Lỗi hoặc giới hạn:
- Kết luận review:

## Bảng điều tra hiện có

| Sample ID | SHA-256 | Hiện tượng | Bằng chứng | Nguyên nhân đã xác minh | Phân loại | Tác động | Trạng thái |
|---|---|---|---|---|---|---|---|
| S-EB8A4426E1 (B5) | `EB8A4426E124E9660B8E7B73F8B6D52AE596AC015F14809D85AC12B747ADFA38` | D0 dự đoán dương cho đối chứng âm | TV2 run `R-20261118T031327Z-test-1.0.1`, per-sample.csv và static report | Ba điều kiện D0 cùng có mặt. TV2 xác minh không có luồng tên export → hash. | Detector | 1 FP trong kết quả D0 của tám mẫu test. STATIC-ONLY phân loại âm. | Đã ghi nhận, giữ nguyên rule và kết quả test |
| S-2916E4F9E8 (E1) | `2916E4F9E886E86343E08E0E525CF2CA13D9D6E4705EC68C7C0921E9A81EAA0E` | Build log có cảnh báo C4702 | Build log TV2 và các run `20261209-091442-620-E1-1` đến `-E1-3` | Compiler báo mã không tới được. E1 dừng theo kỳ vọng trong 3/3 lượt, exit 10, vắng marker. | Cảnh báo build | 0 lỗi correctness trong ba lượt E1. | Đã đối chiếu batch TV1 |
| S-F24E0C6E20 (E2) | `F24E0C6E2066452C8C8CC3CA7A4E51103E27AF2BF435C87CCADBF021271E5DE8` | Static dự đoán dương, cấu hình mặc định dự kiến exit 20 và vắng marker | Source đối chiếu, per-sample.csv TV2 và các run `20261209-091442-620-E2-1` đến `-E2-3` | Đường dừng sớm là thiết kế. E2 dừng theo kỳ vọng trong 3/3 lượt, exit 20, vắng marker. | Hành vi dự kiến của PoC | 0 lỗi correctness trong ba lượt E2. | Đã đối chiếu batch TV1 |

D0 chưa ghi FN trong run test này. Chưa có lỗi PoC hoặc collector trên bộ chung được xác minh. Những trường `not_measured` của TV3 thuộc batch khác SHA-256. [Báo cáo TV2](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G3-TV2-02/static-detector-report.md)

## Kết quả thực nghiệm

Hai batch `20261209-091442-620` và `20261211-203259-830` đều có 27/27 PASS, 0 FAIL, 0 timeout và 0 lỗi runner ghi nhận. Cả hai batch có stderr rỗng ở mọi lượt và collector `not_collected`. Trạng thái collector phản ánh phạm vi thu dữ liệu. Chờ TV3 cung cấp trace cùng SHA-256 và TV4 cung cấp kết quả D1 để đối chiếu detection. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

## Đối chiếu static checklist

Đã đối chiếu 12 dấu hiệu với nguồn TV2 và xác minh SHA-256 mẫu liên quan. [Bảng đối chiếu, phạm vi và giới hạn](STATIC-CHECKLIST-REVIEW.md)
