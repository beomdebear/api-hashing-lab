# G3-TV2-02 — Báo cáo static detector

Trạng thái: **Bị chặn ở phần cụ thể**.

## Tài liệu trong thư mục này

- [static-detector-report.md](static-detector-report.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G3/TV2/G3-TV2-02/`](../../evidence/G3/TV2/G3-TV2-02)

## Còn thiếu

- Bảng D0/D1 thực đo: D1 của TV4 đã chạy nhưng 13/13 mẫu `analysis_failed`, vì telemetry TV3 chưa có SHA-256 nào trùng bộ chung ([`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`](../../evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md)).

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G3-TV2-02.01 | Viết báo cáo từ số liệu đo | Hoàn thành và đã kiểm chứng | Không |
| G3-TV2-02.02 | Bảng D0/D1 | Bị chặn ở phần cụ thể | Kết quả D1 có kết luận: cần telemetry TV3 trên SHA-256 bộ chung, rồi TV4 chạy lại D1 với `d1-input-*` |
