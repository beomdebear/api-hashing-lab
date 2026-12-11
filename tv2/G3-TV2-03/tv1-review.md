# Review phần PoC của TV1

- Phiên bản được review: `1aadb9d` (09/12/2026, nhánh `tv1`, gồm `cdca089`, `635480d`, `1aadb9d`), đã có trong nhánh `TV2` qua merge `79adf30`. Lần review trước dùng `e4ded37`.
- Người thực hiện: AI hỗ trợ TV2. Không có tệp TV1 nào bị sửa nội dung.
- TV1 trả lời R1–R13 trong `docs/TV1-REVIEW-RESPONSE.md`: 11 mục resolved, R8 và R9 pending. R14, R15 không có dòng trả lời riêng nhưng đã được sửa. TV1 đề nghị TV2 chấp thuận ngoại lệ cho R9. Kết quả kiểm từng mục nằm ở bảng "Phản hồi của TV1".
- `docs/TV1-REVIEW-RESPONSE.md` ghi TV2 đã đồng ý 11 mục. Cột "Đề xuất" của các bản review trước là đề xuất của AI; repo TV2 chưa ghi quyết định của thành viên TV2.
- Binary kiểm tra: build `20261118-094956` do TV2 build lại từ source, là bộ chung nhóm đã chọn. TV1 chạy correctness trên chính bộ này (batch `20261209-091442-620`).

## Kết luận đề xuất

TV1 ghi reviewer là TV2 (chưa phê duyệt) ở hai task dưới đây. Đây là đề xuất của AI, quyết định thuộc về thành viên TV2.

| Task | Đề xuất | Lý do |
|---|---|---|
| G1-TV1-02 | Chưa phê duyệt | B1/B2 đạt 6/6 trên bộ chung, đã kiểm lại từng lượt và khớp. Imports và strings trên cùng SHA-256 có ở export Ghidra của TV2, nguồn khớp `0620b59`. Còn chặn: R9 (lượt chạy dùng để nghiệm thu không có minh chứng snapshot và ngắt mạng) và ảnh marker gắn run ID mà TV1 tự ghi là còn thiếu. |
| G1-TV1-03 | Chưa phê duyệt | P1 đạt 3/3 trên bộ chung, đã kiểm lại từng lượt và khớp. Audit DJB2 khớp ba hash. Còn chặn: R9 như trên. Mã thoát của tiến trình audit vẫn thiếu (R8), đề xuất ghi ở lần audit mới trên DLL của VM. |

Nếu TV1 chạy lại batch sau khi tạo snapshot và ngắt mạng, có ảnh kèm theo, và thành viên TV2 chấp nhận cách đóng R8 dưới đây, hai task này đủ điều kiện xem xét phê duyệt.

## Phản hồi của TV1 (`1aadb9d`)

Cột cuối là đề xuất của AI. Thành viên TV2 quyết định có chấp nhận hay không.

