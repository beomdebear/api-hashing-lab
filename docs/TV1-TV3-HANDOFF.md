# Bàn giao bộ binary chung giữa TV1, TV2, TV3 và TV4

Ngày 07/12/2026, nhóm chốt phương án A dùng nguyên 13 EXE của TV2, build `20261118-094956`. Biên bản `origin/TV2:evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` ghi lựa chọn của TV1 và xác nhận của TV3, TV4 do TV2 báo lại. Tin gốc của TV3 và TV4 còn thiếu.

TV1 đã nhận gói và [đối chiếu SHA-256 của 13 EXE](TV1-COMMON-BINARY-CHECK.md). Cả hai batch correctness trên bộ chung đều đạt 27/27 PASS. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md) Xem [quy trình VM](TV1-NEXT-STEPS.md).

| Thành viên | Bàn giao |
|---|---|
| TV2 | Gói gốc, checksum, manifest, provenance nguồn, build log và static features. |
| TV1 | Correctness theo từng run và SHA-256 của B1, B2, P1–P5, E1, E2. |
| TV3 | Runtime và dynamic features trên cùng bộ. Ghi SHA-256, run ID, PID, Windows build, module base của EXE, module chứa đích gọi và RVA nếu thu được, cùng trạng thái collector. |
| TV4 | Manifest, nhãn, split chính thức, tích hợp D1 và evaluator. |

TV2 ghi nhận PE linker timestamp của B1 trùng thời điểm build. Build lại có thể tạo SHA-256 khác dù dùng cùng compiler. Mọi thành viên dùng nguyên gói đã chốt và ghép bằng chứng theo SHA-256 của từng mẫu.

## Correctness lịch sử của TV1

| Mẫu | Build ID | SHA-256 |
|---|---|---|
| B1 | `20261102-071051-495` | `8BC030497FBF144C3A6A0BDA35EC8E474111686A687FD9A660B97B5DDE88F327` |
| B2 | `20261103-075931-423` | `546C2B771087AD12A470632AD6CA83B1960BCD4901D02DFD3EBAEFDBB22AB183` |
| P1 | `20261103-081901-822` | `DDFB2A2903D6D63C822831BF8650B57F56A2CAA710585154BF14DBE46E04B215` |

Mỗi mẫu có một run PASS với `collector_status=not_collected`. SHA-256 của cả ba EXE lịch sử đã được đối chiếu lại ở workspace. Source commit lúc build và thông tin VM còn cần xác minh. PR #3 chứa source, bản tóm tắt correctness và audit. Binary và log cục bộ nằm trong `artifacts/`.

## Đầu ra có thể dùng sau đối chiếu

| Nguồn | Đầu ra và phạm vi sử dụng |
|---|---|
| TV2, PR #10 `3c87301` | Build logs và provenance trong `evidence/TV2-shared/`. Static analysis B1/B2/P1 ở G1, static features, D0 và STATIC-ONLY ở G2/G3, ground truth tạm tại `configs/tv2/ground-truth-provisional.csv`. Run test `R-20261118T031327Z-test-1.0.1` có tám mẫu, D0 ghi 6 TP, 1 TN, 1 FP và 0 FN. STATIC-ONLY ghi 6 TP, 2 TN, 0 FP và 0 FN. [Báo cáo TV2](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G3-TV2-02/static-detector-report.md) |
| TV3, `main` tại `d55a18e` | Trace/debug B1/B2/P1, module map/RVA và bảng dynamic features. Batch Procmon có 9/9 dòng collector `success` trong bảng dynamic features, với resolution và indirect call `not_measured` ở batch đó. Bảng run summary giữ `pending_verification` từ bước runner. Cả 9 SHA-256 của batch khác bộ chung. Trace P1 debugger riêng cũng khác SHA-256. Dùng làm ví dụ phương pháp thu. [Dynamic features](https://github.com/beomdebear/api-hashing-lab/tree/d55a18e/evidence/G2/TV3) |
| TV4, PR #12 `2e04bbc`, tuần 2 `0775ff2` | Manifest/ground truth tuần 1 khớp ZIP. Runner tuần 2 có kết quả fixture. Hai tệp `evaluation/split.json` và `evaluation/evaluate.py` ở nhánh tuần 2 đều rỗng. TV2 có adapter và năm bản ghi static đầu vào D1 dành cho tập phát triển. Chưa thấy D1 hoặc kết quả evaluator của TV4 trên bộ chung. Split theo biên bản TV2 dùng B1/B2/P1/B3/B4 cho phát triển và giữ P2–P5/E1/E2/B5/B6 cho test. [PR #12](https://github.com/beomdebear/api-hashing-lab/pull/12) |

Ghép bản ghi theo SHA-256 đầy đủ và theo run ID khi cùng phiên thu. Ground truth và split thuộc luồng đánh giá. `role`, `variant` và `group` phục vụ quản lý danh mục. Giữ nguyên detector khi báo cáo kết quả test.

## Sau thực nghiệm 11/12/2026

Hai batch `20261209-091442-620` và `20261211-203259-830` có 27/27 PASS mỗi batch và ghi `collector_status=not_collected` ở mọi lượt. Dùng run ID đúng batch khi trích dẫn kết quả. TV3 cần bàn giao trace và collector status theo SHA-256 bộ chung. TV4 còn chốt manifest, split và evaluator. [Kết quả theo batch](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

R8 đã đóng với giới hạn. Static checklist được đối chiếu theo minh chứng công bố của TV2. R9 ở `WAITING_REVIEW`. Hai ảnh correctness đọc lại CSV đã khớp theo run ID. Ảnh mạng preflight 11/12 chưa xác nhận trực tiếp trạng thái mạng khi checker chạy. [Bảng đối chiếu 12 dấu hiệu](../evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md) · [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)
