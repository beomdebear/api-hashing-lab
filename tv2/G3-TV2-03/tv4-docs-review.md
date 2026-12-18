# Đối chiếu tài liệu cuối của TV4 với kết quả TV2

Phạm vi G3-TV2-03: "liên kết minh chứng trong báo cáo". Lượt re-review ngày 18/12/2026 theo đề nghị của TV4, trên PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`), đọc tại `5db1504` bằng `git show`. Tệp đã đọc: `docs/final-report-draft.md`, `docs/demo-script-10min.md`, `docs/presentation-slides-outline.md`, `README.md`, `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md`, `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt`, `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md`, `5db1504:configs/tv4/experiment-freeze-g3-final.json`. 12 điểm góp ý gửi TV4 được viết trên bản ở `dev` `870e8c5` (15/12/2026). Sinh bởi `detectors/tv2/tv2report.py`; mỗi dòng "Khớp" và mỗi kết quả sửa được tính lại ở mọi lần chạy.

**Kết quả:** 17/17 ý so được khớp kết quả TV2. 12 điểm góp ý: 12 đã sửa. 3 ghi chú mới (mục 3).

## 1. Những ý khớp

| Ý | Vị trí ở `5db1504` | Kết quả TV2 | Đối chiếu |
|---|---|---|---|
| Metric D0 trên test | `docs/final-report-draft.md:45` | TP=4 TN=1 FP=1 FN=0, P=0.800 R=1.000 F1=0.889 FPR=0.500 (`evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135522Z-test-1.0.1-tv4split/metrics.json`) | Khớp |
| Metric SR-R1 trên test | `docs/final-report-draft.md:46` | TP=4 TN=2 FP=0 FN=0, P=1.000 R=1.000 F1=1.000 FPR=0.000 (`evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135522Z-test-1.0.1-tv4split/metrics.json`) | Khớp |
| Metric D1 trên test | `docs/final-report-draft.md:47` | TP=4 TN=2 FP=0 FN=0, P=1.000 R=1.000 F1=1.000 FPR=0.000 (bảng TV4; TV2 tính lại và chạy lại D1, mục 7 của `tv2/G3-TV2-02/static-detector-report.md`) | Khớp |
| Tập `dev` | `docs/final-report-draft.md:15` | B1, B2, B3, B4, P1 | Khớp |
| Tập `test` | `docs/final-report-draft.md:16` | B5, B6, P2, P3, P4, P5 | Khớp |
| Tập `diagnostic` | `docs/final-report-draft.md:17` | E1, E2 | Khớp |
| E1/E2 là TP của D0, SR-R1, D1 | `docs/final-report-draft.md:50` | D0 TP=2/2, SR-R1 TP=2/2 (run TV2); D1 TP=2/2 (bảng TV4) | Khớp |
| FP của D0 trên B5; D1 phân loại đúng | `docs/final-report-draft.md:5` | TV2C-B5: D0 FP, SR-R1 TN (`evidence/G3/TV2/G3-TV2-01/error-analysis.md`); D1 TN (bảng TV4) | Khớp |
| Số lượt x64dbg có liên kết | `docs/final-report-draft.md:31` | `5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv`: `indirect_call_status` `false` 12, `true` 27; `resolution_status` `not_observed` 12, `observed` 27 | Khớp |
| B3–B6 là đối chứng chính thức | `docs/final-report-draft.md:11` | `5db1504:evaluation/manifest.csv`: `record_status=accepted_control` ở 4/4 mẫu (B3, B4, B5, B6); SHA-256 trùng manifest TV2 4/4 | Khớp |
| SHA-256 13 binary | `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt` | 13/13 trùng manifest TV2 | Khớp |
| SHA-256 tệp văn bản trong danh sách cuối | `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt` | 132/132 tệp khớp byte Git lưu ở cùng commit | Khớp |
| Freeze G3 | `docs/final-report-draft.md:41` | 62/62 tệp trong `5db1504:configs/tv4/experiment-freeze-g3-final.json` khớp byte Git lưu ở cùng commit (mục 6.2 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`) | Khớp |
| SHA-256 gói ZIP bộ binary | `README.md:47` | `9B3E511707870102…` (tệp ở `artifacts/handoff/`) | Khớp |
| Phiên bản MSVC | `docs/final-report-draft.md:11` | `cl.exe 19.44.35221.0` (build manifest) | Khớp |
| Bảng import của P1 không có API ghi file | `docs/demo-script-10min.md:7` | P1 không import CreateFileW, WriteFile, CloseHandle: True (ảnh `P1-D0-C1-imports.png`) | Khớp |
| Tái lập của TV3 ở `9b7ac87` dùng được cho `5db1504` | `docs/final-report-draft.md:60` | Giữa hai commit, ngoài tệp `.md` và `ui/`, chỉ đổi: `docs/task-tracker.csv`, `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt`, `evidence/evidence-index.csv`. TV2 chạy lại ở `5db1504`: mục 7 của báo cáo static | Khớp |

