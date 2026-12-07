# Phản hồi của TV1 về bộ binary chung

- Nhận: 2026-12-07, người dùng (TV2) dán nội dung tin nhắn nhóm vào phiên làm việc. Chưa có ảnh chụp gốc.
- Bản dán bị cắt ở câu cuối ("Nếu cả nhóm thống nhất A").
- Phạm vi: TV1 chọn phương án A và nêu điều kiện. **Nhóm chưa chốt**: TV3, TV4 chưa trả lời.
- TV1 chưa trả lời R1–R13 trong `tv2/G3-TV2-03/tv1-review.md` và ba câu trong `tv2/G1-TV2-01/static-checklist.md`.

## Nội dung (nguyên văn)

> Mình là TV1, mình nghiêng về **phương án A** nha.
>
> Vì TV2 đã phân tích tĩnh xong bộ binary hiện tại nên mình nghĩ tận dụng bộ đó sẽ tiết kiệm thời gian hơn, tránh phải phân tích lại Ghidra.
>
> Tuy nhiên, trước khi chốt mình đề xuất:
>
> 1. TV2 gửi bộ binary chung kèm SHA-256, build manifest và source commit tương ứng.
> 2. Mình sẽ chạy kiểm tra correctness B1/B2/P1 và các mẫu P2–P5/E1/E2 trên đúng bộ binary đó, đối chiếu exit code, marker và kết quả audit khi cần.
> 3. TV3 dùng chính bộ binary đã chốt để thu dynamic trace, đảm bảo kết quả của TV2 và TV3 có thể ghép với nhau.
> 4. TV4 tổng hợp manifest và chốt SHA-256 để cả nhóm không tự build lại trong giai đoạn đánh giá.
>
> Các kết quả B1/B2/P1 trước đây của mình vẫn giữ nguyên để làm minh chứng, còn kết quả trên bộ binary chung sẽ được lưu thành các run mới.
>
> Về D1, theo kế hoạch thì TV4 phụ trách tích hợp, TV2 cung cấp static features và TV3 cung cấp dynamic/memory features. Nhờ TV4 xác nhận lại phần này.
>
> Mình nghĩ static-only nên được hiểu là detector chỉ sử dụng đặc trưng tĩnh, không dùng trace hay memory. Còn D0 là baseline ban đầu, nên nhóm cần thống nhất xem static-only có dùng đúng D0 hay dùng phần static của D1.
>
> Mốc kết thúc tuần 7 thì nhờ mọi người xác nhận ngày cụ thể để cùng khóa rule, binary và cấu hình trước khi đánh giá.
>
> Nếu cả nhóm thống nhất A

## TV2 đã làm theo điều kiện 1

Gói `artifacts/handoff/tv2-binaries-20261118-094956.zip` (không có trong Git), SHA-256 của zip `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Gồm 13 file `.exe`, `SHA256SUMS.csv`, `build-manifest.csv`, `build-manifest.json`, build log và README.

Source commit, đối chiếu SHA-256 từng tệp source (bỏ qua kiểu xuống dòng):

| Phần | Số tệp | Giống nội dung commit |
|---|---:|---|
| 9 mẫu TV1 | 12 | `0620b59` (TV1), cũng là `dev` `d90769d` |
| 4 mẫu đối chứng | 5 | `1befa67` |
| Toàn bộ | 17 | `dc9887b` |

## Quan sát liên quan đến TV3

TV3 đã thu bằng chứng trên build riêng ngày 2026-12-06: P1 `B8C61E64…` (build `20261206-183911-669`) và batch 9 mẫu (build `20261206-194137-497`), nhánh `origin/tv3/g1-tv3-03` và `origin/tv3/g2-tv3-0*`.

Ở P1 của TV3, địa chỉ trả về của `GetProcAddress` là `0x00007FF7A2FD13B7` và lời gọi gián tiếp ở `0x00007FF7A2FD15B1`. P1 của TV2 có `CALL GetProcAddress` 6 byte tại RVA `0x13B1` (lệnh kế tiếp `0x13B7`) và `CALL qword ptr [RSP + 0x68]` tại RVA `0x15B1`. Image P1 dài `0x7000` byte và image base dưới ASLR căn theo 64 KiB, nên hai offset này là RVA. Điều này phù hợp với giả thuyết phần mã giống nhau giữa hai build, nhưng chưa chứng minh được khi chưa so byte hai file.
