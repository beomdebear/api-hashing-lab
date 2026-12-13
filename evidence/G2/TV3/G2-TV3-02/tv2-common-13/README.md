# Bộ chung TV2 · 13 binary, 3 lượt capture

`batch-03`, `batch-04` và `batch-05` mỗi batch có 13 lượt của build chung `20261118-094956`, gồm 9 mẫu từ build con TV1 `20261118-094958-476` và 4 control TV2. Batch lịch sử `trace_batch_20261206-050015` dùng build khác và có [hồ sơ riêng](../README.md).

| Batch | Start + Exit có Exit Status | Procmon exit 0 | Procmon exit khác 0 | Sự kiện CSV | WriteFile trong CSV | WriteFile marker theo PID |
|---|---:|---:|---:|---:|---:|---:|
| batch-03 | 13/13 | 11 | 2 | 966 | 0 | missing |
| batch-04 | 13/13 | 11 | 2 | 1.804 | 107 | 11 |
| batch-05 | 13/13 | 11 | 2 | 1.720 | 102 | 11 |

39/39 lượt khớp SHA-256 giữa runner, `SHA256SUMS.csv` và build manifest. Chuỗi ghép dùng batch, run ID, PID và SHA-256. Process Start phải ghi đúng thư mục run và đường dẫn image trong cây của build chung. Mỗi PID trong mỗi batch phải có đúng một Start và một Exit, theo thứ tự và nằm trong khoảng thời gian runner. Số dòng trong [bảng đối soát](reconciled-runs.csv) là số record CSV từ 1 sau header, kể cả record có nội dung nhiều dòng. Kết quả đối chiếu lại khớp 39 record của `verified-39-runs.csv` và 13 dòng của `repeatability-report.csv` từ VM. Runner để trống exit code ở 39 lượt. Bảng chuẩn hóa thành `missing` và giữ riêng Exit Status từ Procmon.

[Repeatability](repeatability.csv) tính theo cặp sample/SHA, mỗi cặp đủ ba batch. Lifecycle đạt 39/39 và Exit Status lặp lại ở 13/13 cặp. E1 luôn trả 10, E2 luôn trả 20, 11 mẫu còn lại luôn trả 0. Tỷ lệ 100% trong bảng là tỷ lệ xác minh lifecycle. Event count tính tất cả record theo PID trong CSV, kể cả ngoài hai mốc Start/Exit. Cả 13 cặp đều có số sự kiện thay đổi giữa các batch. CSV của `batch-03` thiếu sự kiện filesystem, gồm cả `WriteFile`, dù ZIP chứa 11 tệp marker của batch này. Dữ liệu đó chưa đủ để kết luận về hành vi `WriteFile`. Số sự kiện ghi marker theo PID của `batch-03` được ghi là `missing`. Kết quả lifecycle và Exit Status có thể so sánh giữa ba lượt. Repeatability của số sự kiện dưới cùng cấu hình collector chưa được xác minh. [Coverage](coverage.csv), [cấu hình collector](collector-config.json)

## Provenance và lưu trữ

- ZIP gốc lưu cục bộ tại `D:\api-hashing-lab\TV3-13samples-3runs.zip`, có trạng thái `local_only` và chưa có URI truy cập chung. SHA-256 của ZIP là `cc6619e910124e607dc27520af57357801385ec4972dda671c7ae1ef5ca21213`. [Inventory](archive-inventory.csv) ghi đúng tên, dung lượng, CRC32 và SHA-256 cho 126 file đã giải nén. PML được kiểm tra toàn vẹn file. Đối soát sự kiện đọc từ CSV xuất sẵn.
- VM báo 13/13 binary khớp hash theo byte. ZIP chỉ chứa manifest và bằng chứng capture, nên kiểm tra tại đây xác minh SHA-256 giữa các bản ghi. `--binary-root` cho phép đối chiếu byte nếu có thư mục binary gốc.
- `0620b59` là commit nguồn tham chiếu được cung cấp. Manifest build ghi HEAD `7ee5880387d326e276f306c42b20cfe03dbb9bf8` và `source_tree_dirty=true`. HEAD này có commit tham chiếu trong lịch sử. Commit tái tạo chính xác byte build để `missing`. Manifest có 18 mục, trong đó `SHA256SUMS.csv` xác định 13 binary dùng cho capture. [Provenance](provenance.json)
- Trạng thái khóa cấu hình collector vẫn là `not_verified` vì [PMC](procmon-tv3-13.pmc) được xuất sau capture. SHA-256 của PMC và runner lưu trong [cấu hình collector](collector-config.json). Phiên bản và SHA-256 của Procmon cho ba capture còn thiếu.
- Ba PML gốc của bộ này nằm trong ZIP cục bộ, chưa được commit và chưa được bàn giao qua kho lưu trữ chung. CSV gốc chứa cả môi trường tiến trình và được lưu cùng archive.

## Tái lập

Chạy từ worktree PR #7 với Python 3.11+. Thay đường dẫn ZIP bằng bản gốc. `--check` đối chiếu byte với các đầu ra đã tạo. Script chỉ đọc chứng cứ và có thể băm byte binary.

```powershell
$zip = 'D:\api-hashing-lab\TV3-13samples-3runs.zip'
$scratch = Join-Path ([IO.Path]::GetTempPath()) ("tv3-13-" + [guid]::NewGuid())
Expand-Archive -LiteralPath $zip -DestinationPath $scratch
$audit = 'evidence/G2/TV3/G2-TV3-02/verify_tv2_common.py'
python -B $audit $zip $scratch --check
```

Để xuất lại các bảng, bỏ `--check`. Nếu có bộ binary gốc, truyền `--binary-root` trỏ tới thư mục chứa `tv1/` và `controls/`, đồng thời chọn `--output-dir` riêng để ghi nhận kiểm tra bổ sung. Các bảng sinh ra dùng UTF-8 không BOM và LF.