| Mã | TV1 ghi | TV2 kiểm | Đề xuất |
|---|---|---|---|
| R1 | resolved | Từ `0620b59` (nguồn của bộ chung) tới `1aadb9d`, source mẫu chỉ đổi hai dòng chú thích trong `samples/common/tv1_resolver.h`. Bộ binary chung vẫn ứng với mã hiện tại | Đồng ý |
| R2 | resolved | `docs/TV1-HUONG-DAN.md` mục 3 ghi GetProcAddress nhận tên export hoặc ordinal, PoC truyền tên | Đồng ý |
| R3, R4 | resolved | Đã sửa ở `c6c7a7a`. `README-TV1.md` viết lại phần trạng thái theo đúng phạm vi minh chứng | Đồng ý |
| R5, R10, R11 | resolved | `docs/TV1-TV3-HANDOFF.md` ghi phương án A, giới hạn linker timestamp và bảng trách nhiệm TV1–TV4. TV1 đã nhận gói; ZIP, 13 EXE và 27 lượt chạy khớp (mục "Correctness trên bộ chung") | Đồng ý |
| R6 | resolved | `scripts/tv1-build.ps1` ghi `build_flags` bằng chính danh sách đối số, gồm `/utf-8` và `/INCREMENTAL:NO`. Chỉ áp dụng cho build mới (xem R14) | Đồng ý |
| R7 | resolved | Phần giới hạn của `docs/TV1-HUONG-DAN.md` ghi sáu C4702 của E1 và cách đối chiếu | Đồng ý |
| R8 | pending | TV1 đã tìm lại và ghi `missing` cho ba mục: strings B1/B2 lịch sử, source commit lúc build lịch sử, log exit của tiến trình audit. Các build lịch sử không còn là bộ đánh giá. Với bộ chung, strings B1/B2 có ở `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`, `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B2/strings.csv` (cùng SHA-256 bộ chung: đúng), nguồn khớp `0620b59`, build log ở `evidence/TV2-shared/build/20261118-094956/` | Đóng R8 với giới hạn: giữ ghi `missing` cho phần lịch sử, dùng bằng chứng bộ chung cho G1-TV1-02. Mã thoát audit ghi ở lần audit mới trên DLL của VM (G2-TV1-03) |
| R9 | pending, xin TV2 chấp thuận ngoại lệ | `evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md` ghi adapter Ethernet đang hoạt động và có tuyến mặc định IPv4 trước batch. TV1 xác nhận chưa tạo snapshot. Quy trình của chính TV1 (`docs/TV1-HUONG-DAN.md` từ `0620b59`, `docs/TV1-NEXT-STEPS.md` bước 2) yêu cầu snapshot sạch và ngắt mạng. Số CPU (VMware 4, guest 2) và toolchain/runtime cùng phiên chưa đối chiếu | Không chấp thuận ngoại lệ. 27 lượt chạy chỉ mất khoảng 2 giây: tạo snapshot, ngắt adapter, chụp Snapshot Manager và trạng thái mạng, rồi chạy lại với batch ID mới. Nếu vẫn muốn dùng batch hiện tại, cả nhóm quyết định |
| R12 | resolved | Nội dung khớp bản UTF-16 LE. Git lưu bản UTF-8 với LF; CRLF chỉ xuất hiện khi checkout trên Windows với `core.autocrlf=true` | Đồng ý |
| R13 | resolved | Đã có dòng trống sau danh sách trạng thái | Đồng ý |
| R14 | Không có dòng riêng | `docs/TV1-NEXT-STEPS.md` dùng `build_id=20261118-094958-476` và giữ build cha trong hồ sơ batch; báo cáo correctness ghi cả hai ID | Đồng ý |
| R15 | Không có dòng riêng | README G1-TV1-03 bỏ câu exit=0 và ghi log chưa tìm thấy; README G1-TV1-02 trỏ tới log imports; phản hồi ghi 18 tệp nguyên byte và 5 bản biên tập, đúng số tệp trong `historical/` và `publication-redacted/` | Đồng ý |

## Ba câu hỏi trong static checklist

| Câu hỏi (`tv2/G1-TV2-01/static-checklist.md`) | TV1 trả lời | Đối chiếu |
|---|---|---|
| 1. Bộ dấu hiệu có khớp cơ chế PoC không | Có, ở mức mô tả cơ chế nguồn. TV1 đã đối chiếu checksum bộ chung | Khớp phần đối chiếu mô tả với binary ở trên. TV1 chưa xác nhận bộ dấu hiệu của `tv2/G1-TV2-01/static-checklist.md` trên byte bộ chung, nên G1-TV2-01.04 còn chờ |
| 2. Binary và commit chốt | 13 EXE build `20261118-094956`; nguồn khớp `0620b59`, `1befa67`, `dc9887b` | Khớp gói và báo cáo bàn giao TV2 |
| 3. Nhãn E1, E2 | Giữ nhãn có mã API hashing, thuộc test; E1 exit 10, E2 exit 20, không marker | Khớp `configs/tv2/ground-truth-provisional.csv`: E1 positive, E2 positive |

## Correctness trên bộ chung (batch `20261209-091442-620`)

Kiểm bằng `tv1_batch()` trong `detectors/tv2/tv2report.py`, trên tệp TV1 đã commit, ZIP TV2 giữ cục bộ, binary TV2 và manifest của TV2, TV4. TV2 không chạy lại mẫu.

