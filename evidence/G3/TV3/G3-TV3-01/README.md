# G3-TV3-01 · Latency, coverage và repeatability của 39 lượt lịch sử

README này và cả ba CSV bên dưới ghi **historical analysis** của 39 lượt capture cũ thuộc build chung TV2 `20261118-094956`. Mỗi batch có B1, B2, P1–P5, E1, E2 và TV2C-B3–B6. Collector lock của cả ba batch là `not_verified`. Preflight PMC cho đợt Procmon mới vẫn `pending`.

**TV4 đã nghiệm thu kỹ thuật D1 cho đợt runtime x64dbg full.** G3-TV3-01 đã có [đợt runtime x64dbg mới](runtime-full/README.md) với 39 lượt và collector khóa trước test. Bản gốc có 21 success và 18 incomplete. TV4 xác nhận 39/39 lượt hợp lệ trên gói review offline. TV3 đã xác minh ZIP cục bộ khớp SHA-256 trong freeze G3 tại `9b7ac87`. [Danh sách 18 hiệu chỉnh](runtime-full/operator-confirmation.md) đã được operator TV3 xác nhận. G3-TV3-02 đã tái lập evaluator, kiểm SHA binary và chạy marker B1/B2 trên VMware. Tái thu trace x64dbg còn mở, còn G3-TV3-03 chờ thực hiện demo và lưu bằng chứng trình diễn. [Checklist theo nhiệm vụ](../acceptance-checklist.md)

- [historical-runs.csv](historical-runs.csv) ghi 39 lượt với khóa batch/run ID/PID/SHA-256, hai khoảng thời gian và trạng thái riêng theo nguồn.
- [historical-coverage.csv](historical-coverage.csv) ghi ba batch, số lượt có lifecycle, Exit Status, marker và các thống kê thời gian.
- [historical-repeatability.csv](historical-repeatability.csv) ghi 13 cặp mẫu/SHA-256, mỗi cặp có ba lượt, cùng latency, số event và marker theo batch.

| Batch | Start + Exit đã xác minh | Procmon exit 0 / khác 0 | Tổng event CSV | WriteFile trong CSV | WriteFile marker theo PID | Median runner (ms) | Median tiến trình (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| batch-03 | 13/13 | 11 / 2 | 966 | 0 | `missing` | 2698.2419 | 2624.6377 |
| batch-04 | 13/13 | 11 / 2 | 1804 | 107 | 11 | 1664.5526 | 1559.0183 |
| batch-05 | 13/13 | 11 / 2 | 1720 | 102 | 11 | 1657.9313 | 1562.6365 |

## Cách tính và đọc kết quả

- `runner_elapsed_ms` là `end_time - start_time` của runner. Phép trừ dùng thời điểm UTC sau khi đọc offset `-08:00`, giữ đủ bảy chữ số phần giây. Khoảng này gồm khởi chạy, chờ và phần việc của runner trước mốc kết thúc. Min/median/max toàn bộ 39 lượt lần lượt là 1366.7566 / 1775.6824 / 10053.5322 ms.
- `process_lifetime_ms` là chênh lệch giữa đồng hồ Process Start và Process Exit từ cặp sự kiện đã đối soát trong cùng lượt. Cả 39 cặp có thứ tự hợp lệ, nằm cùng ngày theo đồng hồ capture và có thời lượng không vượt khoảng runner. Min/median/max là 1312.4276 / 1599.8482 / 9635.2140 ms.
- `collector_overhead_ms=not_measured`. Chênh lệch runner và lifetime gồm các phần việc bao quanh tiến trình. Dữ liệu thiếu một phép đo đối chứng hoặc phép đo riêng để quy thời gian cho Procmon.
- `collector_status=success` ở 39 lượt biểu thị lifecycle đã đối soát. `run_status` lấy theo Exit Status của Procmon, gồm 33 lượt `exit_zero` và 6 lượt `exit_nonzero`. `exit_code` là giá trị runner, còn `missing` ở cả 39 lượt. Exit Status số của Procmon nằm ở `trace_exit_code`.
- CSV của batch-03 thiếu sự kiện `WriteFile` dù archive có 11 file marker của batch. Coverage ghi 0 record `WriteFile` trong CSV và giữ `marker_write_events=missing` ở cả 13 lượt. Hai batch kia có 26 lượt đo được marker, gồm 22 lượt có một sự kiện và 4 lượt có số 0 quan sát được.
- Lifecycle và Exit Status lặp lại ở 13/13 cặp mẫu/SHA-256. E1 luôn trả 10, E2 luôn trả 20, 11 mẫu còn lại trả 0. Tổng event theo PID thay đổi ở cả 13 cặp. Repeatability của latency và event count dưới cấu hình Procmon đã khóa còn chờ capture.
- Các trường API resolution, indirect call, module map và memory snapshot đều là `not_measured` ở 39 lượt. Phiên x64dbg riêng có provenance riêng.

## Nguồn và kiểm tra

- PR #7 `3e38ac8c1a97f0644f3d7863d0230b5ec818f052` cung cấp `evidence/G2/TV3/G2-TV3-02/tv2-common-13/{reconciled-runs,coverage,repeatability}.csv`, `provenance.json` và `collector-config.json`. PR #8 `46634a2d10d0ae0cf24a763c2ee52a5310131d02` cung cấp `evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv`. Các file đầu vào đọc từ hai worktree khớp Git blob ở commit tương ứng. SHA-256 của bảng đối soát khớp `provenance.json`.
- Hai bảng khớp 39/39 khóa `(batch_id, run_id, pid, sha256)`. Mỗi `run_id` duy nhất và mỗi PID duy nhất trong batch. Mỗi cặp mẫu/SHA xuất hiện đúng một lần trong từng batch. Audit archive của PR #7 và chế độ `--check` của exporter PR #8 đều đạt. SHA-256 của binary được đối chiếu giữa các bản ghi và manifest. Byte binary gốc vắng mặt trong archive.
- ZIP/PML gốc hiện lưu cục bộ. Audit PML kiểm tra toàn vẹn file, còn sự kiện được đối soát từ các CSV xuất sẵn. Manifest ghi cây nguồn đã thay đổi nên commit tái tạo chính xác build còn `pending`.

## Còn thiếu cho phép đo Procmon dưới cấu hình khóa

Khôi phục snapshot VM sạch, xác minh byte của 13 binary trên VM và thu bằng chứng [collector freeze](collector-freeze.md) cùng preflight PMC cho từng batch. Sau đó thu ba batch đủ Start, Exit và filesystem, ghi timeout/exit code runner, lưu PML và CSV nguồn theo PID/run ID/SHA-256, rồi đối soát lại. Đo riêng phần collector nếu overhead là tiêu chí nghiệm thu. Thu bằng chứng API/memory cùng provenance theo phạm vi đã thống nhất với TV4 nếu dùng làm đầu vào D1. Bàn giao trace, cấu hình và manifest kèm hash qua vị trí lưu trữ dùng chung.
