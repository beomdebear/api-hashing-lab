# Minh chứng G3-TV1-03

**IN_PROGRESS.** Tài liệu chuẩn bị đã có. Điền biểu mẫu sau khi có minh chứng thực tế.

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
- [ ] Thu 27 run hợp lệ, audit collision, kiểm tra không ghi đè và đối chiếu đường lỗi.
- [ ] Chốt R8/R9 với TV2 và ghi người review, ngày và phạm vi ký nhận.
- [ ] Chốt manifest/ground truth/split đánh giá với TV4, ghép TV3 theo SHA-256 nếu có dữ liệu bộ chung.
- [ ] Lưu ảnh, video thử và ghi nhận tập thuyết trình đúng phiên bản.
