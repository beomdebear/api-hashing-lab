# Theo dõi task TV2

Cập nhật: 2026-12-18T18:32:28+07:00. Trạng thái dùng đúng sáu mức trong prompt. Tệp được sinh từ `detectors/tv2/tv2tasks.py`.

| Task | Nội dung | Trạng thái | Còn thiếu |
|---|---|---|---|
| G1-TV2-01 | Cơ chế PE, imports, exports và địa chỉ hàm | Hoàn thành và đã kiểm chứng | Không thiếu phần của TV2. Giới hạn: TV1 đồng ý trong phạm vi tài liệu TV2 và khớp SHA-256, chưa disassemble độc lập (xem `tv2/G3-TV2-03/tv1-review.md`). |
| G1-TV2-02 | Phân tích B1/B2 bằng Ghidra | Hoàn thành và đã kiểm chứng | Không thiếu. Giới hạn: bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu lấy từ export headless (`evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`). Chú thích `B1-strings.png` đã hiệu đính ngày 13/12/2026 theo review TV1 trên PR #17; dải tiêu đề trong ảnh còn câu cũ, ảnh không chụp lại. |
| G1-TV2-03 | Chuỗi bằng chứng API hashing trong P1 | Hoàn thành và đã kiểm chứng | Không thiếu. Giới hạn: ảnh `P1-4-pointer-use.png` không chứa lời gọi resolver `0x1509`; quan hệ resolver → con trỏ được dùng ở `0x15B1` lấy từ `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`. |
| G2-TV2-01 | Baseline D0 | Hoàn thành và đã kiểm chứng | Không thiếu. |
| G2-TV2-02 | Đối chứng B3–B6 | Hoàn thành và đã kiểm chứng | Không thiếu phần của TV2. Ngày 18/12/2026 TV4 báo B3–B6 đã chuyển sang `accepted_control` (`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`); `5db1504:evaluation/manifest.csv` ở PR #22 ghi `accepted_control` ở 4/4 mẫu, SHA-256 trùng manifest TV2 4/4. PR #22 chưa vào `dev`, nên `evaluation/manifest.csv` trong `dev` và `TV2` vẫn ghi `proposed_control` đến khi PR này merge. |
| G2-TV2-03 | Static features, bàn giao D1 và khóa rule | Hoàn thành và đã kiểm chứng | Không thiếu phần của TV2. Ghi chú cho nhóm: nhánh static bên trong D1 khác SR-R1 ở hai điểm, freeze tuần 7 của TV4 khớp 12/12 tệp nhưng ghi `frozen_at_utc` ngày 16/12/2026, sau lượt test; freeze G3 ở PR #22 (`5db1504`) khớp 62/62 tệp và tự ghi là lượt chấm lại sau test (mục 6 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`). |
| G3-TV2-01 | Đánh giá và phân tích FP/FN | Hoàn thành và đã kiểm chứng | Không thiếu. |
| G3-TV2-02 | Báo cáo static detector | Đã kiểm tra, còn thiếu minh chứng nghiệm thu | Bảng D0/D1 (mục 7 của báo cáo) đã lập từ ba bảng `per-sample.csv` của TV4 ở PR #22 (`5db1504`) và đã kiểm lại: D0, SR-R1 26/26 dòng trùng run của TV2; D1 chạy lại trong bộ nhớ 13/13 mẫu cùng trạng thái; TV2 tái lập toàn bộ lượt G3 của TV4 trong worktree tách: 52/52 dòng, 12/12 ma trận nhầm lẫn (`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`). Còn thiếu: PR #22 chưa vào `dev`, nên báo cáo đọc bảng D1 bằng `git show` tại `5db1504` và còn ghi trạng thái bản thảo. Khi PR có head mới hoặc vào `dev`, làm theo mục 7 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`. |
| G3-TV2-03 | Kiểm tra cuối và review PoC TV1 | Đã kiểm tra, còn thiếu minh chứng nghiệm thu | Review PR #11 (11/12/2026) đã đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch 09/12, xác nhận R14/R15 (`evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`). Review `d63711f`: hồ sơ R9 và batch `20261211-203259-830` khớp. TV2 đóng R9 với giới hạn, phê duyệt G1-TV1-02 và G1-TV1-03 (giới hạn R8) (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`). Đã đăng trên PR #11 (review `6300280977`, 21:23:06, trên `5e09c88`). PR #11 merge vào `dev` lúc 21:24:55 cùng ngày (`e91d141`), vào `TV2` qua merge `e2c93bb`. TV1 review PR #17 (12/12/2026, trên `5e663f8`): `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1; ba nhóm yêu cầu hiệu đính (đồng bộ trạng thái; phạm vi kết luận mạng, chú thích B1-strings, cách diễn đạt E1; cột trung vị) đã xử lý ngày 13/12/2026 (`evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`). TV2 trả lời TV1 trên PR #17 lúc 19:19 ngày 13/12/2026; TV1 re-review lần cuối lúc 19:22 cùng ngày (bình luận `7672103878`, trên `c2cb9fe` và head `5defa52`): toàn bộ finding đã xử lý, không yêu cầu sửa thêm, giữ `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1 (nguyên văn ở cuối cùng biên bản). PR #17 merge vào `dev` ngày 14/12/2026 (`ce56b3d`). Theo yêu cầu của TV3 sau lượt re-review PR #4 của TV1 (13/12/2026): reader `evidence/G1/TV3/api-resolution.csv` trong `tv1_review()` nhận `not_verified` ở cột địa chỉ là chưa quan sát, không tính là sai; giá trị lạ được báo ra thay vì bỏ qua; bảng chưa có cột `call_target_address` vẫn đọc được; SHA-256 TV3 đọc theo nhãn từ `G1-TV3-02/README.md` (cả dạng bảng của PR #4 và dạng cũ); 11 test `Tv3ResolutionReader`. Bản cho `dev`: nhánh `tv2-fix-tv3-not-verified` (`6ac88d2`, tách từ `dev` `17882ae`), cùng hàm và test. Lượt merge thẳng vào `dev` (`b3b4992`) đã được thu lại theo yêu cầu người dùng: force-push `dev` về `17882ae` ngày 13/12/2026. PR #19 (base `main`) đã đóng, không merge. Bản sửa vào `dev` qua PR #20 (base `dev`), merge lúc 20:36 ngày 13/12/2026 (`f5f1d02`); `main` không đổi. Kiểm tra cuối 12/12/2026 sau khi có ảnh: thiếu 0 ảnh, 0 lỗi liên kết hoặc phiên bản (`evidence/G3/TV2/G3-TV2-03/final-check.md`). Báo cáo static còn là bản thảo: bảng D0/D1 đọc từ PR #22 của TV4 (`5db1504`), chưa vào `dev` (G3-TV2-02.02). Đối chiếu tài liệu cuối của TV4 ngày 12/12/2026: 11/11 ý so được khớp kết quả TV2; 12 điểm TV4 cần sửa hoặc giải thích (SR-R1 là 5 quan hệ, dòng TV2 trong checklist nghiệm thu, freeze hash, lượt P1 batch 09/12...) (`tv2/G3-TV2-03/tv4-docs-review.md`). Tin gửi TV4 kèm 12 điểm đã soạn ngày 15/12/2026 (`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`); repo không ghi lúc gửi. Ngày 18/12/2026 TV4 báo đã sửa các điểm góp ý tài liệu ở PR #22 (`5db1504`) và nhờ TV2 review lại (`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`). Re-review của TV2 trên `5db1504`: 17/17 ý so được khớp kết quả TV2, 12/12 điểm đã sửa, 3 ghi chú mới N1–N3 (độ phủ D1 phụ thuộc 18 lượt x64dbg được đổi trạng thái; dòng TV2 trong checklist có thể trỏ mục 7 báo cáo static; PR #22 conflict với `dev` ở hai tệp có trong danh sách SHA-256) (`tv2/G3-TV2-03/tv4-docs-review.md`). Bản nháp trả lời trên PR #22 ở `tv2/G3-TV2-03/review-pr22-2026-12-18.md`, người dùng đăng. |

