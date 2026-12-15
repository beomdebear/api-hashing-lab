# Minh chứng G2-TV2-02

Nội dung: Đối chứng B3–B6.

Trạng thái: **Đã kiểm tra, còn thiếu minh chứng nghiệm thu**.

Tài liệu của task: `tv2/G2-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `samples/tv2_controls/`
- `evidence/G2/TV2/G2-TV2-02/control-signals.md`
- `evidence/G2/TV2/G2-TV2-02/ghidra-headless/`
- `evidence/G2/TV2/G2-TV2-02/gui-images.md`

## Còn thiếu

- Xác nhận cuối của TV4 cho TV2C-B3..B6: `evaluation/ground-truth.csv` ghi nhãn `approved` cho bốn mẫu, nhưng `evaluation/manifest.csv` vẫn ghi `record_status=proposed_control`. Kiểm lại ngày 15/12/2026: `dev` và bốn nhánh TV4 (`quyen-g2`, `quyen-g3`, `quyen-week3`, `quyen-ui`) đều còn `proposed_control` cho bốn mẫu. Câu hỏi gửi TV4 đã soạn (`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`, mục 1), chưa gửi.

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
