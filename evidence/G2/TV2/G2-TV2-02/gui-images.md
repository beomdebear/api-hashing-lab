# Ảnh GUI Ghidra của G2-TV2-02

- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, 12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7). `artifacts/ghidra/20261118-094956/gui-capture-result.json` (không có trong Git) ghi exit `0` và 22 ảnh.
- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.
- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.
- Project gốc `artifacts/ghidra/20261118-094956/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa 18/11/2026 10:35.
- TV2 đã mở từng ảnh, so với phiếu của nó ở Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026) và so SHA-256 mẫu trên dải tiêu đề với manifest. Cột "TV2 đọc được" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi "cần đọc lại".

| Ảnh | Mẫu | SHA-256 mẫu | Vị trí | Ảnh chứng minh | SHA-256 ảnh | Giờ lưu (UTC+7) | TV2 đọc được |
|---|---|---|---|---|---|---|---|
| [`B3-name-table.png`](images/B3-name-table.png) | TV2C-B3 | DAA4113A | RVA 0x1161 | B3: resolve hợp lệ theo tên lấy từ bảng chuỗi, không có hash | 1136CD5549B572EF | 12/12 07:33:41 | `LEA RCX,[PTR_s_CreateFileW_140003240]`, rồi dòng `[TV2]` tại `140001161 CALL [->GetProcAddress]`; Decompiler `FUN_1400010e0`: vòng `local_48 < 3` gọi `GetProcAddress(local_40, (&PTR_s_Create…)[…])`. Chú thích `0x1046` ở hàm khác, không có trong ảnh (phiếu cho phép) |
| [`B4-data-hash.png`](images/B4-data-hash.png) | TV2C-B4 | DCD2080F | RVA 0x1026 | B4: vòng DJB2 chỉ băm dữ liệu marker | DAA4AE23081DEDB0 | 12/12 07:33:48 | Dòng `[TV2]` tại `140001026 IMUL`; Decompiler `FUN_140001000`: seed `0x1505`, `local_18 * 0x21 + (uint)*local_10` |
| [`B4-static-imports.png`](images/B4-static-imports.png) | TV2C-B4 | DCD2080F | RVA 0x10B9 | B4: API file được gọi qua import sẵn | CA8DC365B8E1992B | 12/12 07:33:52 | Dòng `[TV2]` tại `1400010b9 CALL [->KERNEL32.DLL::CreateFileW]`; Decompiler `FUN_140001060`: `FUN_140001000((byte *)s_D08_LAB_MARKER…)`, `CreateFileW(u_marker_txt_140003038, …)`, `WriteFile(…)` |
| [`B6-export-strcmp.png`](images/B6-export-strcmp.png) | TV2C-B6 | 6E7DCBA2 | RVA 0x11CA | B6: duyệt tên export nhưng so bằng strcmp, không hash | 35140F694AA18480 | 12/12 07:34:14 | Dòng `[TV2]` tại `1400011ca CALL API-MS-WIN-CRT-STRING-L1-1-0.DLL::strcmp`; Decompiler `FUN_1400010e0`: kiểm `0x5a4d`, duyệt tên export, `iVar3 = strcmp(_Str1, param_2)` |
| [`B6-resolve.png`](images/B6-resolve.png) | TV2C-B6 | 6E7DCBA2 | RVA 0x1224 | B6: tên export tìm được đi vào GetProcAddress | 2E320FD36EBFE8FB | 12/12 07:34:17 | Dòng `[TV2]` tại `140001224 CALL [->GetProcAddress]`; Decompiler `FUN_1400011f0`: `lpProcName = FUN_1400010e0(…)`, `GetProcAddress(param_1, lpProcName)` |

## Ảnh

### B3-name-table.png

B3: resolve hợp lệ theo tên lấy từ bảng chuỗi, không có hash.

![B3: resolve hợp lệ theo tên lấy từ bảng chuỗi, không có hash](images/B3-name-table.png)

### B4-data-hash.png

B4: vòng DJB2 chỉ băm dữ liệu marker.

![B4: vòng DJB2 chỉ băm dữ liệu marker](images/B4-data-hash.png)

### B4-static-imports.png

B4: API file được gọi qua import sẵn.

![B4: API file được gọi qua import sẵn](images/B4-static-imports.png)

### B6-export-strcmp.png

B6: duyệt tên export nhưng so bằng strcmp, không hash.

![B6: duyệt tên export nhưng so bằng strcmp, không hash](images/B6-export-strcmp.png)

### B6-resolve.png

B6: tên export tìm được đi vào GetProcAddress.

![B6: tên export tìm được đi vào GetProcAddress](images/B6-resolve.png)
