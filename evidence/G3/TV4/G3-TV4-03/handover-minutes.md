# Biên bản chốt gói bàn giao TV4 trước phiên review PR (`G3-TV4-03`)

- **Ngày lập:** 2026-12-11
- **Người lập:** TV4
- **Phạm vi:** Chốt toàn bộ mã nguồn, cấu hình, bộ test, kết quả đánh giá, tài liệu báo cáo và danh sách SHA-256 của TV4 (Giai đoạn 1–3) để mở Pull Request cho TV1, TV2, TV3 review trước khi hợp nhất vào nhánh `main`.

## 1. Xác nhận đồng bộ phiên bản
- Mọi kết quả đánh giá `dev` (`G2-TV4-03`) và `test`/`diagnostic` (`G3-TV4-01`) đều sử dụng đúng một phiên bản `evaluation/evaluate.py`, `evaluation/split.json`, `evaluation/ground-truth.csv` và `detectors/d1/d1_detector.py` khớp danh sách SHA-256 tại `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt`.
- Toàn bộ 9/9 unit test (`scripts/`, `evaluation/`, `detectors/d1/`) và 3/3 test runner PowerShell (`scripts/test-week2-runner.ps1`) đều PASS.

## 2. Các đầu việc còn mở cần phối hợp sau khi review PR
1. **Merge PR của TV1, TV2, TV3, TV4 vào `main`** và đối chiếu lại không xung đột đường dẫn.
2. **TV3:** Nộp `dynamic-features.csv` chạy lại trên bộ binary chung `20261118-094956` (trùng SHA-256) và thực hiện tái lập theo `README.md` trên VM sạch.
3. **Cả nhóm:** Chạy lại `scripts/run_week8_eval.py` khi có dữ liệu TV3 mới (không sửa rule), ghép ảnh minh chứng `[TV1]`/`[TV2]`/`[TV3]` vào `docs/final-report-draft.md`, quay video demo dự phòng và ghi SHA-256 file video vào biên bản nộp cuối.

