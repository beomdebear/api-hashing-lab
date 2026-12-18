# Báo cáo phần static detector

Trạng thái: **bản thảo**. Còn chờ PR #22 của TV4, nguồn kết quả D1 ở mục 7 (chưa vào `dev`). Bộ binary và các mẫu `TV2C-*` do TV2 đề xuất, nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`). Kết quả chấm theo nhãn và split chính thức do TV4 công bố ngày 11/12/2026 (`evaluation/ground-truth.csv`, `evaluation/split.json`).

## 1. Mục tiêu

Phát hiện tĩnh việc một chương trình PE32+ x64 tìm API bằng hash của tên export. Detector chỉ đọc byte của binary và không chạy mẫu.

## 2. Cơ chế cần phát hiện

Import sẵn để loader điền IAT. Resolve động theo tên gọi `GetProcAddress` với tên có trong chương trình. API hashing không cần giữ tên đích: chương trình duyệt tên export, hash từng tên, so với giá trị đích rồi dùng tên khớp. Xem [ghi chú PE](../G1-TV2-01/pe-notes.md) và [sơ đồ](../G1-TV2-01/images/pe-mechanism.png).

## 3. Phương pháp

1. Đọc PE32+, import, `.pdata` và giải mã lệnh bằng Capstone.
2. Dựng CFG và lan truyền nhãn dữ liệu trong từng hàm, kèm tóm tắt hàm để đi qua lời gọi và tham số out.
3. Dùng phụ thuộc điều khiển để biết tên export chỉ được giữ khi phép so hash đúng.
4. Ghi đặc trưng và vị trí bằng chứng vào tài liệu có schema.
5. Áp rule từ cấu hình có phiên bản. Phân tích lỗi cho `unknown`, không cho `negative`.

## 4. Rule

- **D0** ([chi tiết](../G2-TV2-01/d0-rule.md)): import `GetProcAddress`, có vòng giống hash, có lời gọi gián tiếp ngoài IAT. Rule chỉ xét đồng xuất hiện.
- **Static-only** (nhóm đồng ý: chỉ dùng static features TV2 giao cho D1, không dùng trace hay memory): cả năm quan hệ duyệt tên export, tên → hash, hash → so sánh, so sánh → chọn tên, tên → resolve phải được xác minh. Việc dùng con trỏ được báo cáo nhưng không bắt buộc, vì ở E1 không có lời gọi nào nối được với địa chỉ resolve (`rel.resolve_to_pointer_use` = `heuristic`, giá trị `false`) dù binary có đủ mã resolve.
- Danh sách đặc trưng ở [features.md](../G2-TV2-03/features.md). Lịch sử thay đổi ở [rule-changelog.md](../G2-TV2-03/rule-changelog.md).

## 5. Dữ liệu và quy trình

- Build `20261118-094956`, MSVC `/Od /MD`, là bộ binary chung của nhóm. Lúc build cây nguồn có thay đổi chưa commit; đối chiếu sau đó cho thấy cả 17 tệp source giống nội dung commit `dc9887b`. Provenance ở `evidence/TV2-shared/build/20261118-094956/build-manifest.json`.
- Split chính thức của TV4: dev gồm B1, B2, TV2C-B3, TV2C-B4, P1; test gồm TV2C-B5, TV2C-B6, P2–P5; `diagnostic` gồm E1, E2. E1, E2 có mã API hashing nhưng không tới hành vi ghi marker (log correctness của TV1: E1 exit 10, E2 exit 20, không marker), nên được báo riêng và không tính vào metric chính.
- Split tạm của TV2 ngày 18/11/2026 xếp E1, E2 vào test. Kết quả đó giữ trong `evidence/G3/TV2/G3-TV2-01/error-analysis.md`; nhãn hai bản trùng nhau ở cả 13 mẫu.
- Năm mẫu probe chỉ có ở TV2, dùng để quan sát compiler.
- Rule được khóa trước khi chạy test. Lock hiện tại `1.0.1`, tạo lúc `2026-11-18T10:13:26+07:00`, gồm checksum code, config, schema và manifest.
- Commit `1befa67` do người dùng tạo chứa đúng các tệp của lock này; đã đối chiếu từng SHA-256.

