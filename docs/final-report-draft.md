# Đồ án D08 · Phát hiện API hashing trên Windows x64

## 1. Câu hỏi nghiên cứu

Làm thế nào để phân biệt một chương trình chọn hàm bằng hash với một chương trình vừa tính hash dữ liệu vừa gọi hàm theo tên? Trên sáu mẫu test của nhóm, D0 báo nhầm B5. Quy tắc tĩnh SR-R1 và bộ tích hợp D1 đều phân loại đúng cả sáu. Dữ liệu động giúp giải thích hoạt động đã diễn ra, nhưng chưa cho thấy mức tăng F1 so với SR-R1.

Trong PoC của nhóm, chương trình đối chiếu giá trị hash của tên export rồi dùng tên khớp với `GetProcAddress`. Cách tự tính địa chỉ qua bảng hàm hoặc duyệt PEB chưa được kiểm thử. Kết quả chỉ nhận diện kỹ thuật. Các chương trình lab chạy trong Windows VM cô lập, có snapshot, ngắt mạng.

## 2. Dữ liệu và kiểm soát phiên bản

[Manifest](../evaluation/manifest.csv) ghi 13 binary của build `20261118-094956`, MSVC `cl.exe 19.44.35221.0`, x64. B3–B6 có trạng thái `accepted_control`. Thay đổi này chỉ cập nhật trạng thái quản lý, giữ nguyên SHA-256, nhãn và [phân tập](../evaluation/split.json).

| Tập | Mẫu | Mục đích |
|---|---|---|
| dev | B1–B4, P1 | Phát triển quy tắc với các đối chứng và DJB2 |
| test | B5, B6, P2–P5 | Kiểm tra đối chứng khó, FNV-1a, CRC32, đổi seed, đổi thứ tự |
| diagnostic | E1, E2 | Tách trường hợp hash sai và dừng sớm khỏi mẫu số test |

TV1 xác nhận [27/27 lượt correctness R9](../evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) trên 9 mẫu. B1, B2 và P1 cùng tạo marker dù cơ chế gọi khác nhau. E1/E2 thoát trước marker. Các lượt TV1 và TV3 được liên kết theo SHA-256, không gộp thành cùng phiên.

## 3. Phương pháp

### Phân tích tĩnh

[Ảnh B1/B2](../evidence/G1/TV2/G1-TV2-02/images/) cho thấy sự khác biệt giữa import trực tiếp và phân giải theo tên. [D0](../evidence/G2/TV2/G2-TV2-01/images/) kiểm tra các dấu hiệu rời trên binary. [SR-R1](../configs/tv2/static-only.json) yêu cầu năm quan hệ `export → hash → compare → select → resolve`. [P1 trên Ghidra](../evidence/G1/TV2/G1-TV2-03/images/) còn có bước dùng con trỏ, được báo cáo riêng.

![P1 đối chiếu tên export và giá trị hash](../evidence/G1/TV2/G1-TV2-03/images/P1-2-export-hash-compare.png)

### Phân tích động và ghép dữ liệu

TV3 cung cấp 39 lượt Procmon và 39 lượt x64dbg. Với từng SHA-256, ba lượt Procmon theo dõi vòng đời, ba lượt debugger đo phân giải và gọi gián tiếp. TV4 đã [đối soát log](../evidence/G3/TV4/G3-TV4-01/README.md) của 39 lượt debugger, gồm 18 lượt được rà soát lại từ dữ liệu gốc. Có 27 lượt ghi nhận ít nhất một liên kết và 12 lượt không thấy liên kết trong phạm vi quan sát.

[D1 v1.3.0](../detectors/d1/d1_detector.py) kiểm tra định danh, loại lượt trùng, yêu cầu ít nhất hai lượt hợp lệ và gộp theo đa số. Nếu thiếu dữ liệu động hợp lệ thì trả `analysis_failed`. Nếu phép đo hợp lệ nhưng đường chạy không đi qua đoạn phân giải, D1 vẫn có thể kết luận nhờ bằng chứng tĩnh. Nhánh `static-only` nội bộ của D1 yêu cầu thêm `resolve_to_pointer_use` và chấp nhận `heuristic` ở trường ngoài lõi. **Số liệu static-only chính thức dùng SR-R1 của TV2**.

### Chấm điểm

