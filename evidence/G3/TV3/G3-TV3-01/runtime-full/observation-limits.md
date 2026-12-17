# Giới hạn quan sát và lịch sử lỗi

Collector quan sát các entry `GetProcAddress`/`LdrGetProcedureAddress` trong phạm vi breakpoint, các return bắt được và ba target `CreateFileW`, `WriteFile`, `CloseHandle`. Link trong báo cáo dựa trên entry từ module mẫu, return cùng thread và return site, rồi target cùng thread khớp giá trị trả về, với dấu hiệu lệnh gọi gián tiếp trong log. Disassembly trước return address là bằng chứng hỗ trợ. Việc xác minh thuật toán hash, các nhánh ngoài phạm vi probe và memory snapshot cần evidence riêng.

## Các lượt thiếu bản ghi resolver return

**21 lượt** dưới đây đều ghi 3 entry từ mẫu và 1 return ghép được với target. Khoảng thiếu là 2 bản ghi mỗi lượt, tổng 42 trên 81 entry. [Chỉ mục theo run ID, PID và SHA-256](run-index.csv) ghi các cột `sample_resolver_entries`, `sample_resolver_returns`, `entry_return_gap`, `linked_targets` và đường dẫn raw. Gói đề xuất có thêm dòng log tham chiếu trong `offline-review-reconciliation.csv`.

| Split | Mẫu/slot | API ghép được ở từng slot |
| --- | --- | --- |
| dev | B3/1, B3/2, B3/3 | CreateFileW |
| dev | P1/1, P1/2, P1/3 | CreateFileW |
| test | B6/1, B6/2, B6/3 | CreateFileW |
| test | P2/1, P2/2, P2/3 | CreateFileW |
| test | P3/1, P3/2, P3/3 | CreateFileW |
| test | P4/1, P4/2, P4/3 | CreateFileW |
| test | P5/1, P5/2, P5/3 | WriteFile |

B2 và B5 có 3/3 return và 3 link trong từng slot. Có 99 target hit từ module mẫu trên toàn phiên và 39 link có return tương ứng. Chẳng hạn log P1 slot 1 có `Breakpoint already set!` khi gặp lại return site. Log có target WriteFile và CloseHandle, còn return tương ứng vắng mặt. Nguyên nhân thiếu return của toàn bộ 21 lượt chưa được xác nhận. Báo cáo giữ các target hit và resolver link ở hai cột riêng.

B1, B4, E1, E2 có ba slot với kết luận `not_observed/false` trong phạm vi resolver probe. Các entry quan sát ở những slot này đều từ `vcruntime140.dll`. B1 và B4 vẫn có target hit từ mẫu và marker. E1/E2 kết thúc sớm với exit 10/20 và vắng marker. Kết luận âm chỉ áp dụng cho link từ resolver được theo dõi trong chính lượt đó.

## Hồ sơ lỗi và hiệu chỉnh

| Hiện tượng | Evidence và xử lý đã ghi |
| --- | --- |
| x64dbg chưa đóng sau B2 slot 1 | `B2_20261215-120826-771_821bbd97`, PID 8260. Còn `capture.initial-error.json` và `resume-event-20261215-121314-644.json`. Đóng debugger thủ công, giữ PID/exit gốc. Thời điểm recovery là 12:13:14, offset −08:00. |
| x64dbg chưa đóng sau P1 slot 2 | `P1_20261215-121410-975_b7afb22b`, PID 1248. Còn `capture.initial-error.json` và `resume-event-20261215-121642-783.json`. Thời điểm recovery là 12:16:42, offset −08:00. |
| 18 review gốc `incomplete` | 15 ghi lựa chọn operator không nhất quán với điều kiện cấu trúc, hai ghi operator chưa xác nhận, một là B2 slot 3 có ghi chú `y`. Audit gốc để trống lý do. Dữ liệu hiện có ghi kết quả review, chưa xác định từng thao tác nhập. |
| B2 slot 3 được đề xuất hiệu chỉnh | `B2_20261215-121332-290_9f596964`. Raw có ba link cùng thread với các bộ dòng entry/return/target 33/35/42, 36/38/43 và 39/41/44. Gói đề xuất giữ byte review gốc ở `review.before-offline-reconciliation.json`. |

Hai lượt recovery vẫn mang lỗi đóng debugger trong `capture.json`. SHA của metadata lỗi gốc khớp `initial_capture_sha256`. Hồ sơ recovery ghi việc băm log và marker sau khi đóng thủ công, với kiểm SHA lại muộn hơn mốc exit gốc. Hai lượt này đã có trạng thái `success` trong gói gốc. Hiệu chỉnh 18 review là hoạt động offline trên raw đã có. TV4 xác nhận kỹ thuật D1 với 39/39 lượt hợp lệ. Xác nhận operator cho 18 hiệu chỉnh và nghiệm thu cuối theo digest ZIP vẫn còn mở. [Kết quả D1](results.md#nghiệm-thu-kỹ-thuật-d1-của-tv4)
