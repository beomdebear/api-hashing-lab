# Việc cần người dùng thực hiện

## 1. Chụp ảnh từ giao diện Ghidra

> **Trạng thái 12/12/2026: đã xong, không cần chạy lại.** `application.log` của Ghidra ghi hai phiên sáng 12/12/2026: phiên 07:30 chỉ mở P1, phiên 07:32 mở lần lượt bảy mẫu. Ảnh hiện có là của phiên 07:32 (giờ lưu 07:32:52–07:34:17), `gui-capture-result.json` ghi `exit 0` và 22 ảnh. TV2 đã mở cả 22 ảnh và so với phiếu ở Phần 7 của bản Word: đúng mẫu và SHA-256, đúng địa chỉ, có dòng `[TV2]` của riêng ảnh đó, Decompiler hiện đúng hàm. Điều đọc được trong từng ảnh ghi ở `gui-images.md` của mỗi thư mục minh chứng, ví dụ [G1-TV2-03](../evidence/G1/TV2/G1-TV2-03/gui-images.md). Project gốc không bị sửa. Hai giới hạn: bảng Defined Strings không có cột tham chiếu (việc chuỗi của B1 không được mã tham chiếu vẫn dựa vào export headless), và ảnh `P1-4-pointer-use.png` không chứa lời gọi resolver `0x1509`.
>
> Phần dưới giữ lại để chụp lại khi cần.

**Task từng thiếu ảnh:** G1-TV2-02, G1-TV2-03, G2-TV2-01, G2-TV2-02, G3-TV2-01, và ảnh chú thích cho G3-TV2-02.

**Vì sao AI chưa tự làm được:** lệnh mở giao diện Ghidra bị chế độ kiểm soát quyền của Claude Code từ chối. Ngoài ra Ghidra hiển thị thỏa thuận người dùng ở lần mở GUI đầu tiên, và việc đồng ý nên do bạn quyết định.

**Đã thử:** chạy headless thành công cho 13 mẫu. Một lần khởi chạy GUI tự động bị từ chối trước khi Ghidra mở, nên AI không thử lại bằng đường khác.

**Đã chuẩn bị:** project Ghidra đã phân tích, script mở đúng từng binary, tự thêm chú thích `[TV2]`, chụp ảnh và ghi vào đúng thư mục.

> Lần chạy thật đầu tiên (11/12/2026, `-Only P1`) dừng ngay khi khởi động: `TypeError: Class ghidra.framework.main.AppInfo is not found`, `finished: exit=1 images=0`. Nguyên nhân: script tìm lớp Ghidra ngay khi JVM vừa chạy, trước khi `GhidraLauncher.initializeGhidraEnvironment()` nạp các jar. Đã sửa cùng ngày: chờ lớp nạp xong; thay `DecompilerProvider.isBusy()` (package-private) bằng `getController().isDecompiling()` và `getFunction()`; lấy `JTree` bằng cách duyệt component thay cho `GTree.getJTree()` (protected); chờ bảng Defined Strings ngừng tăng số dòng. Một probe headless (không mở cửa sổ) tái hiện đúng lỗi trước khi nạp jar và xác nhận mọi lớp, phương thức mới gọi được từ Python.
>
> Lần chạy thứ hai (cùng ngày) qua được bước nạp lớp, mở project và mở P1 trong CodeBrowser, rồi dừng ở ảnh Imports: `No matching overloads found for java.awt.Component.setSize(int,JDouble)`, `images=0`. Nguyên nhân: pyghidra biến hàm get thành thuộc tính, nên `size.height` gọi `Dimension.getHeight()` và trả số thực. Đã ép kiểu `int` ở cây Imports và ở phần đầu bảng Defined Strings (chỗ này sẽ lỗi tương tự với B1/B2). Probe headless tái hiện đúng lỗi; chạy `Capture.strings()` và `Capture.save()` thật với cửa sổ giả 79 dòng cho ra ảnh đủ dòng và dải tiêu đề đúng. **Chưa có lần chạy GUI nào ra ảnh.**

Bản Word chi tiết từng bước, kèm bảng kiểm cho từng ảnh, bảng xử lý lỗi và cách chụp tay: [HUONG-DAN-CHUP-ANH.docx](HUONG-DAN-CHUP-ANH.docx). Bản 2 (11/12/2026, 23 trang) thêm diễn biến màn hình khi chạy script, một phiếu cho mỗi ảnh (lưu vào đâu, mở gì, Go To địa chỉ nào, chữ `[TV2]` ở từng địa chỉ, lệnh máy và mã Decompiler phải thấy), cách chụp tay từng thao tác và phiếu ghi nhận kết quả.

Ngày 11/12/2026 đã sửa `scripts/ghidra/tv2_gui_capture.py`: ảnh Defined Strings vẽ tối đa 150 dòng thay vì 60. Theo bản export headless, B2 có 79 chuỗi và ba chuỗi `CreateFileW`, `WriteFile`, `CloseHandle` mà ảnh `B2-strings.png` cần chỉ ra nằm ở dòng 69–71, nên bản cũ sẽ cắt mất chúng.

