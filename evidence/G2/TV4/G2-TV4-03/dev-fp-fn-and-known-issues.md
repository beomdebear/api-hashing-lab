# Tổng hợp FP/FN tập phát triển (`dev`) và bảng lỗi còn biết (`G2-TV4-03`)

## 1. Kết quả tổng hợp trên tập `dev` (5 mẫu: `B1`, `B2`, `B3`, `B4`, `P1`)

Nguồn số liệu: `evidence/G2/TV4/G2-TV4-03/dev-eval/metrics.json` và `evidence/G2/TV4/G2-TV4-03/dev-eval/per-sample.csv` (chạy thật từ dữ liệu TV2 `R-20261118T031326Z-dev-1.0.1`, `d1-input-dev/` và TV3 `dynamic-features.csv`).

| Chế độ | Scored / Total | `analysis_failed` | Coverage | TP | TN | FP | FN | Precision | Recall | F1 | FPR | Mean ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `d0` | 5 / 5 | 0 | 1.00 | 1 | 4 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0.00 | 56.86 |
| `static-only` | 5 / 5 | 0 | 1.00 | 1 | 4 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0.00 | 0.016* |
| `dynamic-only` | 0 / 5 | 5 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.015* |
| `d1` | 0 / 5 | 5 | 0.00 | 0 | 0 | 0 | 0 | `null` | `null` | `null` | `null` | 0.026* |

*\*Lưu ý về `Mean ms`: với `d0`, thời gian là `feature_extraction_ms` do TV2 đo trên PE; với `static-only`/`dynamic-only`/`d1`, thời gian chỉ đo bước quyết định rule từ file features đã trích xuất sẵn (chưa cộng thời gian trích xuất Ghidra/Capstone và thời gian chạy VM).*

### Kết quả chi tiết từng mẫu trên `dev` (`static-only` và `d0`)
- **`B1` (`S-1B52E1BC5C`, negative):** `d0` = `not_detected` (`TN`), `static-only` = `not_detected` (`TN`).
- **`B2` (`S-4332381DAC`, negative):** `d0` = `not_detected` (`TN`), `static-only` = `dynamic_resolution_observed` (`TN` – phân biệt đúng resolve theo tên với API hashing).
- **`B3` (`S-DAA4113A94`, negative):** `d0` = `not_detected` (`TN`), `static-only` = `dynamic_resolution_observed` (`TN`).
- **`B4` (`S-DCD2080F7D`, negative):** `d0` = `not_detected` (`TN`), `static-only` = `not_detected` (`TN` – không nhầm vòng hash dữ liệu cục bộ thành API hashing).
- **`P1` (`S-0277D53B11`, positive):** `d0` = `api_hashing_detected` (`TP`), `static-only` = `api_hashing_detected` (`TP`).

**Kết luận FP/FN trên `dev`:** Không có FP/FN trên nhánh tĩnh (`d0` và `static-only` đều đạt 0 FP, 0 FN trên 5 mẫu `dev`). Điểm yếu dự kiến của `d0` nằm ở đối chứng khó `B5` (tập `test`, nơi kết hợp vòng hash dữ liệu và `GetProcAddress` ở hai phần rời nhau).

## 2. Bảng lỗi và giới hạn còn biết trước khi mở tập `test`

| Mã lỗi | Thành phần | Mô tả hiện tượng | Tác động | Hướng xử lý (Giai đoạn 3) |
|---|---|---|---|---|
| `KI-01` | TV3 Telemetry | Các file `dynamic-features.csv` và `debug-reference.csv` hiện có của TV3 thuộc build `20261206-*` khác SHA-256 bộ chung `20261118-094956`. | `dynamic-only` và `d1` trả `analysis_failed` trên 5/5 mẫu `dev` (`coverage = 0.0`) do bị chặn ghép khác SHA. | TV3 chạy lại 3 lượt/mẫu trên đúng bộ binary chung `20261118-094956`; khi có CSV mới khớp SHA, chạy lại `d1_detector.py` mà không sửa rule. |
| `KI-02` | TV3 Procmon | Batch Procmon đơn lẻ không đo được địa chỉ trả về `GetProcAddress` và đích gọi gián tiếp (`api_resolution_status = not_measured`). | Nếu chỉ nộp Procmon CSV không có debugger/API trace bổ sung, `dynamic-only` và `d1` vẫn ghi `analysis_failed`. | TV3 cần cung cấp trường `api_resolution_status` và `indirect_call_status` có xác minh `binary_sha256_vm` khớp manifest. |
| `KI-03` | `d1_detector.py` timing | `analysis_ms` hiện mới đo thời gian đánh giá rule trên features có sẵn. | Không so trực tiếp độ trễ end-to-end với `d0` nếu chưa cộng thời gian extractor + VM runtime. | Khi báo cáo Tuần 8 (`G3-TV4-01`), tách rõ `extraction_ms`, `vm_runtime_ms` và `decision_ms`. |
| `KI-04` | Tập mẫu nhỏ | `dev` chỉ có 5 mẫu (1 positive, 4 negative) và `test` có 6 mẫu (4 positive, 2 negative). | Không đủ chứng minh tổng quát hóa trên mọi phần mềm Windows hay compiler/obfuscator khác. | Nêu rõ trong phần Giới hạn của báo cáo cuối kỳ. |

