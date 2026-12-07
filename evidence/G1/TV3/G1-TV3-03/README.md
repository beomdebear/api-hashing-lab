# G1-TV3-03 – Phân tích động P1 (DJB2 API Hashing)

## 1. Thông tin thực nghiệm

- Thành viên: TV3
- Ngày thực nghiệm: 06/12/2026
- Mẫu: P1.exe
- Build ID: 20261206-183911-669
- SHA-256: B8C61E6461F768D32717E3C3CD8B6BE29254527DE1B784379F05C2B6B2F757A4
- Môi trường: Windows 11 x64 trên VMware
- Công cụ: Process Monitor, x64dbg, PowerShell

## 2. Mục tiêu

Quan sát quá trình P1 phân giải API khi thực thi, ghi nhận
địa chỉ trả về và xác minh địa chỉ đã resolve được sử dụng
trong lời gọi gián tiếp.

## 3. Kết quả Procmon

Quan sát được các sự kiện trên file:

C:\APIHashingLab\samples\P1\marker.txt

| Operation | Result | Ghi chú |
|---|---|---|
| CreateFile | SUCCESS | Tạo file mới |
| WriteFile | SUCCESS | Ghi 16 byte |
| CloseFile | SUCCESS | Đóng file |

Minh chứng:
- P1_procmon_createfile.png
- P1_procmon_writefile.png
- P1_procmon_closefile.png
- P1_procmon_trace.PML

Lưu ý: CloseFile trong Procmon không trực tiếp chứng minh
lời gọi API CloseHandle.

## 4. Kết quả x64dbg

Phiên debug:
- PID: 8356
- Thread ID: 1992
- API quan sát: CreateFileW
- Lời gọi GetProcAddress có địa chỉ trả về trong P1:
  0x00007FF7A2FD13B7

Địa chỉ API:
- Module: kernel32.dll
- Base: 0x00007FFD3D140000
- CreateFileW: 0x00007FFD3D1970B0
- RVA: 0x570B0

Công thức:
RVA = 0x00007FFD3D1970B0 - 0x00007FFD3D140000
    = 0x570B0

## 5. Xác minh lời gọi gián tiếp

Đã quan sát lệnh tại:

0x00007FF7A2FD15B1

call qword ptr [rsp+68]

Con trỏ tại [rsp+68] trỏ đến kernel32.CreateFileW.

Sau khi Step Into bằng F7:
- RIP = 0x00007FFD3D1970B0
- Module = kernel32.dll
- API = CreateFileW

Điều này xác nhận P1 sử dụng con trỏ API đã phân giải.

Minh chứng:
- P1_GetProcAddress_CreateFileW.png
- P1_CreateFileW_return.png
- P1_kernel32_module_map.png
- P1_indirect_call.png
- P1_call_target.png

## 6. Giới hạn

- Chưa có ảnh debugger riêng về vòng hash DJB2.
- Bằng chứng runtime xác minh resolve và indirect call,
  không tự nó chứng minh thuật toán hashing.
- Chưa xác minh call target của WriteFile và CloseHandle.
- Địa chỉ tuyệt đối chỉ áp dụng cho phiên PID 8356.
- PML và phiên x64dbg có thể thuộc hai lần chạy khác nhau,
  không được coi là một run_id duy nhất.
- Cần đối chiếu thuật toán DJB2 với source P1 khi viết
  phần cơ chế.

## 7. Hướng dẫn tái chạy

1. Dùng binary P1.exe có SHA-256 đúng như trên.
2. Chạy trong Windows VM có snapshot, ngắt Internet.
3. Tạo thư mục làm việc sạch, chưa có marker.txt.
4. Dùng Procmon lọc Process Name = P1.exe.
5. Chạy P1 và lưu trace PML ở định dạng Native.
6. Dùng x64dbg đặt breakpoint kernel32.GetProcAddress.
7. Chỉ chọn lời gọi có return address thuộc P1.exe.
8. Ghi tên API từ RDX và địa chỉ trả về từ RAX.
9. Ghi module base trong Memory Map rồi tính RVA.
10. Xác minh call target bằng Step Into tại lời gọi gián tiếp.

## 8. Kết luận

Đã quan sát được P1 tạo marker và sử dụng địa chỉ
kernel32.CreateFileW sau khi phân giải API.

Kết quả phù hợp với mục tiêu thu bằng chứng runtime
cho G1-TV3-03, nhưng không thay thế phân tích riêng
về vòng hash DJB2.
