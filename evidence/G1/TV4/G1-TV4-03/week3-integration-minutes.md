# Biên bản tích hợp Tuần 3 (`G1-TV4-03`) – Hồ sơ chạy P1 và rà soát nhãn

- **Ngày lập:** 2026-12-11
- **Phụ trách:** TV4 (Kiểm tra chéo: TV3)
- **Phạm vi:** Ghép static (TV2), runtime trace (TV3) và execution/marker (TV1) cho mẫu nền `P1` (`S-0277D53B11`), đồng thời rà soát lại nhãn toàn bộ 13 mẫu trong `evaluation/ground-truth.csv`.

## 1. Đối chiếu SHA-256 mẫu nền `P1` (`S-0277D53B11`)

- **Binary chuẩn (Phương án A, build `20261118-094956`):** `artifacts/builds/tv1/20261118-094958-476/P1/P1.exe`
- **SHA-256 chuẩn trong `evaluation/manifest.csv`:** `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787`

| Nguồn | Thành viên | Tham chiếu gốc | SHA-256 quan sát | Khớp bộ chung? | Trạng thái ghép |
|---|---|---|---|---|---|
| Manifest & danh mục mẫu | TV4 | `evaluation/manifest.csv` | `0277D53B11...6787` | Có (chuẩn) | Đã đối chiếu |
| Execution & Marker (`20261209-091442-620-P1-1`) | TV1 | `origin/tv1@1aadb9d:...20261209-091442-620-P1-1/run-metadata.json` | `0277D53B11...6787` | **Khớp 100%** | `matched` (`exit_code=0`, marker `D08 LAB MARKER` hợp lệ) |
| Static Ghidra + D1 Input (`A-20261118T031327031692Z-0277D53B`) | TV2 | `origin/TV2@3c87301:evidence/G2/TV2/G2-TV2-03/d1-input-dev/S-0277D53B11.json` | `0277D53B11...6787` | **Khớp 100%** | `matched` (`analysis_status=ok`, đủ 6 bước chuỗi bằng chứng) |
| Runtime Procmon batch (`P1_20261206-050016-006`) | TV3 | `origin/tv3/g2-tv3-03@db2e0d2:evidence/G2/TV3/G2-TV3-03/dynamic-features.csv` | `76FB3C5E20...075F` (build `20261206-194137-497`) | **Lệch SHA-256** | `sha256_mismatch_rejected` (chặn ghép tự động) |
| Debugger x64dbg (`debug_pid=8356`) | TV3 | `origin/tv3/g2-tv3-03@db2e0d2:evidence/G2/TV3/G2-TV3-03/debug-reference.csv` | `binary_sha256_vm=not_verified`, host `B8C61E6461...57A4` | **Lệch SHA-256** | `sha256_mismatch_rejected` (chặn ghép tự động) |

### Kết luận ghép hồ sơ `20261209-091442-620-P1-1`
- Truy xuất từ `run_id = 20261209-091442-620-P1-1` bằng `scripts/build_run_profile.py lookup` trỏ chính xác về `S-0277D53B11` (`P1`), SHA-256 `0277D53B11...`, binary path, marker hợp lệ và toàn bộ 6 đặc trưng tĩnh từ TV2.
- Script tự động **từ chối ghép** trace/debugger cũ của TV3 do khác SHA-256, tránh lỗi trộn dữ liệu khác build. Trace TV3 cũ chỉ giữ ở mục `mismatched_references` để tham khảo phương pháp, không đưa vào luồng kết luận D1 cho `0277D53B11...`.

## 2. Rà soát nhãn 13 mẫu cùng nhóm (`evaluation/ground-truth.csv`)

Theo quy ước nghiệm thu (kế hoạch chung, trang 8): *nhãn phản ánh cơ chế có trong mẫu; `E1`/`E2` chứa cơ chế API hashing nhưng không đi tới hành vi mục tiêu (tạo marker), nên phải ghi riêng nhãn kỹ thuật và việc hành vi mục tiêu có chạy tới hay không.*

TV4 đã bổ sung 2 cột vào `evaluation/ground-truth.csv`:
- `target_behavior_reached`: `true` cho `B1–B6`, `P1–P5`; `false` cho `E1` (hash sai, thoát lỗi an toàn) và `E2` (dừng sớm trước khi gọi API marker).
- `evaluation_role`: `main` cho 11 mẫu tính metric chính (`B1–B6`, `P1–P5`); `diagnostic` cho `E1`, `E2` (đánh giá riêng, không trộn vào mẫu số metric chính).

| Role | `sample_id` | `label` | `technique` | `target_behavior_reached` | `evaluation_role` | Ghi chú rà soát |
|---|---|---|---|---|---|---|
| B1–B2 | `S-1B52E1BC5C`, `S-4332381DAC` | `negative` | `no_api_hashing` | `true` | `main` | Đã chốt đối chứng cơ bản & resolve theo tên |
| B3–B6 | `S-DAA4113A94`, `S-DCD2080F7D`, `S-EB8A4426E1`, `S-6E7DCBA2D1` | `negative` | `no_api_hashing` | `true` | `main` | Đối chứng do TV2 build (`pending_tv2_tv4_review` → rà chốt ở Tuần 4–5) |
| P1–P5 | `S-0277D53B11`, `S-C0A9BE62C1`, `S-9D9F49C84A`, `S-9750799FF7`, `S-0ABF1577D2` | `positive` | `api_hashing` | `true` | `main` | Đã xác nhận correctness trên bộ chung (TV1) |
| E1–E2 | `S-2916E4F9E8`, `S-F24E0C6E20` | `positive` | `api_hashing` | `false` | `diagnostic` | Có cơ chế resolver nhưng không ghi marker; tách riêng khỏi tập chấm chính |

## 3. Tồn đọng cần xử lý trước khi ghép D1 (Tuần 4–6)

1. **TV3:** Chạy lại collector/debugger trên đúng bộ binary chung `20261118-094956` (bắt đầu từ `P1` SHA `0277D53B11...`) để xuất `dynamic-features.csv` trùng SHA-256; khi có file mới, TV4 chỉ cần chạy lại `scripts/build_run_profile.py build` để chuyển `profile_complete` từ `false` sang `true`.
2. **TV2 + TV4:** Chốt review 4 mẫu đối chứng `B3–B6` và lập `evaluation/split.json` ở bước `G2-TV4-01`.

