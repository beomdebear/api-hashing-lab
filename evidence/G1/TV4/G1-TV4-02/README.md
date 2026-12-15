# G1-TV4-02 – Runner B1/B2 và xử lý timeout

- **Người làm:** TV4
- **Tuần:** 2 (`G1-TV4-02`)
- **Nhánh:** `quyen-week2`
- **Công cụ / phiên bản đã kiểm chứng:** Windows PowerShell `5.1.26100.9818`.
  - *Lưu ý tương thích PowerShell 7+ (`pwsh`):* Mã nguồn đã có nhánh xử lý riêng cho PowerShell 7+ (`$process.Kill($true)` khi `$PSVersionTable.PSVersion.Major -ge 7`), **nhưng chưa được chạy kiểm chứng trực tiếp trên PowerShell 7** (môi trường hiện tại chỉ cài Windows PowerShell 5.1).
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** `đang làm` — Đã hoàn thiện source runner (theo dõi liên tục cây tiến trình từ lúc launch để bắt cả grandchild, cleanup kể cả khi parent thoát bình thường, vẫn gọi `taskkill`/fallback và không báo `process_terminated=true` nếu `Win32_Process` lỗi), bộ test tự động **8/8 PASS** trên PowerShell 5.1 và log timeout có giải thích. **Chưa đánh dấu hoàn tất nghiệm thu `G1-TV4-02`** cho đến khi bổ sung log chạy thật B1/B2 trên bộ binary chung TV2 (`20261118-094956`) trong Windows VM cô lập.

## Đường dẫn minh chứng

- Source runner từng mẫu (kiểm tra cleanup toàn bộ process tree): `scripts/run-experiment.ps1`
- Source runner tuần 2 (preflight B1/B2 + SHA-256): `scripts/run-week2.ps1`
- Script kiểm thử tái lập 8 kịch bản (exited, preflight mismatch, process-tree timeout, surviving-child, taskkill stderr, parent-exit orphan child, grandchild after intermediate exit, Win32_Process query failure): `scripts/test-week2-runner.ps1`
- Cấu hình mặc định: `configs/tv4/week2-run.json`
- Hướng dẫn chạy trong VM: `docs/experiment-guide.md`
- Log kiểm tra 8 kịch bản (PS 5.1): `evidence/G1/TV4/G1-TV4-02/runner-verification.log`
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

Chạy `scripts/test-week2-runner.ps1 -SaveEvidence` đạt **8/8 PASS** (chi tiết trong `runner-verification.log`):

- **Test 1–5:** Exited (`exit_code=0`), Preflight SHA-256 mismatch, Controlled process-tree timeout (`run_id=20261214T170509075Z-c9b8ad4bbc0c41a68dc395013a28d783`), Surviving child negative test, và `taskkill` ghi `stderr` negative test — đều PASS.
- **Test 6 (Parent thoát bình thường nhưng child còn sống):** Parent thoát `exit 0`, để lại child `23140` sống; khi cleanup không dừng được child → runner ghi `status=runner_failed`, `process_terminated=false`, `remaining_descendant_pids` chứa `23140`.
- **Test 7 (Child trung gian thoát trước grandchild):** Child trung gian thoát sau khi sinh grandchild `2340`; vòng theo dõi liên tục từ lúc launch vẫn bắt được `2340` trong `descendant_pids` và dừng sạch khi timeout (`grandchild_alive=False`, `process_terminated=true`).
- **Test 8 (`Win32_Process` query thất bại):** Giả lập lỗi truy vấn (`-ProcessQueryMode fail`) → runner vẫn gọi `taskkill`/fallback dừng parent (`parent_alive=False`) nhưng từ chối báo `process_terminated=true` (`process_tree_verified=false`, `status=runner_failed`).

## Phần còn chờ trước khi đóng nghiệm thu `G1-TV4-02`

- Bổ sung log chạy thật của `B1` (`1B52E1BC5C2CA66B7388DFD6AE2E15A5D296541487D9DAB2BC9345B2D87636D8`) và `B2` (`4332381DAC1948769C6A4D7BD02800A09302678907044FDF7A211DA1DA9446CE`) từ gói chung `tv2-binaries-20261118-094956.zip` trong Windows VM cô lập (tắt mạng, snapshot sạch) bằng `scripts/run-week2.ps1`.
- Nếu VM sử dụng PowerShell 7+, chạy bổ sung `pwsh -File scripts/test-week2-runner.ps1` để xác minh trực tiếp nhánh PS 7+.
- Không dùng fixture thay thế cho log B1/B2 thật và không ghép trace TV3 thuộc build khác SHA-256.
