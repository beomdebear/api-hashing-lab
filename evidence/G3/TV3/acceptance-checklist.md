# Checklist nghiệm thu TV3

Checklist đối chiếu nhiệm vụ theo hồ sơ G1/G2 trên `dev` và phạm vi G3 trong PR #18. Hồ sơ TV3 ở PR #18, commit `9c7eb86`. TV4 đã nghiệm thu ZIP full và cập nhật freeze G3. TV3 đã xác minh ZIP và chấm lại độc lập trên [PR #22 tại 9b7ac87](https://github.com/beomdebear/api-hashing-lab/commit/9b7ac87e96de95e440a8d5f7053c01468ac6707b). Replay evaluator trên VMware đã đạt. Kiểm SHA trực tiếp và marker B1/B2 trên VMware đã đạt. Operator TV3 đã xác nhận 18/18 hiệu chỉnh. Tái thu trace x64dbg và demo vẫn mở. [PR #18](https://github.com/beomdebear/api-hashing-lab/pull/18)

| Nhiệm vụ | Evidence đã đối chiếu | Tiêu chí còn mở |
| --- | --- | --- |
| G1-TV3-01 · Môi trường | Hồ sơ VM, cấu hình công cụ, thử Procmon/x64dbg. Phiên full có OS, PowerShell, timezone, hash debugger và fixture. [PR #1](https://github.com/beomdebear/api-hashing-lab/pull/1), [PR #2](https://github.com/beomdebear/api-hashing-lab/pull/2) | Ghi snapshot thực tế và kiểm tra toolchain khi tái lập trên VM sạch. |
| G1-TV3-02 · B1/B2 | PR #4 đã merge. Evidence Procmon/debug riêng phiên. Full có ba slot B1 và ba slot B2, với đề xuất runtime theo PID/SHA của phiên full. [PR #4](https://github.com/beomdebear/api-hashing-lab/pull/4) | Giữ trạng thái thiếu SHA VM hoặc run ID của các phiên debug cũ theo chính hồ sơ đó. |
| G1-TV3-03 · P1 | PR #5 đã merge. Full có ba slot P1 với link CreateFileW theo đề xuất. [PR #5](https://github.com/beomdebear/api-hashing-lab/pull/5) | Thu bằng chứng đường hash và return-link còn thiếu nếu cần cho kết luận hoặc demo. |
| G2-TV3-01 · Module map/RVA | PR #6 đã merge, có module map và RVA từ phiên B2/P1. [PR #6](https://github.com/beomdebear/api-hashing-lab/pull/6) | Memory snapshot và đo độ lặp module/RVA theo phiên có đầy đủ provenance. |
| G2-TV3-02 · Chất lượng trace | PR #7 đã merge, có batch Procmon và hồ sơ đối soát lịch sử. Full x64dbg có 39/39 lifecycle/exit và marker theo kỳ vọng. [PR #7](https://github.com/beomdebear/api-hashing-lab/pull/7) | Xác minh PMC trước capture nếu nghiệm thu filesystem coverage bằng một batch Procmon mới. |
| G2-TV3-03 · Dynamic/memory export | PR #8 đã merge trong phạm vi export của PR. PR #20 đã merge bản sửa TV2 reader cho `not_verified`. Gói đề xuất có 39 dòng debugger kèm review provenance. [PR #8](https://github.com/beomdebear/api-hashing-lab/pull/8), [PR #20](https://github.com/beomdebear/api-hashing-lab/pull/20) | TV4 đã xác nhận kết quả kỹ thuật D1 trên 13 mẫu. Operator TV3 đã xác nhận 18/18 hiệu chỉnh. |
| G3-TV3-01 · Latency, coverage, repeatability | Có báo cáo lịch sử riêng. Full x64dbg có cấu hình khóa trước test, chỉ mục và báo cáo ba lượt từ raw. [Kết quả full](G3-TV3-01/runtime-full/results.md) | TV4 xác nhận kỹ thuật D1 với 39/39 lượt. SHA-256 ZIP đã khớp freeze cuối. Giới hạn return và hai lượt phục hồi có hồ sơ riêng. Overhead và thời gian đối chứng ngoài debugger chưa đo. |
| G3-TV3-02 · Tái lập | Replay trên snapshot `clean-api-hashing-lab` tại `9b7ac87` đạt exit 0, freeze 62/62, checksum 382/382, kết quả 52/52 và tổng hợp 12/12. [Biên bản và ZIP evidence](G3-TV3-02/tv4-g3-replay-9b7ac87.md#kết-quả-trên-vmware) SHA 13/13 và marker B1/B2 2/2, exit 0. [Báo cáo marker](G3-TV3-02/vmware-marker-verification.md) | Tái thu trace x64dbg theo phạm vi đã thống nhất. |
| G3-TV3-03 · Demo | Có kịch bản và version matrix, có run index để tìm trace B1/B2/P1. [Kịch bản demo](G3-TV3-03/demo-runtime-script.md) | **Pending.** Thực hiện demo, ghi phiên bản, quay hoặc chụp evidence và đối chiếu các tuyên bố demo với quan sát. |

## Kiểm tra full trước khi chốt

- [x] Đối chiếu hai ZIP, checksum nội bộ, 39 khóa và ba slot cho từng mẫu.
- [x] Gắn raw, capture, process, review và các lần phục hồi vào đúng lượt. Giữ fixture và ba batch Procmon lịch sử ngoài mẫu số runtime.
- [x] Xác minh hash cấu hình và thứ tự freeze trước test từ hồ sơ đã lưu.
- [x] Operator TV3 đã xác nhận 18/18 hiệu chỉnh offline. [Danh sách từng lượt](G3-TV3-01/runtime-full/operator-confirmation.md)
- [x] TV4 nghiệm thu kỹ thuật D1 với 382/382 checksum nội bộ, 39/39 lượt hợp lệ và 0/13 mẫu có `analysis_failed`. [Kết quả theo split](G3-TV3-01/runtime-full/results.md#nghiệm-thu-kỹ-thuật-d1-của-tv4)
- [x] Xác minh ZIP TV4 đã nghiệm thu theo SHA-256 trong freeze G3 và 382/382 checksum nội bộ. [Đối chiếu ZIP](G3-TV3-01/runtime-full/README.md#đối-chiếu-zip-và-digest)
- [x] Tái lập evaluator G3-TV3-02 trên VMware. [ZIP evidence](G3-TV3-02/TV3-G3-reproduction.zip)
- [x] Kiểm SHA-256 13 binary và chạy marker B1/B2 trên VM sạch. [ZIP evidence](G3-TV3-02/g3-tv3-02-20261217-215233-a3eebedf.zip)
- [ ] Tái thu trace x64dbg trên VM sạch sau khi thống nhất phạm vi.
- [ ] Thực hiện demo G3-TV3-03 và lưu bằng chứng.
- [x] Xác minh freeze và chạy lại evaluator G3 tại `9b7ac87` với đầu vào TV4 đã chốt. [Biên bản](G3-TV3-02/tv4-g3-replay-9b7ac87.md)
