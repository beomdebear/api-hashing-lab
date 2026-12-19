# G3-TV4-03 · Checklist nghiệm thu sau review PR #18 tại 8b30091

| Hạng mục | Đã đối chiếu | Còn mở |
|---|---|---|
| TV1 và TV2 · Bộ mẫu | [Manifest](../../../../evaluation/manifest.csv) có 13 SHA, B3–B6 là `accepted_control`. [R9](../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) có 27/27 lượt đạt | TV3 đã kiểm SHA 13/13 và chạy B1/B2 trên VM sạch, exit 0, marker 2/2 khớp. Video demo còn mở |
| TV2 · Phân tích tĩnh | Ảnh Ghidra đã vào dev qua [PR #17](https://github.com/beomdebear/api-hashing-lab/pull/17) (`ce56b3d`). Đủ D0, SR-R1, 13 JSON và [bảng D0/D1](../G3-TV4-01/evaluation-summary-and-limitations.md) | TV2 đã đối chiếu 52/52 dòng và 12/12 tổ hợp tại 5db1504, D0/SR-R1 khớp 26/26. [Mục 7 báo cáo TV2](https://github.com/beomdebear/api-hashing-lab/blob/ca2c7bd/tv2/G3-TV2-02/static-detector-report.md#7-bảng-d0d1). Chờ PR #22 vào dev để TV2 đồng bộ |
| TV3 · Runtime | [39 Procmon và 39 x64dbg](../G3-TV4-01/README.md) khớp 13 SHA. 382/382 checksum nội bộ đạt. 18 lượt được rà lại trên log gốc | TV3 đã xác nhận 18/18 hiệu chỉnh và cung cấp minh chứng VMware. Demo runtime và video còn mở |
| TV4 · Công cụ | 18 test D1, 4 evaluator, 20 scripts, 6 UI và 8 runner PowerShell 5.1 đạt. D1 v1.3.0 giữ chính sách không fallback | TV3 đã tái lập độc lập trên snapshot clean-api-hashing-lab theo 9b7ac87 |
| TV4 · Đánh giá | 52 dòng kết quả cho bốn chế độ, 0 lỗi phân tích với review đã hiệu chỉnh. [Biểu đồ](../G3-TV4-01/mode-comparison.svg), [phân tích lỗi](../../../../evaluation/error-analysis.md) và ma trận theo từng tập | VMware khớp 52/52 dòng và 12/12 tổ hợp tại 9b7ac87. Đã tích hợp PR #18 vào nhánh #22; kiểm tra lại theo bản hợp nhất |
| TV4 · Tài liệu | README, báo cáo, kịch bản, dàn ý slide, chỉ mục và checksum LF | Nhóm review, quay video dự phòng và ghi hash |
| Phát hành | [Freeze G3](../../../../configs/tv4/experiment-freeze-g3-final.json) tách mốc lịch sử | PR #21 đã merge vào dev tại 520f7cc. PR #18 đã merge tại 44a8f5d. UI đọc kết quả G3 chính thức. Hai conflict đã được xử lý và checksum được sinh lại. Chờ review PR #22, chưa gắn tag |

## Kết luận review TV4

TV4 chấp nhận G3-TV3-02 trong phạm vi tái lập đánh giá và kiểm chứng binary trên snapshot sạch theo commit 9b7ac87. Đã đọc hai ZIP ở PR #18 tại 8b30091, kiểm CRC, checksum và đối chiếu kết quả. [Biên bản replay](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/tv4-g3-replay-9b7ac87.md) và [kiểm chứng B1/B2](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md) ghi nguồn minh chứng. 52 dòng theo mẫu và 12 tổ hợp metric khớp TV4. Bảng SHA quan sát của 13 binary khớp manifest, năm tệp đầu vào khớp byte Git, 17/17 checksum thành viên gói marker và hai run metadata hợp lệ.

Không yêu cầu tái thu 39 lượt x64dbg để hoàn thành G3-TV3-02 với đầu vào hiện tại. Chỉ thu bổ sung nếu thay đổi binary, cấu hình collector hoặc cần kiểm chứng thêm quan sát cho demo. G3-TV3-03 còn mở. TV4 đã kiểm tra hiện vật được nộp, chưa trực tiếp vận hành VM của TV3.

PR #18 đã merge vào dev tại 44a8f5d. Nhánh #22 đã giữ phần báo cáo TV4 mới và bổ sung đầy đủ minh chứng TV3 trong hai tệp xung đột. Danh sách SHA-256 và freeze được sinh lại sau khi tích hợp. Nghiệm thu cuối bộ nộp còn chờ video/demo và review nhóm.

## Review TV2 N1–N3

N1 đã được đo lại ở artifacts/g3-original-review bằng CSV review-history ban đầu, D1 có 7/13 analysis_failed (dev 2, test 3, diagnostic 2). Chấm chính thức tiếp tục dùng review đã xác nhận. N2 trỏ mục 7 báo cáo TV2 tại ca2c7bd. N3 giữ báo cáo TV4, đủ ba dòng G3 của TV3 trong evidence-index, sinh lại freeze và danh sách checksum sau khi giải conflict. ZIP evidence dùng byte gốc, văn bản dùng LF chuẩn.
