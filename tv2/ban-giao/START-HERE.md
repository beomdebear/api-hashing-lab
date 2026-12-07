# START HERE — TV2 API Hashing Lab

- Cập nhật: 2026-12-07T08:52:33+07:00
- Dự án: API Hashing Lab. Phạm vi: 9 task TV2 (G1, G2, G3).
- Prompt: `prompt-claude/PROMPT-CLAUDE-TV2.md`. PDF: `prompt-claude/API-Hashing.pdf`.
- Tài liệu theo task: `tv2/README.md`. Đặc tả: `tv2/EXECUTION-SPEC.md`. Tracker: `tv2/TASK-TRACKER.md`.
- Nhánh `TV2`. Xem commit hiện tại bằng `git log -1`. Commit chứa đúng rule lock 1.0.1 là `1befa67`.
- Báo cáo hợp lệ mới nhất: [07-12-2026_08-52.md](07-12-2026_08-52.md) (ghi nhận quyết định chung của nhóm).

## Thứ tự đọc

1. `CLAUDE.md`
2. `tv2/EXECUTION-SPEC.md`, rồi tính lại SHA-256 của PDF để so
3. Báo cáo mới nhất ở trên
4. `tv2/TASK-TRACKER.md`
5. `git status` và `artifacts/tools/venv/Scripts/python.exe detectors/tv2/tv2freeze.py verify configs/tv2/locks/rule-lock-1.0.1.json`

## Tình trạng

- **Đã có và đã kiểm tra:** sơ đồ và ghi chú PE, phân tích Ghidra headless 13 mẫu, chuỗi bằng chứng P1, D0, static-only, features, lock 1.0.1 và commit chứa đúng lock, kết quả dev/test/probe, phân tích lỗi, review TV1.
- **Chưa task nào đạt đủ nghiệm thu.** G1-TV2-01 và G3-TV2-03 còn chờ phản hồi của TV1. Bảy task còn lại bị chặn ở ảnh GUI, D1, mốc tuần 7 hoặc xác nhận của TV4.
- **Gộp nhánh 30/11/2026:** `TV2` đã chứa `origin/dev` (`8078f69`) và `origin/tv3/g1-tv3-02` (`d40ebf3`); đã push tại `eff5b8d`. Tệp của TV1/TV3 đã về đúng bản gốc. Ngày 07/12/2026 gộp thêm `origin/tv3/g1-tv3-02`, `g1-tv3-03`, `g2-tv3-01`, `g2-tv3-02`, `g2-tv3-03`; nhánh `TV2` chứa mọi commit trên remote tại thời điểm đó.
- **Bộ binary chung (07/12/2026):** TV1 chọn phương án A (dùng build `20261118-094956` của TV2), xem `evidence/TV2-shared/team/2026-12-07-tv1-chon-phuong-an-A.md`. Người dùng báo cả nhóm đồng ý (bộ binary, nhãn, split, B3–B6, D1 do TV4, định nghĩa static-only), xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`; chưa lưu tin gốc của TV3, TV4. Gói gửi nhóm ở `artifacts/handoff/tv2-binaries-20261118-094956.zip`, không có trong Git.
- **Trở ngại:** lệnh tự mở GUI Ghidra bị từ chối; chưa có D1.

## Bước tiếp tục chính xác

`tv2/G3-TV2-03/tv1-review.md` đã cập nhật theo `c6c7a7a` của TV1 (R1–R13). Chờ thành viên TV2 quyết định phê duyệt G1-TV1-02, G1-TV1-03 và gửi TV1.

Việc chờ ảnh GUI:

- Task: G1-TV2-02.04, G1-TV2-03.03, G2-TV2-01.03, G2-TV2-02.03, G3-TV2-01.03.
- Đầu vào: ảnh do người dùng tạo bằng `scripts/tv2-capture-gui.ps1`.
- Hành động: kiểm tra ảnh theo bảng trong `tv2/HUONG-DAN-CHUP-ANH.md`, cập nhật `detectors/tv2/tv2tasks.py`, chạy `detectors/tv2/tv2report.py --docs-only` và `detectors/tv2/tv2linkcheck.py`.
- Xong khi: `evidence/G3/TV2/G3-TV2-03/final-check.md` báo thiếu 0 ảnh và 0 lỗi.

## Việc cần người dùng

Xem `tv2/HUONG-DAN-CHUP-ANH.md`: chụp ảnh GUI, lấy xác nhận từ TV1, TV4 và nhóm.

## Lưu ý Git và tệp cần bảo toàn

- Không reset, clean, stash hoặc đổi nhánh. Không commit hoặc push khi chưa được yêu cầu.
- Trước khi commit, kiểm tra `git diff --stat` để không đưa thay đổi CRLF vào tệp của thành viên khác.
- Không chạy `scripts/tv1-generate-hashes.py`.
- Không sửa tệp thuộc lock 1.0.1 nếu không tạo phiên bản mới. Giữ nguyên các thư mục `runs/`.
- `artifacts/` không vào Git nhưng đang chứa binary, project Ghidra và công cụ. Đừng xóa nếu chưa có bản thay thế.
