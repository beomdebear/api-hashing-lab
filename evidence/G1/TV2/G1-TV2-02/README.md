# Minh chứng G1-TV2-02

Nội dung: Phân tích B1/B2 bằng Ghidra.

Trạng thái: **Hoàn thành và đã kiểm chứng**.

Tài liệu của task: `tv2/G1-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `evidence/G1/TV2/G1-TV2-02/b1-b2-comparison.md`
- `evidence/G1/TV2/G1-TV2-02/ghidra-headless/`
- `scripts/tv2-ghidra.ps1`
- `scripts/ghidra/Tv2Export.java`
- `evidence/G1/TV2/G1-TV2-02/gui-images.md`

## Còn thiếu

- Không thiếu. Giới hạn: bảng Defined Strings trong ảnh không có cột tham chiếu; việc chuỗi tên API của B1 không được mã tham chiếu lấy từ export headless (`evidence/G1/TV2/G1-TV2-02/ghidra-headless/B1/strings.csv`). Chú thích `B1-strings.png` đã hiệu đính ngày 13/12/2026 theo review TV1 trên PR #17; dải tiêu đề trong ảnh còn câu cũ, ảnh không chụp lại.

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