| Điều TV1 ghi | Nguồn | Cách kiểm và bằng chứng | Kết quả |
|---|---|---|---|
| SHA-256 của ZIP bàn giao | `docs/TV1-COMMON-BINARY-CHECK.md` | Tính lại trên ZIP TV2 giữ cục bộ: `9B3E511707870102…` | Khớp |
| 13/13 EXE khớp `SHA256SUMS.csv`, manifest JSON và manifest TV4 | `docs/TV1-COMMON-BINARY-CHECK.md`, `evidence/G2/TV1/G2-TV1-03/checksum-preflight.csv` | Tính SHA-256 từng EXE trong ZIP và binary TV2 cục bộ, so với `SHA256SUMS.csv`, `evidence/TV2-shared/build/20261118-094956/build-manifest.json`, `evaluation/manifest.csv` của TV4, bảng và CSV của TV1; so cả kích thước và build con: 13/13 khớp | Khớp |
| Nguồn TV1 khớp `0620b59` (12/12), nguồn bộ chung khớp `1befa67` và `dc9887b` (17/17) | `docs/TV1-COMMON-BINARY-CHECK.md` | SHA-256 của input ghi trong manifest JSON so với nội dung Git, thử LF và CRLF: 12/12, 17/17, 17/17 | Khớp |
| 27 lượt, ba lượt cho mỗi mẫu | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `correctness-summary.csv` có 27 dòng, 27 run ID khác nhau, hậu tố 1–3 cho cả chín mẫu | Khớp |
| SHA-256 và build ID của từng lượt | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Mỗi dòng có SHA-256 bằng EXE tương ứng trong ZIP và `build_id` bằng build con `20261118-094958-476` trong `tv1/build-manifest.csv` của gói | Khớp |
| Exit code, marker và stdout | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | B1, B2, P1–P5 exit 0, marker đúng 16 byte của `TV1_MARKER`: 21/21. E1 exit 10, E2 exit 20, không có marker: 6/6. Stdout trùng thông báo trong `samples/common/tv1_program.h`: có. Không timeout, không FAIL, collector `not_collected`: đúng | Khớp |
| CSV khớp JSON từng lượt, stderr rỗng, không có tệp lạ | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | So 14 trường của mỗi dòng CSV với `run-metadata.json`: khớp; stderr rỗng: cả 27; mỗi thư mục run chỉ có tệp dự kiến: đúng | Khớp |
| 103 tệp log công bố giữ nguyên byte | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | `log-sha256.csv` có 103 dòng, trùng đúng tập 103 tệp đã commit, 103 SHA-256 khớp. Chỉ kiểm được bản công bố; bản gốc trên máy TV1 không có trong repo | Khớp |
| Thời gian batch ghi trong báo cáo | `evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md` | Lượt đầu bắt đầu 02:14:42.6832835 UTC, lượt cuối kết thúc 02:14:44.6833291 UTC ngày 2026-12-09; các lượt nối tiếp, không chồng nhau; batch ID (UTC+7) trước lượt đầu | Khớp |
| Môi trường của batch | `evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md`, `evidence/G1/TV1/G1-TV1-01/README.md` | Biên bản preflight ghi adapter Ethernet đang hoạt động và có tuyến mặc định IPv4. TV1 xác nhận chưa tạo snapshot. Quy trình của TV1 (`docs/TV1-HUONG-DAN.md`, `docs/TV1-NEXT-STEPS.md` bước 2) yêu cầu snapshot sạch và ngắt mạng khi chạy mẫu | Không có minh chứng VM cô lập |

## Đối chiếu mô tả với binary

