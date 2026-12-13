# G1-TV4-03 – Ghép hồ sơ chạy P1 và rà soát nhãn Tuần 3

- **Người làm:** TV4
- **Tuần:** 3 (`G1-TV4-03`)
- **Nhánh:** `quyen-week3`
- **Công cụ / phiên bản:** Python `3.12.6` (standard library), Git
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Đã cập nhật đủ các điểm re-review của TV3 trên PR #15 (phân biệt `same_run_evidence` vs `same_binary_evidence`, chỉ chấp nhận PID nguyên dương `>= 1`, bắt buộc `collector_status=success` tường minh kể cả với debugger, kiểm tra whitelist enum chặt cho `d1_runtime_ready`, phân biệt `--marker-file` với `--marker-text`, `marker_sha256 = 73804B0F...F187` từ raw bytes gốc, và **11/11 unit tests** PASS).

## Đường dẫn minh chứng

- Schema hồ sơ chạy (`tv4-run-profile/1.1`): `schemas/run-profile.schema.json`
- Script ghép và truy xuất theo `run_id`: `scripts/build_run_profile.py`
- Unit test (2 positive + 9 negative tests): `scripts/test_build_run_profile.py`
- Hồ sơ chạy P1: `evidence/G1/TV4/G1-TV4-03/profiles/20261209-091442-620-P1-1.json`
- Biên bản tích hợp Tuần 3 & rà soát nhãn: `evidence/G1/TV4/G1-TV4-03/week3-integration-minutes.md`
- Bảng nhãn cập nhật tách `target_behavior_reached` và `evaluation_role`: `evaluation/ground-truth.csv`
- Danh mục minh chứng cập nhật: `evidence/evidence-index.csv`

## Lệnh và thao tác

Chạy toàn bộ 11 unit test (gồm 9 negative test):

```powershell
python -m unittest discover -s scripts -p "test_*.py" -v
```

Truy xuất binary, kết quả và minh chứng từ `run_id`:

```powershell
python scripts/build_run_profile.py lookup --profile-dir evidence/G1/TV4/G1-TV4-03/profiles --run-id 20261209-091442-620-P1-1
```

## Kết quả thực tế

- **Unit test:** `Ran 11 tests ... OK` (kiểm chứng đủ: ghép `same_run` hoàn chỉnh, chặn SHA lệch, tách `same_binary_only` khi khác `run_id`/PID hoặc PID không hợp lệ `0`/`-1`, từ chối khi `binary_sha256_vm` rỗng/unverified, chặn debugger thiếu `collector_status`, chặn static thiếu feature/lỗi, chặn collector lỗi/`not_measured`, chặn runtime status ngoài whitelist enum, chặn `--marker-text` không có file gốc, và chặn marker sai nội dung).
- **Hồ sơ P1 (`20261209-091442-620-P1-1`):**
  - `sample_id = S-0277D53B11`, `role = P1`, `sha256 = 0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787`.
  - `tv4_marker_verified = true` (`tv4_marker_file_content_and_sha256`, `marker_sha256 = 73804B0F305C0C9FCC5F938FF32DE550041FE685679023FBB637694C2CA8F187` tính trực tiếp trên raw bytes gốc của `marker.txt`).
  - `static_status = matched_complete` (đủ 6/6 đặc trưng tĩnh từ TV2).
  - `trace_status = same_binary_only` (liên kết 3 bản ghi TV3 `batch-03/04/05` cùng SHA-256 nhưng khác `run_id`/PID với lượt TV1 ngày 09/12; 2 bản ghi lịch sử build `20261206-*` giữ ở `mismatched_references`).
  - `same_binary_linked = true`, `same_run_linked = false`, `d1_evidence_complete = false`.
