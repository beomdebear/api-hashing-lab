# G1-TV2-02 — Phân tích B1/B2 bằng Ghidra

Trạng thái: **Hoàn thành và đã kiểm chứng**.

## Tài liệu trong thư mục này

- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới.

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G1/TV2/G1-TV2-02/`](../../evidence/G1/TV2/G1-TV2-02)
- [`evidence/G1/TV2/G1-TV2-02/b1-b2-comparison.md`](../../evidence/G1/TV2/G1-TV2-02/b1-b2-comparison.md)
- [`evidence/G1/TV2/G1-TV2-02/ghidra-headless/`](../../evidence/G1/TV2/G1-TV2-02/ghidra-headless)
- [`scripts/tv2-ghidra.ps1`](../../scripts/tv2-ghidra.ps1)
- [`scripts/ghidra/Tv2Export.java`](../../scripts/ghidra/Tv2Export.java)
- [`evidence/G1/TV2/G1-TV2-02/gui-images.md`](../../evidence/G1/TV2/G1-TV2-02/gui-images.md)

## Còn thiếu

- Không thiếu. Giới hạn: bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu lấy từ export headless ([`evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`](../../evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv)). Chú thích `B1-strings.png` đã hiệu đính ngày 13/12/2026 theo review TV1 trên PR #17; dải tiêu đề trong ảnh còn câu cũ, ảnh không chụp lại.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G1-TV2-02.01 | Build và định danh B1/B2 | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-02.02 | Phân tích headless | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-02.03 | Lập bảng B1/B2 | Hoàn thành và đã kiểm chứng | Không |
| G1-TV2-02.04 | Chụp ảnh GUI | Hoàn thành và đã kiểm chứng | Bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu dựa vào export headless |
