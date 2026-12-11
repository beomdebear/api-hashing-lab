# START HERE — TV2 API Hashing Lab

- Cập nhật: 2026-12-11T20:20:07+07:00
- Dự án: API Hashing Lab. Phạm vi: 9 task TV2 (G1, G2, G3).
- Prompt: `prompt-claude/PROMPT-CLAUDE-TV2.md`. PDF: `prompt-claude/API-Hashing.pdf`.
- Tài liệu theo task: `tv2/README.md`. Đặc tả: `tv2/EXECUTION-SPEC.md`. Tracker: `tv2/TASK-TRACKER.md`.
- Nhánh `TV2`. Xem commit hiện tại bằng `git log -1`. Commit chứa đúng rule lock 1.0.1 là `1befa67`.
- Báo cáo hợp lệ mới nhất: [11-12-2026_20-20.md](11-12-2026_20-20.md) (commit và push `TV2` lên `origin/TV2`). Trước đó: [11-12-2026_20-14.md](11-12-2026_20-14.md) (review PR TV1 `1aadb9d`: correctness bộ chung khớp, R8/R9 còn chờ quyết định), [11-12-2026_20-02.md](11-12-2026_20-02.md) (gộp mọi nhánh remote vào `TV2`), [08-12-2026_13-00.md](08-12-2026_13-00.md) (đồng bộ 12 nhánh, rà tiến độ và các phụ thuộc TV2), [07-12-2026_13-33.md](07-12-2026_13-33.md) (review TV1 và kiểm gói binary), [07-12-2026_13-10.md](07-12-2026_13-10.md) (gộp nhánh), [07-12-2026_09-35.md](07-12-2026_09-35.md) (hướng dẫn Word chụp ảnh).

## Thứ tự đọc

1. `CLAUDE.md`
2. `tv2/EXECUTION-SPEC.md`, rồi tính lại SHA-256 của PDF để so
3. Báo cáo mới nhất ở trên
4. `tv2/TASK-TRACKER.md`
5. `git status` và `artifacts/tools/venv/Scripts/python.exe detectors/tv2/tv2freeze.py verify configs/tv2/locks/rule-lock-1.0.1.json`

## Tình trạng

