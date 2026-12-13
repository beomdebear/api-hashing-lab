# G1-TV4-02 – Runner B1/B2 và xử lý timeout

- **Người làm:** TV4
- **Tuần:** 2 (`G1-TV4-02`)
- **Nhánh:** `quyen-week2`
- **Công cụ / phiên bản đã kiểm chứng:** Windows PowerShell `5.1.26100.9818`.
  - *Lưu ý tương thích PowerShell 7+ (`pwsh`):* Mã nguồn đã có nhánh xử lý riêng cho PowerShell 7+ (`$process.Kill($true)` khi `$PSVersionTable.PSVersion.Major -ge 7`), **nhưng chưa được chạy kiểm chứng trực tiếp trên PowerShell 7** (môi trường hiện tại chỉ cài Windows PowerShell 5.1).
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** `đang làm` — Đã hoàn thiện source runner (cô lập lỗi `stderr`/không gọi được `taskkill` để luôn chạy fallback và cập nhật `remaining_descendant_pids` trước khi ném lỗi), cấu hình, bộ test tự động **5/5 PASS** trên PowerShell 5.1 và log timeout có giải thích. **Chưa đánh dấu hoàn tất nghiệm thu `G1-TV4-02`** cho đến khi bổ sung log chạy thật B1/B2 trên bộ binary chung TV2 (`20261118-094956`) trong Windows VM cô lập.

## Đường dẫn minh chứng

- Source runner từng mẫu (kiểm tra cleanup toàn bộ process tree): `scripts/run-experiment.ps1`
- Source runner tuần 2 (preflight B1/B2 + SHA-256): `scripts/run-week2.ps1`
- Script kiểm thử tái lập 5 kịch bản (exited, preflight mismatch, process-tree timeout, surviving-child, taskkill stderr/missing): `scripts/test-week2-runner.ps1`
- Cấu hình mặc định: `configs/tv4/week2-run.json`
- Hướng dẫn chạy trong VM: `docs/experiment-guide.md`
- Log kiểm tra 5 kịch bản (PS 5.1): `evidence/G1/TV4/G1-TV4-02/runner-verification.log`
- Log timeout có kiểm soát (cha + con):
  - Metadata: `evidence/G1/TV4/G1-TV4-02/timeout-sample/run.json`
  - PID tiến trình con: `evidence/G1/TV4/G1-TV4-02/timeout-sample/child.pid`
  - Stdout: `evidence/G1/TV4/G1-TV4-02/timeout-sample/stdout.log`
  - Stderr: `evidence/G1/TV4/G1-TV4-02/timeout-sample/stderr.log`

## Lệnh và thao tác

Kiểm thử tái lập 4 kịch bản runner và xuất log timeout mẫu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-week2-runner.ps1 -SaveEvidence
```

Chạy B1/B2 trên bộ binary chung trong Windows VM cô lập (sau khi tắt mạng VM, tạo snapshot sạch và giải nén gói `tv2-binaries-20261118-094956.zip` đúng đường dẫn `binary_path` trong `evaluation/manifest.csv`):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-week2.ps1
```

## Kết quả mong đợi

1. Mỗi lần chạy tạo một thư mục `run_id` riêng chứa `run.json`, `stdout.log`, `stderr.log` và `marker.txt` (nếu mẫu tạo ra).
2. `run.json` ghi đủ `sample_id`, `sha256`, `started_at_utc`, `timeout_seconds`, `status`, `exit_code`, `duration_ms`, `pid`, `descendant_pids`, `remaining_descendant_pids`, `process_terminated`, `marker_sha256`.
3. Preflight của `run-week2.ps1` chặn toàn bộ phiên chạy nếu bất kỳ mẫu nào thiếu file hoặc sai SHA-256 so với `evaluation/manifest.csv`.
4. Khi quá hạn `timeout_seconds`, runner thu thập toàn bộ PID tiến trình con (`Get-CimInstance Win32_Process`), dừng cả cây tiến trình và xác minh **cả tiến trình cha lẫn toàn bộ `descendant_pids` đều đã thoát** trước khi ghi `process_terminated = true`. Nếu bất kỳ tiến trình con nào còn sống (kể cả khi rơi vào nhánh fallback chỉ kill parent), runner ghi `status = "runner_failed"`, `process_terminated = false`, lưu `remaining_descendant_pids` và báo lỗi.

## Kết quả thực tế (Windows PowerShell 5.1.26100.9818)

Chạy `scripts/test-week2-runner.ps1 -SaveEvidence` đạt **5/5 PASS** (chi tiết trong `runner-verification.log`):

- **Test 1 (Fixture exited – `FIXTURE-MARKER`):** `run_id = 20261213T125924548Z-e0363eb447f44bfaaca22703f58b3c30`, `status = exited`, `exit_code = 0`, thu đủ `stdout.log`, `stderr.log` và `marker_sha256`.
- **Test 2 (Preflight SHA-256 mismatch):** B2 cố tình sai SHA-256 bị chặn ngay ở bước preflight (`SHA-256 của B2 không khớp evaluation/manifest.csv.`), B1 không bị chạy trước.
- **Test 3 (Controlled process-tree timeout – `FIXTURE-TIMEOUT`):** `run_id = 20261213T125924912Z-cda82141cbb54367a115f1400ef2a2d1`, `status = timed_out`, `parent_pid = 14964`, `child_pid = 12048`, `remaining_descendant_pids = []`, `duration_ms = 4260`, `process_terminated = true`, `parent_alive = False`, `child_alive = False`.
- **Test 4 (Negative test – tiến trình con còn sống sau fallback chỉ kill parent):** `run_id = 20261213T125929544Z-5dfa4f0c1e4a445480416f74260443d8`, `status = runner_failed`, `process_terminated = false`, `remaining_descendant_pids` chứa `9156`.
- **Test 5 (Negative test – `taskkill` ghi lỗi ra `stderr`):** Giả lập `taskkill` in lỗi ra `stderr` (`stderr-taskkill.cmd`) dưới `$ErrorActionPreference = 'Stop'`; runner vẫn chạy nhánh fallback dừng tiến trình cha (`parent_alive = False`), đồng thời điền đầy đủ `remaining_descendant_pids` chứa `surviving_child_pid = 7584`, ghi `status = runner_failed`, `process_terminated = false`.

## Phần còn chờ trước khi đóng nghiệm thu `G1-TV4-02`

- Bổ sung log chạy thật của `B1` (`1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8`) và `B2` (`4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE`) từ gói chung `tv2-binaries-20261118-094956.zip` trong Windows VM cô lập (tắt mạng, snapshot sạch) bằng `scripts/run-week2.ps1`.
- Nếu VM sử dụng PowerShell 7+, chạy bổ sung `pwsh -File scripts/test-week2-runner.ps1` để xác minh trực tiếp nhánh PS 7+.
- Không dùng fixture thay thế cho log B1/B2 thật và không ghép trace TV3 thuộc build khác SHA-256.
