# Ảnh GUI Ghidra của G3-TV2-01

- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, 12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7). `artifacts/ghidra/20261118-094956/gui-capture-result.json` (không có trong Git) ghi exit `0` và 22 ảnh.
- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.
- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.
- Project gốc `artifacts/ghidra/20261118-094956/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa 18/11/2026 10:35.
- TV2 đã mở từng ảnh, so với phiếu của nó ở Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026) và so SHA-256 mẫu trên dải tiêu đề với manifest. Cột "TV2 đọc được" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi "cần đọc lại".

| Ảnh | Mẫu | SHA-256 mẫu | Vị trí | Ảnh chứng minh | SHA-256 ảnh | Giờ lưu (UTC+7) | TV2 đọc được |
|---|---|---|---|---|---|---|---|
| [`B5-FP-D0-C1-imports.png`](images/B5-FP-D0-C1-imports.png) | TV2C-B5 | EB8A4426 | Symbol Tree > Imports | FP của D0: điều kiện C1 đúng vì có import GetProcAddress | 5EDED8E83163C5A0 | 12/12 07:33:59 | KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle |
| [`B5-FP-D0-C2-hash-loop.png`](images/B5-FP-D0-C2-hash-loop.png) | TV2C-B5 | EB8A4426 | RVA 0x1125 | FP của D0: vòng FNV-1a chỉ kiểm tra chuỗi cấu hình | 8AA26B00D136A5DD | 12/12 07:34:02 | Dòng `[TV2]` tại `140001111 XOR` và `140001125 IMUL …,0x1000193`; Decompiler `FUN_1400010e0`: seed `0x811c9dc5`, `local_18 = (local_18 ^ *local_10) * 0x1000193` |
| [`B5-FP-D0-resolve-by-name.png`](images/B5-FP-D0-resolve-by-name.png) | TV2C-B5 | EB8A4426 | RVA 0x119E | FP của D0: tên API là hằng chuỗi, không lấy từ hash | 056F4C53976F432A | 12/12 07:34:05 | `LEA RDX,[s_CreateFileW_140003070]`, dòng `[TV2]` tại `14000119e` và `1400011b5 CALL [->GetProcAddress]`; Decompiler `FUN_140001140`: `FUN_1400010e0("mode=marker;version=…")`, `LoadLibraryW`, ba `GetProcAddress(hModule, s_…)` |
| [`B5-FP-D0-C3-indirect-call.png`](images/B5-FP-D0-C3-indirect-call.png) | TV2C-B5 | EB8A4426 | RVA 0x1046 | FP của D0: lời gọi gián tiếp dùng con trỏ resolve theo tên | AD737A24F476BC8E | 12/12 07:34:08 | Dòng `[TV2] D0-C3` tại `140001046 CALL qword ptr [RSP + local_res8]`; Decompiler `FUN_140001000`: `(*(code *)param_1)(u_marker_txt_140003000, …)` |

## Ảnh

### B5-FP-D0-C1-imports.png

FP của D0: điều kiện C1 đúng vì có import GetProcAddress.

![FP của D0: điều kiện C1 đúng vì có import GetProcAddress](images/B5-FP-D0-C1-imports.png)

### B5-FP-D0-C2-hash-loop.png

FP của D0: vòng FNV-1a chỉ kiểm tra chuỗi cấu hình.

![FP của D0: vòng FNV-1a chỉ kiểm tra chuỗi cấu hình](images/B5-FP-D0-C2-hash-loop.png)

### B5-FP-D0-resolve-by-name.png

FP của D0: tên API là hằng chuỗi, không lấy từ hash.

![FP của D0: tên API là hằng chuỗi, không lấy từ hash](images/B5-FP-D0-resolve-by-name.png)

### B5-FP-D0-C3-indirect-call.png

FP của D0: lời gọi gián tiếp dùng con trỏ resolve theo tên.

![FP của D0: lời gọi gián tiếp dùng con trỏ resolve theo tên](images/B5-FP-D0-C3-indirect-call.png)
