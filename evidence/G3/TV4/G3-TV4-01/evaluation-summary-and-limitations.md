# Tổng hợp kết quả đánh giá 4 chế độ và báo cáo giới hạn (`G3-TV4-01`)

## 1. Bảng kết quả tổng hợp theo chế độ

### Tập `test` chính thức (6 mẫu: `B5`, `B6`, `P2`, `P3`, `P4`, `P5`)

| Chế độ | Scored / Total | `analysis_failed` | Coverage | TP | TN | FP | FN | Precision | Recall | F1 | FPR | Mean ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `d0` | 6 / 6 | 0 | 1.00 | 4 | 1 | 1 | 0 | 0.800 | 1.000 | 0.889 | 0.500 | 100.133 |
| `static-only` | 6 / 6 | 0 | 1.00 | 4 | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 | 100.133 |
| `d1` | 0 / 6 | 6 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.013* |
| `dynamic-only` | 0 / 6 | 6 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.005* |

### Tập `diagnostic` (2 mẫu lỗi: `E1`, `E2` – báo cáo riêng)

| Chế độ | Scored / Total | `analysis_failed` | Coverage | TP | TN | FP | FN | Precision | Recall | F1 | FPR | Mean ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `d0` | 2 / 2 | 0 | 1.00 | 2 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | `null` | 116.200 |
| `static-only` | 2 / 2 | 0 | 1.00 | 2 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | `null` | 116.200 |
| `d1` | 0 / 2 | 2 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.009* |
| `dynamic-only` | 0 / 2 | 2 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.005* |

*\*Thời gian của `d1`/`dynamic-only` hiện chỉ phản ánh bước kiểm tra thiếu telemetry khớp SHA-256 (chưa bao gồm thời gian chạy VM của TV3).*

![So sánh 4 chế độ trên tập Test](mode-comparison.svg)

## 2. Tổng hợp theo từng mẫu và biến thể

| Tập | Role | `sample_id` | Biến thể | Nhãn | `d0` | `static-only` | `d1` | `dynamic-only` |
|---|---|---|---|---|---|---|---|---|
| `test` | `B5` | `S-EB8A4426E1` | Hash dữ liệu + resolve tên tách biệt | `negative` | **FP** | **TN** | `analysis_failed` | `analysis_failed` |
| `test` | `B6` | `S-6E7DCBA2D1` | Duyệt export + `strcmp` (không hash) | `negative` | **TN** | **TN** | `analysis_failed` | `analysis_failed` |
| `test` | `P2` | `S-C0A9BE62C1` | Resolver `FNV-1a` | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |
| `test` | `P3` | `S-9D9F49C84A` | Resolver `CRC32` | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |
| `test` | `P4` | `S-9750799FF7` | Đổi hằng số seed | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |
| `test` | `P5` | `S-0ABF1577D2` | Đổi thứ tự resolve | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |
| `diagnostic` | `E1` | `S-2916E4F9E8` | Hash mục tiêu sai (không ghi marker) | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |
| `diagnostic` | `E2` | `S-F24E0C6E20` | Dừng sớm trước khi gọi API marker | `positive` | **TP** | **TP** | `analysis_failed` | `analysis_failed` |

## 3. Báo cáo giới hạn (Limitations)

1. **Kích thước tập mẫu nhỏ:** Tập `test` gồm 6 mẫu (4 positive, 2 negative) cùng biên dịch bằng MSVC `/Od` trên Windows x64; kết quả `F1 = 1.00` của `static-only` chỉ chứng minh tính đúng đắn trên bộ mẫu lab, **không** chứng minh hiệu quả tổng quát trên mọi phần mềm thực tế.
2. **Ảnh hưởng của compiler và obfuscation:** Các cờ tối ưu hóa mạnh (`/O2`, inlining, loop unrolling), compiler khác (GCC/Clang), hoặc kỹ thuật làm rối (packing, control-flow flattening, gọi trực tiếp export address không qua `GetProcAddress`) có thể làm gãy một số mắt xích tĩnh.
3. **Thiếu độ bao phủ động trên bộ chung hiện tại:** Do telemetry TV3 chưa được thu lại trên đúng SHA-256 bộ chung `20261118-094956`, đánh giá định lượng hiện mới có kết luận hợp lệ cho nhánh tĩnh (`d0`, `static-only`); nhánh `dynamic-only` và `d1` được báo riêng ở trạng thái `analysis_failed` theo đúng quy tắc minh bạch.
4. **Phạm vi kết luận:** Kết luận `api_hashing_detected` chỉ xác nhận sự tồn tại của kỹ thuật che giấu tên API bằng hash, **không** đồng nghĩa kết luận chương trình là mã độc.

