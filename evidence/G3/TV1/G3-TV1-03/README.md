# Minh chứng G3-TV1-03

**IN_PROGRESS.** Hồ sơ ký nhận đã bổ sung kết quả thực nghiệm trên bộ chung.

- Người làm / review:
- Ngày:
- Source commit:
- Sample ID / SHA-256:
- Build ID / Run ID:
- Lệnh hoặc thao tác:
- Kết quả mong đợi:
- Kết quả thực tế:
- File log / ảnh / marker:
- Giải thích minh chứng:
- Lỗi hoặc giới hạn:
- Kết luận review:

## Checklist ký nhận

- [x] ZIP, manifest CSV/JSON, 13 SHA-256 và ánh xạ TV4 tại `2e04bbc`. [Checksum](../../../../docs/TV1-COMMON-BINARY-CHECK.md)
- [x] Định danh nguồn TV1 `0620b59`, tham chiếu chung `dc9887b`, phiên bản compiler, architecture, build chung và build con. [Hồ sơ build](https://github.com/beomdebear/api-hashing-lab/tree/3c87301/evidence/TV2-shared/build/20261118-094956)
- [x] Có source, config, bảng hash và hướng dẫn build. [Hướng dẫn TV1](../../../../docs/TV1-HUONG-DAN.md)
- [ ] Xác nhận ngoại lệ tiêu chí build lại của kế hoạch. Phương án A sử dụng nguyên build TV2 và build log đã bàn giao.
- [x] Xác minh 27/27 lượt PASS trong từng batch trên bộ chung. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
- [ ] Hoàn tất audit collision, kiểm tra không ghi đè và đối chiếu đường lỗi ngoài phạm vi batch.
- [x] Ghi quyết định TV2 đóng R8 với giới hạn và xác nhận R14/R15 đã xử lý.
- [x] Liên kết chín ảnh công bố và ghi phạm vi xác nhận của ảnh phần correctness.
- [ ] Ghi quyết định nghiệm thu R9 của TV2, gồm giới hạn về bằng chứng mạng lúc chạy.
- [ ] Chốt manifest/ground truth/split đánh giá với TV4, ghép TV3 theo SHA-256 nếu có dữ liệu bộ chung.
- [ ] Lưu ảnh, video thử và ghi nhận tập thuyết trình đúng phiên bản.

## Trạng thái sau thực nghiệm

Đã đối chiếu SHA-256 bản giải nén và cả hai batch. Ký nhận còn chờ hồ sơ R9, audit, kiểm tra không ghi đè và review. R9 ở `WAITING_REVIEW`. [Hồ sơ R9](../../../G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)
