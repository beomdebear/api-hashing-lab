# Phản hồi TV1 cho review R1–R15

TV2 đã kiểm lại ZIP, 13 SHA-256, provenance, 27 lượt và 103 tệp của batch 09/12. TV2 đồng ý đóng R8 với giới hạn, chưa chấp thuận ngoại lệ R9 và xác nhận R14/R15 đã xử lý. [Review PR #11](https://github.com/beomdebear/api-hashing-lab/pull/11#pullrequestreview-6299323538)

| Mã | Trạng thái | Phản hồi và bằng chứng |
|---|---|---|
| R1 | resolved | Diff `samples/common/tv1_resolver.h` chỉ sửa chú thích. Đầu vào là handle của module PE32+ đã nạp. Nơi gọi chọn DLL. |
| R2 | resolved | `docs/TV1-HUONG-DAN.md` mục 3 ghi API nhận tên hoặc ordinal và PoC truyền tên export. |
| R3 | resolved | Xác nhận `README-TV1.md` ở `c6c7a7a` đã cập nhật trạng thái build MSVC và correctness B1/B2/P1. CSV lịch sử và manifest cục bộ xác nhận. |
| R4 | resolved | Xác nhận `evidence/G1/TV1/G1-TV1-03/README.md` ở `c6c7a7a` đã ghi run P1 và kết quả audit. CSV và build log audit có sẵn. Mã thoát tiến trình audit vẫn thiếu log. |
| R5 | resolved | `docs/TV1-TV3-HANDOFF.md` ghi phương án A. TV1 đã xác minh SHA-256 của ZIP và 13 EXE. |
| R6 | resolved | `scripts/tv1-build.ps1` lấy `build_flags` từ danh sách đối số hiện có, gồm `/utf-8` và `/INCREMENTAL:NO`. Lệnh compiler và manifest lịch sử giữ nguyên. |
| R7 | resolved | `docs/TV1-HUONG-DAN.md` ghi giới hạn quét tuyến tính theo TV2. `origin/TV2:evidence/TV2-shared/build/20261118-094956/E1.build.log` có sáu C4702. Nhận định về mã không tới được trong binary do TV2 báo. |
| R8 | closed with limitations | TV2 đồng ý đóng. Đã có imports B1/B2 lịch sử và build/run logs. Strings B1/B2, source commit build lịch sử và log mã thoát audit lịch sử vẫn `missing`. Dùng strings TV2 trên đúng SHA-256 bộ chung. Audit mới cần ghi mã thoát riêng. |
| R9 | WAITING_REVIEW | Có chín ảnh, gồm snapshot, adapter, mạng preflight và hai bảng PowerShell đọc lại CSV. Batch `20261211-203259-830` đạt 27/27 PASS và là minh chứng chính đề nghị nghiệm thu. Còn thiếu đầu ra tuyến mặc định đầy đủ và bằng chứng mạng tại thời điểm chạy. Chờ TV2 quyết định nghiệm thu hoặc chấp thuận giới hạn. [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md) |
| R10 | resolved | Handoff ghi giới hạn linker timestamp TV2 báo và quyết định dùng nguyên gói TV2. |
| R11 | resolved | Handoff và hướng dẫn mục 7 ghi trách nhiệm TV1–TV4. Gói đã tiếp nhận. Hai batch correctness đã xác minh. Telemetry cùng SHA-256 còn chờ TV3. |
| R12 | resolved | Thêm `evidence/G1/TV1/G1-TV1-03/audit-djb2.utf8.csv` dạng UTF-8 không BOM. Văn bản giải mã khớp toàn bộ header, ba dòng và xuống dòng với bản UTF-16 LE. Bản gốc có SHA-256 `967012905AC1C23AD8553AA3C5881EA46A8EDB7B7E2056CDA432C1537FD17FDB`. |
| R13 | resolved | Thêm dòng trống sau danh sách trạng thái trong `README-TV1.md`. |
| R14 | resolved | TV2 xác nhận đã xử lý trong review PR #11. Bình luận không mô tả riêng nội dung mục. |
| R15 | resolved | TV2 xác nhận đã xử lý trong review PR #11. Bình luận không mô tả riêng nội dung mục. |

## Static checklist và bộ tham chiếu

1. TV1 xác nhận 12 dấu hiệu phù hợp với mô tả PoC trong phạm vi số liệu TV2 công bố. Đã khớp SHA-256 từ bộ chung với binary trong tài liệu, còn kết quả về lệnh và luồng tĩnh theo TV2. [Bảng đối chiếu 12 dấu hiệu](../evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md)
2. Theo quyết định nhóm, dùng 13 EXE từ build `20261118-094956`, build con TV1 `20261118-094958-476`. Đã khớp 12/12 input TV1 với `0620b59` và 17/17 input bộ chung với cả `1befa67` và `dc9887b`. Manifest JSON ghi HEAD `7ee5880` và cây build có thay đổi. Phạm vi đối chiếu là các input được liệt kê. [Provenance](TV1-COMMON-BINARY-CHECK.md)
3. E1 và E2 giữ nhãn **có mã API hashing** và thuộc test. Cả hai batch ở chế độ mặc định xác nhận E1 exit 10 và E2 exit 20, cả hai vắng marker. [Hai batch correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

## Strings TV2 dùng cho bộ chung trong R8

| Mẫu | SHA-256 | Kết quả và nguồn |
|---|---|---|
| B1 | `1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8` | Ba tên API xuất hiện trong dữ liệu import. Ghidra không ghi xref từ mã tới chuỗi. [Strings B1](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv) · [Danh tính bản export](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/summary.json) |
| B2 | `4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE` | Ba tên API có xref từ mã dùng resolve theo tên. [Strings B2](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G1/TV2/G1-TV2-02/ghidra-headless/B2/strings.csv) · [Danh tính bản export](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G1/TV2/G1-TV2-02/ghidra-headless/B2/summary.json) |

Hai export cùng SHA-256 với các lượt trên bộ chung. Input TV1 của bộ chung khớp `0620b59`. Strings của các SHA-256 TV1 lịch sử vẫn `missing`.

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