Chỉ [evaluator](../evaluation/evaluate.py) đọc nhãn để chấm. `api_hashing_detected` là dương, `dynamic_resolution_observed` và `not_detected` là âm. Lỗi phân tích được báo riêng và loại khỏi ma trận nhầm lẫn. Coverage bằng số mẫu chấm được chia tổng số mẫu. Khi mẫu số bằng 0, metric là `null`.

## 4. Kết quả và phân tích lỗi

[Lock 1.0.1](../configs/tv2/locks/rule-lock-1.0.1.json) của TV2 ở commit `1befa67` có trước lượt test 11/12/2026. D1 được hoàn thiện từ 13–15/12. [Freeze G3](../configs/tv4/experiment-freeze-g3-final.json) ghi nhận bản chấm lại ngày 17/12 sau khi đã xem test. Lượt lịch sử thiếu phép đo API từ Procmon và thiếu JSON tĩnh trên test/diagnostic. Lượt này dùng đủ dữ liệu, D1 chấm 13/13 với 0 lỗi phân tích.

| Test | TP | TN | FP | FN | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D0 | 4 | 1 | 1 | 0 | 0.800 | 1 | 0.889 | 0.500 |
| SR-R1 | 4 | 2 | 0 | 0 | 1 | 1 | 1 | 0 |
| D1 | 4 | 2 | 0 | 0 | 1 | 1 | 1 | 0 |
| Dynamic-only | 0 | 2 | 0 | 4 | Không xác định | 0 | 0 | 0 |

[Bảng theo mẫu](../evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv) cho thấy ở B5, hash dữ liệu và phân giải hàm theo tên là hai hoạt động độc lập. D0 báo nhầm. D1 ghi `dynamic_resolution_observed` và phân loại âm đúng. Trên E1/E2, D0, SR-R1 và D1 đều TP. Dynamic-only trả `not_detected` ở cả hai. Xem [phân tích lỗi](../evaluation/error-analysis.md) và [bảng đầy đủ](../evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md).

![B5 phân giải theo tên](../evidence/G3/TV2/G3-TV2-01/images/B5-FP-D0-resolve-by-name.png)

## 5. Giới hạn và kết luận

FPR của D0 là 1/2 mẫu âm, còn SR-R1 và D1 là 0/2. Người viết quy tắc biết mã nguồn. Hai mẫu âm và một lần chấm lại sau khi hoàn thiện D1 chưa đủ để suy rộng kết quả. Trên [probe của TV2](../tv2/G3-TV2-02/static-detector-report.md), MSVC `/O2` vẫn xác minh được chuỗi ở P1, P3. Hai probe GCC `-O2` dừng ở `partial` do hết ngân sách. Kết quả tiếp theo cần được kiểm tra trên mẫu độc lập, với phiên bản bộ phát hiện cố định trước khi mở tập đánh giá.

## 6. Kiểm chứng tái lập độc lập

TV3 đã tái lập theo commit 9b7ac87 của PR #22 trên snapshot clean-api-hashing-lab. TV4 review evidence tại 8b30091 của PR #18, xác nhận 52/52 dòng kết quả và 12/12 tổ hợp split/mode khớp, bảng SHA binary 13/13, hai lượt B1/B2 exit 0 và marker khớp. [Biên bản VMware](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/tv4-g3-replay-9b7ac87.md) và [kiểm chứng binary](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md) lưu minh chứng. G3-TV3-02 đủ điều kiện nghiệm thu trong phạm vi này. Demo runtime và video dự phòng còn mở.

## 7. Hồ sơ runtime TV3 trong dev

[PR #18](https://github.com/beomdebear/api-hashing-lab/pull/18) đã merge tại 44a8f5d. [Kiểm chứng marker VMware](../evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md) xác nhận 13 SHA binary và hai lượt B1/B2. Báo cáo giữ kết quả đánh giá ở bản chuẩn 9b7ac87 để đối chiếu lần tái lập.

D1 chấm đủ 13/13 mẫu sau khi 18 lượt x64dbg được hiệu chỉnh trạng thái qua đối soát raw log và được operator TV3 xác nhận. Nếu giữ bảng review ban đầu (21 success, 18 incomplete), D1 trả analysis_failed ở 7/13 mẫu. Đây là hiệu chỉnh cách diễn giải evidence đã có, không phải 18 lượt chạy mới. Các bản review gốc vẫn nằm trong review-history để truy vết.
