"""Single source for TV2 task status, used by the tracker and the evidence READMEs."""

DONE = "Hoàn thành và đã kiểm chứng"
CHECKED = "Đã kiểm tra, còn thiếu minh chứng nghiệm thu"
BLOCKED = "Bị chặn ở phần cụ thể"


def step(sid, what, status, inputs, place, output, checks, evidence, missing, depends, next_action, done_when):
    return dict(id=sid, what=what, status=status, inputs=inputs, place=place, output=output, checks=checks,
                evidence=evidence, missing=missing, depends=depends, next=next_action, done_when=done_when)


TASKS = [
    {"id": "G1-TV2-01", "folder": "evidence/G1/TV2/G1-TV2-01", "title": "Cơ chế PE, imports, exports và địa chỉ hàm", "status": DONE,
     "have": ["`tv2/G1-TV2-01/images/pe-mechanism.png`", "`tv2/G1-TV2-01/pe-notes.md`", "`tv2/G1-TV2-01/static-checklist.md`",
              "TV1 đồng ý 12 dấu hiệu: `evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md` (`d63711f`); TV1 xác nhận lại trong review PR #17 ngày 12/12/2026 (`evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`)"],
     "missing": ["Không thiếu phần của TV2. Giới hạn: TV1 đồng ý trong phạm vi tài liệu TV2 và khớp SHA-256, chưa disassemble độc lập (xem `tv2/G3-TV2-03/tv1-review.md`)."],
     "steps": [
         step("G1-TV2-01.01", "Vẽ sơ đồ cơ chế", DONE, "Mã máy B1/B2/P1", "`scripts/tv2-make-diagram.py`", "`tv2/G1-TV2-01/images/pe-mechanism.png`", "Đã mở ảnh kiểm tra bố cục và địa chỉ", "Ảnh sơ đồ", "Không", "Không", "Không", "Có sơ đồ PE và ba luồng"),
         step("G1-TV2-01.02", "Viết ghi chú PE", DONE, "PE format, export Ghidra", "`tv2/G1-TV2-01/pe-notes.md`", "Ghi chú", "Link checker", "`tv2/G1-TV2-01/pe-notes.md`", "Không", "Không", "Không", "Giải thích được import sẵn khác resolve lúc chạy"),
         step("G1-TV2-01.03", "Lập static-checklist", DONE, "Kết quả phân tích", "`tv2/G1-TV2-01/static-checklist.md`", "Checklist", "Link checker", "`tv2/G1-TV2-01/static-checklist.md`", "Không", "Không", "Không", "Có dấu hiệu, vị trí, cách kiểm và lỗi hiểu nhầm"),
         step("G1-TV2-01.04", "Thống nhất dấu hiệu với TV1", DONE, "`tv2/G1-TV2-01/static-checklist.md`", "Trao đổi nhóm", "Xác nhận của TV1", "Đối chiếu bảng 12 dấu hiệu của TV1 với checklist và features trong `tv2/G3-TV2-03/tv1-review.md` (mục ba câu hỏi)", "`evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md` (`d63711f`), `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`", "TV1 dựa trên tài liệu TV2, không disassemble độc lập; câu \"E1/E2 thuộc test\" theo split đề xuất cũ, split TV4 xếp vào diagnostic", "Không", "Không", "Có ghi nhận TV1 đồng ý hoặc yêu cầu sửa"),
     ]},
    {"id": "G1-TV2-02", "folder": "evidence/G1/TV2/G1-TV2-02", "title": "Phân tích B1/B2 bằng Ghidra", "status": DONE,
     "have": ["`evidence/G1/TV2/G1-TV2-02/b1-b2-comparison.md`", "`evidence/G1/TV2/G1-TV2-02/ghidra-headless/`", "`scripts/tv2-ghidra.ps1`", "`scripts/ghidra/Tv2Export.java`", "`evidence/G1/TV2/G1-TV2-02/gui-images.md`"],
     "missing": ["Không thiếu. Giới hạn: bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu lấy từ export headless (`evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`). Chú thích `B1-strings.png` đã hiệu đính ngày 13/12/2026 theo review TV1 trên PR #17; dải tiêu đề trong ảnh còn câu cũ, ảnh không chụp lại."],
     "steps": [
         step("G1-TV2-02.01", "Build và định danh B1/B2", DONE, "Source TV1", "`scripts/tv2-build.ps1`", "`evidence/TV2-shared/build/20261118-094956/build-manifest.json`", "So SHA-256 trước khi nhập Ghidra", "Build manifest", "Không", "MSVC", "Không", "Có SHA-256 và provenance"),
         step("G1-TV2-02.02", "Phân tích headless", DONE, "B1.exe, B2.exe", "`scripts/tv2-ghidra.ps1`", "`ghidra-headless/`", "Đối chiếu với extractor", "`evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv`", "Không", "Ghidra 12.2, JDK 25", "Không", "Có imports, strings, calls, decompile"),
         step("G1-TV2-02.03", "Lập bảng B1/B2", DONE, "Export Ghidra", "`detectors/tv2/tv2report.py`", "`b1-b2-comparison.md`", "Đọc lại bảng, kiểm tham chiếu chuỗi", "`b1-b2-comparison.md`", "Không", "G1-TV2-02.02", "Không", "Chỉ ra B2 resolve theo tên, không hash"),
         step("G1-TV2-02.04", "Chụp ảnh GUI", DONE, "Bản sao project Ghidra đã phân tích", "`scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026)", "`evidence/G1/TV2/G1-TV2-02/images/`", "Mở 6 ảnh, so với phiếu 1–6 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py`", "`evidence/G1/TV2/G1-TV2-02/gui-images.md`", "Bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu dựa vào export headless", "Không", "Không", "Có 6 ảnh B1/B2 từ Ghidra"),
     ]},
    {"id": "G1-TV2-03", "folder": "evidence/G1/TV2/G1-TV2-03", "title": "Chuỗi bằng chứng API hashing trong P1", "status": DONE,
     "have": ["`evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`", "`evidence/G1/TV2/G1-TV2-03/p1-decompile-annotated.md`", "`evidence/G1/TV2/G1-TV2-03/ghidra-headless/`", "`evidence/G1/TV2/G1-TV2-03/gui-images.md`"],
     "missing": ["Không thiếu. Giới hạn: ảnh `P1-4-pointer-use.png` không chứa lời gọi resolver `0x1509`; quan hệ resolver → con trỏ được dùng ở `0x15B1` lấy từ `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`."],
     "steps": [
         step("G1-TV2-03.01", "Truy chuỗi trên một binary P1", DONE, "P1.exe", "`detectors/tv2/tv2analysis.py`", "Features P1", "Test chuỗi cùng binary", "`p1-evidence-chain.md`", "Không", "G1-TV2-02.01", "Không", "Đủ export → hash → so sánh → resolve → dùng con trỏ"),
         step("G1-TV2-03.02", "Đối chiếu bằng Ghidra", DONE, "Export Ghidra P1", "`detectors/tv2/tv2crosscheck.py`", "`ghidra-crosscheck.csv`", "RVA và mnemonic khớp", "`evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv`", "Không", "G1-TV2-03.01", "Không", "Mọi lệnh chuỗi có trong Ghidra"),
         step("G1-TV2-03.03", "Chụp ảnh decompile chú thích", DONE, "Bản sao project Ghidra đã phân tích", "`scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026)", "`evidence/G1/TV2/G1-TV2-03/images/`", "Mở 4 ảnh, so với phiếu 7–10 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py`", "`evidence/G1/TV2/G1-TV2-03/gui-images.md`", "Ảnh P1-4 không có lời gọi resolver `0x1509` trong khung nhìn; quan hệ resolver → con trỏ nằm trong `p1-evidence-chain.md`", "Không", "Không", "Có 4 ảnh P1"),
     ]},
    {"id": "G2-TV2-01", "folder": "evidence/G2/TV2/G2-TV2-01", "title": "Baseline D0", "status": DONE,
     "have": ["`configs/tv2/d0.json`", "`tv2/G2-TV2-01/d0-rule.md`", "`evidence/G2/TV2/G2-TV2-01/d0-dev-results.md`", "`evidence/G2/TV2/G2-TV2-01/runs/`", "`evidence/G2/TV2/G2-TV2-01/gui-images.md`"],
     "missing": ["Không thiếu."],
     "steps": [
         step("G2-TV2-01.01", "Viết extractor và rule D0", DONE, "Binary", "`detectors/tv2/`, `configs/tv2/d0.json`", "CLI `tv2detect.py`", "`tests/tv2/test_tv2.py`", "Source, config", "Không", "Capstone", "Không", "Chạy được trên binary thật"),
         step("G2-TV2-01.02", "Chạy tập phát triển", DONE, "Split dev", "`scripts/tv2-evaluate-all.ps1`", "`runs/`", "Evaluator, schema", "`d0-dev-results.md`", "Không", "Rule lock", "Không", "Có kết luận và vị trí bằng chứng từng mẫu"),
         step("G2-TV2-01.03", "Chụp ảnh match", DONE, "Bản sao project Ghidra đã phân tích", "`scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026)", "`evidence/G2/TV2/G2-TV2-01/images/`", "Mở 3 ảnh, so với phiếu 11–13 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py`", "`evidence/G2/TV2/G2-TV2-01/gui-images.md`", "Không", "Không", "Không", "Có 3 ảnh D0-C1, C2, C3"),
     ]},
    {"id": "G2-TV2-02", "folder": "evidence/G2/TV2/G2-TV2-02", "title": "Đối chứng B3–B6", "status": CHECKED,
     "have": ["`samples/tv2_controls/`", "`evidence/G2/TV2/G2-TV2-02/control-signals.md`", "`evidence/G2/TV2/G2-TV2-02/ghidra-headless/`", "`evidence/G2/TV2/G2-TV2-02/gui-images.md`"],
     "missing": ["Xác nhận cuối của TV4 cho TV2C-B3..B6: `evaluation/ground-truth.csv` ghi nhãn `approved` cho bốn mẫu, nhưng `evaluation/manifest.csv` vẫn ghi `record_status=proposed_control`."],
     "steps": [
         step("G2-TV2-02.01", "Viết và build bốn mẫu đề xuất", DONE, "Điều kiện PDF", "`samples/tv2_controls/`", "Binary TV2C-B3..B6", "Build log, SHA-256", "Build manifest", "Không", "MSVC", "Không", "Đúng điều kiện B3/B6 và B4/B5"),
         step("G2-TV2-02.02", "Phân tích bằng Ghidra và D0", DONE, "Binary đối chứng", "`scripts/tv2-ghidra.ps1`", "`control-signals.md`", "Đối chiếu Ghidra, D0", "`control-signals.md`", "Không", "G2-TV2-01", "Không", "Có bảng dấu hiệu và FP/FN"),
         step("G2-TV2-02.03", "Chụp ảnh Ghidra", DONE, "Bản sao project Ghidra đã phân tích", "`scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026)", "`evidence/G2/TV2/G2-TV2-02/images/`", "Mở 5 ảnh, so với phiếu 14–18 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py`", "`evidence/G2/TV2/G2-TV2-02/gui-images.md`", "Không", "Không", "Không", "Có ảnh B3, B4, B6"),
         step("G2-TV2-02.04", "TV4 xác nhận mẫu", CHECKED, "Source và bảng dấu hiệu", "Trao đổi nhóm", "Xác nhận TV4", "So SHA-256, nhãn và trạng thái B3–B6 với `evaluation/manifest.csv`, `evaluation/ground-truth.csv` (TV4, 11/12/2026)", "`evaluation/ground-truth.csv`, `evaluation/manifest.csv`, `evidence/G3/TV2/G3-TV2-01/official-split-results.md`", "Nhãn ghi `approved` nhưng manifest vẫn ghi `proposed_control`; cần TV4 nói rõ đã nhận bốn mẫu làm đối chứng chính thức", "TV4", "Hỏi TV4, lưu câu trả lời vào `evidence/TV2-shared/team/`", "TV4 chấp nhận hoặc yêu cầu sửa"),
     ]},
    {"id": "G2-TV2-03", "folder": "evidence/G2/TV2/G2-TV2-03", "title": "Static features, bàn giao D1 và khóa rule", "status": DONE,
     "have": ["`detectors/tv2/tv2features.py`", "`schemas/tv2/static-features-1.0.schema.json`", "`tv2/G2-TV2-03/features.md`", "`tv2/G2-TV2-03/rule-changelog.md`", "`tv2/G2-TV2-03/D1-HANDOFF.md`", "`configs/tv2/locks/rule-lock-1.0.1.json`", "`configs/tv2/locks/lock-commits.json`", "`evidence/G2/TV2/G2-TV2-03/features-dev-summary.md`", "`evidence/G2/TV2/G2-TV2-03/missing-evidence-examples.md`",
              "`evidence/G2/TV2/G2-TV2-03/d1-input-dev/`", "`evidence/G2/TV2/G2-TV2-03/d1-input-test/`", "`evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`", "`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`",
              "TV4 dùng định dạng `tv2-d1-static-input/1.0` và quy ước `null` của TV2 (`configs/tv4/d1-config.json`); bản freeze tuần 7 của TV4 trỏ tới lock 1.0.1 (`configs/tv4/experiment-freeze-week7.json`)"],
     "missing": ["Không thiếu phần của TV2. Ghi chú cho nhóm: nhánh static bên trong D1 khác SR-R1 ở hai điểm, và 7/11 hash trong freeze của TV4 không khớp nội dung đã commit (xem `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`)."],
     "steps": [
         step("G2-TV2-03.01", "Trích đặc trưng và schema", DONE, "Binary", "`detectors/tv2/tv2features.py`", "Features JSON", "Schema, test đổi tên, test ổn định", "`features-dev-summary.md`", "Không", "G2-TV2-01", "Không", "Mỗi đặc trưng có kiểu, trạng thái, bằng chứng"),
         step("G2-TV2-03.02", "Ví dụ thiếu bằng chứng", DONE, "P1, B6, E1, B2", "`detectors/tv2/tv2report.py`", "`missing-evidence-examples.md`", "Schema", "`missing-evidence-examples.md`", "Không", "G2-TV2-03.01", "Không", "Có ví dụ lỗi, không hỗ trợ, thiếu quan hệ"),
         step("G2-TV2-03.03", "Adapter cho D1", DONE, "Features", "`detectors/tv2/tv2d1adapter.py`", "`d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/`", "Schema, test contract; đối chiếu `configs/tv4/d1-config.json` và kết quả D1 của TV4; chạy nhánh static của D1 trên 13 bản ghi", "`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`", "Không", "TV4", "Không", "Có bản ghi hợp lệ theo schema và TV4 dùng được"),
         step("G2-TV2-03.04", "Khóa rule bằng checksum", DONE, "Code, config, schema, manifest", "`detectors/tv2/tv2freeze.py`", "`configs/tv2/locks/`", "`tv2freeze.py verify`", "Lock 1.0.0 và 1.0.1", "Không", "Không", "Không", "Lock kiểm tra được"),
         step("G2-TV2-03.05", "Commit khóa", DONE, "Lock 1.0.1", "Git", "Commit `1befa67`", "So SHA-256 từng tệp trong commit với lock", "`configs/tv2/locks/lock-commits.json`", "Không", "Không", "Không", "Có commit chứa đúng phiên bản lock"),
     ]},
    {"id": "G3-TV2-01", "folder": "evidence/G3/TV2/G3-TV2-01", "title": "Đánh giá và phân tích FP/FN", "status": DONE,
     "have": ["`evidence/G3/TV2/G3-TV2-01/error-analysis.md`", "`evidence/G3/TV2/G3-TV2-01/official-split-results.md`", "`evidence/G3/TV2/G3-TV2-01/runs/`", "`evidence/G3/TV2/G3-TV2-01/ghidra-headless/`", "`evidence/G3/TV2/G3-TV2-01/gui-images.md`"],
     "missing": ["Không thiếu."],
     "steps": [
         step("G3-TV2-01.01", "Chạy dev, test, probe theo lock", DONE, "Lock 1.0.1", "`scripts/tv2-evaluate-all.ps1`", "`runs/`", "Lock verify, evaluator", "`runs/`", "Không", "G2-TV2-03.04", "Không", "Có prediction gốc từng mẫu"),
         step("G3-TV2-01.02", "Phân tích lỗi", DONE, "Prediction, Ghidra", "`detectors/tv2/tv2report.py`", "`error-analysis.md`", "Kiểm chứng bằng symbol và Ghidra", "`error-analysis.md`", "Không", "G3-TV2-01.01", "Không", "Có vị trí và lý do từng lỗi"),
         step("G3-TV2-01.03", "Chụp ảnh FP", DONE, "Bản sao project Ghidra đã phân tích", "`scripts/tv2-capture-gui.ps1` (người dùng chạy 12/12/2026)", "`evidence/G3/TV2/G3-TV2-01/images/`", "Mở 4 ảnh, so với phiếu 19–22 của `tv2/HUONG-DAN-CHUP-ANH.docx` và SHA-256 mẫu trên dải tiêu đề; khóa SHA-256 từng ảnh đã đọc trong `GUI_SEEN` của `detectors/tv2/tv2report.py`", "`evidence/G3/TV2/G3-TV2-01/gui-images.md`", "Không", "Không", "Không", "Có 4 ảnh FP của TV2C-B5"),
         step("G3-TV2-01.04", "Đối chiếu cùng TV4", DONE, "`error-analysis.md`, nhãn và split TV4", "`scripts/tv2-evaluate-all.ps1 -Tag tv4split`", "`evidence/G3/TV2/G3-TV2-01/official-split-results.md`", "Chạy lại theo `evaluation/split.json` và chấm bằng `evaluation/ground-truth.csv`; so 26/26 kết quả với bảng của TV4; đọc phân tích FP của TV4", "`evidence/G3/TV2/G3-TV2-01/official-split-results.md`, `evaluation/error-analysis.md` (TV4, `62ada8e`)", "Không", "TV4", "Không", "Có kết quả theo split chính thức"),
     ]},
    {"id": "G3-TV2-02", "folder": "evidence/G3/TV2/G3-TV2-02", "title": "Báo cáo static detector", "status": BLOCKED,
     "have": ["`tv2/G3-TV2-02/static-detector-report.md` (mục 8 có hai ảnh GUI chú thích: chuỗi P1 và FP của D0 trên TV2C-B5)"],
     "missing": ["Bảng D0/D1 thực đo: D1 của TV4 đã chạy nhưng 13/13 mẫu `analysis_failed`. Telemetry lifecycle của TV3 đã khớp 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` và `TV2`; PR #8 còn mở), nhưng API-resolution còn `not_measured`, nên D1 chạy thử vẫn `analysis_failed` (mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`)."],
     "steps": [
         step("G3-TV2-02.01", "Viết báo cáo từ số liệu đo", DONE, "Run 1.0.1 theo split chính thức", "`detectors/tv2/tv2report.py`", "`tv2/G3-TV2-02/static-detector-report.md`", "Link checker, đối chiếu run", "Báo cáo", "Không", "G3-TV2-01", "Không", "Có cơ chế, rule, dữ liệu, kết quả, giới hạn"),
         step("G3-TV2-02.02", "Bảng D0/D1", BLOCKED, "Kết quả D1", "Báo cáo mục 7", "Bảng so sánh", "Đọc kết quả D1 của TV4 trên dev, test, diagnostic", "`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`", "Kết quả D1 có kết luận: cần telemetry API-resolution của TV3 trên 13 SHA-256 bộ chung (lifecycle đã có), rồi TV4 chạy lại D1 với `d1-input-*`", "TV3, TV4", "Chạy lại generator khi D1 có kết luận", "Có bảng D0/D1 cùng tập mẫu"),
     ]},
    {"id": "G3-TV2-03", "folder": "evidence/G3/TV2/G3-TV2-03", "title": "Kiểm tra cuối và review PoC TV1", "status": CHECKED,
     "have": ["`tv2/G3-TV2-03/tv1-review.md`", "`tv2/G3-TV2-03/tv4-docs-review.md`", "`evidence/G3/TV2/G3-TV2-03/final-check.md`", "`tv2/G2-TV2-03/rule-changelog.md`"],
     "missing": ["Review PR #11 (11/12/2026) đã đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch 09/12, xác nhận R14/R15 (`evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`).", "Review `d63711f`: hồ sơ R9 và batch `20261211-203259-830` khớp. TV2 đóng R9 với giới hạn, phê duyệt G1-TV1-02 và G1-TV1-03 (giới hạn R8) (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`). Đã đăng trên PR #11 (review `6300280977`, 21:23:06, trên `5e09c88`). PR #11 merge vào `dev` lúc 21:24:55 cùng ngày (`e91d141`), vào `TV2` qua merge `e2c93bb`.", "TV1 review PR #17 (12/12/2026, trên `5e663f8`): `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1; ba nhóm yêu cầu hiệu đính (đồng bộ trạng thái; phạm vi kết luận mạng, chú thích B1-strings, cách diễn đạt E1; cột trung vị) đã xử lý ngày 13/12/2026 (`evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`).", "Kiểm tra cuối 12/12/2026 sau khi có ảnh: thiếu 0 ảnh, 0 lỗi liên kết hoặc phiên bản (`evidence/G3/TV2/G3-TV2-03/final-check.md`).", "Báo cáo static chưa hoàn chỉnh: còn chờ bảng D0/D1 (G3-TV2-02.02).", "Đối chiếu tài liệu cuối của TV4 ngày 12/12/2026: 11/11 ý so được khớp kết quả TV2; 12 điểm TV4 cần sửa hoặc giải thích (SR-R1 là 5 quan hệ, dòng TV2 trong checklist nghiệm thu, freeze hash, lượt P1 batch 09/12...), chưa gửi TV4 (`tv2/G3-TV2-03/tv4-docs-review.md`)."],
     "steps": [
         step("G3-TV2-03.01", "Review PoC trên binary", DONE, "Source, docs TV1, Ghidra, batch correctness và ảnh R9 của TV1", "`tv2/G3-TV2-03/tv1-review.md`", "Checklist review", "Đối chiếu lệnh trong binary; kiểm lại hai batch (54 lượt, 206 tệp log), 13 SHA-256 bằng `tv1_batch()`; chín ảnh R9 bằng `tv1_r9()` và đọc từng ảnh", "`tv2/G3-TV2-03/tv1-review.md`, `evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`, `evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`, `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`", "Không", "Không", "Không", "Mỗi điểm có bằng chứng"),
         step("G3-TV2-03.02", "Kiểm tra phiên bản và liên kết", DONE, "Tài liệu, lock, run; tài liệu cuối của TV4", "`detectors/tv2/tv2linkcheck.py`, `tv4_docs_review()` trong `detectors/tv2/tv2report.py`", "`final-check.md`, `tv4-docs-review.md`", "Link checker; lượt 12/12/2026 sau khi có đủ 22 ảnh. Đối chiếu metric, split, 13 SHA-256, gói ZIP, compiler trong báo cáo, demo, slide, README, checklist của TV4 với run chính thức", "`final-check.md`, `tv2/G3-TV2-03/tv4-docs-review.md`", "Không", "Các task trên", "Chạy lại khi có thay đổi", "Không thiếu file, cùng phiên bản"),
     ]},
]
