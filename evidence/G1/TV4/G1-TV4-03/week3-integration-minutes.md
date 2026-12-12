# Biên bản tích hợp Tuần 3 (`G1-TV4-03`) – Hồ sơ chạy P1 và rà soát nhãn

- **Ngày lập / cập nhật:** 2026-12-12 (cập nhật sau review TV3 trên PR #15 và dữ liệu mới của TV3 ở PR #7/#8)
- **Phụ trách:** TV4 (Kiểm tra chéo: TV3)
- **Phạm vi:** Ghép static (TV2), runtime trace (TV3) và execution/marker (TV1) cho mẫu nền `P1` (`S-0277D53B11`), phân biệt rõ phạm vi liên kết `same_run_evidence` vs `same_binary_evidence`, đồng thời rà soát lại nhãn toàn bộ 13 mẫu trong `evaluation/ground-truth.csv`.

## 1. Đối chiếu SHA-256 và phạm vi liên kết mẫu nền `P1` (`S-0277D53B11`)

- **Binary chuẩn (Phương án A, build `20261118-094956`):** `artifacts/builds/tv1/20261118-094958-476/P1/P1.exe`
- **SHA-256 chuẩn trong `evaluation/manifest.csv`:** `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787`

| Nguồn | Thành viên | Tham chiếu gốc | SHA-256 quan sát | Phạm vi liên kết | Trạng thái chất lượng |
|---|---|---|---|---|---|
| Manifest | TV4 | `evaluation/manifest.csv` | `0277D53B11...6787` | Chuẩn đối chiếu | Hợp lệ |
| Execution & Marker (`20261209-091442-620-P1-1`, PID `12524`) | TV1 | `origin/tv1@5e09c88:...20261209-091442-620-P1-1/run-metadata.json` + `marker.txt` | `0277D53B11...6787` | Lượt chạy gốc (`2026-12-09`) | `tv4_marker_verified=true` (TV4 tự đối chiếu nội dung `D08 LAB MARKER` và SHA-256 từ `marker.txt`) |
| Static Ghidra + D1 Input (`A-20261118T031327031692Z-0277D53B`) | TV2 | `origin/TV2@5e663f8:evidence/G2/TV2/G2-TV2-03/d1-input-dev/S-0277D53B11.json` | `0277D53B11...6787` | `same_binary` | `matched_complete` (`analysis_status=ok`, đủ 6/6 trường chuỗi quan hệ) |
| Runtime Procmon bộ chung (`batch-03/04/05`, `P1_20261211-*`, PID `7252/8632/9828`) | TV3 | `origin/tv3/g2-tv3-03@46634a2:evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv` | `0277D53B11...6787` (3/3 lượt khớp manifest) | **`same_binary_evidence`** (khác `run_id`/`pid` ngày 11/12 vs TV1 ngày 09/12) | `collector_status=success`, nhưng `api_resolution_status=not_measured` & `memory_snapshot_status=not_measured` → `d1_runtime_ready=false` |
| Runtime Procmon cũ (`P1_20261206-050016-006`) | TV3 | `origin/tv3/g2-tv3-03@46634a2:evidence/G2/TV3/G2-TV3-03/dynamic-features.csv` | `76FB3C5E20...075F` (build `20261206-194137-497`) | `mismatched_references` | `sha256_mismatch_rejected` (chặn ghép tự động) |
| Debugger x64dbg cũ (`debug_pid=8356`) | TV3 | `origin/tv3/g2-tv3-03@46634a2:evidence/G2/TV3/G2-TV3-03/debug-reference.csv` | `binary_sha256_vm=not_verified`, host `B8C61E6461...57A4` | `mismatched_references` | `vm_sha256_unverified` (chặn ghép tự động) |

### Kết luận ghép hồ sơ `20261209-091442-620-P1-1`
- Truy xuất bằng `scripts/build_run_profile.py lookup --run-id 20261209-091442-620-P1-1` trỏ chính xác về `S-0277D53B11` (`P1`), SHA-256 `0277D53B11...`, binary path, marker đã được TV4 xác minh độc lập và đủ 6/6 đặc trưng tĩnh từ TV2.
- 3 bản ghi TV3 mới trên bộ binary chung (`dynamic-features-tv2-common-13.csv`) được liên kết minh bạch ở mức **`same_binary_evidence`** (`same_binary_linked=true`, `same_run_linked=false`), không khẳng định là cùng lượt capture ngày 09/12 với TV1.
- Do `api_resolution_status` và `memory_snapshot_status` của TV3 vẫn ở trạng thái `not_measured`, hồ sơ giữ nguyên **`d1_evidence_complete=false`** và **`profile_complete=false`** (chưa coi dữ liệu lifecycle là bằng chứng D1 đầy đủ).

## 2. Rà soát nhãn 13 mẫu cùng nhóm (`evaluation/ground-truth.csv`)

Theo quy ước nghiệm thu (kế hoạch chung, trang 8), TV4 tách riêng:
- `target_behavior_reached`: `true` cho `B1–B6`, `P1–P5`; `false` cho `E1` (hash sai) và `E2` (dừng sớm trước API marker).
- `evaluation_role`: `main` cho 11 mẫu tính metric chính (`B1–B6`, `P1–P5`); `diagnostic` cho `E1`, `E2`.

| Role | `sample_id` | `label` | `technique` | `target_behavior_reached` | `evaluation_role` |
|---|---|---|---|---|---|
| B1–B2 | `S-1B52E1BC5C`, `S-4332381DAC` | `negative` | `no_api_hashing` | `true` | `main` |
| B3–B6 | `S-DAA4113A94`, `S-DCD2080F7D`, `S-EB8A4426E1`, `S-6E7DCBA2D1` | `negative` | `no_api_hashing` | `true` | `main` |
| P1–P5 | `S-0277D53B11`, `S-C0A9BE62C1`, `S-9D9F49C84A`, `S-9750799FF7`, `S-0ABF1577D2` | `positive` | `api_hashing` | `true` | `main` |
| E1–E2 | `S-2916E4F9E8`, `S-F24E0C6E20` | `positive` | `api_hashing` | `false` | `diagnostic` |
