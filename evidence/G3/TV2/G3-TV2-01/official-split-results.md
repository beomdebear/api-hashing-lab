# Kết quả theo nhãn và split chính thức của TV4

Detector, extractor và lock giữ nguyên (`configs/tv2/locks/rule-lock-1.0.1.json`, `lock OK` trước khi chạy). Chỉ đổi manifest và tệp nhãn mà evaluator đọc. Kết quả theo split tạm của TV2 ngày 18/11/2026 giữ nguyên trong `runs/` và trong `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.

## 1. Nguồn

| Tệp | Commit cuối | Nội dung dùng |
|---|---|---|
| `evaluation/split.json` | 7953377 | `approved_pre_d1_tuning`, phiên bản 1.0.0, ngày 2026-12-11 |
| `evaluation/ground-truth.csv` | 7953377 | 13/13 mẫu `label_status=approved`; E1, E2 `evaluation_role=diagnostic` |
| `evaluation/manifest.csv` | 2e04bbc | `record_status=proposed_control` ở TV2C-B3, TV2C-B4, TV2C-B5, TV2C-B6 |
| `configs/tv2/manifest-official-tv4.csv` | — | TV2 sinh ngày 11/12/2026 bằng `detectors/tv2/tv2manifest.py --official-from-tv4`: chỉ lấy sample ID, SHA-256, split, đường dẫn binary; không chép cột nhãn. Nguồn và SHA-256 ở `configs/tv2/manifest-official-tv4.source.json` |

## 2. So với đề xuất của TV2

- Nhãn: 13/13 mẫu trùng `configs/tv2/ground-truth-provisional.csv`.
- Split: tập dev và tập test chính thức giống đề xuất, trừ 2 mẫu chuyển nhóm: E1 từ `test` sang `diagnostic`, E2 từ `test` sang `diagnostic`.
- Quy tắc của TV4 trong `evaluation/split.json`: E1 và E2 chứa cơ chế resolver nhưng không đi tới hành vi ghi marker; tách riêng vào nhóm diagnostic, không trộn vào mẫu số metric chính của dev/test.
- Năm mẫu probe compiler chỉ có ở TV2 và không thuộc split của TV4. Kết quả probe vẫn là lượt ngày 18/11/2026.

## 3. Kết quả

| Tập | Detector | Số mẫu | Phân tích ok | TP | TN | FP | FN | Unknown | Precision | Recall | F1 | Trung vị ms | `metrics.json` median ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | d0 | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 41.5 | 41.5 |
| dev | static-only | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 41.5 | 41.5 |
| test | d0 | 6 | 6 | 4 | 1 | 1 | 0 | 0 | 0.8 | 1.0 | 0.8889 | 133.25 | 138.5 |
| test | static-only | 6 | 6 | 4 | 2 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 133.25 | 138.5 |
| diagnostic | d0 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 124.3 | 131.9 |
| diagnostic | static-only | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 124.3 | 131.9 |

Nhóm `diagnostic` báo riêng, không cộng vào metric chính của dev hay test. Thời gian là thời gian trích đặc trưng của lượt này, đo trên máy host.

Cột "Trung vị ms" là trung vị thông thường của thời gian trích đặc trưng từng mẫu, tính lại từ `per-sample.csv`: với số mẫu chẵn, lấy trung bình hai giá trị ở giữa. Cột "`metrics.json` median ms" chép nguyên trường `analysis_ms.median` của run; `detectors/tv2/tv2evaluate.py` tính trường này bằng `times[len(times) // 2]`, tức phần tử thứ ⌊n/2⌋+1 sau khi sắp xếp. Khi số mẫu chẵn, đó là giá trị giữa phía trên chứ không phải trung vị thông thường; khi số mẫu lẻ, hai cột bằng nhau. Các `metrics.json` đã lưu không bị sửa.

## 4. Từng mẫu của test và diagnostic

| Tập | Detector | Mẫu | Sample ID | SHA-256 | Nhãn TV4 | Kết luận | KQ | Lý do | Bằng chứng đầu | ms |
|---|---|---|---|---|---|---|---|---|---|---|
| test | D0 | P5 | S-0ABF1577D2 | 0ABF1577D295D3B1… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x15B1: call qword ptr [rsp + 0x68] | 128.0 |
| test | D0 | TV2C-B6 | S-6E7DCBA2D1 | 6E7DCBA2D1CAAA8E… | negative | negative | TN | failed conditions: D0-C2 | D0-C3 RVA 0x1046: call qword ptr [rsp + 0x70] | 54.1 |
| test | D0 | P4 | S-9750799FF7 | 9750799FF7B91A59… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x15B1: call qword ptr [rsp + 0x68] | 144.1 |
| test | D0 | P3 | S-9D9F49C84A | 9D9F49C84A60E629… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x15F1: call qword ptr [rsp + 0x68] | 144.5 |
| test | D0 | P2 | S-C0A9BE62C1 | C0A9BE62C1B2B7EF… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x15B1: call qword ptr [rsp + 0x68] | 138.5 |
| test | D0 | TV2C-B5 | S-EB8A4426E1 | EB8A4426E124E966… | negative | positive | FP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x1046: call qword ptr [rsp + 0x70] | 47.5 |
| test | STATIC-ONLY | P5 | S-0ABF1577D2 | 0ABF1577D295D3B1… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13B1: call qword ptr [rip + 0x1c59] | 128.0 |
| test | STATIC-ONLY | TV2C-B6 | S-6E7DCBA2D1 | 6E7DCBA2D1CAAA8E… | negative | negative | TN | failed conditions: SR-C2, SR-C3, SR-C4, SR-C5 | SR-C1 RVA 0x1153: mov eax, dword ptr [rcx + rax + 0x88] | 54.1 |
| test | STATIC-ONLY | P4 | S-9750799FF7 | 9750799FF7B91A59… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13B1: call qword ptr [rip + 0x1c59] | 144.1 |
| test | STATIC-ONLY | P3 | S-9D9F49C84A | 9D9F49C84A60E629… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13F1: call qword ptr [rip + 0x1c19] | 144.5 |
| test | STATIC-ONLY | P2 | S-C0A9BE62C1 | C0A9BE62C1B2B7EF… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13B1: call qword ptr [rip + 0x1c59] | 138.5 |
| test | STATIC-ONLY | TV2C-B5 | S-EB8A4426E1 | EB8A4426E124E966… | negative | negative | TN | failed conditions: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | — | 47.5 |
| diagnostic | D0 | E1 | S-2916E4F9E8 | 2916E4F9E886E863… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x154F: call qword ptr [rsp + 0x60] | 116.7 |
| diagnostic | D0 | E2 | S-F24E0C6E20 | F24E0C6E2066452C… | positive | positive | TP | all conditions passed: D0-C1, D0-C2, D0-C3 | D0-C3 RVA 0x15F7: call qword ptr [rsp + 0x68] | 131.9 |
| diagnostic | STATIC-ONLY | E1 | S-2916E4F9E8 | 2916E4F9E886E863… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13B1: call qword ptr [rip + 0x1c59] | 116.7 |
| diagnostic | STATIC-ONLY | E2 | S-F24E0C6E20 | F24E0C6E2066452C… | positive | positive | TP | all conditions passed: SR-C1, SR-C2, SR-C3, SR-C4, SR-C5 | SR-C5 RVA 0x13B1: call qword ptr [rip + 0x1c59] | 131.9 |

## 5. Kiểm lại

- Features: 13/13 mẫu có phần `features` và `analysis` giống hệt lượt 1.0.1 ngày 18/11/2026 (`R-20261118T031326Z-dev-1.0.1`, `R-20261118T031327Z-test-1.0.1`). Chỉ run ID, analysis ID và thời gian khác.
- Prediction: 26/26 cặp mẫu × detector giống kết luận và điều kiện.
- Bảng của TV4 ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`), đọc tại `5db1504` bằng `git show` (`5db1504:evidence/G2/TV4/G2-TV4-03/dev-eval/per-sample.csv`, `5db1504:evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv`, `5db1504:evidence/G3/TV4/G3-TV4-01/diagnostic-eval/per-sample.csv`) chấm prediction của TV2 theo cùng split: 26/26 kết quả TP/TN/FP/FN trùng. Cột `evidence_ref` của các dòng D0, static-only trỏ tới 3/3 run ở mục 6.
- Lỗi duy nhất trên test chính thức vẫn là FP của D0 ở TV2C-B5. Phân tích vị trí và nguyên nhân ở `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.

## 6. Dữ liệu gốc

- dev: `evidence/G2/TV2/G2-TV2-01/runs/R-20261211T135522Z-dev-1.0.1-tv4split` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
- test: `evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135522Z-test-1.0.1-tv4split` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
- diagnostic: `evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135524Z-diagnostic-1.0.1-tv4split` gồm `run.json`, `features/`, `predictions/`, `per-sample.csv`, `metrics.json`.
- Tái lập: `pwsh -NoProfile -File scripts/tv2-evaluate-all.ps1 -Splits 'dev,test,diagnostic' -Manifest configs/tv2/manifest-official-tv4.csv -Truth evaluation/ground-truth.csv -Tag tv4split`.
