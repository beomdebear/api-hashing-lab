# Review phần PoC của TV1

- Phiên bản được review: `c6c7a7a` (22/11/2026), đã có trong nhánh `TV2` qua merge `8078f69`. Source mẫu và script không đổi nội dung so với lần review trước.
- Người thực hiện: AI hỗ trợ TV2. Không có tệp TV1 nào bị sửa nội dung.
- **TV1 chưa phản hồi review này.** Commit `c6c7a7a` ghi mục đích là trả lời review PR #3 và bàn giao TV3. R3 và R4 được sửa trong đó, nhưng repo không cho biết TV1 sửa theo review của TV2 hay không.
- Binary kiểm tra: build `20261118-094956` do TV2 build lại từ source, không phải binary gốc của TV1.

## Kết luận đề xuất

TV1 ghi reviewer là TV2 (chưa phê duyệt) ở hai task dưới đây. Đây là đề xuất của AI, quyết định thuộc về thành viên TV2.

| Task | Đề xuất | Lý do |
|---|---|---|
| G1-TV1-02 | Chưa phê duyệt | Số liệu khớp CSV. Còn thiếu kết quả chạy trên bộ binary chung và log imports/strings (R8). |
| G1-TV1-03 | Chưa phê duyệt | Số liệu và audit khớp. Còn thiếu kết quả chạy P1 trên bộ binary chung và log exit của audit. |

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

## Đối chiếu tài liệu mới của TV1 (`c6c7a7a`)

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
| Đã xem imports bằng dumpbin | `evidence/G1/TV1/G1-TV1-02/README.md` | Không có log hoặc ảnh dumpbin | Chưa có minh chứng trong repo |
| Audit process exit 0 | `evidence/G1/TV1/G1-TV1-03/README.md` | Không có log exit code | Chưa có minh chứng trong repo |
| Chạy trên Windows 10 x64 VM | `README-TV1.md:18` | G1-TV1-01 chưa điền, không có thông tin hệ điều hành | Chưa có minh chứng trong repo |

## Điểm đề nghị TV1 xem

| Mã | Mức | Vị trí | Nhận xét | Đề xuất | Tình trạng |
|---|---|---|---|---|---|
| R1 | Nên sửa | `samples/common/tv1_resolver.h:8` | Chú thích nói chỉ chấp nhận system DLL hợp lệ, nhưng mã chỉ kiểm tra cấu trúc PE. Việc dùng kernel32 do nơi gọi quyết định. | Sửa chú thích thành điều kiện thực tế của tham số. | Còn mở |
| R2 | Nên sửa | `docs/TV1-HUONG-DAN.md:87` | Câu GetProcAddress nhận TÊN đúng với PoC nhưng chưa đủ với API. | Ghi: API nhận tên hoặc ordinal; PoC truyền tên đã tìm được. | Còn mở |
| R3 | Nên sửa | `README-TV1.md:15` | Mục trạng thái từng ghi chưa build bằng MSVC, trong khi `evidence/G1/TV1/` đã có kết quả correctness và audit. | Không cần thêm. | Đã sửa ở `c6c7a7a` |
| R4 | Nên sửa | `evidence/G1/TV1/G1-TV1-03/README.md` | README từng ghi chưa thực hiện, nhưng cùng thư mục đã có CSV kết quả. | Không cần thêm. | Đã sửa ở `c6c7a7a` |
| R5 | Cần phối hợp | `docs/TV1-TV3-HANDOFF.md` | TV1 đã công bố build ID và SHA-256, nhưng repo chưa có binary và source commit lúc build vẫn chưa xác minh. P1 của TV1 là `DDFB2A29…`, của TV2 là `0277D53B…`. Hai bản không được trộn địa chỉ. | TV1 gửi chính binary gốc cho TV2, hoặc nhóm chốt một bộ binary khác. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R6 | Ghi nhận | `scripts/tv1-build.ps1:49` | Trường `build_flags` trong manifest bỏ sót `/utf-8` và `/INCREMENTAL:NO` đang được dùng. | Ghi đủ cờ để tái lập. | Còn mở |
| R7 | Ghi nhận | `samples/common/tv1_program.h` | Với E1, MSVC báo C4702 (6 cảnh báo) và vẫn sinh đoạn mã không chạy tới. Công cụ quét tuyến tính sẽ thấy các lời gọi gián tiếp trong đoạn đó. | Nêu trong báo cáo khi so sánh công cụ. | Còn mở |
| R8 | Nên sửa | `evidence/G1/TV1/G1-TV1-02/README.md` | Imports được ghi là đã xem qua dumpbin nhưng repo không có log hoặc ảnh. `docs/TV1-CHECKLIST.md` yêu cầu imports/strings, source commit và build/run logs cho G1-TV1-02. | Đưa log dumpbin, build log và run log của đúng các SHA-256 đã công bố vào thư mục minh chứng. | Mới |
| R9 | Nên sửa | `README-TV1.md:18` | Ghi Windows 10 x64 VM, nhưng `evidence/G1/TV1/G1-TV1-01/README.md` vẫn là chưa thực hiện. TV3 ghi Windows 11 x64. | TV1 điền G1-TV1-01. Nhóm ghi rõ phiên bản Windows của từng kết quả động. | Mới |
| R10 | Cần phối hợp | `docs/TV1-TV3-HANDOFF.md` | Phương án B không tái tạo được SHA-256 cũ ngay cả khi cùng compiler, vì linker ghi thời điểm build vào PE header. Ở B1 của TV2, TimeDateStamp là 2026-11-18T02:49:59Z, trùng lúc build `20261118-094956` (UTC+7). `scripts/tv1-build.ps1` không dùng `/Brepro`. | Dùng Phương án A cho mọi thành viên, hoặc cân nhắc thêm `/Brepro` khi chốt bộ build mới. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R11 | Cần phối hợp | `docs/TV1-HUONG-DAN.md:185` | Hướng dẫn yêu cầu gửi TV2 source commit và binary, nhưng gói bàn giao mới chỉ dành cho TV3. | Bổ sung TV2 và TV4 vào danh sách nhận cùng bộ binary. | Đã xử lý: nhóm chọn bộ binary chung ngày 07/12/2026 |
| R12 | Ghi nhận | `evidence/G1/TV1/G1-TV1-03/audit-djb2.csv` | Tệp mã hóa UTF-16 LE nên Git coi là nhị phân và công cụ đọc UTF-8 sẽ lỗi. | Xuất lại bằng UTF-8, giữ tệp gốc nếu cần làm bằng chứng. | Mới |
| R13 | Ghi nhận | `README-TV1.md:24` | Thiếu dòng trống sau danh sách, nên đoạn văn bị nối vào gạch đầu dòng cuối khi hiển thị Markdown. | Thêm một dòng trống. | Mới |

