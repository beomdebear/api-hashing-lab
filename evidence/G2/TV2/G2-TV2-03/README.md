# Minh chứng G2-TV2-03

Nội dung: Static features, bàn giao D1 và khóa rule.

Trạng thái: **Hoàn thành và đã kiểm chứng**.

Tài liệu của task: `tv2/G2-TV2-03/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `detectors/tv2/tv2features.py`
- `schemas/tv2/static-features-1.0.schema.json`
- `tv2/G2-TV2-03/features.md`
- `tv2/G2-TV2-03/rule-changelog.md`
- `tv2/G2-TV2-03/D1-HANDOFF.md`
- `configs/tv2/locks/rule-lock-1.0.1.json`
- `configs/tv2/locks/lock-commits.json`
- `evidence/G2/TV2/G2-TV2-03/features-dev-summary.md`
- `evidence/G2/TV2/G2-TV2-03/missing-evidence-examples.md`
- `evidence/G2/TV2/G2-TV2-03/d1-input-dev/`
- `evidence/G2/TV2/G2-TV2-03/d1-input-test/`
- `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`
- `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`
- TV4 dùng định dạng `tv2-d1-static-input/1.0` và quy ước `null` của TV2 (`configs/tv4/d1-config.json`); bản freeze tuần 7 của TV4 trỏ tới lock 1.0.1 (`configs/tv4/experiment-freeze-week7.json`)

## Còn thiếu

- Không thiếu phần của TV2. Ghi chú cho nhóm: nhánh static bên trong D1 khác SR-R1 ở hai điểm, và 7/11 hash trong freeze của TV4 không khớp nội dung đã commit (xem `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`).

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
