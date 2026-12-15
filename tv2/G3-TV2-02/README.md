# G3-TV2-02 — Báo cáo static detector

Trạng thái: **Bị chặn ở phần cụ thể**.

## Tài liệu trong thư mục này

- [static-detector-report.md](static-detector-report.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G3/TV2/G3-TV2-02/`](../../evidence/G3/TV2/G3-TV2-02)

## Còn thiếu

- Bảng D0/D1 thực đo: D1 của TV4 đã chạy nhưng 13/13 mẫu `analysis_failed`. Telemetry lifecycle của TV3 đã khớp 13/13 SHA-256 bộ chung (PR #7 và PR #8 đã vào `dev` và `TV2`), nhưng API-resolution còn `not_measured`, nên D1 chạy thử vẫn `analysis_failed` (mục 5 của [`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`](../../evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md)). Kiểm lại ngày 15/12/2026: bảng 39 lượt `historical-runs.csv` trong PR #18 của TV3 (nhánh `tv3/g3-evidence`, chưa merge, không có trong cây) cũng ghi `not_measured`; D1 bản mới nhất ở PR #16 của TV4 (`537a497`, chưa merge) vẫn trả `analysis_failed` với tín hiệu `api_resolution_not_measured_or_invalid` khi gặp giá trị này. Tin nhờ TV3 đo API-resolution đã soạn ([`tv2/G3-TV2-03/tin-gui-tv3-2026-12-15.md`](../G3-TV2-03/tin-gui-tv3-2026-12-15.md), mục 1) và tin nhờ TV4 chạy lại D1 ([`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`](../G3-TV2-03/tin-gui-tv4-2026-12-15.md), mục 2), chưa gửi.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G3-TV2-02.01 | Viết báo cáo từ số liệu đo | Hoàn thành và đã kiểm chứng | Không |
| G3-TV2-02.02 | Bảng D0/D1 | Bị chặn ở phần cụ thể | Kết quả D1 có kết luận: cần telemetry API-resolution của TV3 trên 13 SHA-256 bộ chung (lifecycle đã có), PR #16 (D1) của TV4 vào `dev`, rồi TV4 chạy lại D1 với `d1-input-*` |
