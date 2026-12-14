# G1-TV4-03 – Ghép hồ sơ chạy P1 và rà soát nhãn Tuần 3

- **Người làm:** TV4
- **Tuần:** 3 (`G1-TV4-03`)
- **Nhánh:** `quyen-week2` (hoặc tách nhánh `quyen-week3` khi commit)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library), Git
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Đã hoàn thiện schema hồ sơ chạy, công cụ ghép/truy xuất theo `run_id` (`build_run_profile.py`), unit test 2/2 PASS, hồ sơ P1 (`20261209-091442-620-P1-1.json`), biên bản tích hợp Tuần 3 và cập nhật `evaluation/ground-truth.csv`; ghi nhận rõ gap SHA-256 của trace TV3 để không ghép nhầm khác build.

## Đường dẫn minh chứng

- Schema hồ sơ chạy: `schemas/run-profile.schema.json`
- Script ghép và truy xuất theo `run_id`: `scripts/build_run_profile.py`
- Unit test kiểm chứng ghép đúng & chặn lệch SHA-256: `scripts/test_build_run_profile.py`
- Hồ sơ chạy P1: `evidence/G1/TV4/G1-TV4-03/profiles/20261209-091442-620-P1-1.json`
- Biên bản tích hợp Tuần 3 & rà soát nhãn: `evidence/G1/TV4/G1-TV4-03/week3-integration-minutes.md`
- Bảng nhãn cập nhật tách `target_behavior_reached` và `evaluation_role`: `evaluation/ground-truth.csv`
- Danh mục minh chứng cập nhật: `evidence/evidence-index.csv`

## Lệnh và thao tác

Chạy unit test:

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
```

Truy xuất binary, kết quả và minh chứng từ `run_id`:

```powershell
python scripts/build_run_profile.py lookup --profile-dir evidence/G1/TV4/G1-TV4-03/profiles --run-id 20261209-091442-620-P1-1
```

## Kết quả mong đợi

1. Từ `run_id` truy ra đúng `sample_id`, `role`, `sha256`, `binary_path`, kết quả marker và trạng thái bằng chứng tĩnh/động.
2. Nếu bất kỳ nguồn static hoặc runtime trace nào lệch SHA-256 so với `evaluation/manifest.csv`, công cụ tự động từ chối ghép vào trường `matched` và ghi rõ nguyên nhân vào `mismatched_references`.
3. `evaluation/ground-truth.csv` tách riêng nhãn kỹ thuật (`technique`) với việc hành vi mục tiêu có chạy tới hay không (`target_behavior_reached`) cho `E1`/`E2`.

## Kết quả thực tế

- **Unit test:** `Ran 2 tests ... OK` (xác nhận cả kịch bản ghép đủ 3 nguồn khớp SHA-256 lẫn kịch bản chặn trace lệch SHA-256).
- **Hồ sơ P1 (`20261209-091442-620-P1-1`):**
  - `sample_id = S-0277D53B11`, `role = P1`, `sha256 = 0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787`.
  - `marker_verified = true` (khớp TV1 `origin/tv1@1aadb9d`).
  - `static_status = matched` (khớp TV2 `origin/TV2@3c87301`, `analysis_id = A-20261118T031327031692Z-0277D53B`).
  - `trace_status = sha256_mismatch_rejected` (2 bản ghi hiện có của TV3 thuộc build `20261206-*` có SHA khác nên bị chặn tự động, chờ TV3 thu lại trên bộ chung `20261118-094956`).

