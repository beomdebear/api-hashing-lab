# Minh chứng G2-TV2-02

Nội dung: Đối chứng B3–B6.

Trạng thái: **Hoàn thành và đã kiểm chứng**.

Tài liệu của task: `tv2/G2-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `samples/tv2_controls/`
- `evidence/G2/TV2/G2-TV2-02/control-signals.md`
- `evidence/G2/TV2/G2-TV2-02/ghidra-headless/`
- `evidence/G2/TV2/G2-TV2-02/gui-images.md`

## Còn thiếu

- Không thiếu phần của TV2. Ngày 18/12/2026 TV4 báo B3–B6 đã chuyển sang `accepted_control` (`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`); `5db1504:evaluation/manifest.csv` ở PR #22 ghi `accepted_control` ở 4/4 mẫu, SHA-256 trùng manifest TV2 4/4. PR #22 chưa vào `dev`, nên `evaluation/manifest.csv` trong `dev` và `TV2` vẫn ghi `proposed_control` đến khi PR này merge.

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
