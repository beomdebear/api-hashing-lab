# G1-TV4-02 – Runner B1/B2 và xử lý timeout

- **Người làm:** TV4
- **Tuần:** 2 (`G1-TV4-02`)
- **Nhánh / Commit nền:** `quyen-week2` (cập nhật trên nền `0775ff2`)
- **Công cụ / phiên bản:** Windows PowerShell `5.1.26100.9818` (runner hỗ trợ cả Windows PowerShell 5.1 và PowerShell 7+)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Hoàn thiện source runner, cấu hình, bộ test tự động, log kiểm tra và log timeout có giải thích; chờ chạy bổ sung log B1/B2 trên gói binary chung trong Windows VM cô lập.

## Đường dẫn minh chứng

- Source runner từng mẫu: `scripts/run-experiment.ps1`
- Source runner tuần 2 (preflight B1/B2 + SHA-256): `scripts/run-week2.ps1`
- Script kiểm thử tái lập (fixture exited, preflight mismatch, controlled timeout): `scripts/test-week2-runner.ps1`
- Cấu hình mặc định: `configs/tv4/week2-run.json`
- Hướng dẫn chạy trong VM: `docs/experiment-guide.md`
- Log kiểm tra 3 kịch bản: `evidence/G1/TV4/G1-TV4-02/runner-verification.log`
- Log timeout có kiểm soát:
  - Metadata: `evidence/G1/TV4/G1-TV4-02/timeout-sample/run.json`
  - Stdout: `evidence/G1/TV4/G1-TV4-02/timeout-sample/stdout.log`
  - Stderr: `evidence/G1/TV4/G1-TV4-02/timeout-sample/stderr.log`

## Lệnh và thao tác

Kiểm thử tái lập luồng runner và xuất log timeout mẫu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-week2-runner.ps1 -SaveEvidence
```

Chạy B1/B2 trên bộ binary chung trong Windows VM cô lập (sau khi tắt mạng VM, tạo snapshot sạch và giải nén gói `tv2-binaries-20261118-094956.zip` đúng đường dẫn `binary_path` trong `evaluation/manifest.csv`):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-week2.ps1
```

*(Hoặc chạy bằng `pwsh -File scripts/run-week2.ps1` nếu VM có cài PowerShell 7+).*

## Kết quả mong đợi

1. Mỗi lần chạy tạo một thư mục `run_id` riêng chứa `run.json`, `stdout.log`, `stderr.log` và `marker.txt` (nếu mẫu tạo ra).
2. `run.json` ghi đủ `sample_id`, `sha256`, `started_at_utc`, `timeout_seconds`, `status`, `exit_code`, `duration_ms`, `pid`, `process_terminated`, `marker_sha256`.
3. Preflight của `run-week2.ps1` chặn toàn bộ phiên chạy nếu bất kỳ mẫu nào thiếu file hoặc sai SHA-256 so với `evaluation/manifest.csv`.
4. Khi quá hạn `timeout_seconds`, runner dừng cả cây tiến trình (`$process.Kill($true)` trên PS 7+ hoặc `taskkill /PID <pid> /T /F` trên PS 5.1), chờ xác nhận dừng và ghi `status = "timed_out"`, `process_terminated = true`.

## Kết quả thực tế

Chạy `scripts/test-week2-runner.ps1 -SaveEvidence` đạt **3/3 PASS** (chi tiết trong `runner-verification.log`):

- **Test 1 (Fixture exited – `FIXTURE-MARKER`):** `run_id = 20261211T071148991Z-5eddc218482b4b4d8fd968e22dd107cf`, `status = exited`, `exit_code = 0`, thu đủ `stdout.log`, `stderr.log` và `marker_sha256`.
- **Test 2 (Preflight SHA-256 mismatch):** B2 cố tình sai SHA-256 bị chặn ngay ở bước preflight (`SHA-256 của B2 không khớp evaluation/manifest.csv.`), B1 không bị chạy trước.
- **Test 3 (Controlled timeout – `FIXTURE-TIMEOUT`):** `run_id = 20261211T071149332Z-83b018089beb4adeb4e0476e603e94dd`, `status = timed_out`, `pid = 24344`, `duration_ms = 2335`, `process_terminated = true`.

### Giải thích log timeout mẫu (`timeout-sample/`)

- **Mục tiêu:** Chứng minh runner phát hiện tiến trình vượt quá `timeout_seconds`, dừng tiến trình triệt để và ghi nhận trạng thái rõ ràng thay vì treo hoặc báo nhầm thành chạy bình thường.
- **Cấu hình thử:** Chạy `C:\Windows\System32\ping.exe -n 10 127.0.0.1` (mất khoảng 9 giây nếu để chạy hết) với `timeout_seconds = 2`.
- **Quan sát thực tế:**
  - `timeout-sample/stdout.log` chỉ ghi 3 gói reply đầu tiên rồi dừng đột ngột, chứng tỏ tiến trình chưa kịp chạy hết 10 gói.
  - `timeout-sample/run.json` ghi `status = "timed_out"`, `exit_code = null`, `duration_ms = 2335` (~2s timeout + ~335ms gọi `taskkill /T /F` và chờ xác nhận thoát), `process_terminated = true`, `error = null`.
  - Kiểm tra lại bằng `Get-Process -Id 24344` ngay sau khi runner trả về xác nhận tiến trình đã dừng hoàn toàn.

## Phần còn chờ để đóng log chạy thật B1/B2 trên VM

- TV1 đã xác nhận correctness 27/27 PASS trên bộ binary chung `20261118-094956` (nhánh `origin/tv1`, ngày 09/12/2026).
- Khi có gói `tv2-binaries-20261118-094956.zip` (SHA-256 `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`) trong Windows VM cô lập đã tắt mạng và có snapshot sạch, chạy `scripts/run-week2.ps1` để xuất thư mục run B1/B2 thật dưới `artifacts/runs/tv4/week2/` và bổ sung `run_id` vào `evidence/evidence-index.csv`.
- Không dùng fixture thay thế cho log B1/B2 thật và không ghép trace TV3 thuộc build khác SHA-256.
