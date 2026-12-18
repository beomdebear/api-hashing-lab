# G2-TV2-03 — Static features, bàn giao D1 và khóa rule

Trạng thái: **Hoàn thành và đã kiểm chứng**.

## Tài liệu trong thư mục này

- [D1-HANDOFF.md](D1-HANDOFF.md)
- [features.md](features.md)
- [rule-changelog.md](rule-changelog.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G2/TV2/G2-TV2-03/`](../../evidence/G2/TV2/G2-TV2-03)
- [`detectors/tv2/tv2features.py`](../../detectors/tv2/tv2features.py)
- [`schemas/tv2/static-features-1.0.schema.json`](../../schemas/tv2/static-features-1.0.schema.json)
- [`configs/tv2/locks/rule-lock-1.0.1.json`](../../configs/tv2/locks/rule-lock-1.0.1.json)
- [`configs/tv2/locks/lock-commits.json`](../../configs/tv2/locks/lock-commits.json)
- [`evidence/G2/TV2/G2-TV2-03/features-dev-summary.md`](../../evidence/G2/TV2/G2-TV2-03/features-dev-summary.md)
- [`evidence/G2/TV2/G2-TV2-03/missing-evidence-examples.md`](../../evidence/G2/TV2/G2-TV2-03/missing-evidence-examples.md)
- [`evidence/G2/TV2/G2-TV2-03/d1-input-dev/`](../../evidence/G2/TV2/G2-TV2-03/d1-input-dev)
- [`evidence/G2/TV2/G2-TV2-03/d1-input-test/`](../../evidence/G2/TV2/G2-TV2-03/d1-input-test)
- [`evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`](../../evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic)
- [`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`](../../evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md)
- TV4 dùng định dạng `tv2-d1-static-input/1.0` và quy ước `null` của TV2 ([`configs/tv4/d1-config.json`](../../configs/tv4/d1-config.json)); bản freeze tuần 7 của TV4 trỏ tới lock 1.0.1 ([`configs/tv4/experiment-freeze-week7.json`](../../configs/tv4/experiment-freeze-week7.json))

## Còn thiếu

- Không thiếu phần của TV2. Ghi chú cho nhóm: nhánh static bên trong D1 khác SR-R1 ở hai điểm, freeze tuần 7 của TV4 khớp 12/12 tệp nhưng ghi `frozen_at_utc` ngày 16/12/2026, sau lượt test; freeze G3 ở PR #22 (`5db1504`) khớp 62/62 tệp và tự ghi là lượt chấm lại sau test (mục 6 của [`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`](../../evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md)).

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G2-TV2-03.01 | Trích đặc trưng và schema | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.02 | Ví dụ thiếu bằng chứng | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.03 | Adapter cho D1 | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.04 | Khóa rule bằng checksum | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.05 | Commit khóa | Hoàn thành và đã kiểm chứng | Không |
