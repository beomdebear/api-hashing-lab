# G2-TV2-03 — Static features, bàn giao D1 và khóa rule

Trạng thái: **Bị chặn ở phần cụ thể**.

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

## Còn thiếu

- TV4 chốt định dạng đầu vào D1 và cách xử lý `null`. TV4 đặt mục tiêu chốt tuần 7 ngày 11/12/2026 trong `31e2d42`; cần nhóm xác nhận mốc khóa chung.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G2-TV2-03.01 | Trích đặc trưng và schema | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.02 | Ví dụ thiếu bằng chứng | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.03 | Adapter đề xuất cho D1 | Hoàn thành và đã kiểm chứng | TV4 tích hợp D1; định dạng đầu vào và cách xử lý null chưa chốt |
| G2-TV2-03.04 | Khóa rule bằng checksum | Hoàn thành và đã kiểm chứng | Không |
| G2-TV2-03.05 | Commit khóa | Hoàn thành và đã kiểm chứng | Không |
