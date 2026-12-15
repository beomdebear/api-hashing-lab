# G2-TV2-02 — Đối chứng B3–B6

Trạng thái: **Đã kiểm tra, còn thiếu minh chứng nghiệm thu**.

## Tài liệu trong thư mục này

- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới.

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G2/TV2/G2-TV2-02/`](../../evidence/G2/TV2/G2-TV2-02)
- [`samples/tv2_controls/`](../../samples/tv2_controls)
- [`evidence/G2/TV2/G2-TV2-02/control-signals.md`](../../evidence/G2/TV2/G2-TV2-02/control-signals.md)
- [`evidence/G2/TV2/G2-TV2-02/ghidra-headless/`](../../evidence/G2/TV2/G2-TV2-02/ghidra-headless)
- [`evidence/G2/TV2/G2-TV2-02/gui-images.md`](../../evidence/G2/TV2/G2-TV2-02/gui-images.md)

## Còn thiếu

- Xác nhận cuối của TV4 cho TV2C-B3..B6: `evaluation/ground-truth.csv` ghi nhãn `approved` cho bốn mẫu, nhưng `evaluation/manifest.csv` vẫn ghi `record_status=proposed_control`. Kiểm lại ngày 15/12/2026: `dev` và bốn nhánh TV4 (`quyen-g2`, `quyen-g3`, `quyen-week3`, `quyen-ui`) đều còn `proposed_control` cho bốn mẫu. Câu hỏi gửi TV4 đã soạn ([`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`](../G3-TV2-03/tin-gui-tv4-2026-12-15.md), mục 1), chưa gửi.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G2-TV2-02.01 | Viết và build bốn mẫu đề xuất | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.02 | Phân tích bằng Ghidra và D0 | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.03 | Chụp ảnh Ghidra | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.04 | TV4 xác nhận mẫu | Đã kiểm tra, còn thiếu minh chứng nghiệm thu | Nhãn ghi `approved` nhưng manifest vẫn ghi `proposed_control`; cần TV4 nói rõ đã nhận bốn mẫu làm đối chứng chính thức |
