# Review phần PoC của TV1

- Phiên bản được review: `d63711f` (11/12/2026, nhánh `tv1`, head của PR #11 lúc review), đã có trong nhánh `TV2` qua merge `5715cc9`. Lần review trước dùng `1aadb9d`.
- Sau review, TV1 đẩy `5e09c88` lúc 21:21:10 ngày 11/12/2026: chỉ sửa câu chữ trong tài liệu TV1, không đổi ảnh, CSV hay log của hai batch. PR #11 đã merge vào `dev` tại `e91d141` lúc 21:24:55 ngày 11/12/2026 (UTC+7) với head `5e09c88`. `5e09c88` cũng có trong `TV2` (nhánh `TV2` đã lên bằng `dev`). Các bảng đối chiếu tài liệu TV1 bên dưới đọc bản trong cây `TV2` (commit cuối của `docs/TV1-REVIEW-RESPONSE.md`: `5e09c88`).
- Người thực hiện: AI hỗ trợ TV2. Không có tệp TV1 nào bị sửa nội dung.
- Quyết định lần 1: TV2 đăng review PR #11 (`6299323538`, `COMMENTED`) lúc 20:19:11 ngày 11/12/2026 (UTC+7) trên `1aadb9d`. Nội dung: đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch `20261209-091442-620`, R14/R15 đã xử lý, G1-TV1-02/03 chưa phê duyệt. Nguyên văn ở `evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`.
- Quyết định lần 2 (nội dung review `d63711f`): thành viên TV2 đóng R9 với giới hạn theo batch `20261211-203259-830`, phê duyệt G1-TV1-02 và phê duyệt G1-TV1-03 với giới hạn R8. Đăng trên PR #11: review `6300280977` (`COMMENTED`) lúc 21:23:06 ngày 11/12/2026 (UTC+7) trên `5e09c88`, head của PR lúc đó. Biên bản `evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`.
- TV1 review PR #17 lúc 10:09:11 ngày 12/12/2026 (UTC+7) trên commit TV2 `5e663f8`: xác nhận đối chiếu R1–R15, R8/R9 đóng với giới hạn, static checklist trong phạm vi tài liệu và SHA-256, 22/22 ảnh Ghidra, 26/26 kết quả phân loại, 11/11 checksum lock; kết luận `APPROVE_WITH_LIMITATIONS` trong phạm vi chuyên môn TV1. Ba nhóm yêu cầu hiệu đính được xử lý ngày 13/12/2026. Biên bản `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`.
- TV1 re-review lần cuối PR #17 lúc 19:22:13 ngày 13/12/2026 (UTC+7) trên `c2cb9fe` và head `5defa52`: toàn bộ finding của TV1 đã xử lý, không yêu cầu sửa thêm, giữ `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1. PR #17 merge vào `dev` lúc 13:08:13 ngày 14/12/2026 (`ce56b3d`). Nguyên văn ở cuối `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`.
- TV1 trả lời R1–R15 trong `docs/TV1-REVIEW-RESPONSE.md` (bản `5e09c88`): 13 mục `resolved`, 1 mục `closed with limitations`, 1 mục `WAITING_REVIEW`. Sau review lúc 20:19, TV1 thêm batch `20261211-203259-830` và chín ảnh cho R9. Bản này vẫn ghi R9 là `WAITING_REVIEW`, vì TV1 đẩy nó lúc 21:21:10, trước khi TV2 đăng quyết định đóng R9 lúc 21:23:06; TV1 chưa cập nhật dòng này.
- Binary kiểm tra: build `20261118-094956` do TV2 build lại từ source, là bộ chung nhóm đã chọn. TV1 chạy correctness hai lần trên chính bộ này (batch `20261209-091442-620` và `20261211-203259-830`).

## Kết luận

Thành viên TV2 quyết định ngày 11/12/2026 theo đề xuất của AI trong bản review này (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`). Cột lý do được tính lại mỗi lần sinh tài liệu.

| Mục | Quyết định của TV2 | Lý do |
|---|---|---|
| R9 | Đóng với giới hạn | TV1 đã làm đủ bốn việc TV2 nhờ: có snapshot và adapter ngắt trước batch, có ảnh Snapshot Manager và ảnh trạng thái mạng, đã chạy lại 27 lượt với batch ID mới và cả 27 lượt khớp. Giới hạn: không có minh chứng mạng từ lúc chụp ảnh mạng tới hết batch, ảnh tuyến không trọn, ảnh 08–09 là bản đọc lại sau phiên. Correctness chỉ xét exit code, marker và stdout. Phân tích tĩnh không thấy dấu hiệu mạng trong chín binary (dòng "Dấu hiệu mạng trong binary" của bảng "Hồ sơ R9"), nhưng đó không phải quan sát lúc chạy, nên quyết định này không kết luận VM được cô lập suốt batch. Batch `20261209-091442-620` giữ quyết định không chấp thuận. Hiệu đính 13/12/2026 theo review TV1 trên PR #17: review đã đăng ghi "Chín mẫu không import DLL mạng nên các giới hạn này không đổi kết quả correctness"; câu đó được thu hẹp như trên, quyết định không đổi. |
| G1-TV1-02 | Phê duyệt | B1/B2 đạt 6/6 ở mỗi batch, đã kiểm lại từng lượt ở cả hai batch và khớp. Nội dung marker kiểm từ byte đã commit; ảnh 09 gắn cờ marker với run ID. Imports và strings trên cùng SHA-256 có ở export Ghidra của TV2, nguồn khớp `0620b59`. R8 đã đóng với giới hạn. |
| G1-TV1-03 | Phê duyệt với giới hạn R8 | P1 đạt 3/3 ở mỗi batch, đã kiểm lại từng lượt ở cả hai batch và khớp. Audit DJB2 khớp ba hash. Mã thoát của tiến trình audit vẫn thiếu; theo quyết định R8, ghi ở lần audit mới trên VM (G2-TV1-03). |

## Hồ sơ R9 (batch `20261211-203259-830`)

Đối chiếu các việc TV2 nhờ ở review PR #11 với `evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md` và ảnh. Kiểm bằng `tv1_r9()` trong `detectors/tv2/tv2report.py`.

| Yêu cầu | Nguồn | Bằng chứng | Kết quả |
|---|---|---|---|
| Batch `20261209-091442-620` (đã quyết định) | `evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md` | Preflight ghi adapter Ethernet hoạt động và có tuyến mặc định IPv4. Snapshot duy nhất TV1 công bố tạo ngày 11/12, sau batch này. TV2 không chấp thuận ngoại lệ ở review PR #11 | Không có minh chứng VM cô lập |
| Tạo snapshot | `04-snapshot-manager.png` | Snapshot tạo lúc 20:24:24, trước lượt đầu của batch 8 phút 36 giây. Mô tả ghi build chung và adapter đã ngắt | Đạt |
| Ngắt adapter | `03-vmware-network.png`, `05-network-isolation.png` | VMware bỏ chọn `Connected` và `Connect at power on`. Guest ghi `Ethernet0 Disconnected` lúc 20:26:15, trước batch 6 phút 44 giây | Đạt ở preflight |
| Chụp Snapshot Manager và trạng thái mạng | `04`, `05` | Có cả hai ảnh. Ảnh 05 không cho thấy trọn đầu ra hai lệnh `Get-NetRoute`, nhưng adapter duy nhất đang `Disconnected` | Đạt, đầu ra tuyến không trọn |
| Chạy lại 27 lượt với batch ID mới | `08`, `09`, bảng correctness ở trên | Batch `20261211-203259-830` chạy 20:32:59–20:33:01 (UTC+7). Hai ảnh đọc lại CSV sau phiên khớp từng dòng CSV | Đạt |
| Mạng tại lúc chạy (TV2 không yêu cầu) | Không có | Không có ảnh hay log mạng trong khoảng 20:26:15–20:33:01. Checker không ghi trạng thái mạng | Không có minh chứng |
| Dấu hiệu mạng trong binary (phân tích tĩnh) | Imports và strings Ghidra của chín mẫu trên bộ chung | DLL ngoài KERNEL32, VCRUNTIME140 và `api-ms-win-crt-*` trong bảng import: không có. Tên DLL được mã tham chiếu (đối số `LoadLibraryW`): `kernel32.dll`. Ba API resolve động là API tệp (`CreateFileW`, `WriteFile`, `CloseHandle`). Đây là bằng chứng tĩnh, không phải quan sát lúc chạy: không kết luận được mẫu có phát sinh lưu lượng mạng hay VM có cô lập suốt batch | Không thấy dấu hiệu mạng trong binary |
| Cấu hình CPU | `01-vmware-cpu.png`, `06-windows-cpu-information.png` | VMware cấp 2 socket × 2 lõi; Windows 10 Home chỉ dùng 1 socket nên guest thấy 2 lõi. Không ảnh hưởng correctness, cần ghi khi so thời gian với TV3 | Ghi nhận |

Chín ảnh ở `evidence/G1/TV1/G1-TV1-01/r9/20261211/publication-redacted/`. Giờ sửa ảnh gốc (UTC+7) lấy từ `image-sha256.csv` do TV1 ghi; ảnh gốc giữ trên máy TV1. SHA-256 của chín bản công bố khớp danh mục: có. Cột cuối là nội dung TV2 đọc trực tiếp từ ảnh.

| Ảnh | Giờ sửa ảnh gốc | So với batch | TV2 đọc được |
|---|---|---|---|
| `01-vmware-cpu.png` | 20:23:46 | trước batch | VMware: 2 processor × 2 core, tổng 4 lõi; RAM 4 GB; Network Adapter NAT |
| `02-vmware-memory.png` | 20:23:54 | trước batch | VMware cấp 4096 MB |
| `03-vmware-network.png` | 20:24:09 | trước batch | NAT; ô `Connected` và `Connect at power on` đều bỏ chọn. Ô `Connected` bị làm mờ, thường gặp khi VM đang tắt |
| `04-snapshot-manager.png` | 20:25:01 | trước batch | Snapshot `TV1-R9-Preflight-20261211` tạo 11/12/2026 8:24:24 CH, mô tả ghi build chung `20261118-094956` và adapter đã ngắt; `You Are Here` nằm ngay sau snapshot |
| `05-network-isolation.png` | 20:26:24 | trước batch | Giờ guest `2026-12-11T20:26:15.9861958+07:00`; `Ethernet0 Disconnected 0 bps`. Hai lệnh `Get-NetRoute` có trong ảnh nhưng ảnh dừng ngay sau dòng adapter, không thấy dấu nhắc kế tiếp |
| `06-windows-cpu-information.png` | 20:26:50 | trước batch | Windows 10 Home, `10.0.19045`, 64-bit; guest thấy 1 processor, 2 core, 2 logical; RAM 4.293.971.968 byte |
| `07-runtime-information.png` | 20:27:10 | trước batch | PowerShell `5.1.19041.6456`, CLR `4.0.30319.42000`; `vcruntime140.dll` `14.51.36247.0` |
| `08-correctness-summary.png` | 20:42:08 | sau batch | `Import-Csv` từ thư mục batch `20261211-203259-830`: 27 lượt, 3 lượt mỗi mẫu, 27 `True`, 27 timeout `False` |
| `09-correctness-details.png` | 20:47:49 | sau batch | `Format-Table` 27 dòng: run ID `20261211-203259-830-<mẫu>-<1..3>`; B1/B2/P1–P5 exit 0, có marker; E1 exit 10, E2 exit 20, không marker; cả 27 PASS |

## Phản hồi của TV1 (`docs/TV1-REVIEW-RESPONSE.md`, bản `5e09c88`)

Cột cuối ghi quyết định của TV2 nếu đã có (review PR #11 và biên bản R9). Các ô còn lại là kết quả kiểm của AI.

| Mã | TV1 ghi | TV2 kiểm | Quyết định hoặc đề xuất |
|---|---|---|---|
| R1 | resolved | Từ `0620b59` (nguồn của bộ chung) tới `d63711f`, source mẫu chỉ đổi hai dòng chú thích trong `samples/common/tv1_resolver.h`. Bộ binary chung vẫn ứng với mã hiện tại | Đồng ý |
| R2 | resolved | `docs/TV1-HUONG-DAN.md` mục 3 ghi GetProcAddress nhận tên export hoặc ordinal, PoC truyền tên | Đồng ý |
| R3, R4 | resolved | Đã sửa ở `c6c7a7a`. `README-TV1.md` viết lại phần trạng thái theo đúng phạm vi minh chứng | Đồng ý |
| R5, R10, R11 | resolved | `docs/TV1-TV3-HANDOFF.md` ghi phương án A, giới hạn linker timestamp và bảng trách nhiệm TV1–TV4. TV1 đã nhận gói; ZIP, 13 EXE và 54 lượt của hai batch khớp (mục "Correctness trên bộ chung") | Đồng ý |
| R6 | resolved | `scripts/tv1-build.ps1` ghi `build_flags` bằng chính danh sách đối số, gồm `/utf-8` và `/INCREMENTAL:NO`. Chỉ áp dụng cho build mới (xem R14) | Đồng ý |
| R7 | resolved | Phần giới hạn của `docs/TV1-HUONG-DAN.md` ghi sáu C4702 của E1 và cách đối chiếu | Đồng ý |
| R8 | closed with limitations | TV1 đã tìm lại và ghi `missing` cho ba mục: strings B1/B2 lịch sử, source commit lúc build lịch sử, log exit của tiến trình audit. Các build lịch sử không còn là bộ đánh giá. Với bộ chung, strings B1/B2 có ở `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`, `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B2/strings.csv` (cùng SHA-256 bộ chung: đúng), nguồn khớp `0620b59`, build log ở `evidence/TV2-shared/build/20261118-094956/` | Quyết định TV2 (PR #11): đóng với giới hạn. Phần lịch sử giữ `missing`, bộ chung dùng bằng chứng trên, mã thoát audit ghi ở lần audit mới trên VM (G2-TV1-03). Biên bản `evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md` |
| R9 | WAITING_REVIEW | Batch `20261209-091442-620`: preflight ghi Ethernet hoạt động, có tuyến mặc định, chưa có snapshot. Batch `20261211-203259-830`: chín ảnh khớp SHA-256 công bố; snapshot và adapter ngắt có ảnh trước batch; 27 lượt khớp; không có minh chứng mạng lúc chạy (mục "Hồ sơ R9") | Quyết định TV2: batch `20261209-091442-620` không chấp thuận ngoại lệ (PR #11); batch `20261211-203259-830` đóng R9 với giới hạn (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`) |
| R12 | resolved | Nội dung khớp bản UTF-16 LE. Git lưu bản UTF-8 với LF; CRLF chỉ xuất hiện khi checkout trên Windows với `core.autocrlf=true` | Đồng ý |
| R13 | resolved | Đã có dòng trống sau danh sách trạng thái | Đồng ý |
| R14 | resolved | `docs/TV1-NEXT-STEPS.md` (bản rút gọn, commit `5e09c88`) không còn bước checker và không yêu cầu `build_id=20261118-094956`; `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` ghi cả build chung `20261118-094956` và build con `20261118-094958-476` | Quyết định TV2 (PR #11): đã xử lý |
| R15 | resolved | README G1-TV1-03 bỏ câu exit=0 và ghi log chưa tìm thấy; README G1-TV1-02 trỏ tới log imports; phản hồi ghi 18 tệp nguyên byte và 5 bản biên tập, đúng số tệp trong `historical/` và `publication-redacted/` | Quyết định TV2 (PR #11): đã xử lý |

## Ba câu hỏi trong static checklist

| Câu hỏi (`tv2/G1-TV2-01/static-checklist.md`) | TV1 trả lời | Đối chiếu |
|---|---|---|
| 1. Bộ dấu hiệu có khớp cơ chế PoC không | `evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md`: 12 dấu hiệu phù hợp cơ chế trong phạm vi tài liệu TV2 tại `3c87301`. TV1 khớp SHA-256 chín mẫu; phần lệnh và luồng dữ liệu lấy từ tài liệu TV2, chưa disassemble độc lập | Đúng nội dung checklist của TV2. Dòng 11 ghi feature dùng con trỏ của E1 là `false`: features ghi giá trị `false`, trạng thái `heuristic` (khớp). Đủ cho G1-TV2-01.04 ở mức TV1 đồng ý; không phải kiểm độc lập. TV1 xác nhận lại static checklist trong phạm vi tài liệu và SHA-256 khi review PR #17 (`5e663f8`, `evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`) |
| 2. Binary và commit chốt | 13 EXE build `20261118-094956`; nguồn khớp `0620b59`, `1befa67`, `dc9887b` | Khớp gói và báo cáo bàn giao TV2 |
| 3. Nhãn E1, E2 | Giữ nhãn có mã API hashing, thuộc test; E1 exit 10, E2 exit 20, không marker | Nhãn khớp `configs/tv2/ground-truth-provisional.csv`: E1 positive, E2 positive. "Thuộc test" theo split đề xuất của TV2; split chính thức của TV4 xếp E1 `diagnostic`, E2 `diagnostic` |

## Correctness trên bộ chung (hai batch)

Kiểm bằng `tv1_batch()` trong `detectors/tv2/tv2report.py`, trên tệp TV1 đã commit, ZIP TV2 giữ cục bộ, binary TV2 và manifest của TV2, TV4. TV2 không chạy lại mẫu.

| Điều TV1 ghi | Nguồn | Cách kiểm và bằng chứng | Kết quả |
|---|---|---|---|
| SHA-256 của ZIP bàn giao | `docs/TV1-COMMON-BINARY-CHECK.md` | Tính lại trên ZIP TV2 giữ cục bộ: `9B3E511707870102…` | Khớp |
| 13/13 EXE khớp `SHA256SUMS.csv`, manifest JSON và manifest TV4 | `docs/TV1-COMMON-BINARY-CHECK.md`, `evidence/G2/TV1/G2-TV1-03/checksum-preflight.csv` | Tính SHA-256 từng EXE trong ZIP và binary TV2 cục bộ, so với `SHA256SUMS.csv`, `evidence/TV2-shared/build/20261118-094956/build-manifest.json`, `evaluation/manifest.csv` của TV4, bảng và CSV của TV1; so cả kích thước và build con: 13/13 khớp | Khớp |
| Nguồn TV1 khớp `0620b59` (12/12), nguồn bộ chung khớp `1befa67` và `dc9887b` (17/17) | `docs/TV1-COMMON-BINARY-CHECK.md` | SHA-256 của input ghi trong manifest JSON so với nội dung Git, thử LF và CRLF: 12/12, 17/17, 17/17 | Khớp |
| Batch `20261209-091442-620`: 27 lượt, ba lượt cho mỗi mẫu | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `correctness-summary.csv` có 27 dòng, 27 run ID khác nhau, hậu tố 1–3 cho cả chín mẫu | Khớp |
| Batch `20261209-091442-620`: SHA-256 và build ID của từng lượt | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Mỗi dòng có SHA-256 bằng EXE tương ứng trong ZIP và `build_id` bằng build con `20261118-094958-476` trong `tv1/build-manifest.csv` của gói | Khớp |
| Batch `20261209-091442-620`: exit code, marker và stdout | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | B1, B2, P1–P5 exit 0, marker đúng 16 byte của `TV1_MARKER`: 21/21. E1 exit 10, E2 exit 20, không có marker: 6/6. Stdout trùng thông báo trong `samples/common/tv1_program.h`: có. Không timeout, không FAIL, collector `not_collected`: đúng | Khớp |
| Batch `20261209-091442-620`: CSV khớp JSON từng lượt, stderr rỗng, không có tệp lạ | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | So 14 trường của mỗi dòng CSV với `run-metadata.json`: khớp; stderr rỗng: cả 27; mỗi thư mục run chỉ có tệp dự kiến: đúng | Khớp |
| Batch `20261209-091442-620`: 103 tệp log công bố giữ nguyên byte | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `log-sha256.csv` có 103 dòng, trùng đúng tập 103 tệp đã commit, 103 SHA-256 khớp. Chỉ kiểm được bản công bố; bản gốc trên máy TV1 không có trong repo | Khớp |
| Batch `20261209-091442-620`: thời gian ghi trong báo cáo | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Lượt đầu bắt đầu 02:14:42.6832835 UTC, lượt cuối kết thúc 02:14:44.6833291 UTC ngày 2026-12-09; các lượt nối tiếp, không chồng nhau; batch ID (UTC+7) trước lượt đầu | Khớp |
| Batch `20261211-203259-830`: 27 lượt, ba lượt cho mỗi mẫu | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `correctness-summary.csv` có 27 dòng, 27 run ID khác nhau, hậu tố 1–3 cho cả chín mẫu | Khớp |
| Batch `20261211-203259-830`: SHA-256 và build ID của từng lượt | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Mỗi dòng có SHA-256 bằng EXE tương ứng trong ZIP và `build_id` bằng build con `20261118-094958-476` trong `tv1/build-manifest.csv` của gói | Khớp |
| Batch `20261211-203259-830`: exit code, marker và stdout | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | B1, B2, P1–P5 exit 0, marker đúng 16 byte của `TV1_MARKER`: 21/21. E1 exit 10, E2 exit 20, không có marker: 6/6. Stdout trùng thông báo trong `samples/common/tv1_program.h`: có. Không timeout, không FAIL, collector `not_collected`: đúng | Khớp |
| Batch `20261211-203259-830`: CSV khớp JSON từng lượt, stderr rỗng, không có tệp lạ | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | So 14 trường của mỗi dòng CSV với `run-metadata.json`: khớp; stderr rỗng: cả 27; mỗi thư mục run chỉ có tệp dự kiến: đúng | Khớp |
| Batch `20261211-203259-830`: 103 tệp log công bố giữ nguyên byte | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `log-sha256.csv` có 103 dòng, trùng đúng tập 103 tệp đã commit, 103 SHA-256 khớp. Chỉ kiểm được bản công bố; bản gốc trên máy TV1 không có trong repo | Khớp |
| Batch `20261211-203259-830`: thời gian ghi trong báo cáo | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Lượt đầu bắt đầu 13:32:59.9239236 UTC, lượt cuối kết thúc 13:33:01.5178802 UTC ngày 2026-12-11; các lượt nối tiếp, không chồng nhau; batch ID (UTC+7) trước lượt đầu | Khớp |

## Đối chiếu mô tả với binary

| Mô tả được kiểm | Nguồn | Bằng chứng trên binary | Kết quả |
|---|---|---|---|
| P1 dùng DJB2, seed 5381, h*33+byte | `docs/TV1-HUONG-DAN.md` mục 3 | `RVA_00001009  MOV dword ptr [RSP],0x1505`; `RVA_00001026  IMUL EAX,dword ptr [RSP],0x21` | Khớp |
| P2 dùng FNV-1a | `docs/TV1-HUONG-DAN.md` mục 4 | `RVA_00001009  MOV dword ptr [RSP],0x811c9dc5`; `RVA_00001045  IMUL EAX,dword ptr [RSP],0x1000193` | Khớp |
| P3 dùng CRC32 phản chiếu | `docs/TV1-HUONG-DAN.md` mục 4 | `RVA_0000106A  MOV dword ptr [RSP + 0x8],0xedb88320` | Khớp |
| P4 đổi seed thành 1337 | `docs/TV1-HUONG-DAN.md` mục 5 | `RVA_00001009  MOV dword ptr [RSP],0x539` | Khớp |
| P5 đổi thứ tự resolve | `samples/common/tv1_program.h` | Thứ tự slot P1 = ['0x0', '0x1', '0x2'], P5 = ['0x1', '0x2', '0x0'] | Khớp |
| E1 đổi bit cao (bit 31) của hash CreateFileW | `docs/TV1-HUONG-DAN.md` mục 6 | `RVA_000014CE  MOV EDX,0x6b96c610`; DJB2("CreateFileW") = `0xeb96c610`, XOR hai giá trị = `0x80000000`. Tĩnh chỉ thấy hằng đích; việc E1 thoát 10 vì không tìm được export khớp là log correctness của TV1 | Khớp |
| E2 dừng sớm nhưng giữ đường hashing | `docs/TV1-HUONG-DAN.md` mục 6 | `--continue` tham chiếu tại 0x254 0x149B; `strcmp` tại 0x14AE; chuỗi quan hệ tới resolve đã xác minh: True | Khớp |
| GetProcAddress nhận tên, không nhận hash | `docs/TV1-HUONG-DAN.md` mục 3 | P1 + 0x13A7 nạp RDX từ biến tên, P1 + 0x13B1 gọi GetProcAddress | Khớp |
| Không nhúng tên API đích trong P1 | `docs/TV1-HUONG-DAN.md` mục 3 | Không có ASCII/UTF-16 của ba tên trong file: True; không import ba API này: True | Khớp |
| Duyệt hết tên export để phát hiện collision | `samples/common/tv1_resolver.h` | Sau khi ghi tên, mã vẫn quay lại vòng lặp: `RVA_0000130E  JMP 0x140001246` | Khớp |
| Không duyệt PEB, không tự tính địa chỉ qua AddressOfFunctions | `docs/TV1-HUONG-DAN.md` phần giới hạn | Truy cập GS trong các hàm đã xuất: 0; đọc export +0x1C hoặc +0x24 trong hàm tìm tên: 0 | Khớp |

## Đối chiếu tài liệu của TV1 (bản `5e09c88` trong cây `TV2`)

| Điều TV1 ghi | Nguồn | Cách kiểm và bằng chứng | Kết quả |
|---|---|---|---|
| B1: build ID, run ID, SHA-256, exit 0, marker đúng | `evidence/G1/TV1/G1-TV1-02/README.md` | So với `evidence/G1/TV1/G1-TV1-02/B1-correctness-summary.csv` và `docs/TV1-TV3-HANDOFF.md` | Khớp |
| B2: build ID, run ID, SHA-256, exit 0, marker đúng | `evidence/G1/TV1/G1-TV1-02/README.md` | So với `evidence/G1/TV1/G1-TV1-02/B2-correctness-summary.csv` và `docs/TV1-TV3-HANDOFF.md` | Khớp |
| P1: build ID, run ID, SHA-256, exit 0, marker đúng | `evidence/G1/TV1/G1-TV1-03/README.md` | So với `evidence/G1/TV1/G1-TV1-03/P1-correctness-summary.csv` và `docs/TV1-TV3-HANDOFF.md` | Khớp |
| Các lần build diễn ra trước commit bộ kit | `evidence/G1/TV1/G1-TV1-02/README.md` | Build muộn nhất 2026-11-03T08:19:01+07:00 (giả định build ID theo UTC+7), commit `0620b59` lúc 2026-11-03T08:43:07+07:00 | Khớp |
| B1 import ba API; B2 import LoadLibraryW và GetProcAddress | `evidence/G1/TV1/G1-TV1-02/README.md` | Imports Ghidra trên build của TV2, không phải binary của TV1. B2 không import ba API đích | Khớp trên build TV2 |
| Marker chuẩn 16 byte ASCII | `evidence/G1/TV1/G1-TV1-02/README.md` | `TV1_MARKER` trong `samples/common/tv1_program.h` dài 16 byte | Khớp |
| Audit DJB2: ba hash, matches=1, đúng tên và địa chỉ | `evidence/G1/TV1/G1-TV1-03/README.md` | So `evidence/G1/TV1/G1-TV1-03/audit-djb2.csv` với `configs/build/tv1-hash-values.csv` | Khớp |
| Ba hash mục tiêu có trong P1 | `configs/build/tv1-hash-values.csv` | `RVA_00001446  MOV dword ptr [RSP + 0x90],0xeb96c610`; `RVA_00001451  MOV dword ptr [RSP + 0x94],0x663cecb0`; `RVA_0000145C  MOV dword ptr [RSP + 0x98],0x3870ca07` | Khớp trên build TV2 |
| Audit dùng MSVC 19.51.36260.0, x64 | `evidence/G1/TV1/G1-TV1-03/README.md` | `evidence/G1/TV1/G1-TV1-03/audit-build-manifest.csv` | Khớp |
| Lệnh và đường dẫn trong gói bàn giao TV3 | `docs/TV1-TV3-HANDOFF.md` | So tham số và bố cục thư mục với `scripts/tv1-build.ps1`, `scripts/tv1-check.ps1`; chưa chạy lệnh | Khớp |
| Log build và run lịch sử của B1, B2, P1 | `docs/TV1-REVIEW-RESPONSE.md` | SHA-256 trong `run-metadata.json` ở `historical/` trùng bản công bố; `correctness-summary.csv` trùng bản đã công bố (bỏ qua CRLF) | Khớp |
| Đã xem imports bằng dumpbin | `evidence/G1/TV1/G1-TV1-02/README.md` | `imports.txt` của B1, B2 trong `publication-redacted/` (đã thay đường dẫn): B1 có ba API đích; B2 có LoadLibraryW, GetProcAddress và không có ba API đích. Manifest cùng thư mục có SHA-256 trùng bản công bố | Khớp |
| Bản UTF-8 của audit DJB2 khớp bản UTF-16 LE | `docs/TV1-REVIEW-RESPONSE.md` (R12) | Giải mã hai tệp và so từng ký tự sau khi đưa CRLF về LF; bản UTF-8 không có BOM | Khớp |
| Audit process exit 0 | `evidence/G1/TV1/G1-TV1-03/README.md` | Không có log exit code. `docs/TV1-REVIEW-RESPONSE.md` ghi `missing` | Chưa có minh chứng trong repo |
| Môi trường Windows của các run lịch sử | `README-TV1.md` | Câu "Windows 10 x64 VM" đã bị bỏ; `evidence/G1/TV1/G1-TV1-01/README.md` ghi môi trường lịch sử là chưa xác minh | TV1 ghi `missing` |
| Windows VM hiện tại: Windows 10 Home 22H2, build 19045.6456, x64 | `evidence/G1/TV1/G1-TV1-01/README.md` | Bốn ảnh ngày 07/12 TV1 giữ cục bộ. Ảnh R9 `06-windows-cpu-information.png` (11/12) ghi Windows 10 Home, `10.0.19045`, 64-bit; ảnh `07-runtime-information.png` ghi PowerShell BuildVersion `10.0.19041.6456`. Chưa có ảnh đã commit ghi 22H2 | Khớp một phần |

## Điểm đề nghị TV1 xem

| Mã | Mức | Vị trí | Nhận xét | Đề xuất | Tình trạng |
|---|---|---|---|---|---|
| R1 | Nên sửa | `samples/common/tv1_resolver.h:8` | Chú thích nói chỉ chấp nhận system DLL hợp lệ, nhưng mã chỉ kiểm tra cấu trúc PE. Việc dùng kernel32 do nơi gọi quyết định. | Sửa chú thích thành điều kiện thực tế của tham số. | Đã sửa ở `e4ded37` |
| R2 | Nên sửa | `docs/TV1-HUONG-DAN.md:87` | Câu GetProcAddress nhận TÊN đúng với PoC nhưng chưa đủ với API. | Ghi: API nhận tên hoặc ordinal; PoC truyền tên đã tìm được. | Đã sửa ở `e4ded37` |
| R3 | Nên sửa | `README-TV1.md:15` | Mục trạng thái từng ghi chưa build bằng MSVC, trong khi `evidence/G1/TV1/` đã có kết quả correctness và audit. | Không cần thêm. | Đã sửa ở `c6c7a7a` |
| R4 | Nên sửa | `evidence/G1/TV1/G1-TV1-03/README.md` | README từng ghi chưa thực hiện, nhưng cùng thư mục đã có CSV kết quả. | Không cần thêm. | Đã sửa ở `c6c7a7a` |
| R5 | Cần phối hợp | `docs/TV1-TV3-HANDOFF.md` | TV1 đã công bố build ID và SHA-256, nhưng repo chưa có binary và source commit lúc build vẫn chưa xác minh. P1 của TV1 là `DDFB2A29…`, của TV2 là `0277D53B…`. Hai bản không được trộn địa chỉ. | TV1 gửi chính binary gốc cho TV2, hoặc nhóm chốt một bộ binary khác. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R6 | Ghi nhận | `scripts/tv1-build.ps1:49` | Trường `build_flags` trong manifest bỏ sót `/utf-8` và `/INCREMENTAL:NO` đang được dùng. | Ghi đủ cờ để tái lập. | Đã sửa ở `e4ded37` |
| R7 | Ghi nhận | `samples/common/tv1_program.h` | Với E1, MSVC báo C4702 (6 cảnh báo) và vẫn sinh đoạn mã không chạy tới. Công cụ quét tuyến tính sẽ thấy các lời gọi gián tiếp trong đoạn đó. | Nêu trong báo cáo khi so sánh công cụ. | Đã sửa ở `e4ded37` |
| R8 | Nên sửa | `evidence/G1/TV1/G1-TV1-02/README.md` | Imports được ghi là đã xem qua dumpbin nhưng repo không có log hoặc ảnh. `docs/TV1-CHECKLIST.md` yêu cầu imports/strings, source commit và build/run logs cho G1-TV1-02. | Đưa log dumpbin, build log và run log của đúng các SHA-256 đã công bố vào thư mục minh chứng. | Sửa một phần ở `e4ded37`. Phần còn thiếu TV1 ghi `missing`. TV2 đóng với giới hạn ở review PR #11 |
| R9 | Nên sửa | `README-TV1.md:18` | Ghi Windows 10 x64 VM, nhưng `evidence/G1/TV1/G1-TV1-01/README.md` vẫn là chưa thực hiện. TV3 ghi Windows 11 x64. | TV1 điền G1-TV1-01. Nhóm ghi rõ phiên bản Windows của từng kết quả động. | Sửa một phần ở `e4ded37`. Batch `20261209-091442-620` không được chấp thuận ngoại lệ (PR #11). `d63711f` thêm batch `20261211-203259-830` và chín ảnh. TV2 đóng với giới hạn ngày 11/12/2026 |
| R10 | Cần phối hợp | `docs/TV1-TV3-HANDOFF.md` | Phương án B không tái tạo được SHA-256 cũ ngay cả khi cùng compiler, vì linker ghi thời điểm build vào PE header. Ở B1 của TV2, TimeDateStamp là 2026-11-18T02:49:59Z, trùng lúc build `20261118-094956` (UTC+7). `scripts/tv1-build.ps1` không dùng `/Brepro`. | Dùng Phương án A cho mọi thành viên, hoặc cân nhắc thêm `/Brepro` khi chốt bộ build mới. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R11 | Cần phối hợp | `docs/TV1-HUONG-DAN.md:185` | Hướng dẫn yêu cầu gửi TV2 source commit và binary, nhưng gói bàn giao mới chỉ dành cho TV3. | Bổ sung TV2 và TV4 vào danh sách nhận cùng bộ binary. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R12 | Ghi nhận | `evidence/G1/TV1/G1-TV1-03/audit-djb2.csv` | Tệp mã hóa UTF-16 LE nên Git coi là nhị phân và công cụ đọc UTF-8 sẽ lỗi. | Xuất lại bằng UTF-8, giữ tệp gốc nếu cần làm bằng chứng. | Đã sửa ở `e4ded37` |
| R13 | Ghi nhận | `README-TV1.md:24` | Thiếu dòng trống sau danh sách, nên đoạn văn bị nối vào gạch đầu dòng cuối khi hiển thị Markdown. | Thêm một dòng trống. | Đã sửa ở `e4ded37` |
| R14 | Cần phối hợp | `docs/TV1-NEXT-STEPS.md` | Bước dùng checker yêu cầu `build-manifest.csv` ghi `build_id=20261118-094956`. Chín mẫu TV1 trong gói được build qua `scripts/tv1-build.ps1` ở build con `20261118-094958-476`, nên `tv1/build-manifest.csv` của gói ghi ID này và checker sẽ chép nó vào run metadata. Cột `build_flags` của tệp đó vẫn là chuỗi cũ trước bản sửa R6. `build-manifest.json` ghi `sub_build_id` và cờ thực tế của từng mẫu. | Chấp nhận `20261118-094958-476` là build con của `20261118-094956`, ghi cả hai ID khi báo kết quả và ghép theo SHA-256. Không sửa manifest trong gói. | Đã sửa ở `cdca089` |
| R15 | Nên sửa | `evidence/G1/TV1/G1-TV1-03/README.md:18`, `evidence/G1/TV1/G1-TV1-02/README.md:17`, `docs/TV1-REVIEW-RESPONSE.md` | README G1-TV1-03 vẫn ghi audit exit=0, trong khi phản hồi review ghi mã thoát audit là `missing`. README G1-TV1-02 vẫn ghi log imports cần bổ sung, dù log đã có trong `publication-redacted/`. Phản hồi review ghi đã sao lưu nguyên byte 23 tệp tại `historical/`, nhưng `historical/` có 18 tệp; 5 tệp còn lại là bản đã biên tập trong `publication-redacted/`. | Sửa ba chỗ cho khớp bảng R8 và trạng thái `missing`. | Đã sửa ở `cdca089` |

## Danh sách lỗi đã sửa

| Mã | Lỗi | Cách xử lý |
|---|---|---|
| R1 | Chú thích nói chỉ chấp nhận system DLL hợp lệ, nhưng mã chỉ kiểm tra cấu trúc PE. Việc dùng kernel32 do nơi gọi quyết định. | Sửa `samples/common/tv1_resolver.h:8` tại `e4ded37` |
| R2 | Câu GetProcAddress nhận TÊN đúng với PoC nhưng chưa đủ với API. | Sửa `docs/TV1-HUONG-DAN.md:87` tại `e4ded37` |
| R3 | Mục trạng thái từng ghi chưa build bằng MSVC, trong khi `evidence/G1/TV1/` đã có kết quả correctness và audit. | Sửa `README-TV1.md:15` tại `c6c7a7a` |
| R4 | README từng ghi chưa thực hiện, nhưng cùng thư mục đã có CSV kết quả. | Sửa `evidence/G1/TV1/G1-TV1-03/README.md` tại `c6c7a7a` |
| R5 | TV1 đã công bố build ID và SHA-256, nhưng repo chưa có binary và source commit lúc build vẫn chưa xác minh. P1 của TV1 là `DDFB2A29…`, của TV2 là `0277D53B…`. Hai bản không được trộn địa chỉ. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |
| R6 | Trường `build_flags` trong manifest bỏ sót `/utf-8` và `/INCREMENTAL:NO` đang được dùng. | Sửa `scripts/tv1-build.ps1:49` tại `e4ded37` |
| R7 | Với E1, MSVC báo C4702 (6 cảnh báo) và vẫn sinh đoạn mã không chạy tới. Công cụ quét tuyến tính sẽ thấy các lời gọi gián tiếp trong đoạn đó. | Ghi giới hạn quét tuyến tính vào `docs/TV1-HUONG-DAN.md` tại `e4ded37` |
| R10 | Phương án B không tái tạo được SHA-256 cũ ngay cả khi cùng compiler, vì linker ghi thời điểm build vào PE header. Ở B1 của TV2, TimeDateStamp là 2026-11-18T02:49:59Z, trùng lúc build `20261118-094956` (UTC+7). `scripts/tv1-build.ps1` không dùng `/Brepro`. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |
| R11 | Hướng dẫn yêu cầu gửi TV2 source commit và binary, nhưng gói bàn giao mới chỉ dành cho TV3. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |
| R12 | Tệp mã hóa UTF-16 LE nên Git coi là nhị phân và công cụ đọc UTF-8 sẽ lỗi. | Thêm `evidence/G1/TV1/G1-TV1-03/audit-djb2.utf8.csv`, giữ nguyên tệp UTF-16 LE tại `e4ded37` |
| R13 | Thiếu dòng trống sau danh sách, nên đoạn văn bị nối vào gạch đầu dòng cuối khi hiển thị Markdown. | Sửa `README-TV1.md:24` tại `e4ded37` |
| R14 | Bước dùng checker yêu cầu `build-manifest.csv` ghi `build_id=20261118-094956`. Chín mẫu TV1 trong gói được build qua `scripts/tv1-build.ps1` ở build con `20261118-094958-476`, nên `tv1/build-manifest.csv` của gói ghi ID này và checker sẽ chép nó vào run metadata. Cột `build_flags` của tệp đó vẫn là chuỗi cũ trước bản sửa R6. `build-manifest.json` ghi `sub_build_id` và cờ thực tế của từng mẫu. | Checker dùng build con `20261118-094958-476`, hồ sơ batch ghi thêm build cha `20261118-094956` (`docs/TV1-NEXT-STEPS.md`, `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md`) tại `cdca089` |
| R15 | README G1-TV1-03 vẫn ghi audit exit=0, trong khi phản hồi review ghi mã thoát audit là `missing`. README G1-TV1-02 vẫn ghi log imports cần bổ sung, dù log đã có trong `publication-redacted/`. Phản hồi review ghi đã sao lưu nguyên byte 23 tệp tại `historical/`, nhưng `historical/` có 18 tệp; 5 tệp còn lại là bản đã biên tập trong `publication-redacted/`. | Sửa README G1-TV1-02, G1-TV1-03 và số tệp trong `docs/TV1-REVIEW-RESPONSE.md` tại `cdca089` |

## Binary của các thành viên

Không ghép địa chỉ, ảnh hoặc log giữa các cột. Bộ chung của nhóm là cột TV2 (nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`)). Cột TV1 là build lịch sử; hai batch correctness ngày 09/12 và 11/12/2026 của TV1 chạy trên cột TV2.

| Mẫu | TV1 | TV2 | TV3 | So sánh |
|---|---|---|---|---|
| B1 | `8BC030497FBF144C…` | `1B52E1BC5C2CA66B…` | `E6278FF506CC69CC…` | Khác nhau |
| B2 | `546C2B771087AD12…` | `4332381DAC194876…` | `6AB1B272F73766EE…` | Khác nhau |
| P1 | `DDFB2A2903D6D63C…` | `0277D53B1124978B…` | Chưa có | Khác nhau |

## Đối chiếu sơ bộ với bằng chứng động của TV3

Binary của TV3 khác binary của TV2, nên bảng này chỉ so cơ chế và dạng lệnh, không so RVA trong mã.

| TV3 ghi nhận | Phía phân tích tĩnh | Kết quả |
|---|---|---|
| B2 gọi `GetProcAddress` với ba tên API | B2 của TV2 gọi `GetProcAddress` 3 lần; chuỗi `CreateFileW` được tham chiếu tại 0x1058 | Phù hợp |
| `call qword ptr [rsp+68]` tới `CreateFileW` | Địa chỉ trả về được lưu bằng `RVA_0000106A  MOV qword ptr [RSP + 0x68],RAX` rồi gọi bằng `RVA_00001102  CALL qword ptr [RSP + 0x68]` | Phù hợp về dạng lệnh |
| RVA trong `evidence/G1/TV3/api-resolution.csv` | Lấy địa chỉ quan sát (RAX sau resolve và đích gọi, cột nào có) trừ module base: 4 dòng; 4 dòng có địa chỉ quan sát (1 dòng chỉ có đích gọi vì `returned_address` = `not_verified`), 4/4 khớp RVA. Dòng không có địa chỉ quan sát (`not_verified`): 0, tính là chưa xác minh, không tính là sai | Đúng phép tính |
| Exit code 30 là lỗi tạo marker | `samples/common/tv1_program.h:98` đặt `rc = 30` khi `CreateFileW` thất bại | Phù hợp |

## Phạm vi chưa kiểm

- TV2 không chạy các binary, nên chưa tự kiểm hành vi runtime, địa chỉ forwarded export hay collision trên DLL thật. Kết quả runtime ở trên là log của TV1.
- Chưa có binary lịch sử của TV1 và binary của TV3 để tự tính SHA-256.
- Đã xem chín ảnh R9 bản công bố. Chưa xem ảnh gốc, bốn ảnh VM ngày 07/12, các tệp lịch sử gốc và log gốc của hai batch trên máy TV1. Chỉ kiểm các bản TV1 đã commit.
- Bảng TV3 chỉ dùng `evidence/G1/TV3/G1-TV3-02/README.md` và `evidence/G1/TV3/api-resolution.csv`. Telemetry TV3 trên bộ chung được đối chiếu ở `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md` (mục 5): telemetry lifecycle của TV3 đã có trên 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` và `TV2` ở `adc3261`; PR #8 đã vào `dev` và `TV2` ở `17882ae`), nhưng 39/39 lượt chưa đo API-resolution, gọi gián tiếp, module map và memory (`not_measured`).
