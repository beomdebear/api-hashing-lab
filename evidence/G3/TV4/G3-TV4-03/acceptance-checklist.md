# G3-TV4-03 · Checklist nghiệm thu ngày 17/12/2026

| Hạng mục | Đã đối chiếu | Còn mở |
|---|---|---|
| TV1 và TV2 · Bộ mẫu | [Manifest](../../../../evaluation/manifest.csv) có 13 SHA, B3–B6 là `accepted_control`. [R9](../../../G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) có 27/27 lượt đạt | Gói binary nằm ngoài Git. Kiểm lại tệp thật và log B1/B2 trên VM sạch |
| TV2 · Phân tích tĩnh | Ảnh Ghidra đã vào dev qua [PR #17](https://github.com/beomdebear/api-hashing-lab/pull/17) (`ce56b3d`). Đủ D0, SR-R1, 13 JSON và [bảng D0/D1](../G3-TV4-01/evaluation-summary-and-limitations.md) | TV2 cập nhật G3-TV2-02, đối chiếu B5 và E1/E2 |
| TV3 · Runtime | [39 Procmon và 39 x64dbg](../G3-TV4-01/README.md) khớp 13 SHA. 382/382 checksum nội bộ đạt. 18 lượt được rà lại trên log gốc | TV3 hoàn thiện hồ sơ collector và minh chứng tái lập trên VM. Tách PR #18 khỏi kết luận chấm |
| TV4 · Công cụ | 18 test D1, 4 evaluator, 20 scripts và 8 runner PowerShell 5.1 đạt. D1 v1.3.0 giữ chính sách không fallback | TV3 kiểm tra độc lập theo README |
| TV4 · Đánh giá | 52 dòng kết quả cho bốn chế độ, 0 lỗi phân tích. [Biểu đồ](../G3-TV4-01/mode-comparison.svg), [phân tích lỗi](../../../../evaluation/error-analysis.md) và ma trận theo từng tập | Tái lập trên bản nhóm chốt |
| TV4 · Tài liệu | README, báo cáo, kịch bản, dàn ý slide, chỉ mục và checksum LF | Nhóm review, quay video dự phòng và ghi hash |
| Phát hành | [Freeze G3](../../../../configs/tv4/experiment-freeze-g3-final.json) tách mốc lịch sử | Chưa merge, chưa gắn tag. PR #21 cần TV1 review và đồng bộ số liệu trước khi dùng demo |
