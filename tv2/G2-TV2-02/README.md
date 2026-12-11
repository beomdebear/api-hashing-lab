# G2-TV2-02 — Đối chứng B3–B6

Trạng thái: **Bị chặn ở phần cụ thể**.

## Tài liệu trong thư mục này

- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới.

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G2/TV2/G2-TV2-02/`](../../evidence/G2/TV2/G2-TV2-02)
- [`samples/tv2_controls/`](../../samples/tv2_controls)
- [`evidence/G2/TV2/G2-TV2-02/control-signals.md`](../../evidence/G2/TV2/G2-TV2-02/control-signals.md)
- [`evidence/G2/TV2/G2-TV2-02/ghidra-headless/`](../../evidence/G2/TV2/G2-TV2-02/ghidra-headless)

## Còn thiếu

- Ảnh Ghidra từ GUI.
- Xác nhận cuối của TV4 cho TV2C-B3..B6. Manifest `quyen-week1` (`31e2d42`) có đủ bốn SHA-256 khớp và vẫn ghi trạng thái đề xuất.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G2-TV2-02.01 | Viết và build bốn mẫu đề xuất | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.02 | Phân tích bằng Ghidra và D0 | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.03 | Chụp ảnh Ghidra | Bị chặn ở phần cụ thể | Ảnh GUI Ghidra: cần người dùng chạy [`scripts/tv2-capture-gui.ps1`](../../scripts/tv2-capture-gui.ps1) (xem [`tv2/HUONG-DAN-CHUP-ANH.md`](../HUONG-DAN-CHUP-ANH.md)) |
| G2-TV2-02.04 | TV4 xác nhận mẫu | Đã kiểm tra, còn thiếu minh chứng nghiệm thu | TV4 cần xác nhận bốn mẫu đang ghi `proposed_control` |