## 6. Kết quả thực đo

Run: dev `R-20261211T135522Z-dev-1.0.1-tv4split`, test `R-20261211T135522Z-test-1.0.1-tv4split`, diagnostic `R-20261211T135524Z-diagnostic-1.0.1-tv4split`, probe `R-20261118T031328Z-probe-1.0.1`. So với lượt 1.0.1 ngày 18/11/2026, lượt chấm theo split chính thức có 13/13 features và 26/26 prediction giống hệt (`evidence/G3/TV2/G3-TV2-01/official-split-results.md`). Lock 1.0.0 và 1.0.1 cho cùng kết luận trên tập test.

| Tập | Detector | Số mẫu | Phân tích ok | TP | TN | FP | FN | Unknown | Precision | Recall | F1 | Trung vị ms | `metrics.json` median ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | d0 | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 41.5 | 41.5 |
| dev | static-only | 5 | 5 | 1 | 4 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 41.5 | 41.5 |
| test | d0 | 6 | 6 | 4 | 1 | 1 | 0 | 0 | 0.8 | 1.0 | 0.8889 | 133.25 | 138.5 |
| test | static-only | 6 | 6 | 4 | 2 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 133.25 | 138.5 |
| diagnostic | d0 | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 124.3 | 131.9 |
| diagnostic | static-only | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 1.0 | 1.0 | 1.0 | 124.3 | 131.9 |

Cột "Trung vị ms" là trung vị thông thường của thời gian trích đặc trưng từng mẫu, tính lại từ `per-sample.csv`: với số mẫu chẵn, lấy trung bình hai giá trị ở giữa. Cột "`metrics.json` median ms" chép nguyên trường `analysis_ms.median` của run; `detectors/tv2/tv2evaluate.py` tính trường này bằng `times[len(times) // 2]`, tức phần tử thứ ⌊n/2⌋+1 sau khi sắp xếp. Khi số mẫu chẵn, đó là giá trị giữa phía trên chứ không phải trung vị thông thường; khi số mẫu lẻ, hai cột bằng nhau. Các `metrics.json` đã lưu không bị sửa.

### Từng mẫu của test và diagnostic

| Mẫu | Tập | SHA-256 | Nhãn TV4 | D0 | Static-only |
|---|---|---|---|---|---|
| P2 | test | C0A9BE62C1B2B7EF… | positive | positive (TP) | positive (TP) |
| P3 | test | 9D9F49C84A60E629… | positive | positive (TP) | positive (TP) |
| P4 | test | 9750799FF7B91A59… | positive | positive (TP) | positive (TP) |
| P5 | test | 0ABF1577D295D3B1… | positive | positive (TP) | positive (TP) |
| TV2C-B5 | test | EB8A4426E124E966… | negative | positive (FP) | negative (TN) |
| TV2C-B6 | test | 6E7DCBA2D1CAAA8E… | negative | negative (TN) | negative (TN) |
| E1 | diagnostic | 2916E4F9E886E863… | positive | positive (TP) | positive (TP) |
| E2 | diagnostic | F24E0C6E2066452C… | positive | positive (TP) | positive (TP) |

Lý do và vị trí bằng chứng từng mẫu nằm trong `evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135522Z-test-1.0.1-tv4split/per-sample.csv` và `evidence/G3/TV2/G3-TV2-01/runs/R-20261211T135524Z-diagnostic-1.0.1-tv4split/per-sample.csv`. Phân tích lỗi ở `evidence/G3/TV2/G3-TV2-01/error-analysis.md`.

## 7. Bảng D0/D1

