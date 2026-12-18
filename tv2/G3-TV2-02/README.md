# G3-TV2-02 — Báo cáo static detector

Trạng thái: **Đã kiểm tra, còn thiếu minh chứng nghiệm thu**.

## Tài liệu trong thư mục này

- [static-detector-report.md](static-detector-report.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G3/TV2/G3-TV2-02/`](../../evidence/G3/TV2/G3-TV2-02)

## Còn thiếu

- Bảng D0/D1 (mục 7 của báo cáo) đã lập từ ba bảng `per-sample.csv` của TV4 ở PR #22 (`5db1504`) và đã kiểm lại: D0, SR-R1 26/26 dòng trùng run của TV2; D1 chạy lại trong bộ nhớ 13/13 mẫu cùng trạng thái; TV2 tái lập toàn bộ lượt G3 của TV4 trong worktree tách: 52/52 dòng, 12/12 ma trận nhầm lẫn ([`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`](../../evidence/TV2-shared/team/2026-12-18-tv4-pr22.md)). Còn thiếu: PR #22 chưa vào `dev`, nên báo cáo đọc bảng D1 bằng `git show` tại `5db1504` và còn ghi trạng thái bản thảo. Khi PR có head mới hoặc vào `dev`, làm theo mục 7 của [`evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`](../../evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md).

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G3-TV2-02.01 | Viết báo cáo từ số liệu đo | Hoàn thành và đã kiểm chứng | Không |
| G3-TV2-02.02 | Bảng D0/D1 | Đã kiểm tra, còn thiếu minh chứng nghiệm thu | PR #22 chưa vào `dev` |
