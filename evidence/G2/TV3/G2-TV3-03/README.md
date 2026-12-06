# G2-TV3-03 – Xuất đặc trưng động cho TV4

## Mục tiêu

Chuẩn hóa dữ liệu thực nghiệm runtime và bộ nhớ để
bàn giao cho TV4 tích hợp vào bộ phát hiện D1.

## Dữ liệu đã tạo

- dynamic-features.csv: đặc trưng Procmon của 9 mẫu.
- debug-reference.csv: địa chỉ API và RVA đã thu bằng x64dbg.

## Kết quả

Lượt thu Procmon trace_batch_20261206-050015:

- 9/9 mẫu có Process Start và Process Exit.
- B1, B2, P1–P5: exit code 0, có marker.
- E1: exit code 10, không có marker.
- E2: exit code 20, không có marker.

## Phân biệt các nguồn dữ liệu

dynamic-features.csv thuộc lượt batch Procmon.

debug-reference.csv sử dụng các phiên x64dbg khác,
với PID và binary có thể khác.

Không gộp hai nguồn thành một lần chạy.
Không sử dụng dữ liệu từ phiên debugger cũ để tự đánh dấu
API resolution hoặc indirect call đã được quan sát trong batch.

## Giới hạn

- Chưa chạy lặp ba lần với cấu hình collector đã khóa.
- Chưa có bộ đặc trưng memory dump đầy đủ.
- Chưa có script trích xuất features chính thức.
- Chưa khóa cấu hình collector.
- Schema tích hợp D1 do TV4 phụ trách.

## Bàn giao

TV4 có thể sử dụng các CSV trên làm dữ liệu đầu vào
tham khảo để thiết kế schema chính thức.

Các giá trị not_measured hoặc not_verified biểu thị
bằng chứng chưa được quan sát trong phiên tương ứng,
không đồng nghĩa chương trình không sử dụng API.
