# G2-TV3-02 · Kiểm tra chất lượng thu trace

Windows 11 x64 trên VMware, batch `trace_batch_20261206-050015` ngày 06/12/2026. [build-reference.json](build-reference.json) ghi nguồn manifest của build `20261206-194137-497`. Ảnh [đối chiếu VM](G2_TV3_02_vm_hash_verified.png) ghi HashMatch=True cho 9 mẫu. SHA của gói này được đọc từ summary và đối chiếu manifest cùng EXE host. Source commit của gói build vẫn `missing`. [batch-scope.csv](batch-scope.csv) ghi 9/13 mẫu. B3–B6 `blocked` vì thiếu gói bàn giao cho batch này.

## Nguồn kết quả

Ba lượt của bộ chung TV2 build `20261118-094956` có [báo cáo riêng](tv2-common-13/README.md). Phần bên dưới ghi nguồn và quy trình của batch lịch sử 9 mẫu.

- [run-summary.csv](run-summary.csv) là runner summary trước đối soát, với `pending_verification` trên chín run.
- [coverage.csv](coverage.csv) là đối soát lịch sử reviewer đã kiểm tra. File giữ nguyên cách viết đường dẫn lịch sử.
- [verified-run-summary.csv](verified-run-summary.csv) là kết quả cuối cùng có thể tạo lại từ runner summary và [batch-procmon.CSV](batch-procmon.CSV). [batch-procmon.PML](batch-procmon.PML) là trace native. Cả hai đường dẫn trong bảng mới tính từ repo root.
- Script nối run ID với tên thư mục chạy. Process Start phải ghi đúng đường dẫn thư mục đó trong Current directory, đúng executable trong Command line và Process Name, và thời điểm nằm trong khoảng runner ghi theo đồng hồ VM. PID lấy từ event, được đối chiếu runner PID khi có. Event Exit phải khớp PID, thứ tự, image và exit code runner. Hai cột event row đếm bản ghi CSV từ 1 sau header, kể cả record có nội dung nhiều dòng.

| Chỉ số | Giá trị |
|---|---:|
| Đủ Process Start và Process Exit | 9/9 |
| Tất cả sự kiện theo PID trong CSV | 831 |
| Trong vòng đời, tính cả Start và Exit | 768 |
| Sau Process Exit | 63 |
| WriteFile SUCCESS trên đúng marker.txt trong thư mục run | 7 |

B1/B2/P1–P5 exit 0. E1 exit 10, E2 exit 20. `success` xác nhận hai mốc lifecycle và exit khớp runner. `incomplete` biểu thị thiếu mốc trong CSV hoặc runner chưa xác nhận tiến trình tự kết thúc. `analysis_failed` biểu thị mâu thuẫn hoặc ghép mơ hồ. Tệp lỗi schema/parse làm script báo lỗi trước khi xuất bảng. Hai exit khác 0 của E1/E2 vẫn có collector success. Procmon ghi telemetry hệ điều hành. GetProcAddress, RAX và đích indirect call cần nguồn quan sát riêng. 9/9 là tỷ lệ lifecycle trong một batch.

## Runner cũ

Ảnh [batch đầu](G2_TV3_02_batch_results_initial.png) ghi `batch_20261206-045212`, exit code rỗng và phân loại exit_nonzero. Ảnh [kiểm tra B1](G2_TV3_02_B1_exit_verified.png) xác minh lấy `$LASTEXITCODE` ngay sau khi gọi EXE. Ảnh [batch sửa](G2_TV3_02_batch_results_fixed.png) ghi `batch_fixed_20261206-045504` đã có exit code. Batch capture dùng cho đối soát là `trace_batch_20261206-050015`. Log text gốc, phiên bản và bản script runner cũ đều `missing`. Runner VM ghi PID và exit code khi tiến trình tự kết thúc. Mỗi lần thử có giới hạn `-TimeoutSeconds` (mặc định 30 giây). Khi quá hạn, runner dừng tiến trình mẫu qua handle đang giữ và chờ cleanup tối đa 5 giây. Thư mục phiên, marker và stdout/stderr được giữ lại. Nếu cleanup thất bại, runner ghi kết quả của mẫu rồi dừng batch để tránh chồng phiên. Cleanup áp dụng cho tiến trình mẫu được mở trực tiếp.

Mỗi lần thử có dòng trong `run-summary.csv` và sự kiện `run_attempt`/`run_result` trong `runner.jsonl`. Log batch ghi SHA-256 của runner và manifest cùng cấu hình timeout. `stdout.log` và `stderr.log` nằm trong thư mục phiên khi được tạo. `launch_error` hoặc `timeout` để `exit_code=missing`. Phiên chưa khởi chạy cũng để PID và marker là `missing`. Khi Procmon ghi Exit sau timeout, mã đó chỉ nằm ở `trace_exit_code` và collector là `incomplete`. `runner_error` biểu thị lỗi runner sau khi nhận process handle. Runner tiếp tục mẫu kế tiếp sau lỗi launch hoặc timeout được dọn sạch. Dùng batch directory mới và ghi cùng timeout cho các lượt.

## Tái lập

```powershell
$task = 'evidence/G2/TV3/G2-TV3-02'
python -B "$task/reconcile_coverage.py"
python -B "$task/test_reconcile_coverage.py"
```

[collector-config.json](collector-config.json) ghi phiên bản Procmon 4.12 quan sát trong metadata PML. PMC lịch sử và cấu hình khóa còn thiếu. Dùng phần replay làm cấu hình đề xuất trên VM:

1. Tạo thư mục cha riêng cho ba lượt. Chuẩn bị thư mục binary có cấu trúc `<sample>\<sample>.exe` và manifest cột `sample_id,sha256`.
2. Trong Procmon, tạm dừng capture và xóa màn hình. Áp dụng bộ lọc Process Name trong config, giữ các loại event đã liệt kê, tắt Drop Filtered Events. Lưu PMC qua File > Export Configuration. Ghi phiên bản/hash Procmon, SHA PMC, Windows build, múi giờ và runner hash. Cố định chúng cho ba lượt.
3. Bật capture, chạy lệnh dưới đây với đường dẫn batch mới, rồi dừng capture sau khi runner hoàn tất. Lưu **All events** ở native `batch-procmon.PML`. Dùng cùng bộ lọc để Save **Events displayed using current filter** thành `batch-procmon.CSV`, giữ cột và thứ tự sự kiện. Dùng giao diện thời gian AM/PM tiếng Anh và tránh chạy qua nửa đêm để CSV Time of Day có thể đối chiếu với timestamp runner.
4. Chạy đối soát cho từng lượt. Lưu PML, CSV, summary, config và manifest của từng lượt. So sánh theo sample và SHA-256, tính số run success chia số run đã thử và báo riêng incomplete/analysis_failed.

```powershell
$batch = 'C:\APIHashingLab\runs\tv3-repeat\batch-01'
$root = 'C:\APIHashingLab\G2-TV2-02'
& "$task/run_vm_batch.ps1" -BinaryRoot $root -BuildManifest "$root/build-manifest.csv" -BatchDirectory $batch -TimeoutSeconds 30
# Chạy sau khi Procmon export hai file vào $batch.
python -B "$task/reconcile_coverage.py" --source-dir $batch --trace-prefix 'batch-01' --output "$batch/verified-run-summary.csv"
```