## G1-TV2-01 — Cơ chế PE, imports, exports và địa chỉ hàm

### G1-TV2-01.01 — Vẽ sơ đồ cơ chế

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Mã máy B1/B2/P1 |
| Vị trí thao tác | `scripts/tv2-make-diagram.py` |
| Đầu ra | `tv2/G1-TV2-01/images/pe-mechanism.png` |
| Kiểm tra đã chạy | Đã mở ảnh kiểm tra bố cục và địa chỉ |
| Minh chứng | Ảnh sơ đồ |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có sơ đồ PE và ba luồng |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-01.02 — Viết ghi chú PE

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | PE format, export Ghidra |
| Vị trí thao tác | `tv2/G1-TV2-01/pe-notes.md` |
| Đầu ra | Ghi chú |
| Kiểm tra đã chạy | Link checker |
| Minh chứng | `tv2/G1-TV2-01/pe-notes.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Giải thích được import sẵn khác resolve lúc chạy |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-01.03 — Lập static-checklist

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Kết quả phân tích |
| Vị trí thao tác | `tv2/G1-TV2-01/static-checklist.md` |
| Đầu ra | Checklist |
| Kiểm tra đã chạy | Link checker |
| Minh chứng | `tv2/G1-TV2-01/static-checklist.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có dấu hiệu, vị trí, cách kiểm và lỗi hiểu nhầm |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-01.04 — Thống nhất dấu hiệu với TV1

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | `tv2/G1-TV2-01/static-checklist.md` |
| Vị trí thao tác | Trao đổi nhóm |
| Đầu ra | Xác nhận của TV1 |
| Kiểm tra đã chạy | Đối chiếu bảng 12 dấu hiệu của TV1 với checklist và features trong `tv2/G3-TV2-03/tv1-review.md` (mục ba câu hỏi) |
| Minh chứng | `evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md` (`d63711f`), `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md` |
| Còn thiếu | TV1 dựa trên tài liệu TV2, không disassemble độc lập; câu "E1/E2 thuộc test" theo split đề xuất cũ, split TV4 xếp vào diagnostic |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có ghi nhận TV1 đồng ý hoặc yêu cầu sửa |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G1-TV2-02 — Phân tích B1/B2 bằng Ghidra