Nguồn: ba bảng `per-sample.csv` của TV4 ở PR #22 (`codex/quyen-g3-final` ở `5db1504`, chưa vào `dev`), đọc tại `5db1504` bằng `git show`: `5db1504:evidence/G2/TV4/G2-TV4-03/dev-eval/per-sample.csv`, `5db1504:evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv`, `5db1504:evidence/G3/TV4/G3-TV4-01/diagnostic-eval/per-sample.csv`. TV4 chấm D1 v1.3.0 (`configs/tv4/d1-config.json`) trên đầu vào static `d1-input-*` của TV2, bảng Procmon 13 mẫu của TV3 và bảng x64dbg `5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv`. Dòng D0 và SR-R1 là prediction của TV2 (cột `evidence_ref` trỏ về run ở mục 6). Chỉ evaluator của TV4 đọc nhãn.

### Metric

| Tập | Chế độ | Chấm | TP | TN | FP | FN | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|---|
| dev | D0 | 5/5 | 1 | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| dev | SR-R1 | 5/5 | 1 | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| dev | D1 | 5/5 | 1 | 4 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| dev | Dynamic-only | 5/5 | 0 | 4 | 0 | 1 | — | 0.000 | 0.000 | 0.000 |
| test | D0 | 6/6 | 4 | 1 | 1 | 0 | 0.800 | 1.000 | 0.889 | 0.500 |
| test | SR-R1 | 6/6 | 4 | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| test | D1 | 6/6 | 4 | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| test | Dynamic-only | 6/6 | 0 | 2 | 0 | 4 | — | 0.000 | 0.000 | 0.000 |
| diagnostic | D0 | 2/2 | 2 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | — |
| diagnostic | SR-R1 | 2/2 | 2 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | — |
| diagnostic | D1 | 2/2 | 2 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | — |
| diagnostic | Dynamic-only | 2/2 | 0 | 0 | 0 | 2 | — | 0.000 | 0.000 | — |

TV2 tính lại các số trên từ cột `outcome` của ba bảng. Dấu — là mẫu số bằng 0. Nhóm `diagnostic` báo riêng, không cộng vào test.

### Từng mẫu

| Mẫu | Tập | Nhãn TV4 | D0 | SR-R1 | D1 | Dynamic-only |
|---|---|---|---|---|---|---|
| B1 | dev | negative | TN | TN | TN (`not_detected`) | TN (`not_detected`) |
| B2 | dev | negative | TN | TN | TN (`dynamic_resolution_observed`) | TN (`dynamic_resolution_observed`) |
| P1 | dev | positive | TP | TP | TP (`api_hashing_detected`) | FN (`dynamic_resolution_observed`) |
| TV2C-B3 | dev | negative | TN | TN | TN (`dynamic_resolution_observed`) | TN (`dynamic_resolution_observed`) |
| TV2C-B4 | dev | negative | TN | TN | TN (`not_detected`) | TN (`not_detected`) |
| P2 | test | positive | TP | TP | TP (`api_hashing_detected`) | FN (`dynamic_resolution_observed`) |
| P3 | test | positive | TP | TP | TP (`api_hashing_detected`) | FN (`dynamic_resolution_observed`) |
| P4 | test | positive | TP | TP | TP (`api_hashing_detected`) | FN (`dynamic_resolution_observed`) |
| P5 | test | positive | TP | TP | TP (`api_hashing_detected`) | FN (`dynamic_resolution_observed`) |
| TV2C-B5 | test | negative | FP | TN | TN (`dynamic_resolution_observed`) | TN (`dynamic_resolution_observed`) |
| TV2C-B6 | test | negative | TN | TN | TN (`dynamic_resolution_observed`) | TN (`dynamic_resolution_observed`) |
| E1 | diagnostic | positive | TP | TP | TP (`api_hashing_detected`) | FN (`not_detected`) |
| E2 | diagnostic | positive | TP | TP | TP (`api_hashing_detected`) | FN (`not_detected`) |

### Kiểm lại của TV2

