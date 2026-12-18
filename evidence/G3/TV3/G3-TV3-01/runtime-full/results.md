# Kết quả thực nghiệm TV3-auto-v2 · 13 mẫu × 3 lượt

Đã đối chiếu 39 lượt runtime x64dbg theo batch, run ID, SHA-256 trên VM và PID. Mỗi mẫu có đủ ba slot. Bản gốc có 21/39 `success` (53,8%) và 18/39 `incomplete`. TV4 nghiệm thu kỹ thuật D1 với 39/39 lượt runtime hợp lệ từ gói review offline. Bảng gốc và các trạng thái review offline được lưu theo từng lượt. Nguồn và checksum nằm trong [README](README.md), chi tiết từng lượt ở [run-index.csv](run-index.csv).

TV3 chạy lại evaluator tại `9b7ac87` và khớp 52/52 kết quả theo mẫu, 12/12 tổ hợp split/chế độ. [Biên bản replay](../../G3-TV3-02/tv4-g3-replay-9b7ac87.md)

## Nghiệm thu kỹ thuật D1 của TV4

TV4 xác nhận 382/382 checksum nội bộ hợp lệ và 39/39 lượt runtime hợp lệ. Bảng dưới đây tính theo mẫu trong từng split.

| Split | TP | TN | FP | FN | F1 | FPR | Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dev | 1 | 4 | 0 | 0 | 1.000 | 0.000 | 1.000 |
| test | 4 | 2 | 0 | 0 | 1.000 | 0.000 | 1.000 |

Diagnostic có TP=2. Cả hai mẫu ở chế độ `dynamic-only` là `not_detected` và ở D1 là `api_hashing_detected`. D1 ghi nhận 0/13 mẫu có `analysis_failed` trên cả ba split.

