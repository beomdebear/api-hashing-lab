# G3-TV4-03 · Checklist nghiệm thu sau review PR #18 tại 8b30091

| Hạng mục | Đã đối chiếu | Còn mở |
|---|---|---|
| TV1 và TV2 · Bộ mẫu | [Manifest](../../../../evaluation/manifest.csv) có 13 SHA, B3–B6 là `accepted_control`. [R9](../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) có 27/27 lượt đạt | TV3 đã kiểm SHA 13/13 và chạy B1/B2 trên VM sạch, exit 0, marker 2/2 khớp. Video demo còn mở |
| TV2 · Phân tích tĩnh | Ảnh Ghidra đã vào dev qua [PR #17](https://github.com/beomdebear/api-hashing-lab/pull/17) (`ce56b3d`). Đủ D0, SR-R1, 13 JSON và [bảng D0/D1](../G3-TV4-01/evaluation-summary-and-limitations.md) | TV2 cập nhật G3-TV2-02, đối chiếu B5 và E1/E2 |
| TV3 · Runtime | [39 Procmon và 39 x64dbg](../G3-TV4-01/README.md) khớp 13 SHA. 382/382 checksum nội bộ đạt. 18 lượt được rà lại trên log gốc | TV3 đã xác nhận 18/18 hiệu chỉnh và cung cấp minh chứng VMware. Demo runtime và video còn mở |
| TV4 · Công cụ | 18 test D1, 4 evaluator, 20 scripts và 8 runner PowerShell 5.1 đạt. D1 v1.3.0 giữ chính sách không fallback | TV3 đã tái lập độc lập trên snapshot clean-api-hashing-lab theo 9b7ac87 |
| TV4 · Đánh giá | 52 dòng kết quả cho bốn chế độ, 0 lỗi phân tích. [Biểu đồ](../G3-TV4-01/mode-comparison.svg), [phân tích lỗi](../../../../evaluation/error-analysis.md) và ma trận theo từng tập | VMware khớp 52/52 dòng và 12/12 tổ hợp tại 9b7ac87. Kiểm tra lại sau khi tích hợp hai PR |
| TV4 · Tài liệu | README, báo cáo, kịch bản, dàn ý slide, chỉ mục và checksum LF | Nhóm review, quay video dự phòng và ghi hash |
| Phát hành | [Freeze G3](../../../../configs/tv4/experiment-freeze-g3-final.json) tách mốc lịch sử | PR #21 đã merge vào dev tại 520f7cc. UI cần đồng bộ số liệu mới. Đề xuất merge #18 trước, cập nhật #22 và checksum rồi review để merge. Chưa gắn tag |

## Kết luận review TV4

TV4 chấp nhận G3-TV3-02 trong phạm vi tái lập đánh giá và kiểm chứng binary trên snapshot sạch theo commit 9b7ac87. Đã đọc hai ZIP ở PR #18 tại 8b30091, kiểm CRC, checksum và đối chiếu kết quả. [Biên bản replay](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/tv4-g3-replay-9b7ac87.md) và [kiểm chứng B1/B2](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md) ghi nguồn minh chứng. 52 dòng theo mẫu và 12 tổ hợp metric khớp TV4. Bảng SHA quan sát của 13 binary khớp manifest, năm tệp đầu vào khớp byte Git, 17/17 checksum thành viên gói marker và hai run metadata hợp lệ.

Không yêu cầu tái thu 39 lượt x64dbg để hoàn thành G3-TV3-02 với đầu vào hiện tại. Chỉ thu bổ sung nếu thay đổi binary, cấu hình collector hoặc cần kiểm chứng thêm quan sát cho demo. G3-TV3-03 còn mở. TV4 đã kiểm tra hiện vật được nộp, chưa trực tiếp vận hành VM của TV3.

PR #18 cần cập nhật mô tả và các mục trace-pending để phù hợp phạm vi đã nghiệm thu trước khi chuyển Ready for review. Khi ghép với #22, xử lý hai tệp docs/final-report-draft.md và evidence/evidence-index.csv, giữ phần báo cáo mới và đủ dòng minh chứng của hai thành viên. Sau đó sinh lại danh sách SHA-256, kiểm tra freeze và kết quả đánh giá.
