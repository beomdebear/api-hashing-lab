# api-hashing-lab (Đồ án D08)

Tái hiện và phát hiện kỹ thuật **Dynamic API Resolution bằng API hashing** trên Windows x64 trong môi trường phòng lab cô lập.

> **Nguyên tắc an toàn & phạm vi:** API hashing là kỹ thuật che giấu tên API, **không** đồng nghĩa kết luận mã độc. Mọi mẫu PoC đều vô hại (chỉ tạo/ghi `D08 LAB MARKER` vào thư mục lab rồi đóng file). Chỉ chạy mẫu trong **Windows VM có snapshot/rollback và đã ngắt Internet**.

---

## 1. Cấu trúc kho lưu trữ

| Đường dẫn | Vai trò |
|---|---|
| `evaluation/manifest.csv` | Danh mục 13 binary chuẩn (Phương án A, build `20261118-094956`) và SHA-256. |
| `evaluation/ground-truth.csv` | Nhãn chuẩn (chỉ `evaluation/evaluate.py` được phép đọc). |
| `evaluation/split.json` | Chia tập chính thức (`dev`: 5, `test`: 6, `diagnostic`: 2). |
| `evaluation/evaluate.py` | Bộ chấm metric (Confusion matrix, Precision, Recall, F1, FPR, coverage). |
| `detectors/d1/d1_detector.py` | Bộ phát hiện D1 (`d1`, `static-only`, `dynamic-only`) độc lập với ground truth. |
| `configs/tv4/` | Cấu hình runner Tuần 2, cấu hình D1 và file khóa cấu hình Tuần 7. |
| `schemas/` | Schema JSON chuẩn cho `run-profile`, `prediction`. |
| `scripts/` | Runner chạy mẫu (`run-experiment.ps1`, `run-week2.ps1`), ghép hồ sơ (`build_run_profile.py`), đánh giá Tuần 8 (`run_week8_eval.py`), sinh SHA-256 khóa (`generate_freeze_manifest.py`). |
| `evidence/` | Toàn bộ minh chứng theo giai đoạn `G1`/`G2`/`G3` và danh mục `evidence/evidence-index.csv`. |
| `docs/` | Tổng quan, kiến trúc, tracker, hướng dẫn thực nghiệm, bản thảo báo cáo, kịch bản demo và dàn ý slide. |

---

## 2. Yêu cầu môi trường tái lập (VM sạch)

- **Hệ điều hành:** Windows 10/11 x64 trong VM có snapshot sạch, tắt mạng trước khi chạy mẫu.
- **Shell:** Windows PowerShell 5.1 (có sẵn) hoặc PowerShell 7+ (`pwsh`).
- **Python:** Python 3.10+ (chỉ dùng standard library cho toàn bộ script của TV4, không cần `pip install`).
- **Bộ binary chung:** Gói `tv2-binaries-20261118-094956.zip` (SHA-256: `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`) giải nén vào đúng các đường dẫn `binary_path` trong `evaluation/manifest.csv` (thư mục `artifacts/` không đưa lên Git).

---

## 3. Quy trình chạy và tái lập từng bước

### Bước 1: Kiểm thử tự động toàn bộ công cụ (chạy được ngay, không cần binary mẫu)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-week2-runner.ps1
python -m unittest discover -s scripts -p "test_*.py" -v
python -m unittest discover -s evaluation -p "test_*.py" -v
python -m unittest discover -s detectors/d1 -p "test_*.py" -v
```

### Bước 2: Chạy mẫu B1/B2 trong Windows VM cô lập (sau khi tắt mạng & giải nén ZIP)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-week2.ps1
```
Kết quả từng lượt lưu tại `artifacts/runs/tv4/week2/<run_id>/` gồm `run.json`, `stdout.log`, `stderr.log` và `marker.txt`.

### Bước 3: Truy xuất hồ sơ chạy P1 theo `run_id`
```powershell
python scripts/build_run_profile.py lookup --profile-dir evidence/G1/TV4/G1-TV4-03/profiles --run-id 20261209-091442-620-P1-1
```

### Bước 4: Chạy bộ phát hiện D1 và đánh giá bằng `evaluation/evaluate.py`
```powershell
python detectors/d1/d1_detector.py --manifest evaluation/manifest.csv --config configs/tv4/d1-config.json --static-dir <tv2_static_json_dir> --dynamic-csv <tv3_dynamic_csv> --out-dir artifacts/d1-run
python evaluation/evaluate.py --split test --predictions <predictions.csv> --out-dir artifacts/eval-test
```

---

## 4. Tài liệu và minh chứng chính

- [Tổng quan & quy ước mẫu](docs/overview.md) | [Sơ đồ kiến trúc](docs/architecture.md)
- [Hướng dẫn thực nghiệm](docs/experiment-guide.md) | [Tracker theo tuần](docs/task-tracker.csv)
- [Danh mục minh chứng tổng hợp](evidence/evidence-index.csv)
- [Kết quả đánh giá Tuần 8 & giới hạn](evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md)
- [Bản thảo báo cáo cuối kỳ](docs/final-report-draft.md) | [Kịch bản demo 10 phút](docs/demo-script-10min.md) | [Dàn ý slide](docs/presentation-slides-outline.md)