### G1-TV2-02.01 — Build và định danh B1/B2

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Source TV1 |
| Vị trí thao tác | `scripts/tv2-build.ps1` |
| Đầu ra | `evidence/TV2-shared/build/20261118-094956/build-manifest.json` |
| Kiểm tra đã chạy | So SHA-256 trước khi nhập Ghidra |
| Minh chứng | Build manifest |
| Còn thiếu | Không |
| Phụ thuộc | MSVC |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có SHA-256 và provenance |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-02.02 — Phân tích headless

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | B1.exe, B2.exe |
| Vị trí thao tác | `scripts/tv2-ghidra.ps1` |
| Đầu ra | `ghidra-headless/` |
| Kiểm tra đã chạy | Đối chiếu với extractor |
| Minh chứng | `evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv` |
| Còn thiếu | Không |
| Phụ thuộc | Ghidra 12.2, JDK 25 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có imports, strings, calls, decompile |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-02.03 — Lập bảng B1/B2

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Export Ghidra |
| Vị trí thao tác | `detectors/tv2/tv2report.py` |
| Đầu ra | `b1-b2-comparison.md` |
| Kiểm tra đã chạy | Đọc lại bảng, kiểm tham chiếu chuỗi |
| Minh chứng | `b1-b2-comparison.md` |
| Còn thiếu | Không |
| Phụ thuộc | G1-TV2-02.02 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Chỉ ra B2 resolve theo tên, không hash |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-02.04 — Chụp ảnh GUI

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Bản sao project Ghidra đã phân tích |
| Vị trí thao tác | `scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026) |
| Đầu ra | `evidence/G1/TV2/G1-TV2-02/images/` |
| Kiểm tra đã chạy | Mở 6 ảnh, so với phiếu 1–6 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py` |
| Minh chứng | `evidence/G1/TV2/G1-TV2-02/gui-images.md` |
| Còn thiếu | Bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu dựa vào export headless |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có 6 ảnh B1/B2 từ Ghidra |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G1-TV2-03 — Chuỗi bằng chứng API hashing trong P1

