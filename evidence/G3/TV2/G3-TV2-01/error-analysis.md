# Phân tích kết quả và lỗi

Các bảng dưới dùng nhãn và split do TV2 đề xuất, nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`). Các mẫu P1–P5, E1, E2 cùng một họ PoC và cùng cấu hình compiler, nên đây là thử nghiệm nội bộ, không phải đánh giá held-out của nhóm.

Theo nhãn và split chính thức do TV4 công bố ngày 11/12/2026 (`evaluation/ground-truth.csv`, `evaluation/split.json`), nhãn trùng ở cả 13 mẫu; E1, E2 tách khỏi test thành nhóm `diagnostic`. Kết quả chấm lại theo split chính thức ở `evidence/G3/TV2/G3-TV2-01/official-split-results.md`. Lỗi duy nhất trên test chính thức vẫn là FP của D0 ở TV2C-B5.

## Tổng hợp

| Tập | Detector | Số mẫu | Phân tích ok | TP | TN | FP | FN | Unknown | Precision | Recall | F1 | Trung vị ms | `metrics.json` median ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | d0 | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 33.6 | 33.6 |
| dev | static-only | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 33.6 | 33.6 |
| test | d0 | 8 | 8 | 6 | 1 | 1 | 0 | 0 | 0.8571 | 1.0 | 0.9231 | 123.25 | 123.7 |
| test | static-only | 8 | 8 | 6 | 2 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 123.25 | 123.7 |
| probe | d0 | 5 | 3 | 3 | 1 | 1 | 0 | 0 | 0.75 | 1.0 | 0.8571 | 147.6 | 147.6 |
| probe | static-only | 5 | 3 | 2 | 1 | 0 | 0 | 2 | 1.0 | 1.0 | 1.0 | 147.6 | 147.6 |

Cột "Trung vị ms" là trung vị thông thường của thời gian trích đặc trưng từng mẫu, tính lại từ `per-sample.csv`: với số mẫu chẵn, lấy trung bình hai giá trị ở giữa. Cột "`metrics.json` median ms" chép nguyên trường `analysis_ms.median` của run; `detectors/tv2/tv2evaluate.py` tính trường này bằng `times[len(times) // 2]`, tức phần tử thứ ⌊n/2⌋+1 sau khi sắp xếp. Khi số mẫu chẵn, đó là giá trị giữa phía trên chứ không phải trung vị thông thường; khi số mẫu lẻ, hai cột bằng nhau. Các `metrics.json` đã lưu không bị sửa.

Lượt test với lock 1.0.0 và 1.0.1 có 0/16 kết luận khác nhau. Runs 1.0.0 được giữ nguyên trong thư mục `runs/`.

## Lỗi của tập test

| Mẫu | Detector | Loại | Vị trí bằng chứng | Vì sao sai | Phân loại nguyên nhân |
|---|---|---|---|---|---|
| TV2C-B5 | D0 | FP | Vòng hash ở FUN_1400010e0 RVA 0x1125; GetProcAddress và gọi gián tiếp ở các vị trí trong prediction gốc | D0 chỉ cần ba dấu hiệu cùng tồn tại. Vòng FNV-1a chỉ kiểm tra chuỗi cấu hình, còn tên API là hằng chuỗi. | Dự đoán sai do giới hạn của rule đồng xuất hiện |

Static-only không có FP/FN trên tập test đề xuất. Với TV2C-B5, nó báo âm tính vì binary không duyệt tên export và không có luồng tên export → hash.

## Quan sát ở mẫu thăm dò compiler (không tính vào metric chính)

| Mẫu | Sample ID | SHA-256 | Nhãn đề xuất | Kết luận | KQ | Lý do | Bằng chứng đầu | ms |
|---|---|---|---|---|---|---|---|---|
| VAR-P1-MSVC-O2 | S-0B6D9B0A45 | 0B6D9B0A45A5B3EB… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x1150: call qword ptr [rsp + 0x78] | 102.9 |
| VAR-B6-GCC-O2 | S-100FDF18BA | 100FDF18BAE5457E… | negative | positive | FP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x105E: call rdi | 2309.6 |
| VAR-B6-MSVC-O2 | S-49912FB416 | 49912FB41609E306… | negative | negative | TN | failed conditions: D0-C2 | D0-C3 RVA 0x10CA: call rsi | 38.5 |
| VAR-P3-MSVC-O2 | S-ECDFF1066F | ECDFF1066F90F3D5… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x1150: call qword ptr [rsp + 0x78] | 147.6 |
| VAR-P1-GCC-O2 | S-F05446A569 | F05446A5690EA1B2… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x105E: call rdi | 2465.6 |
| VAR-P1-MSVC-O2 | S-0B6D9B0A45 | 0B6D9B0A45A5B3EB… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x1101: call qword ptr [rip + 0x1f09] | 102.9 |
| VAR-B6-GCC-O2 | S-100FDF18BA | 100FDF18BAE5457E… | negative | unknown | UNKNOWN | analysis_status=partial | — | 2309.6 |
| VAR-B6-MSVC-O2 | S-49912FB416 | 49912FB41609E306… | negative | negative | TN | failed conditions: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | — | 38.5 |
| VAR-P3-MSVC-O2 | S-ECDFF1066F | ECDFF1066F90F3D5… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x1101: call qword ptr [rip + 0x1f09] | 147.6 |
| VAR-P1-GCC-O2 | S-F05446A569 | F05446A5690EA1B2… | positive | unknown | UNKNOWN | analysis_status=partial | — | 2465.6 |

- Hai mẫu GCC `-O2` là `partial`: extractor vượt ngân sách ở các hàm runtime `__pformat_emit_float`, `__pformat_xint.isra.0`, nên static-only trả `unknown`. Đây là giới hạn công cụ, không phải kết luận âm tính.
- `VAR-B6-GCC-O2` là FP của D0. Toàn bộ 148 vòng giống hash nằm trong 6 hàm runtime MinGW, nhiều nhất là `__gdtoa` (60), `__mingw_pformat` (39); không có vòng nào trong `main`, `find_export_name` hay `resolve_by_name`. Mẫu này không được dùng để chỉnh rule.
- `VAR-P1-GCC-O2`: GCC inline resolver vào `main` (8 vòng giống hash ở đó). Extractor chỉ truy được tới AddressOfNames (`rel.export_names_enumerated` = `heuristic`), chưa có sự kiện con trỏ tên export. Nếu bỏ giới hạn ngân sách, mẫu này có nguy cơ thành FN. Giả thuyết về cách sửa chưa được kiểm tra.
- Với MSVC `/O2`, static-only xác minh đủ chuỗi ở P1 và P3. Hàm hash đã được inline ở: VAR-P1-MSVC-O2, VAR-P3-MSVC-O2.

## Hạn chế đã đo được của D0

- Điều kiện D0-C3 phân biệt yếu: ngay B1 đã có 3 lời gọi gián tiếp ngoài IAT, đến từ mã khởi động CRT.
- Quét tuyến tính tính cả mã mà luồng điều khiển không tới. Ở E1, extractor thấy 3 lời gọi gián tiếp tại 0x154F, 0x159E, 0x15AB mà Ghidra không disassemble; đây là khác biệt duy nhất trong `ghidra-crosscheck.csv`. Khi build E1, MSVC báo C4702 (mã không tới được) 6 lần (`evidence/TV2-shared/build/20261118-094956/E1.build.log`).
- E1: quan hệ resolve → dùng con trỏ ở mức `heuristic`, giá trị `false` ("indirect calls exist; none was linked to the resolved address"). Hằng hash đích của CreateFileW trong E1 là `0x6b96c610` (`RVA_000014CE  MOV EDX,0x6b96c610`); XOR với DJB2("CreateFileW") `0xeb96c610` cho `0x80000000`. Như vậy binary có đủ mã resolve nhưng không có lời gọi nào nối được với địa chỉ resolve. TV2 không chạy E1; log correctness hai batch của TV1 ghi E1 exit 10, không marker ở 6/6 lượt.

## Phân biệt nguồn lỗi

- Lỗi mẫu: không phát hiện trong phần phân tích tĩnh. Phiên này không chạy các binary.
- Lỗi công cụ: crash số dịch âm ở extractor 1.0.0 đã sửa ở 1.0.1; hai mẫu GCC vượt ngân sách vẫn còn.
- Thiếu dữ liệu: telemetry lifecycle của TV3 đã có trên 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` ở `adc3261` và `TV2` ở `20ac7fb`; PR #8 chưa vào `dev`), nhưng 39/39 lượt chưa đo API-resolution, gọi gián tiếp, module map và memory (`not_measured`), nên chưa đối chiếu được FP/FN với quan sát resolve lúc chạy (mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`). TV4 chấm cùng prediction và ra cùng FP/FN, xem `evidence/G3/TV2/G3-TV2-01/official-split-results.md`.
- Dự đoán sai: FP của D0 trên TV2C-B5.

## Dữ liệu gốc

- dev: `evidence/G2/TV2/G2-TV2-01/runs/R-20261118T031326Z-dev-1.0.1` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
- test: `evidence/G3/TV2/G3-TV2-01/runs/R-20261118T031327Z-test-1.0.1` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
- probe: `evidence/G3/TV2/G3-TV2-01/runs/R-20261118T031328Z-probe-1.0.1` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
