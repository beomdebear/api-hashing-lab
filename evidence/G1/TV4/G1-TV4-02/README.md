# G1-TV4-02 – Runner B1/B2 và xử lý timeout

- **Người làm:** TV4
- **Tuần:** 2 (`G1-TV4-02`)
- **Nhánh:** `quyen-week2`
- **Công cụ / phiên bản đã kiểm chứng:** Windows PowerShell `5.1.26100.9818`.
  - *Lưu ý tương thích PowerShell 7+ (`pwsh`):* Mã nguồn đã có nhánh xử lý riêng cho PowerShell 7+ (`$process.Kill($true)` khi `$PSVersionTable.PSVersion.Major -ge 7`), **nhưng chưa được chạy kiểm chứng trực tiếp trên PowerShell 7** (môi trường hiện tại chỉ cài Windows PowerShell 5.1).
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** `đang làm` — Đã hoàn thiện source runner (kiểm tra toàn bộ cây tiến trình `descendant_pids`/`remaining_descendant_pids` trước khi cho phép ghi `process_terminated=true`), cấu hình, bộ test tự động **4/4 PASS** trên PowerShell 5.1 (gồm cả negative test trường hợp tiến trình con còn sống) và log timeout có giải thích. **Chưa đánh dấu hoàn tất nghiệm thu `G1-TV4-02`** cho đến khi bổ sung log chạy thật B1/B2 trên bộ binary chung TV2 (`20261118-094956`) trong Windows VM cô lập.

## Đường dẫn minh chứng

- Source runner từng mẫu (kiểm tra cleanup toàn bộ process tree): `scripts/run-experiment.ps1`
- Source runner tuần 2 (preflight B1/B2 + SHA-256): `scripts/run-week2.ps1`
- Script kiểm thử tái lập 4 kịch bản (exited, preflight mismatch, process-tree timeout, surviving-child negative test): `scripts/test-week2-runner.ps1`
- Cấu hình mặc định: `configs/tv4/week2-run.json`
- Hướng dẫn chạy trong VM: `docs/experiment-guide.md`
- Log kiểm tra 4 kịch bản (PS 5.1): `evidence/G1/TV4/G1-TV4-02/runner-verification.log`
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

Chạy `scripts/test-week2-runner.ps1 -SaveEvidence` đạt **4/4 PASS** (chi tiết trong `runner-verification.log`):

- **Test 1 (Fixture exited – `FIXTURE-MARKER`):** `run_id = 20261213T123104579Z-e80155cfd6e74bc1b5b0d1999c17445d`, `status = exited`, `exit_code = 0`, thu đủ `stdout.log`, `stderr.log` và `marker_sha256`.
- **Test 2 (Preflight SHA-256 mismatch):** B2 cố tình sai SHA-256 bị chặn ngay ở bước preflight (`SHA-256 của B2 không khớp evaluation/manifest.csv.`), B1 không bị chạy trước.
- **Test 3 (Controlled process-tree timeout – `FIXTURE-TIMEOUT`):** `run_id = 20261213T123104944Z-bda3a87ebe3a41969058cf1dacddb760`, `status = timed_out`, `parent_pid = 11956`, `child_pid = 26564`, `descendant_pids = [17816, 26564]`, `remaining_descendant_pids = []`, `duration_ms = 4639`, `process_terminated = true`, `parent_alive = False`, `child_alive = False`.
- **Test 4 (Negative test – tiến trình con còn sống sau fallback chỉ kill parent):** Giả lập `taskkill` thất bại (`noop-taskkill.cmd`) để rơi vào nhánh fallback `$process.Kill()` chỉ dừng tiến trình cha; `run-experiment.ps1` phát hiện tiến trình con `17508` vẫn còn sống, ghi `run_id = 20261213T123109967Z-de6adb4e20ce46bb9c459fb426557669`, `status = runner_failed`, `process_terminated = false`, `remaining_descendant_pids` chứa `17508`, và ném lỗi `Tiến trình con vẫn còn sống sau timeout (PID: 1464, 17508).`.

## Phần còn chờ trước khi đóng nghiệm thu `G1-TV4-02`

- Bổ sung log chạy thật của `B1` (`1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8`) và `B2` (`4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE`) từ gói chung `tv2-binaries-20261118-094956.zip` trong Windows VM cô lập (tắt mạng, snapshot sạch) bằng `scripts/run-week2.ps1`.
- Nếu VM sử dụng PowerShell 7+, chạy bổ sung `pwsh -File scripts/test-week2-runner.ps1` để xác minh trực tiếp nhánh PS 7+.
- Không dùng fixture thay thế cho log B1/B2 thật và không ghép trace TV3 thuộc build khác SHA-256.