## Danh sách lỗi đã sửa

| Mã | Lỗi | Cách xử lý |
|---|---|---|
| R3 | Mục trạng thái từng ghi chưa build bằng MSVC, trong khi `evidence/G1/TV1/` đã có kết quả correctness và audit. | Sửa `README-TV1.md:15` tại `c6c7a7a` |
| R4 | README từng ghi chưa thực hiện, nhưng cùng thư mục đã có CSV kết quả. | Sửa `evidence/G1/TV1/G1-TV1-03/README.md` tại `c6c7a7a` |
| R5 | TV1 đã công bố build ID và SHA-256, nhưng repo chưa có binary và source commit lúc build vẫn chưa xác minh. P1 của TV1 là `DDFB2A29…`, của TV2 là `0277D53B…`. Hai bản không được trộn địa chỉ. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |
| R10 | Phương án B không tái tạo được SHA-256 cũ ngay cả khi cùng compiler, vì linker ghi thời điểm build vào PE header. Ở B1 của TV2, TimeDateStamp là 2026-11-18T02:49:59Z, trùng lúc build `20261118-094956` (UTC+7). `scripts/tv1-build.ps1` không dùng `/Brepro`. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |
| R11 | Hướng dẫn yêu cầu gửi TV2 source commit và binary, nhưng gói bàn giao mới chỉ dành cho TV3. | Quyết định nhóm 07/12/2026, xem `evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` |

## Binary của các thành viên

Không ghép địa chỉ, ảnh hoặc log giữa các cột. Bộ chung của nhóm là cột TV2 (nhóm đồng ý ngày 07/12/2026 theo TV2 báo lại, chưa lưu tin gốc của TV3, TV4 (`evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md`)).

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
| RVA trong `evidence/G1/TV3/api-resolution.csv` | Lấy địa chỉ trừ module base: 3 dòng, đều đúng | Đúng phép tính |
| Exit code 30 là lỗi tạo marker | `samples/common/tv1_program.h:98` đặt `rc = 30` khi `CreateFileW` thất bại | Phù hợp |

## Phạm vi chưa kiểm

- Không chạy các binary, nên chưa kiểm hành vi runtime, địa chỉ forwarded export hay collision trên DLL thật.
- Chưa có binary gốc của TV1 và TV3 để tự tính SHA-256.
- TV3 chưa có bằng chứng động cho P1, và chưa xác minh đích gọi của `WriteFile`, `CloseHandle` trong B2.
