# Checklist nghiệm thu TV3

Checklist đối chiếu nhiệm vụ theo hồ sơ G1/G2 trên `dev` và phạm vi G3 trong PR #18. PR #18 đang mở ở trạng thái Draft, nhánh `tv3/g3-evidence`, head trước tích hợp `8fafbb6`. Mốc đối chiếu tích hợp là dev `27f74c5` sau PR #15 và #16. TV1 đã chấp thuận có giới hạn phần tài liệu chuẩn bị G3-TV3-02. TV4 đã nghiệm thu kỹ thuật D1 cho gói full. Nghiệm thu cuối của archive, xác nhận operator, tái lập VM sạch và demo vẫn mở. [PR #18](https://github.com/beomdebear/api-hashing-lab/pull/18)

| Nhiệm vụ | Evidence đã đối chiếu | Tiêu chí còn mở |
| --- | --- | --- |
| G1-TV3-01 · Môi trường | Hồ sơ VM, cấu hình công cụ, thử Procmon/x64dbg. Phiên full có OS, PowerShell, timezone, hash debugger và fixture. [PR #1](https://github.com/beomdebear/api-hashing-lab/pull/1), [PR #2](https://github.com/beomdebear/api-hashing-lab/pull/2) | Ghi snapshot thực tế và kiểm tra toolchain khi tái lập trên VM sạch. |
| G1-TV3-02 · B1/B2 | PR #4 đã merge. Evidence Procmon/debug riêng phiên. Full có ba slot B1 và ba slot B2, với đề xuất runtime theo PID/SHA của phiên full. [PR #4](https://github.com/beomdebear/api-hashing-lab/pull/4) | Giữ trạng thái thiếu SHA VM hoặc run ID của các phiên debug cũ theo chính hồ sơ đó. Còn chờ chốt archive full. |
| G1-TV3-03 · P1 | PR #5 đã merge. Full có ba slot P1 với link CreateFileW theo đề xuất. [PR #5](https://github.com/beomdebear/api-hashing-lab/pull/5) | Thu bằng chứng đường hash và return-link còn thiếu nếu cần cho kết luận hoặc demo. |
| G2-TV3-01 · Module map/RVA | PR #6 đã merge, có module map và RVA từ phiên B2/P1. [PR #6](https://github.com/beomdebear/api-hashing-lab/pull/6) | Memory snapshot và đo độ lặp module/RVA theo phiên có đầy đủ provenance. |
| G2-TV3-02 · Chất lượng trace | PR #7 đã merge, có batch Procmon và hồ sơ đối soát lịch sử. Full x64dbg có 39/39 lifecycle/exit và marker theo kỳ vọng. [PR #7](https://github.com/beomdebear/api-hashing-lab/pull/7) | Xác minh PMC trước capture nếu nghiệm thu filesystem coverage bằng một batch Procmon mới. |
| G2-TV3-03 · Dynamic/memory export | PR #8 đã merge trong phạm vi export của PR. PR #20 đã merge bản sửa TV2 reader cho `not_verified`. Gói đề xuất có 39 dòng debugger kèm review provenance. [PR #8](https://github.com/beomdebear/api-hashing-lab/pull/8), [PR #20](https://github.com/beomdebear/api-hashing-lab/pull/20) | TV4 đã xác nhận kết quả kỹ thuật D1 trên 13 mẫu. Còn xác nhận operator cho 18 hiệu chỉnh và chốt archive. |
| G3-TV3-01 · Latency, coverage, repeatability | Có báo cáo lịch sử riêng. Full x64dbg có cấu hình khóa trước test, chỉ mục và báo cáo ba lượt từ raw. [Kết quả full](G3-TV3-01/runtime-full/results.md) | TV4 xác nhận kỹ thuật D1 với 39/39 lượt. Digest cuối còn `blocked` do thiếu ZIP phía TV4. Giới hạn return và hai lượt phục hồi có hồ sơ riêng. Overhead và thời gian đối chứng ngoài debugger chưa đo. |
| G3-TV3-02 · Tái lập | Có checklist, mẫu nhật ký và hướng dẫn runtime. [Checklist VM sạch](G3-TV3-02/reproducibility-checklist.md) | **Pending.** Chạy từ snapshot sạch, xác nhận bản bàn giao/checksum TV4, sinh và chấm lại predictions, đối chiếu kết quả theo SHA/split/mode. |
| G3-TV3-03 · Demo | Có kịch bản và version matrix, có run index để tìm trace B1/B2/P1. [Kịch bản demo](G3-TV3-03/demo-runtime-script.md) | **Pending.** Thực hiện demo, ghi phiên bản, quay hoặc chụp evidence và đối chiếu các tuyên bố demo với quan sát. |

## Kiểm tra full trước khi chốt

- [x] Đối chiếu hai ZIP, checksum nội bộ, 39 khóa và ba slot cho từng mẫu.
- [x] Gắn raw, capture, process, review và các lần phục hồi vào đúng lượt. Giữ fixture và ba batch Procmon lịch sử ngoài mẫu số runtime.
- [x] Xác minh hash cấu hình và thứ tự freeze trước test từ hồ sơ đã lưu.
- [ ] Operator xác nhận review offline đã hiệu chỉnh và 18 thay đổi trạng thái.
- [x] TV4 nghiệm thu kỹ thuật D1 với 382/382 checksum nội bộ, 39/39 lượt hợp lệ và 0/13 mẫu có `analysis_failed`. [Kết quả theo split](G3-TV3-01/runtime-full/results.md#nghiệm-thu-kỹ-thuật-d1-của-tv4)
- [ ] Chốt nghiệm thu archive sau khi nhận đúng ZIP TV4 đã băm, đối chiếu digest và xác nhận URI dùng chung. [Hồ sơ đối chiếu ZIP](G3-TV3-01/runtime-full/README.md#đối-chiếu-zip-và-digest)
- [ ] Hoàn thành thực nghiệm tái lập G3-TV3-02 và demo G3-TV3-03.
- [ ] TV4 chốt ZIP đầu vào và checksum runner tuần 8, sau đó chạy evaluator chính thức với dữ liệu TV3 mới. Xem [cổng chạy lại evaluator](G3-TV3-02/reproducibility-checklist.md#mốc-tích-hợp-và-cổng-chạy-lại-evaluator).