- D0, SR-R1: 26/26 dòng trùng TP/TN/FP/FN với `per-sample.csv` của TV2; `evidence_ref` trỏ tới 3/3 run chính thức (`evidence/G3/TV2/G3-TV2-01/official-split-results.md`, mục 5).
- D1: TV2 gọi lại các hàm D1 của TV4 trong bộ nhớ trên cùng đầu vào: 13/13 mẫu cùng trạng thái với bảng TV4 (mục 5.4 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`).
- Tái lập toàn bộ: ngày 18/12/2026, TV2 chạy `python scripts/run_week8_eval.py --g3 --out-root <thư mục tạm>` của TV4 (Python 3.11.9) trong một worktree tách tại `5db1504`: 52/52 dòng theo mẫu và 12/12 ma trận nhầm lẫn (tập × chế độ) trùng bản TV4 đã commit. So theo tập, chế độ, mẫu, SHA-256, nhãn, trạng thái, kết luận nhị phân và TP/TN/FP/FN; bỏ qua thời gian đo và đường dẫn đầu ra.

### Đọc bảng

- D0 và D1 khác kết quả ở 1/13 mẫu: TV2C-B5 (test): D0 FP, D1 TN (nhánh static `get_proc_address_without_hash_chain`; dynamic 3 lượt hợp lệ trong 6 lượt Procmon và x64dbg; lý do D1 ghi: "Quan sát được phân giải API động nhưng không có đủ chuỗi bằng chứng API hashing.").
- SR-R1 và D1 cùng kết quả ở 13/13 mẫu. Trên bộ này, thêm dữ liệu động không đổi F1 so với SR-R1.
- Dynamic-only không có dự đoán dương trên 7 mẫu dương: `dynamic_resolution_observed` ở P1, P2, P3, P4, P5; `not_detected` ở E1, E2. `dynamic_resolution_observed` chỉ cho biết có resolve lúc chạy, không phân biệt tìm theo hash hay theo tên, nên được chấm là âm.
- E1, E2 là TP của D0, SR-R1 và D1 vì cả ba dựa vào mã có trong binary; debugger không thấy resolve ở các lượt của hai mẫu này, nên dynamic-only trả `not_detected`.

### Giới hạn của bảng

- Không phải lượt chấm mù. Freeze G3 ghi: "First test 2026-12-11. D1 revised 2026-12-13 to 2026-12-15. G3 is a post-test replay." (mục 6.2 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`). Lock 1.0.1 của D0 và SR-R1 có trước lượt test (commit `1befa67`).
- Test chỉ có 2 mẫu âm (TV2C-B5, TV2C-B6), và người viết rule biết source mẫu.
- Bảng x64dbg do TV4 lập từ log của TV3; log nằm ngoài Git và TV2 không đọc. 18/39 lượt được đổi trạng thái thu sau khi đối soát log. Nếu giữ trạng thái ban đầu, D1 trả `analysis_failed` ở 7/13 mẫu (E1, E2, P3, P5, TV2C-B3, TV2C-B4, TV2C-B5) (mục 5.4 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`). TV3 đã xác nhận các hiệu chỉnh này ở `evidence/G3/TV3/G3-TV3-01/runtime-full/operator-confirmation.md`.
- PR #22 chưa vào `dev`. Các tệp cùng đường dẫn trong `TV2` hiện là lượt chấm cũ; bảng trên đọc theo `5db1504`.

Đầu vào static cho D1 ở [D1-HANDOFF.md](../G2-TV2-03/D1-HANDOFF.md); đối chiếu chi tiết ở `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`.

## 8. Ví dụ demo theo kết quả thực đo

| Ví dụ | Binary | Run | Điều quan sát |
|---|---|---|---|
| Chuỗi đầy đủ | P1, `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787` | `R-20261211T135522Z-dev-1.0.1-tv4split` | Cả D0 và static-only báo dương; chuỗi RVA ở `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md` |
| Báo động nhầm của D0 | TV2C-B5, `EB8A4426E124E9660B8E7B73F8B6D52AE596AC015F14809D85AC12B747ADFA38` | `R-20261211T135522Z-test-1.0.1-tv4split` | D0 báo dương vì ba dấu hiệu cùng có mặt; static-only báo âm vì không có luồng tên export → hash |
| D1 không lặp lại FP của D0 | TV2C-B5, `EB8A4426E124E9660B8E7B73F8B6D52AE596AC015F14809D85AC12B747ADFA38` | `5db1504:evidence/G3/TV4/G3-TV4-01/test-eval/d1-out/d1/S-EB8A4426E1.json` (PR #22); lượt x64dbg của TV3: `B5_20261215-232226-082_0fa789f7`, `B5_20261215-232245-363_add7818b`, `B5_20261215-232339-121_f84a2208` | D1 `dynamic_resolution_observed`: nhánh static `get_proc_address_without_hash_chain`; dynamic 3 lượt hợp lệ trong 6 lượt Procmon và x64dbg; lý do D1 ghi: "Quan sát được phân giải API động nhưng không có đủ chuỗi bằng chứng API hashing." |
| D1 trên chuỗi đầy đủ | P1, `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787` | `5db1504:evidence/G2/TV4/G2-TV4-03/dev-eval/d1-out/d1/S-0277D53B11.json` (PR #22); lượt x64dbg của TV3: `P1_20261215-121351-772_f7a59a96`, `P1_20261215-121410-975_b7afb22b`, `P1_20261215-121643-520_5f688406` | D1 `api_hashing_detected`: nhánh static `full_api_hashing_chain`; dynamic 3 lượt hợp lệ trong 6 lượt Procmon và x64dbg; lý do D1 ghi: "Bằng chứng kép: static xác nhận chuỗi API hashing và runtime xác nhận resolve động." |

Ảnh GUI Ghidra có chú thích của hai ví dụ đầu. Dải tối phía trên mỗi ảnh do script ghép sau khi chụp; cách tạo ảnh và điều TV2 đọc được trong từng ảnh ở `evidence/G1/TV2/G1-TV2-03/gui-images.md` và `evidence/G3/TV2/G3-TV2-01/gui-images.md`.

![P1: tên export được hash rồi so với giá trị đích](../../evidence/G1/TV2/G1-TV2-03/images/P1-2-export-hash-compare.png)

![TV2C-B5: GetProcAddress nhận hằng chuỗi tên API, không lấy tên từ hash](../../evidence/G3/TV2/G3-TV2-01/images/B5-FP-D0-resolve-by-name.png)

D0 không bị chỉnh để bỏ sót mẫu nào. Trên tập test chính thức, D0 không có FN.

## 9. Giới hạn đã quan sát

- Tập mẫu nhỏ, các P/E cùng một họ PoC và cùng source dùng chung. Người viết rule biết source, nên điểm số không chứng minh khả năng tổng quát.
- GCC `-O2`: hai probe `partial` do hết ngân sách ở hàm runtime. Với P1, extractor chỉ truy tới AddressOfNames sau khi resolver bị inline vào `main`.
- MSVC `/O2`: chuỗi vẫn được xác minh ở P1 và P3 dù hàm hash bị inline.
- D0-C3 phân biệt yếu vì mã khởi động CRT đã có lời gọi gián tiếp ngoài IAT.
- Hash-like loop của D0 báo nhầm trên mã runtime MinGW.
- Quét tuyến tính của D0 tính cả mã mà luồng điều khiển không tới, như ba lời gọi gián tiếp trong E1 mà Ghidra không disassemble (MSVC báo C4702 khi build E1).

## 10. Giới hạn chưa kiểm tra

- Resolver tự tính địa chỉ qua AddressOfOrdinals và AddressOfFunctions, duyệt PEB, PE32, packer hoặc mã làm rối đều chưa có mẫu thử.
- Dữ liệu lúc chạy chỉ có ở mức từng lượt: bảng x64dbg 39 lượt TV4 dùng cho D1 (`5db1504:evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv`; PR #22, chưa vào `dev`) trùng 13/13 SHA-256 bộ chung và đo API-resolution: `not_observed` 12, `observed` 27. TV2 chưa đối chiếu từng API hay địa chỉ resolve lúc chạy với RVA trong chuỗi tĩnh, vì log x64dbg nằm ngoài Git.

## 11. Tái lập

Xem [README-TV2.md](../../README-TV2.md).