Ngày 07/12/2026 đã sửa `scripts/ghidra/tv2_gui_capture.py`: mỗi ảnh chỉ gắn chú thích `[TV2]` của chính nó rồi xóa sau khi chụp. Bản cũ gắn mọi chú thích của một mẫu cùng lúc, nên ở P1 các địa chỉ `0x1026`, `0x1032`, `0x15B1` sẽ mang chữ của ảnh D0 thay vì của ảnh G1-TV2-03.

### Các bước, trên máy hiện tại (host), không cần VM

Script chỉ đọc project đã phân tích. Nó không chạy binary mẫu.

1. Mở PowerShell tại `D:\Study\HK5\Malware\api-hashing-lab`.
2. Thử trước với P1:

   ```powershell
   pwsh -NoProfile -ExecutionPolicy Bypass -File scripts\tv2-capture-gui.ps1 -Only P1
   ```

3. Nếu Ghidra hiện **User Agreement**, hãy đọc và tự chọn. Nếu không đồng ý, script sẽ không tiếp tục.
4. Để yên cửa sổ Ghidra đến khi PowerShell in `finished: exit=0`. Không đóng hoặc thao tác trong cửa sổ.
5. Mở ảnh trong `evidence\G1\TV2\G1-TV2-03\images\`. Ảnh đúng có dải tiêu đề ghi `P1.exe`, SHA-256 bắt đầu bằng `0277D53B`, và thấy Listing cùng Decompiler.
6. Nếu ảnh đạt, chạy toàn bộ:

   ```powershell
   pwsh -NoProfile -ExecutionPolicy Bypass -File scripts\tv2-capture-gui.ps1
   ```

### Kết quả mong đợi

| Thư mục | Tệp |
|---|---|
| `evidence/G1/TV2/G1-TV2-02/images/` | `B1-imports.png`, `B1-strings.png`, `B1-calls.png`, `B2-imports.png`, `B2-strings.png`, `B2-calls.png` |
| `evidence/G1/TV2/G1-TV2-03/images/` | `P1-1-hash-loop.png`, `P1-2-export-hash-compare.png`, `P1-3-resolve.png`, `P1-4-pointer-use.png` |
| `evidence/G2/TV2/G2-TV2-01/images/` | `P1-D0-C1-imports.png`, `P1-D0-C2-hash-loop.png`, `P1-D0-C3-indirect-call.png` |
| `evidence/G2/TV2/G2-TV2-02/images/` | `B3-name-table.png`, `B4-data-hash.png`, `B4-static-imports.png`, `B6-export-strcmp.png`, `B6-resolve.png` |
| `evidence/G3/TV2/G3-TV2-01/images/` | `B5-FP-D0-C1-imports.png`, `B5-FP-D0-C2-hash-loop.png`, `B5-FP-D0-resolve-by-name.png`, `B5-FP-D0-C3-indirect-call.png` |

Danh sách đã chụp nằm ở `artifacts/ghidra/20261118-094956/gui-capture-result.json`.

### Dấu hiệu lỗi

- PowerShell báo `Capture failed`, ảnh trống, hoặc chạy quá 40 phút.
- Khi đó hãy gửi lại toàn bộ chữ trong cửa sổ PowerShell.

### Nếu muốn chụp tay

Mở `artifacts\tools\ghidra_12.2_PUBLIC\ghidraRun.bat`, chọn JDK trong `artifacts\tools\jdk-25.0.5+8` nếu được hỏi, mở `artifacts\ghidra\20261118-094956\projects\TV2.gpr`, rồi đi tới các RVA trong `evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`. Đặt ảnh đúng tên ở bảng trên.

### Gửi lại cho AI

Chỉ cần nói "đã chụp xong", kèm lỗi nếu có. AI sẽ kiểm tra ảnh, cập nhật báo cáo và chạy lại kiểm tra cuối.

## 2. Xác nhận từ nhóm

| Người | Cần xác nhận | Tài liệu gửi |
|---|---|---|
| TV1 | Không còn việc chờ. TV1 đã xác nhận danh sách dấu hiệu, binary và commit chốt (`evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md`). TV2 đã đóng R9 và phê duyệt G1-TV1-02, G1-TV1-03 (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`) | `tv2/G3-TV2-03/tv1-review.md` |
| TV4 | Bốn mẫu TV2C-B3..B6 là đối chứng chính thức (`evaluation/manifest.csv` còn ghi `proposed_control`); giải thích 7/11 hash trong freeze tuần 7 không khớp nội dung đã commit; chạy lại D1 với `d1-input-dev/`, `d1-input-test/`, `d1-input-diagnostic/` khi có telemetry | `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`, `evidence/G3/TV2/G3-TV2-01/official-split-results.md` |
| TV3 | Telemetry trên đúng 13 SHA-256 của build `20261118-094956`; bảng hiện có trùng 0 SHA-256 | Mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md` |

Nhãn, split, định dạng đầu vào D1 và cách xử lý `null` đã được TV4 chốt ngày 11/12/2026; TV2 đã chạy lại theo split chính thức mà không ghi đè kết quả cũ. Gửi lại phản hồi hoặc đường dẫn kết quả. Nếu nhãn hay split đổi tiếp, AI sẽ tạo manifest và lượt chạy mới.
