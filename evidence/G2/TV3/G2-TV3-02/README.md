# G2-TV3-02 – Kiểm tra chất lượng thu trace

## Mục tiêu

Chạy các mẫu B1, B2, P1–P5, E1, E2 trong Windows VM
và kiểm tra chất lượng thu thập dữ liệu bằng Procmon.

## Môi trường và dữ liệu

- Thành viên: TV3
- Ngày: 06/12/2026
- Build ID: 20261206-194137-497
- Môi trường: Windows 11 x64 trên VMware
- Collector: Process Monitor
- Batch ID: trace_batch_20261206-050015

## Kết quả thực thi

- B1, B2, P1–P5: exit code 0, tạo marker thành công.
- E1: exit code 10, không tạo marker.
- E2: exit code 20, không tạo marker.

## Kết quả thu thập

Procmon ghi nhận các sự kiện tiến trình của cả 9 mẫu.
Bảng coverage.csv ghi số event và trạng thái collector
theo từng run_id và PID.

Trạng thái success được dùng khi xác định được Process Start
và Process Exit trong trace của đúng lần chạy.

## Giới hạn

- Đây là kiểm tra độ đầy đủ của telemetry Procmon,
  không phải bằng chứng đầy đủ về API hashing.
- Procmon không tự ghi lại mọi lần gọi GetProcAddress.
- Chưa kiểm tra độ ổn định qua ba lượt chạy độc lập.
- E1/E2 không tạo marker không đồng nghĩa lỗi collector.
- Lượt batch đầu tiên ghi thiếu exit code do lỗi runner;
  kết quả này sử dụng lượt trace_batch sau khi sửa.

## Minh chứng

- run-summary.csv: Kết quả chạy từng mẫu.
- coverage.csv: Tổng hợp dữ liệu và trạng thái collector.
- batch-procmon.csv: Sự kiện Procmon đã xuất.
- batch-procmon.pml: Trace Procmon gốc.
- Các ảnh thực nghiệm bổ sung.

## Kết luận

Đã kiểm tra dữ liệu Procmon của 9 mẫu trong một batch.
Kết quả hỗ trợ TV4 đánh giá mức độ đầy đủ của telemetry
và phân biệt lỗi chương trình với lỗi thu thập dữ liệu.
