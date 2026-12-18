# G2-TV2-02 — Đối chứng B3–B6

Trạng thái: **Hoàn thành và đã kiểm chứng**.

## Tài liệu trong thư mục này

- Task này không có tài liệu riêng. Sản phẩm nằm ở phần dưới.

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G2/TV2/G2-TV2-02/`](../../evidence/G2/TV2/G2-TV2-02)
- [`samples/tv2_controls/`](../../samples/tv2_controls)
- [`evidence/G2/TV2/G2-TV2-02/control-signals.md`](../../evidence/G2/TV2/G2-TV2-02/control-signals.md)
- [`evidence/G2/TV2/G2-TV2-02/ghidra-headless/`](../../evidence/G2/TV2/G2-TV2-02/ghidra-headless)
- [`evidence/G2/TV2/G2-TV2-02/gui-images.md`](../../evidence/G2/TV2/G2-TV2-02/gui-images.md)

## Còn thiếu

- Không thiếu phần của TV2. Ngày 18/12/2026 TV4 báo B3–B6 đã chuyển sang `accepted_control` ([`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`](../../evidence/TV2-shared/team/2026-12-18-tv4-pr22.md)); `5db1504:evaluation/manifest.csv` ở PR #22 ghi `accepted_control` ở 4/4 mẫu, SHA-256 trùng manifest TV2 4/4. PR #22 chưa vào `dev`, nên `evaluation/manifest.csv` trong `dev` và `TV2` vẫn ghi `proposed_control` đến khi PR này merge.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G2-TV2-02.01 | Viết và build bốn mẫu đề xuất | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.02 | Phân tích bằng Ghidra và D0 | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.03 | Chụp ảnh Ghidra | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-02.04 | TV4 xác nhận mẫu | Hoàn thành và đã kiểm chứng | Không. Manifest trong `dev` còn ghi `proposed_control` đến khi PR #22 merge |
