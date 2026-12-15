# Minh chứng G3-TV2-02

Nội dung: Báo cáo static detector.

Trạng thái: **Bị chặn ở phần cụ thể**.

Tài liệu của task: `tv2/G3-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `tv2/G3-TV2-02/static-detector-report.md` (mục 8 có hai ảnh GUI chú thích: chuỗi P1 và FP của D0 trên TV2C-B5)

## Còn thiếu

- Bảng D0/D1 thực đo: D1 của TV4 đã chạy nhưng 13/13 mẫu `analysis_failed`. Telemetry lifecycle của TV3 đã khớp 13/13 SHA-256 bộ chung (PR #7 và PR #8 đã vào `dev` và `TV2`), nhưng API-resolution còn `not_measured`, nên D1 chạy thử vẫn `analysis_failed` (mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`). Kiểm lại ngày 15/12/2026: bảng 39 lượt `historical-runs.csv` trong PR #18 của TV3 (nhánh `tv3/g3-evidence`, chưa merge, không có trong cây) cũng ghi `not_measured`; D1 bản mới nhất ở PR #16 của TV4 (`537a497`, chưa merge) vẫn trả `analysis_failed` với tín hiệu `api_resolution_not_measured_or_invalid` khi gặp giá trị này. Tin nhờ TV3 đo API-resolution đã soạn (`tv2/G3-TV2-03/tin-gui-tv3-2026-12-15.md`, mục 1) và tin nhờ TV4 chạy lại D1 (`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`, mục 2), chưa gửi.

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
