# TV1 xác nhận phương án A, xin gói binary và báo đã phản hồi review

- Nhận: 2026-12-07, người dùng (TV2) dán hai tin nhắn của TV1 vào phiên làm việc trước 13:32 (UTC+7). Chưa có ảnh chụp gốc và giờ gửi.
- Thứ tự suy từ nội dung: tin B nói "đang xử lý" R1–R13, tin A nói đã xử lý xong tại `e4ded37`. Nên tin B gửi trước tin A.
- Liên quan: [tin TV1 chọn phương án A](2026-12-07-tv1-chon-phuong-an-A.md), [biên bản nhóm đồng ý](2026-12-07-nhom-dong-y.md), review [tv2/G3-TV2-03/tv1-review.md](../../../tv2/G3-TV2-03/tv1-review.md).

## Tin B (nguyên văn)

> Mình xác nhận tiếp tục theo phương án A nha.
>
> Bạn gửi mình bộ tv2-binaries-20261118-094956.zip, manifest SHA-256, build manifest gốc, source commit và build log tương ứng nếu còn nhé.
>
> Mình sẽ kiểm tra SHA rồi chạy correctness 9 mẫu B1/B2/P1–P5/E1/E2 trên đúng bộ binary đó, không tự build lại.
>
> Các minh chứng cũ của mình vẫn giữ nguyên. Kết quả mới sẽ lưu riêng theo build/run ID để TV3 và TV4 có thể đối chiếu.
>
> Mình cũng đang xử lý các nhận xét R1–R13 và static-checklist của bạn.

## Tin A (nguyên văn)

> Mình đã tạo commit e4ded37 để xử lý các nhận xét review của TV2 rồi nha.
>
> 11/13 mục đã xử lý phía mình, còn R8 và R9 vẫn mở và mình đã ghi rõ phần minh chứng còn thiếu.
>
> Mình gửi PR tv1 → dev để bạn review trước. Phần correctness trên bộ binary chung 20261118-094956 sẽ thực hiện trong PR riêng sau khi nhận đủ file.
>
> Bạn gửi giúp mình bộ ZIP và hồ sơ build tương ứng nhé.

## Đối chiếu với repo

- PR `tv1` → `dev` là PR #11, head `e4ded37` (`refs/pull/11/head`). GitHub đã tạo `refs/pull/11/merge`, tức là PR không có conflict. Commit đã được gộp vào nhánh `TV2` qua merge `e763f65`.
- Gói TV1 xin đã có đủ ở `artifacts/handoff/tv2-binaries-20261118-094956.zip` (không có trong Git). SHA-256 ZIP `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`, kiểm lại ngày 07/12/2026:

| TV1 xin | Trong ZIP | Kiểm |
|---|---|---|
| Manifest SHA-256 | `SHA256SUMS.csv` | 13/13 EXE khớp; cũng khớp 13 dòng của `configs/tv2/manifest-provisional.csv` |
| Build manifest gốc | `build-manifest.json`, `tv1/build-manifest.csv` | `build-manifest.json` giống từng byte bản trong `evidence/TV2-shared/build/20261118-094956/` |
| Source commit | `README.md` của gói | `0620b59` (9 mẫu TV1), `1befa67` (4 đối chứng), `dc9887b` (toàn bộ); HEAD lúc build `7ee5880` có thay đổi chưa commit |
| Build log | `*/build.log` | 13 log khớp nội dung bản đã commit (bỏ qua CRLF) |

- `tv1/build-manifest.csv` của gói ghi `build_id=20261118-094958-476` (build con TV1 bên trong build `20261118-094956`). `docs/TV1-NEXT-STEPS.md` yêu cầu `build_id=20261118-094956`. Đây là R14 trong review.
