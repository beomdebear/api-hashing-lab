# G1-TV2-01 — Cơ chế PE, imports, exports và địa chỉ hàm

Trạng thái: **Hoàn thành và đã kiểm chứng**.

## Tài liệu trong thư mục này

- [images/pe-mechanism.png](images/pe-mechanism.png)
- [pe-notes.md](pe-notes.md)
- [static-checklist.md](static-checklist.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G1/TV2/G1-TV2-01/`](../../evidence/G1/TV2/G1-TV2-01)
- TV1 đồng ý 12 dấu hiệu: [`evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md`](../../evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md) (`d63711f`); TV1 xác nhận lại trong review PR #17 ngày 12/12/2026 ([`evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`](../../evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md))

## Còn thiếu

- Không thiếu phần của TV2. Giới hạn: TV1 đồng ý trong phạm vi tài liệu TV2 và khớp SHA-256, chưa disassemble độc lập (xem [`tv2/G3-TV2-03/tv1-review.md`](../G3-TV2-03/tv1-review.md)).

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G1-TV2-01.01 | Vẽ sơ đồ cơ chế | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-01.02 | Viết ghi chú PE | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-01.03 | Lập static-checklist | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-01.04 | Thống nhất dấu hiệu với TV1 | Hoàn thành và đã kiểm chứng | TV1 dựa trên tài liệu TV2, không disassemble độc lập; câu "E1/E2 thuộc test" theo split đề xuất cũ, split TV4 xếp vào diagnostic |