## 2. Kết quả sửa 12 điểm góp ý

"Đã sửa": đoạn cũ không còn và mọi đoạn sửa đều tìm thấy. Vị trí cũ tính trên bản ở `dev` mà TV2 đã đối chiếu.

| # | Mức | Đề nghị ngày 15/12/2026 | Vị trí cũ (`dev` `870e8c5`) | Bản ở `5db1504` | Kết quả |
|---|---|---|---|---|---|
| T1 | Cần sửa | Ghi SR-R1 = 5 quan hệ bắt buộc. Chuỗi 6 bước vẫn đúng khi mô tả P1 trên Ghidra | `docs/final-report-draft.md:19`, `docs/presentation-slides-outline.md:10` | `docs/final-report-draft.md:25` "yêu cầu năm quan hệ"; `docs/presentation-slides-outline.md:10` "SR-R1 có năm quan hệ bắt buộc" | Đã sửa |
| T2 | Cần sửa | Trỏ tới PR #17 (`TV2` → `dev`, merge ở `ce56b3d` ngày 14/12/2026); ghi TV2 "Đạt, còn 2 việc chờ TV3/TV4" | `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md:8` | `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md:6` "Ảnh Ghidra đã vào dev qua [PR #17]" | Đã sửa |
| T3 | Cần ghi rõ | Ghi static-only = SR-R1 của TV2; chế độ `static-only` của `d1_detector.py` là nhánh static của D1, khác SR-R1 ở hai điểm | `README.md:17`, `docs/final-report-draft.md:22` | `README.md:29` "**Static-only chính thức là SR-R1 của TV2**"; `docs/final-report-draft.md:33` "**Số liệu static-only chính thức dùng SR-R1 của TV2**" | Đã sửa |
| T4 | Cần giải thích | TV4 tính lại hoặc giải thích. Có thể dẫn thêm lock 1.0.1 của TV2 (commit `1befa67`), tạo trước khi chạy test | `docs/final-report-draft.md:26` | `docs/final-report-draft.md:41` "ở commit `1befa67` có trước lượt test 11/12/2026"; `docs/final-report-draft.md:41` "ghi nhận bản chấm lại ngày 17/12 sau khi đã xem test"; freeze G3 khớp, danh sách SHA-256 khớp (mục 1) | Đã sửa |
| T5 | Nên sửa | Thêm nguyên nhân thứ hai; chạy lại D1 với `d1-input-*` khi có telemetry | `docs/final-report-draft.md:30` | `docs/final-report-draft.md:41` "thiếu JSON tĩnh trên test/diagnostic" | Đã sửa |
| T6 | Nên sửa | Dùng lượt P1 của batch `20261211-203259-830`, hoặc ghi rõ lượt 09/12 chỉ để minh họa | `docs/demo-script-10min.md:9`, `README.md:53` | `docs/demo-script-10min.md:9` "`20261211-203259-830-P1-1`"; `README.md:62` "20261211-203259-830-P1-1/run-metadata.json" | Đã sửa |
| T7 | Nên sửa | Nói rõ 1/2 mẫu âm và giới hạn tập nhỏ | `docs/demo-script-10min.md:10` | `docs/demo-script-10min.md:10` "FPR giảm từ 1/2 xuống 0/2"; `docs/demo-script-10min.md:10` "người viết rule biết mã nguồn" | Đã sửa |
| T8 | Nên sửa | Tách hai ý: E2 là mẫu chẩn đoán; `analysis_failed` là giới hạn dữ liệu động | `docs/demo-script-10min.md:11` | `docs/demo-script-10min.md:11` "E2 dừng sớm nhưng D0, SR-R1 và D1 vẫn là TP"; `docs/demo-script-10min.md:11` "Phân biệt với `analysis_failed` khi phép đo thiếu" | Đã sửa |
| T9 | Nên sửa | Sửa đường dẫn; gợi ý `P1-2-export-hash-compare.png` và `B5-FP-D0-resolve-by-name.png` (đã chèn ở mục 8 báo cáo static TV2) | `docs/final-report-draft.md:19` | `docs/final-report-draft.md:25` "../evidence/G1/TV2/G1-TV2-02/images/"; `docs/final-report-draft.md:25` "../evidence/G2/TV2/G2-TV2-01/images/"; `docs/final-report-draft.md:27` "P1-2-export-hash-compare.png"; `docs/final-report-draft.md:52` "B5-FP-D0-resolve-by-name.png" | Đã sửa |
| T10 | Gợi ý | Dẫn số liệu probe của TV2 thay cho phỏng đoán | `docs/presentation-slides-outline.md:15`, `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md:43` | `docs/presentation-slides-outline.md:15` "MSVC `/O2` vẫn xác minh được P1, P3"; `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md:47` "TV2 xác minh được chuỗi ở P1 và P3 trên MSVC `/O2`" | Đã sửa |
| T11 | Gợi ý | Viết "Trong PoC của nhóm, …" hoặc nêu cả biến thể không qua `GetProcAddress` | `docs/final-report-draft.md:6` | `docs/final-report-draft.md:7` "Trong PoC của nhóm," | Đã sửa |
| T12 | Gợi ý | Điền đường dẫn cụ thể | `README.md:58` | `README.md:30` "`evidence/G2/TV2/G2-TV2-03/d1-input-dev/`" | Đã sửa |

