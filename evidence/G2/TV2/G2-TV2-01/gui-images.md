# Ảnh GUI Ghidra của G2-TV2-01

- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, 12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7). `artifacts/ghidra/20261118-094956/gui-capture-result.json` (không có trong Git) ghi exit `0` và 22 ảnh.
- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.
- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.
- Project gốc `artifacts/ghidra/20261118-094956/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa 18/11/2026 10:35.
- TV2 đã mở từng ảnh, so với phiếu của nó ở Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026) và so SHA-256 mẫu trên dải tiêu đề với manifest. Cột "TV2 đọc được" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi "cần đọc lại".

| Ảnh | Mẫu | SHA-256 mẫu | Vị trí | Ảnh chứng minh | SHA-256 ảnh | Giờ lưu (UTC+7) | TV2 đọc được |
|---|---|---|---|---|---|---|---|
| [`P1-D0-C1-imports.png`](images/P1-D0-C1-imports.png) | P1 | 0277D53B | Symbol Tree > Imports | D0-C1: chương trình import GetProcAddress | EDEC1B608F32CD18 | 12/12 07:33:18 | KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle |
| [`P1-D0-C2-hash-loop.png`](images/P1-D0-C2-hash-loop.png) | P1 | 0277D53B | RVA 0x1026 | D0-C2: vòng có nạp byte, trộn và kết hợp | 6927863E0E9D0161 | 12/12 07:33:32 | Bốn dòng `[TV2] D0-C2`: nạp byte `14000101f`, trộn IMUL `140001026`, kết hợp ADD `140001032`, cạnh quay lui JMP `140001044`; Decompiler có vòng `local_18 * 0x21 + …` |
| [`P1-D0-C3-indirect-call.png`](images/P1-D0-C3-indirect-call.png) | P1 | 0277D53B | RVA 0x15B1 | D0-C3: lời gọi gián tiếp không qua ô import | 82005A1B347FE4D1 | 12/12 07:33:34 | Dòng `[TV2] D0-C3` tại `1400015b1 CALL qword ptr [RSP + local_60]`; Decompiler `(*local_28[0])(u_marker_txt_140004058, …)` |

## Ảnh

### P1-D0-C1-imports.png

D0-C1: chương trình import GetProcAddress.

![D0-C1: chương trình import GetProcAddress](images/P1-D0-C1-imports.png)

### P1-D0-C2-hash-loop.png

D0-C2: vòng có nạp byte, trộn và kết hợp.

![D0-C2: vòng có nạp byte, trộn và kết hợp](images/P1-D0-C2-hash-loop.png)

### P1-D0-C3-indirect-call.png

D0-C3: lời gọi gián tiếp không qua ô import.

![D0-C3: lời gọi gián tiếp không qua ô import](images/P1-D0-C3-indirect-call.png)
