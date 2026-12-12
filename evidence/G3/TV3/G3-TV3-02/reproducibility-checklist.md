# G3-TV3-02 · Checklist tái lập trên Windows VM sạch

Trạng thái phiên tái lập là `pending`. Ghi thao tác thực tế vào [reproduction-log-template.md](reproduction-log-template.md) và cập nhật cột future VM trong [version-matrix.csv](../G3-TV3-03/version-matrix.csv).

## VM, công cụ và input

- [ ] Khôi phục snapshot sạch, ghi tên/ID snapshot và thời điểm restore. Ghi Windows edition, build/UBR, kiến trúc, timezone, CPU/vCPU, RAM, dung lượng và trạng thái nguồn của thư mục output. Lưu kết quả `Get-CimInstance Win32_OperatingSystem`, `Get-CimInstance Win32_ComputerSystem` và `Get-TimeZone`.
- [ ] Ghi commit và trạng thái cây nguồn bằng `git rev-parse HEAD` và `git status --short`. Ghi build ID, manifest, toolchain, phiên bản compiler và config build nếu có build lại.
- [ ] Ghi path, version và SHA-256 của Procmon, x64dbg, runner, script export và công cụ static đang dùng. Ghi phiên bản PowerShell/Python, quyền chạy, arguments, timeout, working directory và các biến môi trường ảnh hưởng tới kết quả.
- [ ] Đối chiếu SHA-256 của từng binary VM với manifest. Ghi sample ID, đường dẫn và hash quan sát được. Dừng batch nếu lệch SHA hoặc thiếu mẫu. Nếu build lại ra SHA khác, ghi build ID mới và tạo bộ bằng chứng tương ứng.
- [ ] Hoàn thành [collector freeze và preflight](../G3-TV3-01/collector-freeze.md). Test cấu hình bằng một lượt riêng, ghi Start/Exit và WriteFile marker theo PID, rồi dành output khác cho batch chính thức.

## Lệnh chạy và trace

- [ ] Lưu nguyên văn lệnh capture, lệnh runner và lệnh export đã thực thi, kèm working directory, arguments, timestamp có offset và thứ tự thao tác. Với runner 9 mẫu của PR #7, giao diện là `run_vm_batch.ps1 -BinaryRoot $binaryRoot -BuildManifest $manifest -BatchDirectory $batchDir -TimeoutSeconds $timeoutSeconds`. Lệnh và runner đã duyệt cho bộ 13 mẫu vẫn `pending`.
- [ ] Mỗi lượt dùng working directory mới. Ghi batch ID, run ID, sample ID, PID, SHA-256, start/end có timezone, stdout/stderr, `run_status` và `exit_code` runner. Đánh dấu `missing` nếu giá trị dự kiến thiếu.
- [ ] Ghi tình trạng file `marker.txt` và hash file nếu có. Đối soát sự kiện ghi marker với run path và PID trong CSV. Với E1/E2, ghi exit thực tế và trạng thái marker riêng.
- [ ] Lưu PML, CSV và SHA của từng file. Ghép `batch_id`, `run_id`, PID và SHA-256, rồi đối chiếu đúng một Process Start/Exit, Exit Status, event count và marker. Ghi `collector_status` riêng với trạng thái chạy. Nếu một lớp sự kiện bị thiếu, ghi rõ phạm vi ảnh hưởng.
- [ ] Gắn log x64dbg với PID, run ID, SHA và timestamp của phiên debugger. Ghi riêng những quan sát API, indirect call và module map thực sự có bằng chứng. Giữ `not_measured` cho trường không có phép đo.
- [ ] Lưu kết quả verify, phiên bản đầu vào/đầu ra, hash và nơi truy cập bằng chứng. Ghi các sai khác, bước thử lại và kết luận có thể tái lập cho đúng build/config.
