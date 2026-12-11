# G2-TV4-01 – Evaluator, chốt nhãn B3–B6 và chia tập dev/test

- **Người làm:** TV4
- **Tuần:** 4–5 (`G2-TV4-01`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thành evaluator, `split.json`, cập nhật phê duyệt nhãn `B3–B6` theo quyết định nhóm ngày 07/12/2026 và kiểm chứng metric bằng bảng đáp án nhỏ (2/2 unit test PASS).

## Đường dẫn minh chứng

- Source evaluator: `evaluation/evaluate.py`
- Unit test kiểm tra metric bằng bảng đáp án nhỏ: `evaluation/test_evaluate.py`
- File chia tập chính thức: `evaluation/split.json`
- Lý do chia tập: `evidence/G2/TV4/G2-TV4-01/split-rationale.md`
- Bảng nhãn chính thức (chỉ evaluator đọc): `evaluation/ground-truth.csv`
- Danh mục mẫu: `evaluation/manifest.csv`

## Lệnh kiểm tra

```powershell
python -m unittest discover -s evaluation -p "test_*.py" -v
```

## Kết quả kiểm tra

- **Test 1 (`test_hand_calculated_confusion_matrix_and_metrics`):** Với bảng đáp án 5 mẫu (`TP=1, TN=1, FP=1, FN=1, analysis_failed=1`), evaluator tính đúng `Precision=0.5`, `Recall=0.5`, `F1=0.5`, `FPR=0.5`, `coverage=0.8`, và tách riêng mẫu `analysis_failed` (`predicted_binary=excluded`), không âm thầm tính negative.
- **Test 2 (`test_zero_denominator_returns_none_and_missing_not_counted_negative`):** Khi mẫu số bằng 0 (`TP=0, FP=0`), `precision` và `f1` trả `null` thay vì lỗi chia 0; 3 dòng thiếu prediction được đếm riêng vào `missing_prediction_count=3`.