| Mô tả được kiểm | Nguồn | Bằng chứng trên binary | Kết quả |
|---|---|---|---|
| P1 dùng DJB2, seed 5381, h*33+byte | `docs/TV1-HUONG-DAN.md` mục 3 | `RVA_00001009  MOV dword ptr [RSP],0x1505`; `RVA_00001026  IMUL EAX,dword ptr [RSP],0x21` | Khớp |
| P2 dùng FNV-1a | `docs/TV1-HUONG-DAN.md` mục 4 | `RVA_00001009  MOV dword ptr [RSP],0x811c9dc5`; `RVA_00001045  IMUL EAX,dword ptr [RSP],0x1000193` | Khớp |
| P3 dùng CRC32 phản chiếu | `docs/TV1-HUONG-DAN.md` mục 4 | `RVA_0000106A  MOV dword ptr [RSP + 0x8],0xedb88320` | Khớp |
| P4 đổi seed thành 1337 | `docs/TV1-HUONG-DAN.md` mục 5 | `RVA_00001009  MOV dword ptr [RSP],0x539` | Khớp |
| P5 đổi thứ tự resolve | `samples/common/tv1_program.h` | Thứ tự slot P1 = ['0x0', '0x1', '0x2'], P5 = ['0x1', '0x2', '0x0'] | Khớp |
| E1 đổi bit cao của hash CreateFileW | `docs/TV1-HUONG-DAN.md` mục 6 | `RVA_000014CE  MOV EDX,0x6b96c610` | Khớp |
| E2 dừng sớm nhưng giữ đường hashing | `docs/TV1-HUONG-DAN.md` mục 6 | `--continue` tham chiếu tại 0x254 0x149B; `strcmp` tại 0x14AE; chuỗi quan hệ tới resolve đã xác minh: True | Khớp |
| GetProcAddress nhận tên, không nhận hash | `docs/TV1-HUONG-DAN.md` mục 3 | P1 + 0x13A7 nạp RDX từ biến tên, P1 + 0x13B1 gọi GetProcAddress | Khớp |
| Không nhúng tên API đích trong P1 | `docs/TV1-HUONG-DAN.md` mục 3 | Không có ASCII/UTF-16 của ba tên trong file: True; không import ba API này: True | Khớp |
| Duyệt hết tên export để phát hiện collision | `samples/common/tv1_resolver.h` | Sau khi ghi tên, mã vẫn quay lại vòng lặp: `RVA_0000130E  JMP 0x140001246` | Khớp |
| Không duyệt PEB, không tự tính địa chỉ qua AddressOfFunctions | `docs/TV1-HUONG-DAN.md` phần giới hạn | Truy cập GS trong các hàm đã xuất: 0; đọc export +0x1C hoặc +0x24 trong hàm tìm tên: 0 | Khớp |

## Đối chiếu tài liệu của TV1 (`1aadb9d`)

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
| Windows VM hiện tại: Windows 10 Home 22H2, build 19045.6456, x64 | `evidence/G1/TV1/G1-TV1-01/README.md` | Bốn ảnh nguồn được TV1 giữ cục bộ vì có thông tin nhận diện, không có trong repo | Chưa kiểm được |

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
| R8 | Nên sửa | `evidence/G1/TV1/G1-TV1-02/README.md` | Imports được ghi là đã xem qua dumpbin nhưng repo không có log hoặc ảnh. `docs/TV1-CHECKLIST.md` yêu cầu imports/strings, source commit và build/run logs cho G1-TV1-02. | Đưa log dumpbin, build log và run log của đúng các SHA-256 đã công bố vào thư mục minh chứng. | Sửa một phần ở `e4ded37`. Phần còn thiếu TV1 ghi `missing`; đề xuất đóng với giới hạn (xem bảng phản hồi) |
| R9 | Nên sửa | `README-TV1.md:18` | Ghi Windows 10 x64 VM, nhưng `evidence/G1/TV1/G1-TV1-01/README.md` vẫn là chưa thực hiện. TV3 ghi Windows 11 x64. | TV1 điền G1-TV1-01. Nhóm ghi rõ phiên bản Windows của từng kết quả động. | Sửa một phần ở `e4ded37`. Còn mở: batch `20261209-091442-620` không có minh chứng snapshot và ngắt mạng |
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

Không ghép địa chỉ, ảnh hoặc log giữa các cột. Bộ chung của nhóm là cột TV2 (nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`)). Cột TV1 là build lịch sử; correctness ngày 09/12/2026 của TV1 chạy trên cột TV2.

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
| RVA trong `evidence/G1/TV3/api-resolution.csv` | Lấy địa chỉ quan sát (RAX sau resolve, hoặc đích gọi) trừ module base: 4 dòng, đều đúng | Đúng phép tính |
| Exit code 30 là lỗi tạo marker | `samples/common/tv1_program.h:98` đặt `rc = 30` khi `CreateFileW` thất bại | Phù hợp |

## Phạm vi chưa kiểm

- TV2 không chạy các binary, nên chưa tự kiểm hành vi runtime, địa chỉ forwarded export hay collision trên DLL thật. Kết quả runtime ở trên là log của TV1.
- Chưa có binary lịch sử của TV1 và binary của TV3 để tự tính SHA-256.
- Chưa xem bốn ảnh VM, các tệp lịch sử gốc và 103 tệp log gốc trên máy TV1. Chỉ kiểm các bản TV1 đã commit.
- Bảng TV3 chỉ dùng `evidence/G1/TV3/G1-TV3-02/README.md` và `evidence/G1/TV3/api-resolution.csv`. Chưa đối chiếu các commit TV3 ngày 11/12/2026, kể cả trace P1 trên binary khác P1 bộ chung.
