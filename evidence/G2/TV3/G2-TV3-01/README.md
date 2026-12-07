# G2-TV3-01 – Module Map và chuẩn hóa RVA

## 1. Thông tin nhiệm vụ

- Thành viên: TV3
- Nhiệm vụ: G2-TV3-01
- Môi trường: Windows 11 x64 trên VMware
- Công cụ: x64dbg, PowerShell
- Mẫu phân tích: B2 và P1

## 2. Mục tiêu

Ghi nhận địa chỉ module và API trong quá trình thực thi.
Chuẩn hóa địa chỉ dưới dạng module + RVA nhằm hỗ trợ
so sánh kết quả giữa các phiên chạy.

## 3. Công thức RVA

RVA = Địa chỉ API - Địa chỉ base của module

## 4. Kết quả B2

Phiên debug: PID 8560

Module: kernel32.dll
Module base: 0x00007FF8252C0000

| API | Địa chỉ API | RVA |
|---|---|---|
| CreateFileW | 0x00007FF8253170B0 | 0x570B0 |
| WriteFile | 0x00007FF825317580 | 0x57580 |
| CloseHandle | 0x00007FF825316E00 | 0x56E00 |

Nguồn minh chứng:
evidence/G1/TV3/G1-TV3-02/

## 5. Kết quả P1

Phiên debug: PID 8356

Module: kernel32.dll
Module base: 0x00007FFD3D140000

| API | Địa chỉ API | RVA |
|---|---|---|
| CreateFileW | 0x00007FFD3D1970B0 | 0x570B0 |

Đã xác minh lời gọi gián tiếp CreateFileW tại:
0x00007FF7A2FD15B1

Nguồn minh chứng:
evidence/G1/TV3/G1-TV3-03/

## 6. So sánh

B2 và P1 có địa chỉ base kernel32.dll khác nhau.
Trong hai phiên được ghi nhận, RVA của CreateFileW
đều bằng 0x570B0.

Điều này minh họa lợi ích của việc sử dụng module + RVA.

Tuy nhiên, đây là hai mẫu khác nhau. Chưa đủ dữ liệu
để kết luận mức độ ổn định của RVA qua nhiều lần chạy
độc lập cùng mẫu hoặc các phiên bản DLL khác nhau.

## 7. Giới hạn

- Dữ liệu lấy từ các ảnh x64dbg đã thu trước đó.
- Chưa có memory dump gốc.
- Chưa đo độ ổn định trên nhiều lần chạy cùng binary.
- B2 chưa xác minh indirect call của WriteFile và CloseHandle.
- Địa chỉ tuyệt đối chỉ áp dụng cho phiên debug tương ứng.

## 8. Hướng dẫn kiểm tra lại

1. Mở ảnh module map của đúng phiên debug.
2. Ghi địa chỉ base của kernel32.dll.
3. Lấy địa chỉ API đã được GetProcAddress trả về.
4. Tính RVA bằng phép trừ hai địa chỉ.
5. Đối chiếu kết quả với các file JSON.
6. Ghi rõ PID để không trộn dữ liệu các phiên.

## 9. Kết luận

Đã chuẩn hóa địa chỉ API của B2 và P1 dưới dạng
module + RVA và tạo dữ liệu có thể bàn giao cho TV4.

Phần so sánh nhiều lần chạy và snapshot bộ nhớ
cần được bổ sung nếu thực hiện nghiệm thu đầy đủ.
