# START HERE — TV2 API Hashing Lab

- Cập nhật: 2026-12-12T07:56:00+07:00
- Dự án: API Hashing Lab. Phạm vi: 9 task TV2 (G1, G2, G3).
- Prompt: `prompt-claude/PROMPT-CLAUDE-TV2.md`. PDF: `prompt-claude/API-Hashing.pdf`.
- Tài liệu theo task: `tv2/README.md`. Đặc tả: `tv2/EXECUTION-SPEC.md`. Tracker: `tv2/TASK-TRACKER.md`.
- Nhánh `TV2`. Xem commit hiện tại bằng `git log -1`. Commit chứa đúng rule lock 1.0.1 là `1befa67`.
- Báo cáo hợp lệ mới nhất: [12-12-2026_07-55.md](12-12-2026_07-55.md) (sửa bản Word; commit `7b2471c` và push `TV2`; chuẩn bị PR `TV2` → `dev` bằng link điền sẵn, reviewer TV4/TV1/TV3, **chưa xác nhận PR đã tạo**). Trước đó: [12-12-2026_07-45.md](12-12-2026_07-45.md) (người dùng chụp đủ 22 ảnh GUI lúc 07:32–07:34; TV2 đã mở và kiểm cả 22 ảnh theo phiếu, ghi vào năm tệp `gui-images.md`; link checker 0 lỗi, 0 ảnh thiếu; 29/31 bước; bản Word chưa cập nhật vì đang mở; **chưa commit**). Trước đó: [11-12-2026_22-53.md](11-12-2026_22-53.md) (lần chạy GUI thứ hai mở được P1 trong CodeBrowser, dừng ở `setSize(int,JDouble)` khi vẽ ảnh Imports; đã sửa, kiểm phần vẽ bảng và lưu ảnh bằng probe headless; chưa có ảnh GUI; bản Word cập nhật đã vào repo; **chưa commit**). Trước đó: [11-12-2026_22-45.md](11-12-2026_22-45.md) (lần chạy GUI đầu dừng ở `Class ghidra.framework.main.AppInfo is not found`; đã sửa script chụp; **chưa commit**), [11-12-2026_21-32.md](11-12-2026_21-32.md) (hướng dẫn Word chụp ảnh bản 2, 23 trang, 22 phiếu ảnh; script chụp vẽ tối đa 150 dòng Defined Strings; **chưa commit**), [11-12-2026_21-24.md](11-12-2026_21-24.md) (TV2 đóng R9 với giới hạn, phê duyệt G1-TV1-02, G1-TV1-03; **chưa commit**), [11-12-2026_21-19.md](11-12-2026_21-19.md) (biên bản review PR #11, review R9 theo `d63711f`, `origin/dev` lên bằng `main`), [11-12-2026_21-07.md](11-12-2026_21-07.md) (gộp `origin/tv1` `d63711f` vào `TV2` tại `5715cc9`; chưa push), [11-12-2026_21-03.md](11-12-2026_21-03.md) (chấm lại theo split chính thức của TV4, đối chiếu D1, kiểm TV3; **chưa commit**), [11-12-2026_20-20.md](11-12-2026_20-20.md) (commit và push `TV2` lên `origin/TV2`), [11-12-2026_20-14.md](11-12-2026_20-14.md) (review PR TV1 `1aadb9d`: correctness bộ chung khớp, R8/R9 còn chờ quyết định), [11-12-2026_20-02.md](11-12-2026_20-02.md) (gộp mọi nhánh remote vào `TV2`), [08-12-2026_13-00.md](08-12-2026_13-00.md) (đồng bộ 12 nhánh, rà tiến độ và các phụ thuộc TV2), [07-12-2026_13-33.md](07-12-2026_13-33.md) (review TV1 và kiểm gói binary), [07-12-2026_13-10.md](07-12-2026_13-10.md) (gộp nhánh), [07-12-2026_09-35.md](07-12-2026_09-35.md) (hướng dẫn Word chụp ảnh).

## Thứ tự đọc

1. `CLAUDE.md`
2. `tv2/EXECUTION-SPEC.md`, rồi tính lại SHA-256 của PDF để so
3. Báo cáo mới nhất ở trên
4. `tv2/TASK-TRACKER.md`
5. `git status` và `artifacts/tools/venv/Scripts/python.exe detectors/tv2/tv2freeze.py verify configs/tv2/locks/rule-lock-1.0.1.json`

## Tình trạng

- **Đã có và đã kiểm tra:** 22 ảnh GUI Ghidra (chụp 12/12/2026, kiểm từng ảnh, `GUI_SEEN` trong `detectors/tv2/tv2report.py` giữ SHA-256 ảnh đã đọc), sơ đồ và ghi chú PE, phân tích Ghidra headless 13 mẫu, chuỗi bằng chứng P1, D0, static-only, features, lock 1.0.1 và commit chứa đúng lock, kết quả dev/test/probe theo split tạm (18/11) và dev/test/diagnostic theo split chính thức của TV4 (11/12), phân tích lỗi, review TV1, bản ghi D1 cho cả ba tập, đối chiếu D1 của TV4.
- **Đã kiểm chứng 29/31 bước (93,5%) và 6/9 task lớn đủ nghiệm thu (G1-TV2-01, G1-TV2-02, G1-TV2-03, G2-TV2-01, G2-TV2-03, G3-TV2-01).** G2-TV2-02 còn chờ TV4 xác nhận B3–B6; G3-TV2-02 còn chờ D1 có kết luận (cần telemetry TV3 khớp SHA-256); G3-TV2-03 đã chạy kiểm tra cuối (0 lỗi, 0 ảnh thiếu) nhưng còn chờ báo cáo static hoàn chỉnh và chưa đối chiếu tài liệu TV4.
- **Đồng bộ 08/12/2026:** 12/12 nhánh local khớp trực tiếp `origin`. Checkout là `TV2` tại `3c87301`. Nhánh mới `quyen-week1` (`31e2d42`) ghi 13 SHA-256 trùng hồ sơ TV2, B3–B6 còn đề xuất, E1/E2 xếp nhóm `diagnostic` và mốc khóa tuần 7 dự kiến ngày 11/12/2026. Bảng dynamic ở `0489234` của TV3 có 0/9 SHA-256 khớp bộ chung. Xem báo cáo mới nhất để biết các đầu vào D1 còn thiếu.
- **Chốt R9 11/12/2026 (21:24):** người dùng đồng ý đề xuất: đóng R9 với giới hạn (batch `20261211-203259-830`), phê duyệt G1-TV1-02, phê duyệt G1-TV1-03 với giới hạn R8. Biên bản `evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`. Đã đăng trên PR #11: review `6300280977` lúc 21:23:06, nội dung khớp biên bản. Khi fetch thấy: `origin/tv1` `5e09c88` (chỉ sửa câu chữ), `origin/dev` `5de9ba6` (PR #12), TV3 `b8fd431`, `82b0509` có 39 lượt trên bộ chung; chưa gộp.
- **Review R9 11/12/2026 (21:19):** biên bản review PR #11 (nguyên văn, lấy qua GitHub API) ở `evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`: đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch 09/12, R14/R15 đã xử lý. `tv1-review.md` theo `d63711f`: hai batch đều khớp; chín ảnh R9 khớp SHA-256 và đã đọc; snapshot và adapter ngắt trước batch; không có minh chứng mạng lúc chạy; chín mẫu không import DLL mạng. Đề xuất của AI: đóng R9 với giới hạn, rồi phê duyệt G1-TV1-02, G1-TV1-03 (kèm giới hạn R8). TV1 đồng ý checklist trong phạm vi tài liệu TV2, nên G1-TV2-01.04 hoàn thành. `origin/dev` đã fast-forward lên `d55a18e` (bằng `main`).
- **Gộp TV1 11/12/2026 (21:07):** merge `5715cc9` đưa `d63711f` của TV1 vào `TV2`: 133 tệp TV1, không conflict, không đụng thay đổi chưa commit. Có gói R9 (batch `20261211-203259-830`, 27/27 PASS, 9 ảnh snapshot và mạng; TV1 tự ghi thiếu bằng chứng mạng lúc chạy), bản TV1 đối chiếu checklist TV2 (`evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md`), và `docs/TV1-REVIEW-RESPONSE.md` ghi TV2 đã gửi review PR #11 (đóng R8 với giới hạn, chưa chấp thuận ngoại lệ R9). Chưa review các nội dung này.
- **Split chính thức 11/12/2026 (21:03):** TV4 công bố `evaluation/split.json`, `evaluation/ground-truth.csv`. Nhãn trùng 13/13; chỉ E1, E2 chuyển sang `diagnostic`. TV2 chạy lại với lock 1.0.1 (run `-tv4split`, manifest `configs/tv2/manifest-official-tv4.csv`): test D0 P=0,8 R=1,0 (FP TV2C-B5), static-only 1,0/1,0. Features 13/13 và prediction 26/26 giống lượt 18/11; 26/26 kết quả trùng bảng TV4. Báo cáo static dùng lượt này. D1 của TV4 trả `analysis_failed` 13/13; TV2 đã giao thêm `d1-input-test/`, `d1-input-diagnostic/`. Freeze tuần 7: 7/11 hash tệp không khớp nội dung đã commit. TV3: 8 commit ngày 11/12, 0 SHA-256 trùng bộ chung. Chi tiết: `evidence/G3/TV2/G3-TV2-01/official-split-results.md`, `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`.
- **Gộp nhánh 11/12/2026:** `TV2` từ `3c87301` lên `1f302fe` qua 7 merge sạch: `origin/tv1` `1aadb9d`, 5 nhánh `tv3/*`, `origin/quyen-g3` `e667523` (chứa cả `quyen-week1..3`, `quyen-g2`). Không đụng vùng TV2, `lock OK`. Lúc 20:20 cùng ngày đã commit mọi thay đổi TV2 còn chờ và push lên `origin/TV2`. `AGENTS.md` vẫn không commit. Correctness bộ chung của TV1 đã kiểm lúc 20:14 cùng ngày. D1, freeze tuần 7 của TV4 và các commit TV3 ngày 11/12 đã kiểm lúc 21:03.
- **Gộp nhánh 30/11/2026:** `TV2` đã chứa `origin/dev` (`8078f69`) và `origin/tv3/g1-tv3-02` (`d40ebf3`); đã push tại `eff5b8d`. Tệp của TV1/TV3 đã về đúng bản gốc. Ngày 07/12/2026 gộp thêm `origin/tv3/g1-tv3-02`, `g1-tv3-03`, `g2-tv3-01`, `g2-tv3-02`, `g2-tv3-03`. Lúc 13:10 ngày 07/12/2026 gộp tiếp `origin/tv1` `e4ded37` (merge `e763f65`) và `origin/main` (merge `3c87301`), không có conflict. Nhánh `TV2` chứa mọi commit trên remote tại thời điểm đó và đã push lên `origin/TV2` (`4e2fa6a..3c87301`). Hai nhánh local `main`, `tv1` đã lên bằng remote.
- **Bộ binary chung (07/12/2026):** TV1 chọn phương án A (dùng build `20261118-094956` của TV2), xem `evidence/TV2-shared/team/2026-12-07-tv1-chon-phuong-an-A.md`. Người dùng báo cả nhóm đồng ý (bộ binary, nhãn, split, B3–B6, D1 do TV4, định nghĩa static-only), xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`; chưa lưu tin gốc của TV3, TV4. Gói gửi nhóm ở `artifacts/handoff/tv2-binaries-20261118-094956.zip`, không có trong Git; kiểm lại ngày 07/12/2026, đủ mọi thứ TV1 xin. TV1 xin gói và báo đã phản hồi review: `evidence/TV2-shared/team/2026-12-07-tv1-xin-goi-va-phan-hoi-review.md`.
- **Trở ngại:** D1 chưa có kết luận vì telemetry TV3 chưa khớp SHA-256 bộ chung. TV3 đổi cấu trúc `evidence/G1/TV3/` ở `e2e423b`; `tv2report.py` đã sửa để đọc SHA-256 TV3 từ `G1-TV3-02/README.md`.

## Bước tiếp tục chính xác

`tv2/G3-TV2-03/tv1-review.md` đã cập nhật theo `d63711f` và ghi quyết định của TV2 cho R8, R9, R14, R15, G1-TV1-02, G1-TV1-03.

- Khi người dùng đồng ý gộp: merge `origin/tv1` (`5e09c88`), `origin/tv3/g2-tv3-02` (`b8fd431`), `origin/tv3/g2-tv3-03` (`82b0509`). Rồi so SHA-256 trong bảng dynamic mới của TV3 với 13 SHA-256 bộ chung, cập nhật `TV3_TABLES` và mục 5 trong `d1_check()` của `detectors/tv2/tv2report.py` nếu tên tệp đổi.
- Nếu TV1 thay ảnh R9, bảng ảnh sẽ báo "cần đọc lại", vì `R9_SEEN` giữ tiền tố SHA-256 của ảnh đã đọc. Đọc lại ảnh rồi sửa `R9_SEEN`.
- Mọi lượt tới 07:45 ngày 12/12 đã vào commit `7b2471c`, đã push lên `origin/TV2` (cùng merge `5715cc9`). `AGENTS.md` và tệp khóa Word `~$ONG-DAN-CHUP-ANH.docx` trong thư mục `tv2` không commit. Bản Word đã cập nhật tình trạng 12/12.
- PR `TV2` → `dev`: người dùng tạo qua link điền sẵn (mô tả ở báo cáo 07:55). PR kèm 8 commit TV3 và 9 commit TV4 đang chờ ở PR #4–#8, #14–#16; mô tả đề nghị merge các PR đó trước. Khi PR được tạo: lấy số PR qua API, ghi vào đây, theo dõi review. PR #10 (`TV2` → `main`) vẫn mở.
- Chờ TV4: xác nhận TV2C-B3..B6 (manifest TV4 còn `proposed_control`), giải thích 7/11 hash freeze, chạy lại D1 với `d1-input-*`. Khi có trả lời: lưu vào `evidence/TV2-shared/team/`, cập nhật G2-TV2-02.04 trong `detectors/tv2/tv2tasks.py`.
- Khi D1 có kết luận: viết đoạn dựng bảng D0/D1 trong `static_report()` (mục 7), đọc `evidence/G3/TV4/G3-TV4-01/*/per-sample.csv` cùng run `-tv4split`; đổi G3-TV2-02.02.
- Chưa đối chiếu `docs/final-report-draft.md`, `docs/demo-script-10min.md` (TV4) với kết quả TV2 (phạm vi G3-TV2-03).
- Generator chạy đầy đủ (không `--docs-only`) sinh lại sáu tệp `missing-evidence-examples/synthetic-*.json` chỉ khác thời gian; nếu không cần, ghi lại nội dung commit cho chúng.

Ảnh GUI (xong 12/12/2026):

- 22 ảnh ở `evidence/G*/TV2/*/images/`, kết quả kiểm từng ảnh ở `gui-images.md` cùng thư mục. Danh sách ảnh lấy từ `SHOTS` của `scripts/ghidra/tv2_gui_capture.py`.
- Nếu ảnh bị chụp lại, `gui-images.md` ghi "cần đọc lại": mở ảnh, so với phiếu Phần 7 của bản Word, sửa `GUI_SEEN` trong `detectors/tv2/tv2report.py`, chạy `tv2report.py --docs-only` rồi `tv2linkcheck.py`.

## Việc cần người dùng

Ảnh GUI đã xong. Còn: lấy xác nhận từ TV4 và telemetry từ TV3 (bảng ở mục 2 của `tv2/HUONG-DAN-CHUP-ANH.md`); commit khi muốn.

## Lưu ý Git và tệp cần bảo toàn

- Không reset, clean, stash hoặc đổi nhánh. Không commit hoặc push khi chưa được yêu cầu.
- Trước khi commit, kiểm tra `git diff --stat` để không đưa thay đổi CRLF vào tệp của thành viên khác.
- Không chạy `scripts/tv1-generate-hashes.py`.
- Không sửa tệp thuộc lock 1.0.1 nếu không tạo phiên bản mới. Giữ nguyên các thư mục `runs/`.
- `artifacts/` không vào Git nhưng đang chứa binary, project Ghidra và công cụ. Đừng xóa nếu chưa có bản thay thế.
