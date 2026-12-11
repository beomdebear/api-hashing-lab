# Phản hồi TV1 cho review R1–R13

TV1 phản hồi `origin/TV2:tv2/G3-TV2-03/tv1-review.md`. Theo phản hồi TV2 do TV1 cung cấp sau [PR #11](https://github.com/beomdebear/api-hashing-lab/pull/11), TV2 đồng ý 11 mục `resolved`. R8 và R9 vẫn mở. TV1 đã nhận và [xác minh tĩnh gói](TV1-COMMON-BINARY-CHECK.md). Correctness bộ chung đạt 27/27 PASS. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

| Mã | Trạng thái | Phản hồi và bằng chứng |
|---|---|---|
| R1 | resolved | Diff `samples/common/tv1_resolver.h` chỉ sửa chú thích. Đầu vào là handle của module PE32+ đã nạp. Nơi gọi chọn DLL. |
| R2 | resolved | `docs/TV1-HUONG-DAN.md` mục 3 ghi API nhận tên hoặc ordinal và PoC truyền tên export. |
| R3 | resolved | Xác nhận `README-TV1.md` ở `c6c7a7a` đã cập nhật trạng thái build MSVC và correctness B1/B2/P1. CSV lịch sử và manifest cục bộ xác nhận. |
| R4 | resolved | Xác nhận `evidence/G1/TV1/G1-TV1-03/README.md` ở `c6c7a7a` đã ghi run P1 và kết quả audit. CSV và build log audit có sẵn. Mã thoát tiến trình audit vẫn thiếu log. |
| R5 | resolved | `docs/TV1-TV3-HANDOFF.md` ghi phương án A. TV1 đã xác minh SHA-256 của ZIP và 13 EXE. |
| R6 | resolved | `scripts/tv1-build.ps1` lấy `build_flags` từ danh sách đối số hiện có, gồm `/utf-8` và `/INCREMENTAL:NO`. Lệnh compiler và manifest lịch sử giữ nguyên. |
| R7 | resolved | `docs/TV1-HUONG-DAN.md` ghi giới hạn quét tuyến tính theo TV2. `origin/TV2:evidence/TV2-shared/build/20261118-094956/E1.build.log` có sáu C4702. Nhận định về mã không tới được trong binary do TV2 báo. |
| R8 | pending | Hồ sơ Git gồm 18 tệp lịch sử nguyên byte và 5 bản trong `publication-redacted/`. Đã bổ sung bản công bố log imports B1/B2. Log strings và commit của các build TV1 lịch sử vẫn `missing`. Nguồn TV1 của bộ chung được TV2 xác nhận khớp `0620b59`. |
| R9 | pending | Bốn ảnh VM hiện tại xác nhận Windows 10 Home 22H2 build 19045.6456, x64 và PowerShell 5.1.19041.6456. TV1 chưa tạo snapshot, nên khả năng khôi phục và tái lập môi trường của riêng TV1 còn hạn chế. Adapter hiển thị NAT, cách ly mạng chưa được xác nhận và số CPU còn chờ đối chiếu. Hồ sơ môi trường chưa nghiệm thu. Xem [hồ sơ G1-TV1-01](../evidence/G1/TV1/G1-TV1-01/README.md). |
| R10 | resolved | Handoff ghi giới hạn linker timestamp TV2 báo và quyết định dùng nguyên gói TV2. |
| R11 | resolved | Handoff và hướng dẫn mục 7 ghi trách nhiệm TV1–TV4. Gói đã tiếp nhận. Correctness và runtime còn chờ thực nghiệm. |
| R12 | resolved | Thêm `evidence/G1/TV1/G1-TV1-03/audit-djb2.utf8.csv` dạng UTF-8 không BOM. Văn bản giải mã khớp toàn bộ header, ba dòng và xuống dòng với bản UTF-16 LE. Bản gốc có SHA-256 `967012905AC1C23AD8553AA3C5881EA46A8EDB7B7E2056CDA432C1537FD17FDB`. |
| R13 | resolved | Thêm dòng trống sau danh sách trạng thái trong `README-TV1.md`. |

## Ba câu hỏi trong static checklist

1. Có, ở mức mô tả cơ chế nguồn. B1 dùng import trực tiếp, B2 resolve theo tên rõ, P1–P5 duyệt tên export và chọn tên theo kết quả so hash. Các dấu hiệu riêng lẻ có thể xuất hiện ở chương trình khác. E1 có đường resolve và dừng trước tác vụ marker, còn E2 mặc định dừng trước resolve. TV1 đã đối chiếu checksum bộ chung. Kết quả runtime vẫn chờ thực nghiệm.
2. Bộ chính thức theo quyết định nhóm gồm 13 EXE TV2 build `20261118-094956`. Build manifest JSON ghi HEAD `7ee5880387d326e276f306c42b20cfe03dbb9bf8`, `source_tree_dirty=true` và 53 mục Git status. Báo cáo bàn giao TV2 ngày 07/12/2026 ghi nguồn chín mẫu TV1 khớp `0620b59`, nguồn đối chứng khớp `1befa67` và nguồn toàn bộ khớp `dc9887b`. TV1 đối chiếu SHA-256 của các tệp nguồn manifest liệt kê với Git, xét LF và CRLF. Kết quả khớp 12/12 tệp TV1 tại `0620b59` và 17/17 tệp của bộ chung tại cả `1befa67` và `dc9887b`. Phạm vi này là các input được liệt kê. TV4 còn cần công bố manifest chính thức, TV2 cần cung cấp snapshot hoặc diff nếu cần tái lập đầy đủ cây build.
3. E1 và E2 giữ nhãn **có mã API hashing** và thuộc test. Nhãn mô tả mã có trong mẫu. Correctness mặc định dự kiến E1 exit 10, E2 exit 20, cả hai không tạo marker.

## Log TV1 lịch sử tìm được

| Mẫu | Thư mục trong `artifacts/builds/tv1/` | Batch trong `artifacts/runs/tv1/` |
|---|---|---|
| B1 | `20261102-071051-495/B1/` có `imports.txt` và `build.log` | `20261102-071845-521/` |
| B2 | `20261103-075931-423/B2/` có `imports.txt` và `build.log` | `20261103-080051-392/` |
| P1 | `20261103-081901-822/P1/` có `build.log` | `20261103-081929-608/` |

Mỗi thư mục build cha có manifest. Mỗi batch có CSV tổng hợp và thư mục run gồm JSON metadata, stdout, stderr và marker. Ba SHA-256 EXE khớp với hồ sơ đã công bố và run metadata ghi exit 0, PASS, collector chưa thu. Dumpbin B1 liệt kê CreateFileW, WriteFile và CloseHandle. B2 liệt kê LoadLibraryW và GetProcAddress, vắng ba API đích trong bảng import. Log dumpbin ghi đường dẫn, còn checksum được tính trên EXE hiện có tại đường dẫn đó.

Git lưu 18 tệp lịch sử nguyên byte tại [G1-TV1-02/historical](../evidence/G1/TV1/G1-TV1-02/historical/) và [G1-TV1-03/historical](../evidence/G1/TV1/G1-TV1-03/historical/), cùng 5 bản đã biên tập cho [B1/B2](../evidence/G1/TV1/G1-TV1-02/publication-redacted/) và [P1](../evidence/G1/TV1/G1-TV1-03/publication-redacted/). Năm tệp gốc có đường dẫn cá nhân được giữ cục bộ. Ba dòng tóm tắt run khớp từng trường với CSV và JSON metadata đã đối chiếu. Mỗi marker có đúng 16 byte, stdout ghi mã thoát tác vụ marker, stderr rỗng.

- **Strings B1/B2: `missing`.** Kiểm kê lại toàn bộ `artifacts/`, kể cả tệp ẩn và bị Git ignore. Chỉ có `imports.txt` cho kiểm tra tĩnh B1/B2. Không có bản xuất strings. Chưa rõ log từng được lưu ở nơi khác hay chưa từng xuất.
- **Mã thoát tiến trình audit: `missing`.** Nhánh artifacts của audit chứa manifest build, build logs và CSV DJB2 với trạng thái từng dòng. Không có run metadata hay transcript ghi mã thoát audit. Exit 0 của run P1 thuộc checker mẫu P1.
- **Source commit TV1 lúc build: `missing`.** Build log từng mẫu chỉ ghi `main.c`. Manifest cục bộ thiếu commit và các build TV1 lịch sử có trước commit đưa kit vào Git `0620b59`. Bộ TV2 lưu build logs riêng tại `origin/TV2:evidence/TV2-shared/build/20261118-094956/`.

## Đối chiếu bổ sung R8 và R9

TV2 đồng ý 11/13 mục theo phản hồi đã lưu ở trên. R8 vẫn `pending`. Đã kiểm kê cây artifacts kể cả file ignore, hồ sơ lịch sử trong evidence, kit TV1 đã giải nén và danh mục ZIP của kit TV1 và TV2 ở Downloads. Ba mục vẫn `missing`: strings B1/B2 lịch sử, source commit lúc build lịch sử, log exit tiến trình audit lịch sử. Build logs và static outputs TV2 thuộc bộ chung. ZIP TV2 không chứa hồ sơ audit lịch sử. Phạm vi tìm chưa gồm các ổ hoặc bản sao lưu nằm ngoài workspace và Downloads.

R9 vẫn `pending` và chưa nghiệm thu. Tạm hoãn bổ sung ảnh snapshot và minh chứng cách ly mạng theo quyết định TV1. Nếu nghiệm thu khi thiếu hai minh chứng này, cần TV2 chấp thuận ngoại lệ. Phiên thực nghiệm vẫn phải đáp ứng quy trình Windows VM cô lập đã được nhóm phê duyệt.

## Sau thực nghiệm 09/12/2026

Batch `20261209-091442-620` bổ sung bằng chứng correctness. R8 vẫn thiếu hồ sơ lịch sử. R9 vẫn `pending` vì batch chưa kèm xác nhận snapshot, cách ly mạng, CPU và runtime của phiên chạy. [Biên bản preflight](../evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md)
