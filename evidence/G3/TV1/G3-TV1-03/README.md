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
- [x] Xác minh 27/27 lượt PASS trên bộ chung. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
- [ ] Hoàn tất audit collision, kiểm tra không ghi đè và đối chiếu đường lỗi ngoài phạm vi batch.
- [ ] Chốt R8/R9 với TV2 và ghi người review, ngày và phạm vi ký nhận.
- [ ] Chốt manifest/ground truth/split đánh giá với TV4, ghép TV3 theo SHA-256 nếu có dữ liệu bộ chung.
- [ ] Lưu ảnh, video thử và ghi nhận tập thuyết trình đúng phiên bản.

## Trạng thái sau thực nghiệm

Đã đối chiếu SHA-256 bản giải nén và batch `20261209-091442-620`. Ký nhận còn chờ hồ sơ môi trường, audit, kiểm tra không ghi đè và review. R8/R9 vẫn `pending`.
