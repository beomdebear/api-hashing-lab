# Đề xuất cập nhật PR #11 — 11/12/2026

## Tiêu đề

TV1 — Xác minh batch 11/12, bổ sung hồ sơ R9 và phản hồi R1–R15

## Mô tả đề xuất

TV1 đề nghị nghiệm thu bằng batch `20261211-203259-830` đã đối chiếu trên build chung `20261118-094956`, build con `20261118-094958-476`. Kết quả **27/27 PASS**, đủ ba lượt mỗi mẫu. B1/B2/P1–P5 exit 0 với 21 marker hợp lệ. E1/E2 exit 10/20 và vắng marker ở cả sáu lượt. Không có timeout hoặc lỗi runner ghi nhận.

CSV và 27 JSON khớp từng trường. SHA-256 khớp manifest và EXE trong gói. Hồ sơ lưu 103 tệp nguyên byte cùng checksum cho batch 11/12. Batch `20261209-091442-620` được giữ làm minh chứng lịch sử, cũng đạt 27/27 PASS. Collector ghi `not_collected` ở mọi lượt. Kết quả xác nhận correctness của mẫu. [So sánh hai batch](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

R9 chuyển sang `WAITING_REVIEW`. Hồ sơ có chín ảnh công bố, gồm snapshot `TV1-R9-Preflight-20261211`, adapter, mạng preflight, CPU/RAM, runtime và hai ảnh PowerShell đọc lại CSV. Đã đối chiếu ảnh tổng hợp và đủ 27 dòng chi tiết theo run ID. Hai ảnh correctness được chụp từ thao tác đọc dữ liệu sau phiên. Hai truy vấn tuyến mặc định còn thiếu đầu ra đầy đủ và chưa có bản ghi mạng gắn trực tiếp với lúc checker chạy. Nhờ TV2 xem xét giới hạn này khi quyết định nghiệm thu R9. [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)

Theo review TV2, R8 đóng với giới hạn, R14 và R15 đã xử lý. Strings B1/B2 thuộc cùng SHA-256 bộ chung, với input TV1 khớp `0620b59`. Các mục lịch sử thiếu tiếp tục ghi `missing`. TV1 đã đối chiếu 12 dấu hiệu bằng tài liệu và output TV2. Telemetry và kết quả D1 còn chờ đầu ra cùng SHA-256 và evaluator. [Phản hồi R1–R15](TV1-REVIEW-RESPONSE.md) · [Đối chiếu static checklist](../evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md)

## Commit gói R9 đã có trên nhánh

```text
d63711f docs(tv1): complete R9 evidence package for review
```

## Bản nháp lịch sử

<details>
<summary>Xem trao đổi, rà soát riêng tư và danh sách tệp ở các đợt trước</summary>

# PR thứ nhất của TV1

## Nội dung cập nhật đề xuất cho PR #11

> TV1 đã tiếp nhận ZIP TV2 build `20261118-094956` và xác minh thành công SHA-256 của ZIP và đủ 13 EXE. Chín mẫu TV1 cũng khớp manifest build con `20261118-094958-476`. Báo cáo chi tiết nằm trong `docs/TV1-COMMON-BINARY-CHECK.md`.
>
> Đã xử lý ba góp ý bổ sung của TV2. README P1 phân biệt kết quả exit 0 từng được ghi nhận với log exit code audit gốc còn thiếu. README B1/B2 dẫn tới log imports đã bổ sung và ghi rõ strings còn thiếu. Thống kê công bố là 18 tệp lịch sử nguyên byte và 5 bản đã biên tập. TV2 đã đồng ý 11/13 mục. R8 và R9 vẫn mở.
>
> Snapshot VM của TV1 chưa được tạo, nên khả năng khôi phục và tái lập môi trường của riêng TV1 còn hạn chế. Cách ly mạng chưa xác nhận và hồ sơ môi trường chưa nghiệm thu. Correctness trên bộ chung chưa thực hiện.

Phạm vi cập nhật `tv1` → `dev` gồm tám tệp tài liệu:

- `README-TV1.md`
- `docs/TV1-COMMON-BINARY-CHECK.md`
- `docs/TV1-NEXT-STEPS.md`
- `docs/TV1-REVIEW-RESPONSE.md`
- `docs/TV1-TV3-HANDOFF.md`
- `evidence/G1/TV1/G1-TV1-01/README.md`
- `evidence/G1/TV1/G1-TV1-02/README.md`
- `evidence/G1/TV1/G1-TV1-03/README.md`

Commit message đề xuất: `docs(tv1): verify shared binaries and address review follow-ups`.

## Nội dung gốc của PR #11 tại commit e4ded37

Phần bên dưới lưu bản nháp và danh sách tệp của commit đầu tiên, dùng để tra cứu lịch sử.

**Sẵn sàng gửi review với R8 và R9 còn mở.** Phạm vi là phản hồi TV2, minh chứng lịch sử được phép chia sẻ và hồ sơ VM ở mức ảnh hiện có xác nhận. Để nghiệm thu R9 còn cần ảnh snapshot, xác nhận ngắt mạng và giải thích chênh lệch CPU. Tại thời điểm bản nháp lịch sử này, correctness bộ chung còn bị chặn bởi việc bàn giao. Trạng thái hiện tại nằm ở đầu tài liệu.

| Trạng thái | Phạm vi |
|---|---|
| resolved | R1–R7 và R10–R13 đã được xử lý phía TV1. |
| pending | R8 thiếu log strings B1/B2 và source commit lịch sử. Mã thoát tiến trình audit cũng thiếu log. R9 đã ghi nhận ảnh VM hiện tại, còn thiếu snapshot, ngắt mạng, đối chiếu CPU và thông tin SDK/toolchain hoặc runtime. |
| awaiting_review | Mười một mục đã xử lý và ba câu hỏi static checklist chờ TV2 review. |
| blocked | Xác minh và chạy correctness bộ chung `20261118-094956`. |

## Rà soát quyền riêng tư

Đã đọc 23 tệp nguyên byte và kiểm tra theo mẫu tên người dùng, đường dẫn, hostname, email và thông tin xác thực. Phát hiện dưới đây dùng đường dẫn tương đối trong từng thư mục `historical/`, không lặp lại giá trị riêng tư.

| Tệp | Vị trí | Dữ liệu |
|---|---|---|
| `B1/build/20261102-071051-495/build-manifest.csv` | Dòng 2, `executable` | Đường dẫn EXE trong hồ sơ người dùng Windows. |
| `B1/build/20261102-071051-495/imports.txt` | Dòng 5, `Dump of file` | Đường dẫn EXE trong hồ sơ người dùng Windows. |
| `B2/build/20261103-075931-423/build-manifest.csv` | Dòng 2, `executable` | Đường dẫn EXE trong hồ sơ người dùng Windows. |
| `B2/build/20261103-075931-423/imports.txt` | Dòng 5, `Dump of file` | Đường dẫn EXE trong hồ sơ người dùng Windows. |
| `P1/build/20261103-081901-822/build-manifest.csv` | Dòng 2, `executable` | Đường dẫn EXE trong hồ sơ người dùng Windows. |

Ba manifest cũng có `compiler_path` ở dòng 2. Đó là đường dẫn cài MSVC dùng chung dưới Program Files, được giữ để đối chiếu compiler. Trong 18 tệp còn lại, không phát hiện hostname, email, token hay đường dẫn hồ sơ người dùng. PID và timestamp trong run metadata là dữ liệu thực nghiệm của mẫu. Năm bản `publication-redacted/` là bản đã biên tập, thay đúng trường đường dẫn riêng tư bằng `[redacted-local-executable-path]`. 23 bản gốc khớp SHA-256 với nguồn trong `artifacts/` và được áp dụng `-text`.

Ảnh gốc hiện tại giữ cục bộ. Nếu cần công bố ảnh, tạo bản đã che riêng với các vùng sau:

| Ảnh | Vị trí cần che |
|---|---|
| `01-winver.png` | Email ở vùng thông tin licensed-to và phần cửa sổ nền trên mép ảnh. |
| `02-msinfo32.png` | Giá trị `System Name` và `User Name`. |
| `03-vm-settings.png` | Đường dẫn ISO cục bộ trong dòng CD/DVD. |
| `04-powershell.png` | Đường dẫn hồ sơ người dùng ở mọi dấu nhắc PowerShell. |

README G1-TV1-01 mang các giá trị môi trường đã xác nhận. Ảnh gốc và năm bản log chứa đường dẫn riêng tư thuộc danh sách loại.

## Commit message

```text
docs(tv1): address review and document lab evidence
```

## Tiêu đề PR

TV1 — Phản hồi R1–R13, minh chứng lịch sử và hồ sơ VM

## Nội dung PR

TV1 gửi TV2 phản hồi R1–R13 và ba câu hỏi static checklist. Tài liệu bàn giao ghi phương án A cho build TV2 `20261118-094956`. Phần mã sửa chú thích resolver và giá trị metadata `build_flags` cho manifest tương lai.

- Lưu minh chứng lịch sử B1/B2/P1 đã đối chiếu với SHA-256, build ID, run ID và marker. PR dùng 18 tệp nguyên byte và 5 bản đã che đường dẫn cá nhân. CSV audit UTF-8 khớp nội dung CSV gốc.
- Ghi hồ sơ VM hiện tại từ bốn ảnh, gồm Windows 10 Home 22H2 build `19045.6456`, x64, VMware và Windows PowerShell `5.1.19041.6456`. Snapshot và trạng thái ngắt mạng còn thiếu. CPU hiển thị khác nhau giữa hai nguồn ảnh và chờ đối chiếu.
- R8 còn thiếu log strings và commit lịch sử. Mã thoát tiến trình audit cũng chưa có log. R9 còn mở. Correctness bộ chung chưa thực hiện vì TV1 chưa nhận ZIP và manifest chính thức.

Nhờ TV2 review phản hồi và ba câu hỏi static checklist, đồng thời gửi ZIP kèm checksum, manifest và thông tin nguồn để TV1 tiếp nhận bộ chung.


## Danh sách stage chính xác

```text
docs/TV1-HUONG-DAN.md
docs/TV1-NEXT-STEPS.md
docs/TV1-REVIEW-RESPONSE.md
docs/TV1-TV3-HANDOFF.md
evidence/G1/TV1/.gitattributes
evidence/G1/TV1/G1-TV1-01/README.md
evidence/G1/TV1/G1-TV1-02/historical/B1/build/20261102-071051-495/build.log
evidence/G1/TV1/G1-TV1-02/historical/B1/runs/20261102-071845-521/20261102-071845-521-B1-1/marker.txt
evidence/G1/TV1/G1-TV1-02/historical/B1/runs/20261102-071845-521/20261102-071845-521-B1-1/run-metadata.json
evidence/G1/TV1/G1-TV1-02/historical/B1/runs/20261102-071845-521/20261102-071845-521-B1-1/stderr.txt
evidence/G1/TV1/G1-TV1-02/historical/B1/runs/20261102-071845-521/20261102-071845-521-B1-1/stdout.txt
evidence/G1/TV1/G1-TV1-02/historical/B1/runs/20261102-071845-521/correctness-summary.csv
evidence/G1/TV1/G1-TV1-02/historical/B2/build/20261103-075931-423/build.log
evidence/G1/TV1/G1-TV1-02/historical/B2/runs/20261103-080051-392/20261103-080051-392-B2-1/marker.txt
evidence/G1/TV1/G1-TV1-02/historical/B2/runs/20261103-080051-392/20261103-080051-392-B2-1/run-metadata.json
evidence/G1/TV1/G1-TV1-02/historical/B2/runs/20261103-080051-392/20261103-080051-392-B2-1/stderr.txt
evidence/G1/TV1/G1-TV1-02/historical/B2/runs/20261103-080051-392/20261103-080051-392-B2-1/stdout.txt
evidence/G1/TV1/G1-TV1-02/historical/B2/runs/20261103-080051-392/correctness-summary.csv
evidence/G1/TV1/G1-TV1-02/publication-redacted/B1/build/20261102-071051-495/build-manifest.csv
evidence/G1/TV1/G1-TV1-02/publication-redacted/B1/build/20261102-071051-495/imports.txt
evidence/G1/TV1/G1-TV1-02/publication-redacted/B2/build/20261103-075931-423/build-manifest.csv
evidence/G1/TV1/G1-TV1-02/publication-redacted/B2/build/20261103-075931-423/imports.txt
evidence/G1/TV1/G1-TV1-03/audit-djb2.utf8.csv
evidence/G1/TV1/G1-TV1-03/historical/P1/build/20261103-081901-822/build.log
evidence/G1/TV1/G1-TV1-03/historical/P1/runs/20261103-081929-608/20261103-081929-608-P1-1/marker.txt
evidence/G1/TV1/G1-TV1-03/historical/P1/runs/20261103-081929-608/20261103-081929-608-P1-1/run-metadata.json
evidence/G1/TV1/G1-TV1-03/historical/P1/runs/20261103-081929-608/20261103-081929-608-P1-1/stderr.txt
evidence/G1/TV1/G1-TV1-03/historical/P1/runs/20261103-081929-608/20261103-081929-608-P1-1/stdout.txt
evidence/G1/TV1/G1-TV1-03/historical/P1/runs/20261103-081929-608/correctness-summary.csv
evidence/G1/TV1/G1-TV1-03/publication-redacted/P1/build/20261103-081901-822/build-manifest.csv
README-TV1.md
samples/common/tv1_resolver.h
scripts/tv1-build.ps1
```

## Tệp hiện có loại khỏi PR

```text
complete_tv1_pr3.ps1
docs/TV1-PR-DRAFT.md
evidence/G1/TV1/G1-TV1-01/current-vm/01-winver.png
evidence/G1/TV1/G1-TV1-01/current-vm/02-msinfo32.png
evidence/G1/TV1/G1-TV1-01/current-vm/03-vm-settings.png
evidence/G1/TV1/G1-TV1-01/current-vm/04-powershell.png
evidence/G1/TV1/G1-TV1-02/historical/B1/build/20261102-071051-495/build-manifest.csv
evidence/G1/TV1/G1-TV1-02/historical/B1/build/20261102-071051-495/imports.txt
evidence/G1/TV1/G1-TV1-02/historical/B2/build/20261103-075931-423/build-manifest.csv
evidence/G1/TV1/G1-TV1-02/historical/B2/build/20261103-075931-423/imports.txt
evidence/G1/TV1/G1-TV1-03/historical/P1/build/20261103-081901-822/build-manifest.csv
REVIEW-TV1-PR4-8.md
```

Toàn bộ `artifacts/` và mọi binary/OBJ nằm ngoài PR. Bản nháp này dùng để chép vào phần mô tả PR. Các tệp đã tracked ngoài diff, kể cả manifest audit lịch sử, không thuộc danh sách stage.

</details>
