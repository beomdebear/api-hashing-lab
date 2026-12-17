# Dàn ý 12 slide · Đồ án D08

| Slide | Người | Thông điệp | Minh chứng trình chiếu |
|---:|---|---|---|
| 1 | TV4 | Phát hiện API hashing trên Windows x64 | Đề tài, thành viên, giới hạn phòng lab |
| 2 | TV1 | Cùng marker, ba cơ chế gọi khác nhau | B1, B2, P1 trong batch R9 `20261211-203259-830` |
| 3 | TV4 | Từ binary đến kết quả chấm | Luồng phân tích tĩnh, collector, D1, evaluator. Tách nhãn khỏi detector |
| 4 | TV1 | 13 mẫu trong một bộ build | Sáu đối chứng, năm biến thể, hai mẫu diagnostic không tạo marker |
| 5 | TV2 | Dấu hiệu rời có thể gây báo nhầm | Ảnh Ghidra P1 và B5 trong báo cáo |
| 6 | TV2 | SR-R1 có năm quan hệ bắt buộc | `export → hash → compare → select → resolve`. P1 có thêm bước dùng con trỏ |
| 7 | TV3 | Hai nguồn quan sát lúc chạy | 39 Procmon và 39 x64dbg. 27 lượt có liên kết, 12 lượt không quan sát thấy |
| 8 | TV4 | D1 v1.3.0 dùng bằng chứng tĩnh và động | Ghép SHA, tối thiểu hai lượt hợp lệ, bốn trạng thái. Phân biệt thiếu phép đo với kết quả âm |
| 9 | TV4 | Dev 5, test 6, diagnostic 2 | TV2 lock `1befa67`, test 11/12, hoàn thiện D1 ngày 13–15/12, chấm lại 17/12 |
| 10 | TV4 | Cả bốn chế độ chấm đủ sáu mẫu test | [Biểu đồ](../evidence/G3/TV4/G3-TV4-01/mode-comparison.svg). F1 của D0 là 0.889, SR-R1 và D1 là 1, dynamic-only là 0 |
| 11 | TV2 và TV4 | Giới hạn suy rộng | FP của D0 là 1/2 mẫu âm. E1/E2 là FN của dynamic-only. MSVC `/O2` vẫn xác minh được P1, P3. Hai probe GCC `-O2` trả `partial` do hết ngân sách |
| 12 | Cả nhóm | Demo và hỏi đáp | [Kịch bản 10 phút](demo-script-10min.md). Dữ liệu động bổ sung giải thích, chưa cải thiện F1 so với SR-R1 |
