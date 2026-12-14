# Ảnh GUI Ghidra của G1-TV2-02

- Lượt chụp: `scripts/tv2-capture-gui.ps1` chạy toàn bộ, 12/12/2026, phiên Ghidra mở lúc 07:32 (UTC+7). `artifacts/ghidra/20261118-094956/gui-capture-result.json` (không có trong Git) ghi exit `0` và 22 ảnh.
- Cách tạo ảnh: script mở bản sao project đã phân tích trong CodeBrowser thật của Ghidra 12.2, gắn chú thích `[TV2]` của riêng ảnh đó, rồi in (`printAll`) chính các thành phần giao diện đang mở ra PNG. Đây không phải chụp màn hình bằng phím, nên ảnh không có thanh tiêu đề Windows. Ảnh danh sách chỉ gồm cây Symbol Tree hoặc bảng Defined Strings.
- Dải tối phía trên do script ghép sau khi chụp. Dòng `[TV2]` và nền màu do TV2 thêm; tên `FUN_*` do Ghidra tự đặt. Ở địa chỉ chính, nền là màu dòng con trỏ của Ghidra (xanh nhạt) thay cho màu vàng.
- Project gốc `artifacts/ghidra/20261118-094956/projects/` không bị sửa: tệp mới nhất trong đó có giờ sửa 18/11/2026 10:35.
- TV2 đã mở từng ảnh, so với phiếu của nó ở Phần 7 của `tv2/HUONG-DAN-CHUP-ANH.docx` (bản 2, 11/12/2026) và so SHA-256 mẫu trên dải tiêu đề với manifest. Cột "TV2 đọc được" ghi điều thấy trong ảnh. Nếu ảnh bị thay, SHA-256 không còn khớp bản đã đọc và bảng ghi "cần đọc lại".

| Ảnh | Mẫu | SHA-256 mẫu | Vị trí | Ảnh chứng minh | SHA-256 ảnh | Giờ lưu (UTC+7) | TV2 đọc được |
|---|---|---|---|---|---|---|---|
| [`B1-imports.png`](images/B1-imports.png) | B1 | 1B52E1BC | Symbol Tree > Imports | Symbol Tree > Imports: CreateFileW, WriteFile, CloseHandle là import sẵn | 37EF3006EF05D13D | 12/12 07:32:52 | KERNEL32.DLL có CloseHandle, CreateFileW, WriteFile; không có LoadLibraryW, GetProcAddress |
| [`B1-strings.png`](images/B1-strings.png) | B1 | 1B52E1BC | Defined Strings | Defined Strings: có chuỗi CreateFileW, WriteFile, CloseHandle; bảng không có cột tham chiếu (chú thích hiệu đính 13/12/2026; dải tiêu đề trong ảnh còn câu cũ, xem mục Ảnh) | 7EC5EA9FE7ABC5B7 | 12/12 07:32:55 | Bảng đủ dòng tới `ff00001268`: CreateFileW `1400029fa`, WriteFile `140002a08`, CloseHandle `140002a14`. Bảng không có cột tham chiếu, nên ảnh không tự cho thấy các chuỗi này không được mã tham chiếu; điều đó lấy từ `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv` (cột tham chiếu trống) |
| [`B1-calls.png`](images/B1-calls.png) | B1 | 1B52E1BC | RVA 0x1048 | Lời gọi API đi qua ô IAT do loader điền | B978B15FC2F557C1 | 12/12 07:32:58 | Dòng `[TV2]` tại `140001048 CALL qword ptr [->KERNEL32.DLL::CreateFileW]`; Decompiler `FUN_140001000` có `CreateFileW(u_marker_txt_140003000, …)`. Hai lời gọi WriteFile, CloseHandle nằm dưới khung nhìn |
| [`B2-imports.png`](images/B2-imports.png) | B2 | 4332381D | Symbol Tree > Imports | Symbol Tree > Imports: có LoadLibraryW và GetProcAddress | 858910ED9C42EE76 | 12/12 07:33:05 | KERNEL32.DLL có GetProcAddress, LoadLibraryW; không có CreateFileW, WriteFile, CloseHandle |
| [`B2-strings.png`](images/B2-strings.png) | B2 | 4332381D | Defined Strings | Defined Strings: tên API xuất hiện rõ dưới dạng chuỗi | 97123CC7D93DB04B | 12/12 07:33:08 | Bảng đủ dòng tới `ff00001268`: CreateFileW `140003038`, WriteFile `140003048`, CloseHandle `140003058` |
| [`B2-calls.png`](images/B2-calls.png) | B2 | 4332381D | RVA 0x1064 | Resolve động bằng TÊN RÕ, không có hash | 48D181FEE6DE260C | 12/12 07:33:10 | `LEA param_2,[s_CreateFileW_140003038]` tại `140001058` rồi `CALL [->GetProcAddress]` tại `140001064` có dòng `[TV2]`; Decompiler có `LoadLibraryW(u_kernel32_dll_140003000)` và ba `GetProcAddress(hModule, s_…)` cho CreateFileW, WriteFile, CloseHandle |

## Ảnh

### B1-imports.png

Symbol Tree > Imports: CreateFileW, WriteFile, CloseHandle là import sẵn.

![Symbol Tree > Imports: CreateFileW, WriteFile, CloseHandle là import sẵn](images/B1-imports.png)

### B1-strings.png

Defined Strings: có chuỗi CreateFileW, WriteFile, CloseHandle; bảng không có cột tham chiếu.

Dải tiêu đề trong ảnh còn chú thích cũ: "Defined Strings: tên API thuộc bảng import, Ghidra không thấy mã nào tham chiếu các chuỗi này". Hiệu đính 13/12/2026 theo review TV1 trên PR #17. Câu cũ nói quá điều ảnh cho thấy: bảng trong ảnh không có cột tham chiếu. Việc ba chuỗi không được mã tham chiếu lấy từ `evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv` (cột `referenced_from_rva` trống). Đọc bảng import của PE (không đọc từ ảnh): CreateFileW ở RVA 0x29FA là tên trong mục Hint/Name của import KERNEL32.dll; WriteFile ở RVA 0x2A08 là tên trong mục Hint/Name của import KERNEL32.dll; CloseHandle ở RVA 0x2A14 là tên trong mục Hint/Name của import KERNEL32.dll. Ảnh không chụp lại.

![Defined Strings: có chuỗi CreateFileW, WriteFile, CloseHandle; bảng không có cột tham chiếu](images/B1-strings.png)

### B1-calls.png

Lời gọi API đi qua ô IAT do loader điền.

![Lời gọi API đi qua ô IAT do loader điền](images/B1-calls.png)

### B2-imports.png

Symbol Tree > Imports: có LoadLibraryW và GetProcAddress.

![Symbol Tree > Imports: có LoadLibraryW và GetProcAddress](images/B2-imports.png)

### B2-strings.png

Defined Strings: tên API xuất hiện rõ dưới dạng chuỗi.

![Defined Strings: tên API xuất hiện rõ dưới dạng chuỗi](images/B2-strings.png)

### B2-calls.png

Resolve động bằng TÊN RÕ, không có hash.

![Resolve động bằng TÊN RÕ, không có hash](images/B2-calls.png)
