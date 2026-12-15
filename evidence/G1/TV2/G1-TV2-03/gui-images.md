# Ảnh GUI Ghidra của G1-TV2-03

- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, 12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7). `artifacts/ghidra/20261118-094956/gui-capture-result.json` (không có trong Git) ghi exit `0` và 22 ảnh.
- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.
- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.
- Project gốc `artifacts/ghidra/20261118-094956/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa 18/11/2026 10:35.
- TV2 đã mở từng ảnh, so với phiếu của nó ở Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026) và so SHA-256 mẫu trên dải tiêu đề với manifest. Cột "TV2 đọc được" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi "cần đọc lại".

| Ảnh | Mẫu | SHA-256 mẫu | Vị trí | Ảnh chứng minh | SHA-256 ảnh | Giờ lưu (UTC+7) | TV2 đọc được |
|---|---|---|---|---|---|---|---|
| [`P1-1-hash-loop.png`](images/P1-1-hash-loop.png) | P1 | 0277D53B | RVA 0x1026 | Bước hash: vòng DJB2 trên từng byte của chuỗi đầu vào | 6C066980C27FB15B | 12/12 07:33:21 | Dòng `[TV2] h = h * 33` tại `140001026 IMUL EAX,…,0x21`, `[TV2] h = h + byte` tại `140001032 ADD`; Decompiler `FUN_140001000`: `local_18 = 0x1505`, vòng `local_18 = local_18 * 0x21 + (uint)*local_10` |
| [`P1-2-export-hash-compare.png`](images/P1-2-export-hash-compare.png) | P1 | 0277D53B | RVA 0x12DD | Tên export -> hash -> so sánh -> giữ tên được chọn | 538673908206C3BD | 12/12 07:33:23 | Dòng `[TV2][3]` tại `1400012dd CALL FUN_140001000`, `[TV2][4]` tại `1400012e2 CMP`; Decompiler `FUN_1400010b0`: `_Buf = … param_1 + …`, `iVar3 = FUN_140001000(_Buf)`, `if (iVar3 == param_2)`, `*param_3 = _Buf` |
| [`P1-3-resolve.png`](images/P1-3-resolve.png) | P1 | 0277D53B | RVA 0x13B1 | Tên được chọn đi vào GetProcAddress | 504354FC1F4B228E | 12/12 07:33:26 | Dòng `[TV2][6]` tại `1400013a7 MOV param_2,[RSP+local_18]` và `1400013b1 CALL [->GetProcAddress]`; Decompiler `FUN_140001360`: `uVar1 = FUN_1400010b0(…)`, `GetProcAddress(param_1, local_18[0])` |
| [`P1-4-pointer-use.png`](images/P1-4-pointer-use.png) | P1 | 0277D53B | RVA 0x15B1 | Địa chỉ đã resolve được dùng làm đích lời gọi gián tiếp | 3903A9E9BD88098B | 12/12 07:33:28 | Dòng `[TV2][7]` tại `1400015b1 CALL qword ptr [RSP + local_60]`; Decompiler `FUN_1400013f0`: `local_68 = (*local_28[0])(u_marker_txt_140004058, …)`. Lời gọi resolver `140001509` nằm ngoài khung nhìn; quan hệ resolver → `local_28` ở `p1-evidence-chain.md` |

## Ảnh

### P1-1-hash-loop.png

Bước hash: vòng DJB2 trên từng byte của chuỗi đầu vào.

![Bước hash: vòng DJB2 trên từng byte của chuỗi đầu vào](images/P1-1-hash-loop.png)

### P1-2-export-hash-compare.png

Tên export -> hash -> so sánh -> giữ tên được chọn.

![Tên export -> hash -> so sánh -> giữ tên được chọn](images/P1-2-export-hash-compare.png)

### P1-3-resolve.png

Tên được chọn đi vào GetProcAddress.

![Tên được chọn đi vào GetProcAddress](images/P1-3-resolve.png)

### P1-4-pointer-use.png

Địa chỉ đã resolve được dùng làm đích lời gọi gián tiếp.

![Địa chỉ đã resolve được dùng làm đích lời gọi gián tiếp](images/P1-4-pointer-use.png)
