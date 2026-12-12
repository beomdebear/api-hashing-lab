# Xác minh tĩnh bộ binary chung TV2

Ngày kiểm tra 08/12/2026. TV1 đã nhận `tv2-binaries-20261118-094956.zip` và đọc trực tiếp từng entry từ ZIP cục bộ. SHA-256 ZIP khớp giá trị TV2 cung cấp.

`9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`

## SHA-256 của 13 mẫu

Tất cả các dòng dưới đây khớp `SHA256SUMS.csv`, `build-manifest.json` và SHA-256 trong manifest đề xuất của [PR #12](https://github.com/beomdebear/api-hashing-lab/pull/12). Kích thước từng EXE cũng khớp JSON. Chín dòng dưới `tv1/` còn khớp `tv1/build-manifest.csv`.

| Mẫu | Đường dẫn tương đối trong gói | Byte | SHA-256 tính trực tiếp |
|---|---|---:|---|
| B1 | `tv1/B1/B1.exe` | 10240 | `1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8` |
| B2 | `tv1/B2/B2.exe` | 10752 | `4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE` |
| P1 | `tv1/P1/P1.exe` | 12288 | `0277D53B1124978B29154BFA4C11CA62E69CCCF4AF614199DA8D2A5401366787` |
| P2 | `tv1/P2/P2.exe` | 12288 | `C0A9BE62C1B2B7EF24692DAF842C80A91CF55E604B27C9F7D6E59CFDE4C74AE9` |
| P3 | `tv1/P3/P3.exe` | 12288 | `9D9F49C84A60E6297DED31BDE8CF0D34870607EDD58D8FA2FF4D9F2A4618B472` |
| P4 | `tv1/P4/P4.exe` | 12288 | `9750799FF7B91A591D11729A9B1B1FB4496CA09190A52E78A57ED1BF3C939EE7` |
| P5 | `tv1/P5/P5.exe` | 12288 | `0ABF1577D295D3B1D17BA202034B22ED6DA3A3B79F1301B9DF3DD40261C8656D` |
| E1 | `tv1/E1/E1.exe` | 12288 | `2916E4F9E886E86343E08E0E525CF2CA13D9D6E4705EC68C7C0921E9A81EAA0E` |
| E2 | `tv1/E2/E2.exe` | 12288 | `F24E0C6E2066452C8C8CC3CA7A4E51103E27AF2BF435C87CCADBF021271E5DE8` |
| TV2C-B3 | `controls/TV2C-B3/TV2C-B3.exe` | 11264 | `DAA4113A94D76812937F9215305458612CF53BD3512CAB7701CCC4E3A1ECED5D` |
| TV2C-B4 | `controls/TV2C-B4/TV2C-B4.exe` | 10752 | `DCD2080F7D406A4DD64845079D4389D6CEAAC7524B57111129DA9C507EFFF539` |
| TV2C-B5 | `controls/TV2C-B5/TV2C-B5.exe` | 10752 | `EB8A4426E124E9660B8E7B73F8B6D52AE596AC015F14809D85AC12B747ADFA38` |
| TV2C-B6 | `controls/TV2C-B6/TV2C-B6.exe` | 11264 | `6E7DCBA2D1CAAA8E7DBB0A20FA2C44F9CE0ED5D14951D3AC266075675EFEC5F7` |

Gói gồm chín mẫu TV1 và bốn đối chứng TV2. Năm probe chỉ có trong manifest JSON của gói gồm `VAR-P1-MSVC-O2`, `VAR-P3-MSVC-O2`, `VAR-B6-MSVC-O2`, `VAR-P1-GCC-O2`, `VAR-B6-GCC-O2`. Build ID chung là `20261118-094956`. Build ID con của chín mẫu TV1 là `20261118-094958-476`, MSVC `19.44.35221.0`, x64. Lần đối chiếu PR #12 (`quyen-week1` → `dev`) đầu dùng `31e2d42`, sau đó đối chiếu lại tại `2e04bbc`. Manifest đề xuất dùng `build_key` để ánh xạ bốn mẫu đối chứng sang B3–B6. TV4 quản lý việc công bố manifest, nhãn và split chính thức.

## Đối chiếu source

SHA-256 tính từ nội dung Git, thử LF và CRLF, khớp 12/12 tệp nguồn TV1 tại `0620b59` và 17/17 tệp nguồn bộ chung được liệt kê tại cả `1befa67` và `dc9887b`. `0620b59` là commit TV2 xác nhận cho nguồn chín mẫu TV1. Manifest đề xuất TV4 ghi `dc9887b` làm tham chiếu nguồn chung. Hai tham chiếu có cùng nội dung cho 12 tệp TV1 đã đối chiếu. JSON ghi HEAD lúc build `7ee5880387d326e276f306c42b20cfe03dbb9bf8`, `source_tree_dirty=true` và 53 mục Git status. Kết quả chỉ xác minh tập input được ghi. Snapshot hoặc diff lúc build vẫn cần nếu phải tái lập đầy đủ provenance.

## Chuẩn bị gói và lưu kết quả

Khi chuẩn bị phiên mới, giữ ZIP, `SHA256SUMS.csv`, cả hai manifest build, README gói và build log nguyên bản. Đối chiếu đủ 13 vai trò cùng SHA-256 với bảng trên và manifest TV4 dùng cho phiên đó. Dừng nếu thiếu hoặc trùng vai trò hay có sai lệch checksum hoặc manifest.

Đã đọc README trong ZIP và `scripts/tv1-check.ps1`. Gói tương thích với checker hiện có. `-BuildDir` trỏ đến thư mục `tv1/` đã giải nén. CSV có đúng một dòng cho mỗi mã ngắn B1, B2, P1–P5, E1 và E2, cùng `sha256` và `build_id`. Checker ghép đường dẫn `<sample_id>/<sample_id>.exe` và xác minh SHA-256 trước khi chạy từng mẫu. Cột `executable` lưu đường dẫn tuyệt đối của máy TV2 và checker không đọc cột đó.

Sau thực nghiệm, checker ghi stdout, stderr, `run-metadata.json`, marker nếu có, và `correctness-summary.csv` theo batch dưới `artifacts/runs/tv1/`. Trường `build_id` của run lấy từ CSV gốc và sẽ là **build con** `20261118-094958-476`. Ghi build chung `20261118-094956` trong hồ sơ batch riêng để liên kết với manifest TV4. Xem [tiêu chí nghiệm thu](TV1-CHECKLIST.md) và [hướng dẫn chạy trong VM](TV1-HUONG-DAN.md#7-kiểm-tra-toàn-bộ-và-bàn-giao-cuối-tuần-7).

Ngày 08/12 chỉ xác minh tĩnh ZIP. Sau đó TV1 đối chiếu bản giải nén trong [biên bản preflight 09/12](../evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md). Batch `20261211-203259-830` là kết quả chính đề nghị nghiệm thu. Snapshot và ảnh mạng ngày 11/12 được ghi trong hồ sơ R9. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md) · [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)

## Đối chiếu lại với các nhánh sau fetch

Ngày 08/12, ZIP được tìm thấy ở thư mục cha của repo trong Downloads và được kiểm tra trực tiếp trên stream ZIP. Bản giải nén dùng cho đối chiếu sau đó được ghi trong biên bản preflight.

Bản manifest TV4 được đối chiếu tại `2e04bbc` khớp 13/13 SHA-256, ID dạng `S-<10 ký tự đầu SHA-256>`, role, build key, build chung, build con và `handoff_path`. Ground truth khớp SHA-256 từng mẫu, E1/E2 đã đổi thành `positive`. JSON có 18 dòng gồm 13 binary bàn giao và 5 probe ngoài ZIP. CSV con có 9 dòng, cả chín khớp SHA-256 và sub-build. Bốn đối chứng dùng sub-build `20261118-094956`. Provenance vẫn giới hạn ở các input đã kê ở trên. [Manifest TV4](https://github.com/beomdebear/api-hashing-lab/blob/2e04bbc/evaluation/manifest.csv)
