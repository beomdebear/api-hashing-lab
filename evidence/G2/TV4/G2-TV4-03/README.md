# G2-TV4-03 – Tổng hợp FP/FN tập dev và khóa cấu hình cuối Tuần 7

> Cập nhật G3 ngày 17/12/2026. Thư mục `dev-eval/` đã được chấm lại cùng test và diagnostic với dữ liệu x64dbg. Các thông tin tuần 7 và file freeze bên dưới là mốc lịch sử. Xem [bản G3](../../../G3/TV4/G3-TV4-01/README.md) để tái lập kết quả hiện tại.

- **Người làm:** TV4
- **Tuần:** 7 (`G2-TV4-03`)
- **Công cụ / phiên bản:** Python `3.12.6` (standard library)
- **Người kiểm tra chéo:** TV3
- **Trạng thái:** Đã chạy đánh giá thực tế 4 chế độ (`d0`, `d1`, `static-only`, `dynamic-only`) trên 5 mẫu `dev`, tổng hợp FP/FN, lập bảng lỗi còn biết (`KI-01`–`KI-04`) và xuất bộ khóa cấu hình + danh sách SHA-256 trước khi mở tập `test`.

## Đường dẫn minh chứng

- Cấu hình khóa chính thức: `configs/tv4/experiment-freeze-week7.json`
- Danh sách SHA-256 toàn bộ tệp khóa và 13 binary: `evidence/G2/TV4/G2-TV4-03/sha256-freeze-list.txt`
- Biên bản khóa cuối Tuần 7: `evidence/G2/TV4/G2-TV4-03/freeze-minutes.md`
- Tổng hợp FP/FN tập `dev` và bảng lỗi còn biết: `evidence/G2/TV4/G2-TV4-03/dev-fp-fn-and-known-issues.md`
- Kết quả chấm tập `dev`:
  - `evidence/G2/TV4/G2-TV4-03/dev-eval/predictions-dev.csv`
  - `evidence/G2/TV4/G2-TV4-03/dev-eval/metrics.json`
  - `evidence/G2/TV4/G2-TV4-03/dev-eval/per-sample.csv`

