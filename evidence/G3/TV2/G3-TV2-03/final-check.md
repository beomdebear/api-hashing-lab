# Kiểm tra cuối phần TV2

Thời điểm: 2026-12-12T07:55:20+07:00. Sinh bởi `detectors/tv2/tv2linkcheck.py`.

| Mục | Kết quả |
|---|---|
| Tài liệu đã quét | 50 |
| Liên kết nội bộ đã kiểm | 178 |
| Đường dẫn trong mã đã kiểm | 511 |
| Run phiên bản hiện tại | `R-20261211T135522Z-dev-1.0.1-tv4split`, `R-20261211T135522Z-test-1.0.1-tv4split`, `R-20261211T135524Z-diagnostic-1.0.1-tv4split`, `R-20261118T031328Z-probe-1.0.1` |
| Lock hiện tại | `configs/tv2/locks/rule-lock-1.0.1.json` |
| Commit khóa | `1befa67` chứa đúng các tệp của lock |
| Ảnh GUI đã có | 22 |
| Ảnh GUI còn thiếu | 0 |
| Lỗi liên kết hoặc phiên bản | 0 |

## Checklist

- [x] Code, config, schema, manifest và nhãn đề xuất khớp lock 1.0.1.
- [x] Mọi run hiện tại dùng đúng code, config và được báo cáo nêu.
- [x] Liên kết và đường dẫn trong tài liệu TV2 tồn tại.
- [x] Đủ ảnh GUI theo danh sách chụp.
- [x] Có commit chứa đúng các tệp của lock.
- [x] TV1 phản hồi review và đồng ý checklist (`evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md`); TV2 đã chốt R9 (`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`).
- [x] TV4 công bố nhãn và split chính thức (`evaluation/ground-truth.csv`, `evaluation/split.json`); kết quả TV2 theo split này ở `evidence/G3/TV2/G3-TV2-01/official-split-results.md`.
- [ ] TV4 xác nhận bốn mẫu đối chứng TV2C-B3..B6: `evaluation/manifest.csv` vẫn ghi `proposed_control`.
- [ ] Có bảng D0/D1 thực đo.

## Lỗi đã sửa trong phiên

- Extractor 1.0.0 dừng vì số dịch âm; sửa ở 1.0.1 và thêm test.
- Lỗi nội bộ của extractor từng có thể dừng cả lượt chạy; nay trả `analysis_error`.
- Bảng B1/B2 ban đầu chưa phân biệt chuỗi của bảng import với chuỗi được mã tham chiếu; đã sửa.
- Kết luận về GCC và `/O2` ban đầu chưa đủ căn cứ; đã kiểm bằng symbol và sự kiện phân tích.
- Script Ghidra ban đầu dùng API chuỗi cũ, xem `INT3` là lời gọi gián tiếp và không nhập lại được sau lần lỗi; đã sửa.
- Script chụp GUI dừng hai lần ngày 11/12/2026: tìm lớp Ghidra trước khi nạp jar (`AppInfo is not found`), rồi truyền kích thước số thực vào `setSize` (`setSize(int,JDouble)`); đã sửa.

## Còn tồn đọng

- Hai probe GCC vượt ngân sách phân tích; chưa sửa để giữ nguyên phiên bản đã đánh giá.