SHA-256 ZIP cục bộ khớp digest TV4 chốt trong freeze cuối. Replay evaluator đã đạt trên VMware. [Phiên marker riêng](../../G3-TV3-02/vmware-marker-verification.md) đạt SHA 13/13 và B1/B2 2/2, ngoài phạm vi thu trace. Đã rà soát [18 hiệu chỉnh](operator-confirmation.md) và đã được operator TV3 xác nhận. Tái thu trace x64dbg vẫn đang chờ thống nhất phạm vi. [Đối chiếu digest](README.md#đối-chiếu-zip-và-digest)

## Độ đầy đủ theo split

| Split | Lượt | Lifecycle và kết quả tiến trình khớp | Gốc success / incomplete | Đề xuất success | Đề xuất observed / not_observed | Entry / return / link từ mẫu | Lượt có khoảng thiếu return | Có marker |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dev | 15 | 15 | 10 / 5 | 15 | 9 / 6 | 27 / 15 / 15 | 6 | 15 |
| test | 18 | 18 | 9 / 9 | 18 | 18 / 0 | 54 / 24 / 24 | 15 | 18 |
| diagnostic | 6 | 6 | 2 / 4 | 6 | 0 / 6 | 0 / 0 / 0 | 0 | 0 |
| **Tổng** | **39** | **39** | **21 / 18** | **39** | **27 / 12** | **81 / 39 / 39** | **21** | **33** |

Lifecycle được đối chiếu từ log start, armed, ready cùng PID và exit cùng mã thoát, metadata `capture.json`/`process.json`, và kết quả marker. Có 33 exit 0 kèm marker, ba exit 10 của E1 và ba exit 20 của E2 đều vắng marker như cấu hình dự kiến. Review đề xuất ghép `observed` với `indirect_call_status=true` và `not_observed` với `false` trong phạm vi probe của collector. Cột return và link đếm bản ghi thực tế. [Giới hạn của các kết luận](observation-limits.md)

## Độ ổn định qua ba lượt

Bảng đọc trạng thái theo thứ tự slot 1→3. **S** là `success`, **I** là `incomplete` trong gói gốc. Các số entry/return/link cộng từ ba lượt. Cột API ghi tập API có link xuất hiện giống nhau ở cả ba slot theo đề xuất.

| Mẫu | Split | Trạng thái gốc | Đa số gốc | Đề xuất đồng thuận | Entry / return / link | API có link | Exit / marker theo từng slot |
| --- | --- | --- | --- | ---: | ---: | --- | --- |
| B1 | dev | S/S/S | Có | 3/3 | 0 / 0 / 0 | — | 0 / có |
| B2 | dev | S/S/I | Có | 3/3 | 9 / 9 / 9 | CreateFileW, WriteFile, CloseHandle | 0 / có |
| B3 | dev | I/S/I | Chưa | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| B4 | dev | S/I/I | Chưa | 3/3 | 0 / 0 / 0 | — | 0 / có |
| B5 | test | I/S/I | Chưa | 3/3 | 9 / 9 / 9 | CreateFileW, WriteFile, CloseHandle | 0 / có |
| B6 | test | S/I/S | Có | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| P1 | dev | S/S/S | Có | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| P2 | test | S/I/S | Có | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| P3 | test | I/S/I | Chưa | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| P4 | test | S/I/S | Có | 3/3 | 9 / 3 / 3 | CreateFileW | 0 / có |
| P5 | test | I/S/I | Chưa | 3/3 | 9 / 3 / 3 | WriteFile | 0 / có |
| E1 | diagnostic | S/I/I | Chưa | 3/3 | 0 / 0 / 0 | — | 10 / vắng |
| E2 | diagnostic | I/I/S | Chưa | 3/3 | 0 / 0 / 0 | — | 20 / vắng |

Theo `full-summary.csv`, đa số cần ít nhất hai lượt hợp lệ đồng thuận và nhóm đó chiếm hơn một nửa số lượt hợp lệ của mẫu. Bản gốc đạt 6/13 mẫu (dev 3/5, test 3/6, diagnostic 0/2). Đề xuất đạt 13/13 mẫu với cả ba lượt đồng thuận trên cặp trạng thái resolution/indirect call. Exit và marker đồng nhất ở 13/13 mẫu từ dữ liệu gốc. Kết quả này mô tả tính lặp trong một phiên x64dbg với cùng cấu hình và ba tiến trình cho mỗi mẫu. Khả năng lặp trên snapshot sạch hoặc giữa các môi trường vẫn cần đo.

## Thời gian thu và thời gian tiến trình

[Bảng timing 39 lượt](timing.csv) giữ timestamp gốc có offset `−08:00` và tính chênh lệch theo các mốc `capture.json`, với độ phân giải 0,0001 ms của định dạng timestamp. Các số tổng hợp bên dưới làm tròn đến 0,1 ms.

| Split | Chuẩn bị → bắt đầu tiến trình, min / median / max (ms) | Bắt đầu → exit của tiến trình debug, min / median / max (ms) | Chuẩn bị → exit, min / median / max (ms) |
| --- | ---: | ---: | ---: |
| dev | 4.034,1 / 4.353,9 / 9.738,3 | 9.575,8 / 10.020,3 / 12.689,8 | 13.869,6 / 14.234,3 / 22.428,1 |
| test | 4.405,1 / 4.743,1 / 5.282,0 | 10.115,7 / 10.539,8 / 10.957,5 | 14.684,4 / 15.204,0 / 15.966,0 |
| diagnostic | 4.309,7 / 4.669,7 / 4.739,5 | 9.816,0 / 10.046,4 / 10.913,5 | 14.125,7 / 14.727,7 / 15.653,0 |
| **Tổng** | **4.034,1 / 4.688,6 / 9.738,3** | **9.575,8 / 10.420,5 / 12.689,8** | **13.869,6 / 15.005,6 / 22.428,1** |

- `prep_to_start_ms` là phần từ mốc `prepared_at` đến `started_at`, gồm chuẩn bị trước khi tiến trình được tạo kể từ lúc ghi timestamp. `start_to_attach_ms` là khoảng đến khi collector ghi `attached_at`, có median 436,9 ms toàn phiên.
- `debuggee_lifetime_ms` lấy từ `ExitTime − StartTime` của tiến trình mẫu dưới x64dbg, có tính thời gian pause và breakpoint. `collector_window_to_exit_ms` bao gồm phần chuẩn bị đã ghi và vòng đời tiến trình dưới debugger. Dọn dẹp, đóng debugger, băm, review, export và thời gian gián đoạn giữa các lượt nằm ngoài cửa sổ này.
- Tổng thời gian collector, overhead thuần của collector và thời gian thực thi binary khi chạy đối chứng ngoài debugger đều là `not_measured`. Hai lượt phục hồi giữ timestamp Start/Exit của tiến trình gốc. B3 slot 1 có cửa sổ lớn nhất, 22.428,1 ms, với 9.738,3 ms trước khi tiến trình bắt đầu và vòng đời 12.689,8 ms. Hồ sơ chưa xác định nguyên nhân chênh lệch.

## Kiểm tra nhất quán

- Kiểm CRC và SHA-256 của 357/357 mục theo checksum của ZIP gốc và 382/382 mục của ZIP đề xuất. 336/358 mục có sẵn trong ZIP gốc giữ nguyên byte. 22 mục thay đổi gồm 18 review, ba bảng xuất và danh sách checksum. 18 review gốc và bốn file tổng hợp/checksum gốc đều có bản sao khớp byte.
- Đối chiếu 39/39 khóa giữa manifest, config, metadata, log, hai bộ export và bảng đối soát. Kiểm SHA log, script từng lượt, marker hiện diện, giá trị SHA trên VM trước/sau đã ghi và 39 cặp timestamp theo split. Kiểm trực tiếp entry, return, target cùng thread và địa chỉ từ raw log, đối chiếu số đếm với review đề xuất. Các giá trị SHA của binary được kiểm chéo qua metadata của gói vì ZIP full chỉ chứa evidence.
- Bộ Procmon lịch sử batch-03/04/05 được báo cáo [tại đây](../README.md). Phiên fixture và hồ sơ pilot bàn giao trước khi chạy full cũng nằm ngoài mọi mẫu số trong báo cáo này. Đợt đối chiếu cục bộ kiểm tra byte và hồ sơ sẵn có. Kết quả chạy D1/evaluator trong báo cáo này do TV4 xác nhận.
