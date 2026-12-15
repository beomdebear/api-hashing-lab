# Dàn ý Slide thuyết trình đồ án D08 (12 Slide – `G3-TV4-03`)

| Slide | Tiêu đề | Người trình bày | Nội dung cốt lõi & minh chứng |
|---:|---|---|---|
| 1 | Trang bìa: Tái hiện và phát hiện API hashing trên Windows | TV4 | Tên đề tài, 4 thành viên, tuyên bố phạm vi an toàn (VM cô lập, không kết luận mã độc). |
| 2 | Bài toán & động cơ che giấu API | TV1 | So sánh gọi API tĩnh (IAT) vs resolve động theo tên vs API hashing; 6 nhóm API thường bị che giấu. |
| 3 | Kiến trúc hệ thống & quy tắc phòng lab | TV4 | Sơ đồ luồng `Build -> Static/VM Runner -> Collector -> D1 -> Evaluator`; cách ly `ground-truth.csv`. |
| 4 | Bộ mẫu 13 binary & cơ chế PoC | TV1 | `B1–B6`, `P1–P5` (DJB2, FNV-1a, CRC32, đổi seed, đổi thứ tự), `E1–E2`; tất cả ghi `D08 LAB MARKER`. |
| 5 | Phân tích tĩnh bằng Ghidra (`B1` vs `B2` vs `P1`) | TV2 | Ảnh decompile có chú thích vòng hash, phép so sánh, `GetProcAddress` và lời gọi gián tiếp. |
| 6 | Từ `D0` (dấu hiệu rời) đến chuỗi quan hệ `SR-R1` | TV2 | Vì sao thấy `GetProcAddress` + vòng hash rời chưa đủ; 6 mắt xích `export -> hash -> compare -> select -> resolve -> call`. |
| 7 | Quan sát lúc chạy & ánh xạ `module + RVA` | TV3 | Trace runtime, debugger `CreateFileW` (`kernel32.dll + 0x570B0`), giới hạn của Procmon đơn lẻ. |
| 8 | Tích hợp `D1` & 4 trạng thái kết luận | TV4 | Giao diện khớp theo `sha256`, quy tắc xử lý `null`, gộp đa số `>= 2/3` lượt, không quy `analysis_failed` thành negative. |
| 9 | Chia tập `dev`/`test`/`diagnostic` & mốc khóa Tuần 7 | TV4 | 5 `dev` / 6 `test` / 2 `diagnostic`, chống rò rỉ biến thể, tag khóa `v0.7-g2-freeze`. |
| 10 | Kết quả đánh giá trên tập `test` (6 mẫu) | TV4 | Bảng metric & biểu đồ `mode-comparison.svg`: `D0` (`F1=0.889, FPR=0.50`) vs `static-only` (`F1=1.000, FPR=0.00`); báo riêng `analysis_failed` ở `d1`/`dynamic-only`. |
| 11 | Phân tích lỗi (`B5`, `E1`/`E2`) & giới hạn | TV2 + TV4 | Vì sao `D0` FP trên `B5`; giới hạn mẫu nhỏ, compiler `/O2`, thiếu telemetry động cùng SHA-256. |
| 12 | Demo trực tiếp (10 phút) & Q&A | Cả nhóm | Chạy theo `docs/demo-script-10min.md`; chuẩn bị trả lời phản biện theo vai trò từng thành viên. |