- **Đã có và đã kiểm tra:** sơ đồ và ghi chú PE, phân tích Ghidra headless 13 mẫu, chuỗi bằng chứng P1, D0, static-only, features, lock 1.0.1 và commit chứa đúng lock, kết quả dev/test/probe, phân tích lỗi, review TV1.
- **Đã kiểm chứng 22/31 bước (71,0%) và 0/9 task lớn đủ nghiệm thu.** G1-TV2-01 chờ TV1 xác nhận dấu hiệu trên byte bộ chung (đã đồng ý ở mức nguồn; TV1 đã nhận gói nhưng chưa xác nhận dấu hiệu). G3-TV2-03 chờ thành viên TV2 duyệt và gửi review `1aadb9d`. Bảy task còn lại bị chặn ở ảnh GUI, D1, mốc tuần 7 hoặc xác nhận của TV4.
- **Đồng bộ 08/12/2026:** 12/12 nhánh local khớp trực tiếp `origin`. Checkout là `TV2` tại `3c87301`. Nhánh mới `quyen-week1` (`31e2d42`) ghi 13 SHA-256 trùng hồ sơ TV2, B3–B6 còn đề xuất, E1/E2 xếp nhóm `diagnostic` và mốc khóa tuần 7 dự kiến ngày 11/12/2026. Bảng dynamic ở `0489234` của TV3 có 0/9 SHA-256 khớp bộ chung. Xem báo cáo mới nhất để biết các đầu vào D1 còn thiếu.
- **Gộp nhánh 11/12/2026:** `TV2` từ `3c87301` lên `1f302fe` qua 7 merge sạch: `origin/tv1` `1aadb9d`, 5 nhánh `tv3/*`, `origin/quyen-g3` `e667523` (chứa cả `quyen-week1..3`, `quyen-g2`). Không đụng vùng TV2, `lock OK`. Lúc 20:20 cùng ngày đã commit mọi thay đổi TV2 còn chờ và push lên `origin/TV2`. `AGENTS.md` vẫn không commit. Correctness bộ chung của TV1 đã kiểm lúc 20:14 cùng ngày. D1 và freeze tuần 7 của TV4, các commit TV3 ngày 11/12 chưa kiểm.
- **Gộp nhánh 30/11/2026:** `TV2` đã chứa `origin/dev` (`8078f69`) và `origin/tv3/g1-tv3-02` (`d40ebf3`); đã push tại `eff5b8d`. Tệp của TV1/TV3 đã về đúng bản gốc. Ngày 07/12/2026 gộp thêm `origin/tv3/g1-tv3-02`, `g1-tv3-03`, `g2-tv3-01`, `g2-tv3-02`, `g2-tv3-03`. Lúc 13:10 ngày 07/12/2026 gộp tiếp `origin/tv1` `e4ded37` (merge `e763f65`) và `origin/main` (merge `3c87301`), không có conflict. Nhánh `TV2` chứa mọi commit trên remote tại thời điểm đó và đã push lên `origin/TV2` (`4e2fa6a..3c87301`). Hai nhánh local `main`, `tv1` đã lên bằng remote.
- **Bộ binary chung (07/12/2026):** TV1 chọn phương án A (dùng build `20261118-094956` của TV2), xem `evidence/TV2-shared/team/2026-12-07-tv1-chon-phuong-an-A.md`. Người dùng báo cả nhóm đồng ý (bộ binary, nhãn, split, B3–B6, D1 do TV4, định nghĩa static-only), xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`; chưa lưu tin gốc của TV3, TV4. Gói gửi nhóm ở `artifacts/handoff/tv2-binaries-20261118-094956.zip`, không có trong Git; kiểm lại ngày 07/12/2026, đủ mọi thứ TV1 xin. TV1 xin gói và báo đã phản hồi review: `evidence/TV2-shared/team/2026-12-07-tv1-xin-goi-va-phan-hoi-review.md`.
- **Trở ngại:** lệnh tự mở GUI Ghidra bị từ chối; D1 của TV4 đã gộp vào `TV2` ngày 11/12/2026 nhưng TV2 chưa kiểm. TV3 đổi cấu trúc `evidence/G1/TV3/` ở `e2e423b`; `tv2report.py` đã sửa để đọc SHA-256 TV3 từ `G1-TV3-02/README.md`.

## Bước tiếp tục chính xác

`tv2/G3-TV2-03/tv1-review.md` đã cập nhật theo `1aadb9d`: batch `20261209-091442-620` (27 lượt, 103 tệp log, 13 SHA-256, nguồn) khớp hết; R14, R15 đã sửa ở `cdca089`. Đề xuất của AI: đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 (preflight ghi VM còn mạng, chưa có snapshot), G1-TV1-02 và G1-TV1-03 chưa phê duyệt. Đã commit và push.

- Chờ người dùng: quyết định R8, ngoại lệ R9, phê duyệt G1-TV1-02, G1-TV1-03; gửi phản hồi cho TV1 trên PR #11 (chọn Comment, không Approve). Khi có quyết định: lưu biên bản vào `evidence/TV2-shared/team/`, đổi cột "Đề xuất" trong `tv1_review()` thành quyết định, sinh lại tài liệu.
- Khi TV1 chạy lại batch có snapshot và ngắt mạng: đổi `TV1_BATCH`, `TV1_COMMIT` trong `detectors/tv2/tv2report.py`, chạy `--docs-only` và `tv2linkcheck.py`, đọc diff, kiểm thêm ảnh snapshot và trạng thái mạng. `tv1_claims()` và `tv1_batch()` đọc tệp TV1 hiện tại, nên sinh lại là tính lại kết luận review.
- TV4 đã có D1 (`detectors/d1/`) và freeze tuần 7 (`configs/tv4/experiment-freeze-week7.json`), chưa kiểm. Mục 7 của `tv2/G3-TV2-02/static-detector-report.md` vẫn ghi D1 chưa có kết quả.

Việc chờ ảnh GUI:

- Task: G1-TV2-02.04, G1-TV2-03.03, G2-TV2-01.03, G2-TV2-02.03, G3-TV2-01.03.
- Đầu vào: ảnh do người dùng tạo bằng `scripts/tv2-capture-gui.ps1`.
- Hành động: kiểm tra ảnh theo bảng trong `tv2/HUONG-DAN-CHUP-ANH.md`, cập nhật `detectors/tv2/tv2tasks.py`, chạy `detectors/tv2/tv2report.py --docs-only` và `detectors/tv2/tv2linkcheck.py`.
- Xong khi: `evidence/G3/TV2/G3-TV2-03/final-check.md` báo thiếu 0 ảnh và 0 lỗi.

## Việc cần người dùng

Xem `tv2/HUONG-DAN-CHUP-ANH.md` và bản chi tiết `tv2/HUONG-DAN-CHUP-ANH.docx`: chụp ảnh GUI, lấy xác nhận từ TV1, TV4 và nhóm.

## Lưu ý Git và tệp cần bảo toàn

- Không reset, clean, stash hoặc đổi nhánh. Không commit hoặc push khi chưa được yêu cầu.
- Trước khi commit, kiểm tra `git diff --stat` để không đưa thay đổi CRLF vào tệp của thành viên khác.
- Không chạy `scripts/tv1-generate-hashes.py`.
- Không sửa tệp thuộc lock 1.0.1 nếu không tạo phiên bản mới. Giữ nguyên các thư mục `runs/`.
- `artifacts/` không vào Git nhưng đang chứa binary, project Ghidra và công cụ. Đừng xóa nếu chưa có bản thay thế.
