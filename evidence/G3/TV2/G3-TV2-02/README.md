# Minh chứng G3-TV2-02

Nội dung: Báo cáo static detector.

Trạng thái: **Bị chặn ở phần cụ thể**.

Tài liệu của task: `tv2/G3-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `tv2/G3-TV2-02/static-detector-report.md` (mục 8 có hai ảnh GUI chú thích: chuỗi P1 và FP của D0 trên TV2C-B5)

## Còn thiếu

- Bảng D0/D1 thực đo: D1 của TV4 đã chạy nhưng 13/13 mẫu `analysis_failed`. Telemetry lifecycle của TV3 đã khớp 13/13 SHA-256 bộ chung (PR #7 đã vào `dev` và `TV2`; PR #8 còn mở), nhưng API-resolution còn `not_measured`, nên D1 chạy thử vẫn `analysis_failed` (mục 5 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`).

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
