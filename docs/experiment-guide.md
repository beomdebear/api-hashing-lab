# Chuẩn bị đánh giá TV4

Kế hoạch theo tuần gốc và phụ thuộc nhóm nằm trong [task-tracker.csv](task-tracker.csv). Khung hiện tại có thể kiểm bằng dữ liệu giả lập. Manifest và split thật được chốt sau khi đối chiếu bộ bàn giao của nhóm.

## Lượt chạy và minh chứng

Dùng Windows PowerShell 5.1 (đã kiểm chứng thực tế) trong Windows VM cô lập của nhóm; mã nguồn có nhánh tương thích PowerShell 7+ (`$process.Kill($true)`) nhưng chưa kiểm chứng trực tiếp trên `pwsh`. Trước khi chạy, tắt mạng VM, tạo snapshot sạch theo quy trình nhóm và xác nhận B1/B2 đúng SHA-256 ghi trong `evaluation/manifest.csv`. Lệnh Week 2 mặc định kiểm tra đủ cả hai binary và SHA-256 trước khi chạy mẫu nào.

TV1 đã chọn bộ binary chung phương án A do TV2 đóng gói (build ID `20261118-094956`) và xác nhận correctness 27/27 PASS. SHA B1/B2 trong manifest này khớp với manifest provisional của TV2. Gói ZIP được lưu dưới `artifacts/handoff/` và không nằm trong Git; TV2 báo SHA-256 ZIP là `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Lấy gói từ TV2, xác minh SHA trên rồi giải nén đúng các đường dẫn `binary_path` trong manifest trước khi chạy. TV3 đã có trace B1/B2 trên build khác, vì vậy không ghép trace cũ với các run mới nếu SHA khác. Để ghép evidence, TV3 cần dùng đúng binary chung và ghi run ID/SHA mới.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-week2.ps1
```

Để kiểm thử tái lập luồng runner (fixture exited, preflight SHA-256 mismatch và controlled timeout) không cần binary mẫu:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-week2-runner.ps1 -SaveEvidence
```

Thông số mặc định nằm trong `configs/tv4/week2-run.json`. Có thể ghi đè bằng `-TimeoutSeconds`, `-SampleIds B1` hoặc `-SampleIds B2`; đường dẫn cấu hình, manifest và output cũng có tham số tương ứng. Mỗi lượt tạo thư mục riêng dưới `artifacts/runs/tv4/week2/<run_id>/`, lưu `run.json`, `stdout.log`, `stderr.log` và SHA-256 của marker nếu mẫu tạo ra. `timed_out` xác nhận runner đã yêu cầu dừng tiến trình và chờ tiến trình kết thúc; lưu `run.json` làm log timeout và ghi thời lượng, timeout cấu hình cùng trạng thái trong biên bản. `exited` cần đọc kèm exit code và marker kỳ vọng.

Nếu checkout chưa có B1/B2 thực tế thì chỉ kiểm runner bằng chương trình vô hại. Không dùng fixture thay cho log nghiệm thu. Khi nhận gói TV2, TV1 xác nhận correctness trên đúng SHA và TV3 xác nhận VM/snapshot hoặc hỗ trợ chạy lại trên cùng SHA. Sau đó chạy lệnh trên, lưu log B1, B2 và một lượt timeout có kiểm soát kèm giải thích.

Khi ghép P1, thêm đường dẫn features tĩnh, trace của TV3 và marker vào `evidence/evidence-index.csv`. Cùng binary thì SHA-256 phải trùng. Các mục từ lượt chạy có cùng `run_id` và mỗi mục trỏ tới tệp gốc.

## Chấm dự đoán đã lưu

- Điền `evaluation/manifest.csv` với định danh từng binary, cấu hình build và một `group` cho các bản gần giống nhau. Điền `evaluation/ground-truth.csv` với `positive`, `negative` hoặc `diagnostic`.
- Chốt `evaluation/split.json` trước khi tinh chỉnh D1. Giữ các bản cùng nhóm trong một tập chính. Để E1/E2 ở `diagnostic`. Ghi lại mẫu TV2 đã xem trong các lượt thử trước khi chọn tập giữ lại.
- Mỗi chế độ xuất một kết luận đã gộp cho từng SHA-256. CSV đầu vào có các cột `mode,sample_id,sha256,status,analysis_ms,evidence_ref`. `analysis_ms` là số mili giây nguyên hoặc để trống. Với JSON hiện có của TV2, giữ file gốc làm `evidence_ref` và chuyển sang trạng thái tương ứng theo cả verdict và tình trạng phân tích.
- `api_hashing_detected` tính dương. `dynamic_resolution_only` và `not_detected` tính âm. `analysis_failed` và dòng thiếu prediction báo riêng. Báo coverage cùng các chỉ số tính trên kết luận hợp lệ. Mẫu số bằng 0 ghi `null`.
- Đề xuất cho tuần 7 là lấy đa số trên ba lượt. Nếu thiếu hai lượt hợp lệ cùng kết luận nhị phân, ghi `analysis_failed` kèm lý do. Chốt quy tắc này với TV2 và TV3 trước khi mở test.

```powershell
python evaluation/evaluate.py --split dev --predictions <predictions.csv> --out-dir artifacts/evaluation/dev
```

Bốn chế độ mặc định là `d0`, `d1`, `static-only` và `dynamic-only`. Dùng `--modes d0 static-only` khi kiểm bản bàn giao tĩnh. Kết quả gồm `metrics.json` và `per-sample.csv`. Dùng thư mục đầu ra riêng cho mỗi cấu hình hoặc lượt đánh giá.

## Nghiệm thu và demo

- Chốt phiên bản D0/D1, collector, evaluator, split và danh sách SHA-256 sau khi rà FP/FN trên dev. Ghi lỗi đã biết và thời điểm khóa.
- Lập bảng test theo mẫu và biến thể gồm TP/TN/FP/FN, lỗi phân tích, thời gian và tỷ lệ thu log. Gắn đường dẫn minh chứng cho các ca cần giải thích.
- Demo 10 phút gồm 2 phút giới thiệu B1/B2, 3 phút xem hồ sơ P1, 3 phút so bốn chế độ, 2 phút trình bày một lỗi hoặc giới hạn. Quay video dự phòng khi đã có số liệu thật.
- Nhờ TV3 thử lại hướng dẫn trên VM sạch. Đối chiếu source, binary, manifest, cấu hình, telemetry, metrics, báo cáo và demo theo cùng commit/tag trước khi đóng gói.
