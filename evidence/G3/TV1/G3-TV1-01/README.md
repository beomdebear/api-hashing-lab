# Minh chứng G3-TV1-01

**IN_PROGRESS.** Tài liệu chuẩn bị đã có. Điền biểu mẫu sau khi có minh chứng thực tế.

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
| S-2916E4F9E8 (E1) | `2916E4F9E886E86343E08E0E525CF2CA13D9D6E4705EC68C7C0921E9A81EAA0E` | Build log có cảnh báo C4702 | Build log TV2 của E1 | Compiler báo mã không tới được. Tác động runtime chưa xác minh trên SHA này. | Chưa xác định lỗi thực nghiệm | D0 vẫn dự đoán TP trong run test TV2. Correctness TV1 còn thiếu. | Chờ log VM bộ chung |
| S-F24E0C6E20 (E2) | `F24E0C6E2066452C8C8CC3CA7A4E51103E27AF2BF435C87CCADBF021271E5DE8` | Static dự đoán dương, cấu hình mặc định dự kiến exit 20 và vắng marker | Source đối chiếu và per-sample.csv TV2 | Đường dừng sớm là thiết kế. Exit và marker thực tế trên SHA này chưa đo. | Hành vi dự kiến của PoC | Nhãn dương mô tả kỹ thuật trong binary. Chưa có correctness TV1. | Chờ log VM bộ chung |

D0 chưa ghi FN trong run test này. Chưa có lỗi PoC hoặc collector trên bộ chung được xác minh. Những trường `not_measured` của TV3 thuộc batch khác SHA-256. [Báo cáo TV2](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G3-TV2-02/static-detector-report.md)