## 3. Ghi chú mới khi re-review

| # | Mức | Vị trí | Ghi chú | Đề nghị |
|---|---|---|---|---|
| N1 | Nên ghi rõ | `docs/final-report-draft.md:31` | Báo cáo nói 18 lượt được rà soát lại; `evidence/G3/TV4/G3-TV4-01/README.md:11` ghi các lượt này trước đó là `incomplete`. Chưa tài liệu nào nói độ phủ của D1 phụ thuộc vào đợt đối soát: nếu giữ trạng thái ban đầu, D1 trả `analysis_failed` ở 7/13 mẫu (E1, E2, P3, P5, TV2C-B3, TV2C-B4, TV2C-B5) (mục 5.4 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`) | Thêm một câu vào mục giới hạn của báo cáo, dẫn `evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md` của TV3 |
| N2 | Gợi ý | `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md:6` | Dòng TV2 trỏ "bảng D0/D1" sang bảng của TV4. Bảng D0/D1 của TV2 (G3-TV2-02) nằm ở mục 7 của `tv2/G3-TV2-02/static-detector-report.md`, đọc cùng ba bảng `per-sample.csv` | Khi bản mới của báo cáo static TV2 vào `dev`, trỏ thêm tới mục 7 |
| N3 | Cần làm trước khi merge | — | Thử merge `5db1504` với `origin/dev` hiện tại (`44a8f5d`): conflict ở `docs/final-report-draft.md`, `evidence/evidence-index.csv`. 2 tệp trong số này có trong `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt`, nên checksum sẽ đổi sau khi giải conflict. | Gộp `dev`, giải conflict, sinh lại danh sách SHA-256 và freeze G3, rồi báo head mới để TV2 kiểm lại |

## 4. 12 điểm đã gửi ngày 15/12/2026 (bản ở `dev` `870e8c5`)

Gồm 2 cần sửa, 1 cần ghi rõ, 1 cần giải thích, 5 nên sửa, 3 gợi ý. Bảng giữ nguyên nội dung đã gửi để đối chiếu.

| # | Mức | Vị trí | TV4 viết | Đối chiếu TV2 | Đề nghị |
|---|---|---|---|---|---|
| T1 | Cần sửa | `docs/final-report-draft.md:19`, `docs/presentation-slides-outline.md:10` | Gọi SR-R1 là chuỗi 6 bước/6 mắt xích | SR-R1 bắt buộc 5 quan hệ (duyệt tên export → hash → so sánh → chọn tên → resolve); dùng con trỏ được báo cáo nhưng không bắt buộc, vì ở E1 không có lời gọi nào nối được với địa chỉ resolve (`configs/tv2/static-only.json`) | Ghi SR-R1 = 5 quan hệ bắt buộc. Chuỗi 6 bước vẫn đúng khi mô tả P1 trên Ghidra |
| T2 | Cần sửa | `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md:8` | Dòng TV2: "Ảnh Ghidra … Đạt", trỏ `origin/TV2@3c87301` | Tại `3c87301` chưa có ảnh GUI (0 tệp trong `images/`); ảnh vào ở commit `7b2471c`, PR #17 (`TV2` → `dev`, merge ở `ce56b3d` ngày 14/12/2026). TV2 còn chờ TV4 xác nhận B3–B6 và bảng D0/D1 | Trỏ tới PR #17 (`TV2` → `dev`, merge ở `ce56b3d` ngày 14/12/2026); ghi TV2 "Đạt, còn 2 việc chờ TV3/TV4" |
| T3 | Cần ghi rõ | `README.md:17`, `docs/final-report-draft.md:22` | Gọi `static-only` là một chế độ của `d1_detector.py`; không nói nhánh static của D1 khác SR-R1 | Số liệu static-only chính thức lấy từ `per-sample.csv` của TV2 (SR-R1) qua `scripts/run_week8_eval.py`. Nhánh static của D1 bắt buộc thêm `resolve_to_pointer_use` và nhận mức `heuristic` ở trường ngoài lõi (mục 3 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`) | Ghi static-only = SR-R1 của TV2; chế độ `static-only` của `d1_detector.py` là nhánh static của D1, khác SR-R1 ở hai điểm |
| T4 | Cần giải thích | `docs/final-report-draft.md:26` | Dẫn bản freeze tuần 7 làm bằng chứng khóa cấu hình | Freeze tuần 7 bản `4130b20`: 7/11 hash không khớp nội dung đã commit. `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt` ở `870e8c5`: 8/21 tệp văn bản không khớp, kể cả khi đổi LF/CRLF: `evaluation/error-analysis.md`, `scripts/run-experiment.ps1`, `scripts/run-week2.ps1`, `scripts/run_week8_eval.py`, `docs/final-report-draft.md`, `docs/demo-script-10min.md`, `docs/presentation-slides-outline.md`, `evidence/evidence-index.csv` | TV4 tính lại hoặc giải thích. Có thể dẫn thêm lock 1.0.1 của TV2 (commit `1befa67`), tạo trước khi chạy test |
| T5 | Nên sửa | `docs/final-report-draft.md:30` | Nguyên nhân `analysis_failed` của D1 chỉ ghi là thiếu telemetry | Ở lượt D1 đó, test và diagnostic còn thiếu đầu vào static (`missing_static_input` 8/8, mục 4 của `d1-tv4-check.md`). TV2 đã giao `evidence/G2/TV2/G2-TV2-03/d1-input-test/` và `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/` ngày 11/12/2026 | Thêm nguyên nhân thứ hai; chạy lại D1 với `d1-input-*` khi có telemetry |
| T6 | Nên sửa | `docs/demo-script-10min.md:9`, `README.md:53` | Demo và README dùng hồ sơ P1 của lượt `20261209-091442-620-P1-1` | Theo biên bản chốt R9, batch `20261209-091442-620` không dùng để nghiệm thu; batch được chấp nhận là `20261211-203259-830` (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`) | Dùng lượt P1 của batch `20261211-203259-830`, hoặc ghi rõ lượt 09/12 chỉ để minh họa |
| T7 | Nên sửa | `docs/demo-script-10min.md:10` | "Cải thiện từ D0 (FPR=0.50) sang chuỗi quan hệ (FPR=0.00)" | Test chỉ có 2 mẫu âm (B5, B6): FPR 0,50 là 1/2 mẫu. Người viết rule biết source (mục 9 của `tv2/G3-TV2-02/static-detector-report.md`) | Nói rõ 1/2 mẫu âm và giới hạn tập nhỏ |
| T8 | Nên sửa | `docs/demo-script-10min.md:11` | Gộp "E2 dừng sớm" với "`analysis_failed` khi thiếu telemetry" thành một giới hạn | E2 được phát hiện ở nhánh tĩnh (D0 TP, static-only TP); `analysis_failed` là của D1/dynamic-only do thiếu telemetry API-resolution trên SHA-256 bộ chung | Tách hai ý: E2 là mẫu chẩn đoán; `analysis_failed` là giới hạn dữ liệu động |
| T9 | Nên sửa | `docs/final-report-draft.md:19` | Chỗ chèn ảnh [TV2] chỉ trỏ `evidence/G1/TV2/G1-TV2-03/` | Ảnh B1/B2 ở `evidence/G1/TV2/G1-TV2-02/images/`, P1 ở `evidence/G1/TV2/G1-TV2-03/images/`, D0 ở `evidence/G2/TV2/G2-TV2-01/images/`, FP B5 ở `evidence/G3/TV2/G3-TV2-01/images/`; mỗi thư mục có `gui-images.md` | Sửa đường dẫn; gợi ý `P1-2-export-hash-compare.png` và `B5-FP-D0-resolve-by-name.png` (đã chèn ở mục 8 báo cáo static TV2) |
| T10 | Gợi ý | `docs/presentation-slides-outline.md:15`, `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md:43` | Nêu `/O2` là giới hạn ở dạng "có thể làm gãy" | TV2 đã đo trên probe: MSVC `/O2` vẫn xác minh chuỗi ở P1, P3; GCC `-O2` có hai probe `partial` do hết ngân sách (mục 9 của báo cáo static TV2) | Dẫn số liệu probe của TV2 thay cho phỏng đoán |
| T11 | Gợi ý | `docs/final-report-draft.md:6` | Mô tả cơ chế của PoC (truyền tên cho `GetProcAddress`) như bản chất chung của API hashing | Resolver tự tính địa chỉ qua AddressOfFunctions hoặc duyệt PEB chưa có mẫu thử (mục 10 của báo cáo static TV2); chính chương 5 của TV4 cũng xếp vào hướng mở rộng | Viết "Trong PoC của nhóm, …" hoặc nêu cả biến thể không qua `GetProcAddress` |
| T12 | Gợi ý | `README.md:58` | Bước 4 để trống thư mục static | Đầu vào static của TV2: `evidence/G2/TV2/G2-TV2-03/d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` | Điền đường dẫn cụ thể |

## 5. Ngoài phạm vi lần đối chiếu này

- Chỗ chèn của TV1, TV3 trong báo cáo và phần runner của TV4.
- Dòng TV3 trong checklist nghiệm thu. Dữ liệu TV3 dùng cho D1 được kiểm ở mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`: Procmon, telemetry lifecycle của TV3 đã có trên 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` và `TV2` ở `adc3261`; PR #8 đã vào `dev` và `TV2` ở `17882ae`), nhưng 39/39 lượt chưa đo API-resolution, gọi gián tiếp, module map và memory (`not_measured`); x64dbg, bảng x64dbg 39 lượt TV4 dùng cho D1 (`5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv`; PR #22, chưa vào `dev`) trùng 13/13 SHA-256 bộ chung và đo API-resolution: `not_observed` 12, `observed` 27.
- Video demo dự phòng: `evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md:10` ghi còn chờ quay.
