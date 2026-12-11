# Kịch bản Demo 10 phút & Kế hoạch video dự phòng (`G3-TV4-02`)

- **Tổng thời lượng:** 10 phút (có video dự phòng quay sẵn trên VM sạch phòng sự cố trình chiếu).
- **Điều phối:** TV4.

| Mốc thời gian | Thời lượng | Người trình bày | Nội dung & thao tác trực tiếp | Minh chứng / Lệnh |
|---|---:|---|---|---|
| 00:00 – 02:00 | 2 phút | TV1 | Giới thiệu tình huống, chạy `B1`, `B2`, `P1` trong VM cô lập (tắt mạng), chỉ ra cả 3 đều tạo cùng `D08 LAB MARKER` nhưng bảng Import của `P1` ẩn tên API ghi file. | `B1.exe`, `B2.exe`, `P1.exe`, `marker.txt` |
| 02:00 – 05:00 | 3 phút | TV2 + TV3 | Mở hồ sơ `P1` (`20261209-091442-620-P1-1`): TV2 chỉ chuỗi 6 bước trên Ghidra (`export -> hash -> compare -> select -> resolve -> call`); TV3 trình bày trace gọi `GetProcAddress` + `module + RVA`. | `python scripts/build_run_profile.py lookup ...`, ảnh Ghidra & x64dbg |
| 05:00 – 08:00 | 3 phút | TV4 | Chạy nhanh kiểm thử & trình bày bảng so sánh 4 chế độ (`d0`, `static-only`, `d1`, `dynamic-only`) trên tập `test` (`B5, B6, P2–P5`) và biểu đồ `mode-comparison.svg`. Nhấn mạnh cải thiện từ `D0` (`FPR=0.50`) sang chuỗi quan hệ (`FPR=0.00`). | `evidence/G3/TV4/G3-TV4-01/test-eval/metrics.json`, `mode-comparison.svg` |
| 08:00 – 10:00 | 2 phút | TV4 + TV2 | Trình bày 1 lỗi điển hình (**FP của `D0` trên `B5`**) và 1 giới hạn quan trọng (**`E2` dừng sớm / `analysis_failed` khi thiếu telemetry khớp SHA-256**), nhấn mạnh nguyên tắc không kết luận mã độc. | `evaluation/error-analysis.md`, `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md` |

## Kế hoạch video dự phòng
- Quay màn hình 1080p không tiếng ồn cho đúng 4 phân đoạn trên (tổng ≤ 10 phút), lưu ngoài Git (Google Drive/USB nộp kèm bộ bàn giao) và ghi SHA-256 file video vào `evidence/G3/TV4/G3-TV4-03/handover-minutes.md` sau khi quay xong.