### G1-TV2-03.01 — Truy chuỗi trên một binary P1

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | P1.exe |
| Vị trí thao tác | `detectors/tv2/tv2analysis.py` |
| Đầu ra | Features P1 |
| Kiểm tra đã chạy | Test chuỗi cùng binary |
| Minh chứng | `p1-evidence-chain.md` |
| Còn thiếu | Không |
| Phụ thuộc | G1-TV2-02.01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Đủ export → hash → so sánh → resolve → dùng con trỏ |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-03.02 — Đối chiếu bằng Ghidra

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Export Ghidra P1 |
| Vị trí thao tác | `detectors/tv2/tv2crosscheck.py` |
| Đầu ra | `ghidra-crosscheck.csv` |
| Kiểm tra đã chạy | RVA và mnemonic khớp |
| Minh chứng | `evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv` |
| Còn thiếu | Không |
| Phụ thuộc | G1-TV2-03.01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Mọi lệnh chuỗi có trong Ghidra |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G1-TV2-03.03 — Chụp ảnh decompile chú thích

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Bản sao project Ghidra đã phân tích |
| Vị trí thao tác | `scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026) |
| Đầu ra | `evidence/G1/TV2/G1-TV2-03/images/` |
| Kiểm tra đã chạy | Mở 4 ảnh, so với phiếu 7–10 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py` |
| Minh chứng | `evidence/G1/TV2/G1-TV2-03/gui-images.md` |
| Còn thiếu | Ảnh P1-4 không có lời gọi resolver `0x1509` trong khung nhìn; quan hệ resolver → con trỏ nằm trong `p1-evidence-chain.md` |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có 4 ảnh P1 |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G2-TV2-01 — Baseline D0

