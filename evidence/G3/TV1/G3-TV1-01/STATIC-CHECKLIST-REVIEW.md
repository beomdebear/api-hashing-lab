# TV1 đối chiếu 12 dấu hiệu phân tích tĩnh của TV2

TV1 đọc checklist, review, export Ghidra 12.2 và static features do TV2 công bố tại `3c873016712fd35877d34caee736f205d35c3155`. TV1 tính lại SHA-256 của EXE cục bộ và khớp danh tính chín mẫu với manifest cùng `summary.json` của Ghidra. Nhận định về imports, strings, lệnh và luồng dữ liệu đến từ tài liệu TV2. Lần đối chiếu này chưa có lần disassemble hoặc trích xuất features độc lập do TV1 thực hiện. Image base tĩnh của chín mẫu TV1 là `0x140000000`. [Checklist của TV2](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G1-TV2-01/static-checklist.md) · [Review PoC](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G3-TV2-03/tv1-review.md)

- **B** — Export imports, strings, api-calls và đối chiếu B1/B2. [Hồ sơ B1/B2](https://github.com/beomdebear/api-hashing-lab/tree/3c87301/evidence/G1/TV2/G1-TV2-02)
- **P** — Chuỗi P1 có RVA, hàm, lệnh và export cùng SHA-256. [Chuỗi bằng chứng P1](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md)
- **T** — Export Ghidra và JSON features test `R-20261118T031327Z-test-1.0.1`. [Hồ sơ test](https://github.com/beomdebear/api-hashing-lab/tree/3c87301/evidence/G3/TV2/G3-TV2-01) · [Extractor/Ghidra](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/evidence/G2/TV2/G2-TV2-03/ghidra-crosscheck.csv)
- **R** — Review các biến thể và hằng số. [Review PoC](https://github.com/beomdebear/api-hashing-lab/blob/3c87301/tv2/G3-TV2-03/tv1-review.md)

| # | Dấu hiệu | Phạm vi và kết quả theo tài liệu | Giới hạn |
|---:|---|---|---|
| 1 | API đích trong bảng import | **B, P.** B1 import CreateFileW, WriteFile, CloseHandle. B2 và P1 vắng cả ba import. | Cần phân biệt imports của CRT và đọc kèm dấu hiệu luồng mã. |
| 2 | GetProcAddress | **B, P, T.** B2 có ba call site, P1 có một, B1 có 0. Đối chiếu Ghidra có một call site ở từng P2–P5/E1/E2. | Call site tĩnh có thể thuộc nhánh chưa chạy hoặc resolve tên rõ như B2. |
| 3 | Nạp hoặc lấy module | **B, P.** B2 gọi LoadLibraryW ở RVA `0x1027` trước khi resolve. P1 nhận module đã nạp và dùng module base để tra export. | Import loader API có thể đến từ CRT. |
| 4 | Tên API là hằng chuỗi | **B, R.** B2 có ba hằng tên có tham chiếu mã, ví dụ CreateFileW tại RVA tham chiếu `0x1058`. B1 có ba tên trong dữ liệu import, cột tham chiếu rỗng. TV2 ghi P1 vắng ba tên đích ASCII/UTF-16. | Giới hạn ở ba API đích. |
| 5 | Duyệt bảng export | **P, T.** P1 đọc thư mục và tên export, ví dụ RVA `0x1196` và `0x1275`. Features P2–P5/E1/E2 cũng ghi nhận. | TV2C-B6 duyệt export rồi so tên. |
| 6 | Vòng giống hash | **B, P, T, R.** P1–P5/E1/E2 có vòng băm, gồm các biến thể DJB2, FNV-1a và CRC32. Báo cáo B1/B2 ghi 0. | TV2C-B5 băm dữ liệu. Vòng riêng lẻ chưa xác định mục đích. |
| 7 | Tên export đi vào hash | **P, T.** P1 truyền con trỏ tên vào hàm hash tại RVA `0x12DD`. Feature dương ở P2–P5/E1/E2. | Features TV2C-B5/B6 không ghi quan hệ này. |
| 8 | Hash được so sánh | **P, T.** P1 so hash trả về với tham số tại RVA `0x12E2`. Feature dương ở P2–P5/E1/E2. | Phép so riêng lẻ có thể thuộc checksum dữ liệu. |
| 9 | Phép so quyết định tên được giữ | **P, T.** P1 ghi con trỏ tên trong khối khớp tại RVA `0x130B`. Feature dương ở P2–P5/E1/E2. | Cần theo quan hệ phụ thuộc vào phép so hash. |
| 10 | Tên đã chọn đi vào resolve | **P, T, R.** P1 truyền tên vào GetProcAddress tại RVA `0x13B1`. Feature dương ở P2–P5/E1/E2. | E2 giữ đường resolve trong binary, còn batch mặc định dừng trước đó. |
| 11 | Địa chỉ được dùng | **B, P, T.** B2/P1 có chuỗi đến lời gọi qua con trỏ. Feature dương ở P2–P5/E2. Với E1, extractor thấy thêm lời gọi trong đoạn mã không tới được, ba vị trí đó vắng trong export Ghidra, và feature dùng con trỏ là `false`. | B1 gọi qua IAT. Thiếu telemetry để xác nhận đích lúc chạy cùng SHA-256. |
| 12 | Hằng hash đích | **P, R.** TV2 ghi ba hằng P1 tại RVA `0x1446`, `0x1451`, `0x145C` và hằng sai dự kiến của E1 tại `0x14CE`. | Checklist dùng hằng để đọc bằng chứng thủ công và loại chúng khỏi đặc trưng detector. |

## SHA-256 theo phạm vi đối chiếu

Build chung `20261118-094956`, build con TV1 `20261118-094958-476`. Input TV1 được liệt kê trong manifest khớp `0620b59`. Manifest build ghi cây làm việc có thay đổi. [Provenance và checksum gói](../../../../docs/TV1-COMMON-BINARY-CHECK.md)

| Mẫu | SHA-256 |
|---|---|
| B1 | `1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8` |
| B2 | `4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE` |
| P1 | `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787` |
| P2 | `C0A9BE62C1B2B7EF24692DAF842C80A91CF55E604B27C9F7D6E59CFDE4C74AE9` |
| P3 | `9D9F49C84A60E6297DED31BDE8CF0D34870607EDD58D8FA2FF4D9F2A4618B472` |
| P4 | `9750799FF7B91A591D11729A9B1B1FB4496CA09190A52E78A57ED1BF3C939EE7` |
| P5 | `0ABF1577D295D3B1D17BA202034B22ED6DA3A3B79F1301B9DF3DD40261C8656D` |
| E1 | `2916E4F9E886E86343E08E0E525CF2CA13D9D6E4705EC68C7C0921E9A81EAA0E` |
| E2 | `F24E0C6E2066452C8C8CC3CA7A4E51103E27AF2BF435C87CCADBF021271E5DE8` |
| TV2C-B5 | `EB8A4426E124E9660B8E7B73F8B6D52AE596AC015F14809D85AC12B747ADFA38` |
| TV2C-B6 | `6E7DCBA2D1CAAA8E7DBB0A20FA2C44F9CE0ED5D14951D3AC266075675EFEC5F7` |

Checklist phù hợp với cơ chế trong phạm vi tài liệu đã đối chiếu. E1/E2 giữ nhãn **có mã API hashing** và thuộc test. Cả hai batch xác nhận exit 10/20 và vắng marker khi chạy mặc định. Đánh giá detector cần prediction, dữ liệu và evaluator của nhóm.
