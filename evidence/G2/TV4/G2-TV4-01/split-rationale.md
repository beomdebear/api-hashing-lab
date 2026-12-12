# Lý do chia tập phát triển / tập test (`G2-TV4-01`)

Tập mẫu chính thức gồm **13 binary** thuộc bộ chung Phương án A (build `20261118-094956`), định nghĩa tại `evaluation/split.json` và khớp quyết định nhóm ngày 07/12/2026.

## 1. Phân bổ 3 tập

| Tập | Số mẫu | Danh sách mẫu | Mục đích |
|---|---:|---|---|
| `dev` | 5 | `B1`, `B2`, `B3`, `B4`, `P1` | Xây dựng và tinh chỉnh rule của D1; phân tích FP/FN trước mốc khóa tuần 7. |
| `test` | 6 | `B5`, `B6`, `P2`, `P3`, `P4`, `P5` | Đánh giá tổng quát hóa sau khi khóa D0/D1, collector và evaluator. Không dùng để chỉnh rule. |
| `diagnostic` | 2 | `E1`, `E2` | Đánh giá riêng cơ chế xử lý lỗi và giới hạn quan sát động (có resolver nhưng không ghi marker). |

## 2. Nguyên tắc chống rò rỉ dữ liệu (data leakage)

1. **Không chia ngẫu nhiên các bản build gần giống nhau:** Toàn bộ 4 biến thể thuật toán/seed/thứ tự (`P2` FNV-1a, `P3` CRC32, `P4` đổi seed, `P5` đổi thứ tự) được giữ nguyên ở `test`; `dev` chỉ chứa mẫu nền `P1` (DJB2). Nhờ đó kết quả trên `test` phản ánh đúng khả năng tổng quát hóa sang thuật toán và hằng số chưa từng thấy.
2. **Giữ các mẫu đối chứng khó ở `test`:** `B5` (hash dữ liệu + resolve theo tên ở hai phần tách biệt) và `B6` (duyệt export table + so sánh chuỗi trực tiếp không hash) được giữ lại ở `test` để kiểm tra detector có nối nhầm dấu hiệu rời rạc thành FP hay không.
3. **Tách riêng `diagnostic`:** `E1`/`E2` có cơ chế API hashing trong mã nguồn nhưng không hoàn tất đường thực thi marker (`target_behavior_reached = false`), nên báo cáo riêng để không làm méo Precision/Recall trên mẫu thực thi hoàn chỉnh.
4. **Cách ly nhãn:** Chỉ `evaluation/evaluate.py` được phép đọc `evaluation/ground-truth.csv`; mọi bộ phát hiện (`D0`, `D1`, `static-only`, `dynamic-only`) chỉ nhận binary/features và `sha256`.