### G2-TV2-01.01 — Viết extractor và rule D0

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Binary |
| Vị trí thao tác | `detectors/tv2/`, `configs/tv2/d0.json` |
| Đầu ra | CLI `tv2detect.py` |
| Kiểm tra đã chạy | `tests/tv2/test_tv2.py` |
| Minh chứng | Source, config |
| Còn thiếu | Không |
| Phụ thuộc | Capstone |
| Việc tiếp theo | Không |
| Tiêu chí xong | Chạy được trên binary thật |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-01.02 — Chạy tập phát triển

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Split dev |
| Vị trí thao tác | `scripts/tv2-evaluate-all.ps1` |
| Đầu ra | `runs/` |
| Kiểm tra đã chạy | Evaluator, schema |
| Minh chứng | `d0-dev-results.md` |
| Còn thiếu | Không |
| Phụ thuộc | Rule lock |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có kết luận và vị trí bằng chứng từng mẫu |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-01.03 — Chụp ảnh match

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Bản sao project Ghidra đã phân tích |
| Vị trí thao tác | `scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026) |
| Đầu ra | `evidence/G2/TV2/G2-TV2-01/images/` |
| Kiểm tra đã chạy | Mở 3 ảnh, so với phiếu 11–13 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py` |
| Minh chứng | `evidence/G2/TV2/G2-TV2-01/gui-images.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có 3 ảnh D0-C1, C2, C3 |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G2-TV2-02 — Đối chứng B3–B6

### G2-TV2-02.01 — Viết và build bốn mẫu đề xuất

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Điều kiện PDF |
| Vị trí thao tác | `samples/tv2_controls/` |
| Đầu ra | Binary TV2C-B3..B6 |
| Kiểm tra đã chạy | Build log, SHA-256 |
| Minh chứng | Build manifest |
| Còn thiếu | Không |
| Phụ thuộc | MSVC |
| Việc tiếp theo | Không |
| Tiêu chí xong | Đúng điều kiện B3/B6 và B4/B5 |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-02.02 — Phân tích bằng Ghidra và D0

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Binary đối chứng |
| Vị trí thao tác | `scripts/tv2-ghidra.ps1` |
| Đầu ra | `control-signals.md` |
| Kiểm tra đã chạy | Đối chiếu Ghidra, D0 |
| Minh chứng | `control-signals.md` |
| Còn thiếu | Không |
| Phụ thuộc | G2-TV2-01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có bảng dấu hiệu và FP/FN |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-02.03 — Chụp ảnh Ghidra

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Bản sao project Ghidra đã phân tích |
| Vị trí thao tác | `scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026) |
| Đầu ra | `evidence/G2/TV2/G2-TV2-02/images/` |
| Kiểm tra đã chạy | Mở 5 ảnh, so với phiếu 14–18 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py` |
| Minh chứng | `evidence/G2/TV2/G2-TV2-02/gui-images.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có ảnh B3, B4, B6 |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-02.04 — TV4 xác nhận mẫu

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Source và bảng dấu hiệu |
| Vị trí thao tác | Trao đổi nhóm |
| Đầu ra | Xác nhận TV4 |
| Kiểm tra đã chạy | So SHA-256, nhãn và trạng thái B3–B6 với `evaluation/manifest.csv`, `evaluation/ground-truth.csv` (TV4, 11/12/2026); ngày 18/12/2026 so lại với `5db1504:evaluation/manifest.csv` (PR #22): `accepted_control` 4/4, SHA-256 trùng 4/4 |
| Minh chứng | `evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`, `tv2/G3-TV2-03/tv4-docs-review.md` (mục 1) |
| Còn thiếu | Không. Manifest trong `dev` còn ghi `proposed_control` đến khi PR #22 merge |
| Phụ thuộc | TV4 |
| Việc tiếp theo | Khi PR #22 vào `dev` và `TV2` merge `dev`, chạy lại generator |
| Tiêu chí xong | TV4 chấp nhận hoặc yêu cầu sửa |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G2-TV2-03 — Static features, bàn giao D1 và khóa rule

### G2-TV2-03.01 — Trích đặc trưng và schema

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Binary |
| Vị trí thao tác | `detectors/tv2/tv2features.py` |
| Đầu ra | Features JSON |
| Kiểm tra đã chạy | Schema, test đổi tên, test ổn định |
| Minh chứng | `features-dev-summary.md` |
| Còn thiếu | Không |
| Phụ thuộc | G2-TV2-01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Mỗi đặc trưng có kiểu, trạng thái, bằng chứng |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-03.02 — Ví dụ thiếu bằng chứng

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | P1, B6, E1, B2 |
| Vị trí thao tác | `detectors/tv2/tv2report.py` |
| Đầu ra | `missing-evidence-examples.md` |
| Kiểm tra đã chạy | Schema |
| Minh chứng | `missing-evidence-examples.md` |
| Còn thiếu | Không |
| Phụ thuộc | G2-TV2-03.01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có ví dụ lỗi, không hỗ trợ, thiếu quan hệ |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-03.03 — Adapter cho D1

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Features |
| Vị trí thao tác | `detectors/tv2/tv2d1adapter.py` |
| Đầu ra | `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` |
| Kiểm tra đã chạy | Schema, test contract; đối chiếu `configs/tv4/d1-config.json` và kết quả D1 của TV4; chạy nhánh static của D1 trên 13 bản ghi |
| Minh chứng | `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md` |
| Còn thiếu | Không |
| Phụ thuộc | TV4 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có bản ghi hợp lệ theo schema và TV4 dùng được |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-03.04 — Khóa rule bằng checksum

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Code, config, schema, manifest |
| Vị trí thao tác | `detectors/tv2/tv2freeze.py` |
| Đầu ra | `configs/tv2/locks/` |
| Kiểm tra đã chạy | `tv2freeze.py verify` |
| Minh chứng | Lock 1.0.0 và 1.0.1 |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Lock kiểm tra được |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G2-TV2-03.05 — Commit khóa

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Lock 1.0.1 |
| Vị trí thao tác | Git |
| Đầu ra | Commit `1befa67` |
| Kiểm tra đã chạy | So SHA-256 từng tệp trong commit với lock |
| Minh chứng | `configs/tv2/locks/lock-commits.json` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có commit chứa đúng phiên bản lock |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G3-TV2-01 — Đánh giá và phân tích FP/FN

### G3-TV2-01.01 — Chạy dev, test, probe theo lock

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Lock 1.0.1 |
| Vị trí thao tác | `scripts/tv2-evaluate-all.ps1` |
| Đầu ra | `runs/` |
| Kiểm tra đã chạy | Lock verify, evaluator |
| Minh chứng | `runs/` |
| Còn thiếu | Không |
| Phụ thuộc | G2-TV2-03.04 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có prediction gốc từng mẫu |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G3-TV2-01.02 — Phân tích lỗi

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Prediction, Ghidra |
| Vị trí thao tác | `detectors/tv2/tv2report.py` |
| Đầu ra | `error-analysis.md` |
| Kiểm tra đã chạy | Kiểm chứng bằng symbol và Ghidra |
| Minh chứng | `error-analysis.md` |
| Còn thiếu | Không |
| Phụ thuộc | G3-TV2-01.01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có vị trí và lý do từng lỗi |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G3-TV2-01.03 — Chụp ảnh FP

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Bản sao project Ghidra đã phân tích |
| Vị trí thao tác | `scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026) |
| Đầu ra | `evidence/G3/TV2/G3-TV2-01/images/` |
| Kiểm tra đã chạy | Mở 4 ảnh, so với phiếu 19–22 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py` |
| Minh chứng | `evidence/G3/TV2/G3-TV2-01/gui-images.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có 4 ảnh FP của TV2C-B5 |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G3-TV2-01.04 — Đối chiếu cùng TV4

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | `error-analysis.md`, nhãn và split TV4 |
| Vị trí thao tác | `scripts/tv2-evaluate-all.ps1 -Tag tv4split` |
| Đầu ra | `evidence/G3/TV2/G3-TV2-01/official-split-results.md` |
| Kiểm tra đã chạy | Chạy lại theo `evaluation/split.json` và chấm bằng `evaluation/ground-truth.csv`; so 26/26 kết quả với bảng của TV4; đọc phân tích FP của TV4 |
| Minh chứng | `evidence/G3/TV2/G3-TV2-01/official-split-results.md`, `evaluation/error-analysis.md` (TV4, `62ada8e`) |
| Còn thiếu | Không |
| Phụ thuộc | TV4 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có kết quả theo split chính thức |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G3-TV2-02 — Báo cáo static detector

### G3-TV2-02.01 — Viết báo cáo từ số liệu đo

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Run 1.0.1 theo split chính thức |
| Vị trí thao tác | `detectors/tv2/tv2report.py` |
| Đầu ra | `tv2/G3-TV2-02/static-detector-report.md` |
| Kiểm tra đã chạy | Link checker, đối chiếu run |
| Minh chứng | Báo cáo |
| Còn thiếu | Không |
| Phụ thuộc | G3-TV2-01 |
| Việc tiếp theo | Không |
| Tiêu chí xong | Có cơ chế, rule, dữ liệu, kết quả, giới hạn |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G3-TV2-02.02 — Bảng D0/D1

| Mục | Nội dung |
|---|---|
| Trạng thái | Đã kiểm tra, còn thiếu minh chứng nghiệm thu |
| Đầu vào | Ba bảng `per-sample.csv` của TV4 ở PR #22 (`5db1504`) |
| Vị trí thao tác | Báo cáo mục 7, `d0_d1_section()` trong `detectors/tv2/tv2report.py` |
| Đầu ra | Bảng metric 12 dòng và bảng 13 mẫu |
| Kiểm tra đã chạy | Tính lại metric từ cột `outcome`; so D0, SR-R1 với run của TV2 (26/26); gọi lại D1 của TV4 trên cùng đầu vào (13/13); tái lập `scripts/run_week8_eval.py --g3` trong worktree tách tại `5db1504` (52/52 dòng, 12/12 ma trận, Python 3.11.9) |
| Minh chứng | `tv2/G3-TV2-02/static-detector-report.md` (mục 7), `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md` (mục 5, 6) |
| Còn thiếu | PR #22 chưa vào `dev` |
| Phụ thuộc | TV4 |
| Việc tiếp theo | Khi PR #22 có head mới hoặc vào `dev`: cập nhật `TV4_G3`, tái lập lại, chạy generator |
| Tiêu chí xong | Có bảng D0/D1 cùng tập mẫu, đọc từ bản đã vào `dev` |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

## G3-TV2-03 — Kiểm tra cuối và review PoC TV1

### G3-TV2-03.01 — Review PoC trên binary

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Source, docs TV1, Ghidra, batch correctness và ảnh R9 của TV1 |
| Vị trí thao tác | `tv2/G3-TV2-03/tv1-review.md` |
| Đầu ra | Checklist review |
| Kiểm tra đã chạy | Đối chiếu lệnh trong binary; kiểm lại hai batch (54 lượt, 206 tệp log), 13 SHA-256 bằng `tv1_batch()`; chín ảnh R9 bằng `tv1_r9()` và đọc từng ảnh |
| Minh chứng | `tv2/G3-TV2-03/tv1-review.md`, `evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`, `evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`, `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md` |
| Còn thiếu | Không |
| Phụ thuộc | Không |
| Việc tiếp theo | Không |
| Tiêu chí xong | Mỗi điểm có bằng chứng |
| Cập nhật | 2026-12-18T18:32:28+07:00 |

### G3-TV2-03.02 — Kiểm tra phiên bản và liên kết

| Mục | Nội dung |
|---|---|
| Trạng thái | Hoàn thành và đã kiểm chứng |
| Đầu vào | Tài liệu, lock, run; tài liệu cuối của TV4 |
| Vị trí thao tác | `detectors/tv2/tv2linkcheck.py`, `tv4_docs_review()` trong `detectors/tv2/tv2report.py` |
| Đầu ra | `final-check.md`, `tv4-docs-review.md` |
| Kiểm tra đã chạy | Link checker; lượt 12/12/2026 sau khi có đủ 22 ảnh; chạy lại 15/12/2026 sau khi PR #20, #17, #14 vào `dev`; chạy lại 18/12/2026 sau khi PR #15, #16, #21, #18 vào `dev`, re-review tài liệu TV4 ở PR #22 (`5db1504`). Đối chiếu metric, split, 13 SHA-256, gói ZIP, compiler trong báo cáo, demo, slide, README, checklist của TV4 với run chính thức |
| Minh chứng | `final-check.md`, `tv2/G3-TV2-03/tv4-docs-review.md` |
| Còn thiếu | Không |
| Phụ thuộc | Các task trên |
| Việc tiếp theo | Chạy lại khi có thay đổi |
| Tiêu chí xong | Không thiếu file, cùng phiên bản |
| Cập nhật | 2026-12-18T18:32:28+07:00 |
