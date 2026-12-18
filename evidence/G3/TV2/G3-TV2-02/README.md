# Minh chứng G3-TV2-02

Nội dung: Báo cáo static detector.

Trạng thái: **Đã kiểm tra, còn thiếu minh chứng nghiệm thu**.

Tài liệu của task: `tv2/G3-TV2-02/`.

Build dùng chung: `20261118-094956`. Rule lock hiện tại: `configs/tv2/locks/rule-lock-1.0.1.json`.

## Đã có

- `tv2/G3-TV2-02/static-detector-report.md` (mục 7 có bảng D0/D1 trên dev, test, diagnostic; mục 8 có hai ảnh GUI chú thích: chuỗi P1 và FP của D0 trên TV2C-B5)

## Còn thiếu

- Bảng D0/D1 (mục 7 của báo cáo) đã lập từ ba bảng `per-sample.csv` của TV4 ở PR #22 (`5db1504`) và đã kiểm lại: D0, SR-R1 26/26 dòng trùng run của TV2; D1 chạy lại trong bộ nhớ 13/13 mẫu cùng trạng thái; TV2 tái lập toàn bộ lượt G3 của TV4 trong worktree tách: 52/52 dòng, 12/12 ma trận nhầm lẫn (`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`). Còn thiếu: PR #22 chưa vào `dev`, nên báo cáo đọc bảng D1 bằng `git show` tại `5db1504` và còn ghi trạng thái bản thảo. Khi PR có head mới hoặc vào `dev`, làm theo mục 7 của `evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md`.

Chi tiết từng bước ở `tv2/TASK-TRACKER.md`.
