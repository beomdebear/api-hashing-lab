# G3-TV2-03 — Kiểm tra cuối và review PoC TV1

Trạng thái: **Đã kiểm tra, còn thiếu minh chứng nghiệm thu**.

## Tài liệu trong thư mục này

- [review-pr22-2026-12-18.md](review-pr22-2026-12-18.md)
- [tin-gui-tv3-2026-12-15.md](tin-gui-tv3-2026-12-15.md)
- [tin-gui-tv4-2026-12-15.md](tin-gui-tv4-2026-12-15.md)
- [tv1-review.md](tv1-review.md)
- [tv4-docs-review.md](tv4-docs-review.md)

## Minh chứng và sản phẩm liên quan

- Thư mục minh chứng: [`evidence/G3/TV2/G3-TV2-03/`](../../evidence/G3/TV2/G3-TV2-03)
- [`evidence/G3/TV2/G3-TV2-03/final-check.md`](../../evidence/G3/TV2/G3-TV2-03/final-check.md)
- [`tv2/G2-TV2-03/rule-changelog.md`](../G2-TV2-03/rule-changelog.md)

## Còn thiếu

- Review PR #11 (11/12/2026) đã đóng R8 với giới hạn, không chấp thuận ngoại lệ R9 cho batch 09/12, xác nhận R14/R15 ([`evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md`](../../evidence/TV2-shared/team/2026-12-11-tv2-review-pr11.md)).
- Review `d63711f`: hồ sơ R9 và batch `20261211-203259-830` khớp. TV2 đóng R9 với giới hạn, phê duyệt G1-TV1-02 và G1-TV1-03 (giới hạn R8) ([`evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md`](../../evidence/TV2-shared/team/2026-12-11-tv2-chot-r9.md)). Đã đăng trên PR #11 (review `6300280977`, 21:23:06, trên `5e09c88`). PR #11 merge vào `dev` lúc 21:24:55 cùng ngày (`e91d141`), vào `TV2` qua merge `e2c93bb`.
- TV1 review PR #17 (12/12/2026, trên `5e663f8`): `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1; ba nhóm yêu cầu hiệu đính (đồng bộ trạng thái; phạm vi kết luận mạng, chú thích B1-strings, cách diễn đạt E1; cột trung vị) đã xử lý ngày 13/12/2026 ([`evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md`](../../evidence/TV2-shared/team/2026-12-12-tv1-review-pr17.md)). TV2 trả lời TV1 trên PR #17 lúc 19:19 ngày 13/12/2026; TV1 re-review lần cuối lúc 19:22 cùng ngày (bình luận `7672103878`, trên `c2cb9fe` và head `5defa52`): toàn bộ finding đã xử lý, không yêu cầu sửa thêm, giữ `APPROVE_WITH_LIMITATIONS` trong phạm vi TV1 (nguyên văn ở cuối cùng biên bản). PR #17 merge vào `dev` ngày 14/12/2026 (`ce56b3d`).
- Theo yêu cầu của TV3 sau lượt re-review PR #4 của TV1 (13/12/2026): reader [`evidence/G1/TV3/api-resolution.csv`](../../evidence/G1/TV3/api-resolution.csv) trong `tv1_review()` nhận `not_verified` ở cột địa chỉ là chưa quan sát, không tính là sai; giá trị lạ được báo ra thay vì bỏ qua; bảng chưa có cột `call_target_address` vẫn đọc được; SHA-256 TV3 đọc theo nhãn từ `G1-TV3-02/README.md` (cả dạng bảng của PR #4 và dạng cũ); 11 test `Tv3ResolutionReader`. Bản cho `dev`: nhánh `tv2-fix-tv3-not-verified` (`6ac88d2`, tách từ `dev` `17882ae`), cùng hàm và test. Lượt merge thẳng vào `dev` (`b3b4992`) đã được thu lại theo yêu cầu người dùng: force-push `dev` về `17882ae` ngày 13/12/2026. PR #19 (base `main`) đã đóng, không merge. Bản sửa vào `dev` qua PR #20 (base `dev`), merge lúc 20:36 ngày 13/12/2026 (`f5f1d02`); `main` không đổi.
- Kiểm tra cuối 12/12/2026 sau khi có ảnh: thiếu 0 ảnh, 0 lỗi liên kết hoặc phiên bản ([`evidence/G3/TV2/G3-TV2-03/final-check.md`](../../evidence/G3/TV2/G3-TV2-03/final-check.md)).
- Báo cáo static còn là bản thảo: bảng D0/D1 đọc từ PR #22 của TV4 (`5db1504`), chưa vào `dev` (G3-TV2-02.02).
- Đối chiếu tài liệu cuối của TV4 ngày 12/12/2026: 11/11 ý so được khớp kết quả TV2; 12 điểm TV4 cần sửa hoặc giải thích (SR-R1 là 5 quan hệ, dòng TV2 trong checklist nghiệm thu, freeze hash, lượt P1 batch 09/12...) ([`tv2/G3-TV2-03/tv4-docs-review.md`](tv4-docs-review.md)). Tin gửi TV4 kèm 12 điểm đã soạn ngày 15/12/2026 ([`tv2/G3-TV2-03/tin-gui-tv4-2026-12-15.md`](tin-gui-tv4-2026-12-15.md)); repo không ghi lúc gửi.
- Ngày 18/12/2026 TV4 báo đã sửa các điểm góp ý tài liệu ở PR #22 (`5db1504`) và nhờ TV2 review lại ([`evidence/TV2-shared/team/2026-12-18-tv4-pr22.md`](../../evidence/TV2-shared/team/2026-12-18-tv4-pr22.md)). Re-review của TV2 trên `5db1504`: 17/17 ý so được khớp kết quả TV2, 12/12 điểm đã sửa, 3 ghi chú mới N1–N3 (độ phủ D1 phụ thuộc 18 lượt x64dbg được đổi trạng thái; dòng TV2 trong checklist có thể trỏ mục 7 báo cáo static; PR #22 conflict với `dev` ở hai tệp có trong danh sách SHA-256) ([`tv2/G3-TV2-03/tv4-docs-review.md`](tv4-docs-review.md)). Bản nháp trả lời trên PR #22 ở [`tv2/G3-TV2-03/review-pr22-2026-12-18.md`](review-pr22-2026-12-18.md), người dùng đăng.

## Các bước

| Bước | Việc | Trạng thái | Còn thiếu |
|---|---|---|---|
| G3-TV2-03.01 | Review PoC trên binary | Hoàn thành và đã kiểm chứng | Không |
| G3-TV2-03.02 | Kiểm tra phiên bản và liên kết | Hoàn thành và đã kiểm chứng | Không |
