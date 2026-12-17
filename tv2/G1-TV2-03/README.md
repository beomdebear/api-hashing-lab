# G1-TV2-03 — Chuỗi bằng chứng API hashing trong P1

Trạng thái: **Hoàn thành và đã kiểm chứng**.

## Tài liệu trong thư mục này

- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới.

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G1/TV2/G1-TV2-03/`](../../evidence/G1/TV2/G1-TV2-03)
- [`evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`](../../evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md)
- [`evidence/G1/TV2/G1-TV2-03/p1-decompile-annotated.md`](../../evidence/G1/TV2/G1-TV2-03/p1-decompile-annotated.md)
- [`evidence/G1/TV2/G1-TV2-03/ghidra-headless/`](../../evidence/G1/TV2/G1-TV2-03/ghidra-headless)
- [`evidence/G1/TV2/G1-TV2-03/gui-images.md`](../../evidence/G1/TV2/G1-TV2-03/gui-images.md)

## Còn thiếu

- Không thiếu. Giới hạn: ảnh `P1-4-pointer-use.png` không chứa lời gọi resolver `0x1509`; quan hệ resolver → con trỏ được dùng ở `0x15B1` lấy từ [`evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md`](../../evidence/G1/TV2/G1-TV2-03/p1-evidence-chain.md).

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G1-TV2-03.01 | Truy chuỗi trên một binary P1 | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-03.02 | Đối chiếu bằng Ghidra | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-03.03 | Chụp ảnh decompile chú thích | Hoàn thành và đã kiểm chứng | Ảnh P1-4 không có lời gọi resolver `0x1509` trong khung nhìn; quan hệ resolver → con trỏ nằm trong `p1-evidence-chain.md` |
