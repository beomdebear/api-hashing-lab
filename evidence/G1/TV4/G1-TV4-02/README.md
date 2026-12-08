# G1-TV4-02 – Runner B1/B2

**Trạng thái:** Source runner và cấu hình đã sẵn sàng; kiểm tra pipeline bằng fixture vô hại đạt. Log nghiệm thu trên Windows VM còn chờ gói binary chung và xác nhận VM/snapshot.

## Source và cấu hình

- Runner một mẫu: `scripts/run-experiment.ps1`.
- Runner Week 2, preflight B1/B2 và SHA-256 trước khi chạy: `scripts/run-week2.ps1`.
- Cấu hình mặc định: `configs/tv4/week2-run.json`.
- Hướng dẫn chạy trong VM: `docs/experiment-guide.md`.

Mỗi lượt tạo một thư mục `run_id` riêng, chứa `run.json`, `stdout.log`, `stderr.log` và marker nếu chương trình tạo ra. Metadata giữ sample ID, SHA-256, thời gian bắt đầu, timeout, trạng thái, mã thoát, thời lượng, PID và SHA-256 marker. Khi timeout, runner dừng tiến trình cùng tiến trình con, chờ xác nhận dừng rồi ghi `status=timed_out`. Nếu tiến trình không dừng được, run được ghi lỗi thay vì báo timeout thành công.

## Kiểm tra đã làm

- Fixture vô hại B1/B2 tạo hai thư mục run riêng; stdout, stderr, exit code và marker hash được ghi.
- SHA-256 sai ở B2 bị chặn trong preflight trước khi B1 chạy.
- Fixture ngủ quá thời hạn ghi `status=timed_out`; runner đã dừng và chờ tiến trình.
- Các kết quả fixture chỉ xác nhận luồng runner; chúng không thay thế log từ bộ mẫu chung trong VM.

## Còn chờ để nghiệm thu

1. TV2 chuyển gói `tv2-binaries-20261118-094956.zip` từ `artifacts/handoff/`; TV4 xác minh SHA-256 ZIP và hai binary theo `evaluation/manifest.csv`.
2. TV1 xác nhận correctness B1/B2 trên cùng SHA-256.
3. TV3 xác nhận VM Windows cô lập, snapshot sạch và phối hợp dùng đúng bộ binary này.
4. Chạy `pwsh -File scripts/run-week2.ps1` trong VM; lưu thư mục run B1, B2 và một lượt timeout có kiểm soát dưới `artifacts/runs/tv4/week2/`.
5. Ghi run ID, SHA-256, timeout cấu hình, trạng thái và lý do timeout vào biên bản khi nộp log.

Không dùng trace TV3 của build khác để ghép với các lượt mới; SHA-256 phải trùng.
