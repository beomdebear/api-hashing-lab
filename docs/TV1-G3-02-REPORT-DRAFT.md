# G3-TV1-02 — Bản thảo báo cáo và demo

## Mục tiêu và phạm vi

Đồ án D08 dùng các mẫu Windows x64 có tác vụ ghi file marker để khảo sát cách chương trình tìm và gọi API, rồi đối chiếu dấu hiệu tĩnh với quan sát lúc chạy. TV1 phụ trách mẫu và correctness. TV2 phụ trách phân tích tĩnh, TV3 thu runtime, TV4 quản lý manifest và đánh giá, gồm D1. Bộ tham chiếu gồm 13 mẫu của TV2, build `20261118-094956`, đã đối chiếu SHA-256. Phiên bản và checksum từng mẫu nằm trong [hồ sơ xác minh](TV1-COMMON-BINARY-CHECK.md).

## Ba cơ chế và vai trò của các mẫu

| Mẫu | Cơ chế so sánh | Vai trò |
|---|---|---|
| B1 | API mục tiêu được khai báo qua static imports. Windows giải quyết các import khi nạp chương trình. | Mốc so sánh cho import trực tiếp. |
| B2 | Chương trình tìm địa chỉ API lúc chạy dựa trên tên rõ. | Đối chứng cho dynamic resolution theo tên. Sự hiện diện của lời gọi resolve chỉ là một dấu hiệu. |
| P1 | Chương trình đối chiếu hash của tên export với giá trị mục tiêu được tính trước, rồi dùng tên tìm được để lấy địa chỉ. | Mẫu tham chiếu có API hashing. Phần tra cứu chuyển từ tên rõ trong mã sang giá trị hash mục tiêu, trong khi tên và đích gọi vẫn có thể quan sát lúc chạy. |
| B3–B6 | B3 dùng bảng tên, B4 băm dữ liệu, B5 băm dữ liệu và resolve theo tên, B6 duyệt export rồi so tên. | Đối chứng giúp đánh giá liệu detector có nhầm các dấu hiệu xuất hiện riêng lẻ với việc dùng hash để chọn API hay không. |

```mermaid
flowchart LR
    B1["B1 · Static imports"] --> Task["Tác vụ ghi marker"]
    B2["B2 · Tra địa chỉ theo tên rõ"] --> Task
    P1["P1 · Chọn tên bằng đối chiếu hash"] --> Res["Lấy địa chỉ từ tên tìm được"]
    Res --> Task
```

| Mẫu | Yếu tố thay đổi so với P1 |
|---|---|
| P1 | Mẫu tham chiếu dùng DJB2. |
| P2 | Đổi hàm hash sang FNV-1a. |
| P3 | Đổi hàm hash sang CRC32. |
| P4 | Đổi seed DJB2. |
| P5 | Đổi thứ tự tìm địa chỉ, giữ tác vụ ghi marker. |

E1 và E2 kiểm tra điều kiện dừng. E1 được thiết kế để dừng khi không tìm thấy tên phù hợp. E2 mặc định dừng trước bước resolve. Hai mẫu vẫn mang nhãn có mã API hashing theo quy ước bộ mẫu. Kỳ vọng mặc định E1 exit 10 và E2 exit 20, cả hai không có marker. Mỗi batch bộ chung xác nhận cả sáu lượt E1/E2 khớp mã thoát và trạng thái marker dự kiến.

## Marker, correctness và detector

- Marker là file 16 byte chứa `D08 LAB MARKER` và CRLF. Marker cùng mã thoát cho biết tác vụ chuẩn có diễn ra đúng kịch bản.
- Correctness xét mã thoát, trạng thái timeout và marker theo kỳ vọng của từng mẫu. E1/E2 đạt khi dừng đúng kịch bản và không tạo marker. SHA-256 liên kết kết quả với đúng binary, còn run ID phân biệt các lần chạy.
- Detector dự đoán sự hiện diện của cơ chế API hashing từ dữ liệu quan sát. So dự đoán với nhãn và split do nhóm quản lý để đánh giá. Marker giống nhau ở B1/B2/P1 nên chỉ dùng để kiểm tra tác vụ, còn việc phân biệt cơ chế cần bằng chứng tĩnh hoặc runtime.

## Minh chứng và giới hạn

- B1/B2/P1 lịch sử có mỗi mẫu một run PASS trên các SHA-256 riêng. Log imports B1/B2 và CSV audit DJB2 đã có. Log strings lịch sử và transcript ghi exit của tiến trình audit vẫn thiếu. CSV audit chỉ cho biết kết quả từng dòng trên các mục đã kiểm.
- ZIP và 13 EXE của bộ chung đã khớp SHA-256 với manifest trong gói. Các tệp nguồn TV1 được liệt kê khớp `0620b59`. Cây build có thay đổi chưa commit, nên đối chiếu chỉ bao phủ danh sách input đã ghi.
- Hai batch `20261209-091442-620` và `20261211-203259-830` có 27/27 PASS từng batch, 0 FAIL, 0 timeout, 0 lỗi runner ghi nhận. Hai ảnh PowerShell đọc lại CSV khớp batch 11/12 theo run ID và dùng được để trình bày kết quả. R9 ở `WAITING_REVIEW`, còn giới hạn về bằng chứng mạng lúc chạy. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md) · [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)
- TV2 đồng ý đóng R8 với giới hạn và cung cấp strings B1/B2 cùng SHA-256 bộ chung. Phần lịch sử vẫn ghi `missing` tại các mục chưa tìm được. [Đối chiếu 12 dấu hiệu từ tài liệu TV2](../evidence/G3/TV1/G3-TV1-01/STATIC-CHECKLIST-REVIEW.md)

| Hạng mục | Tình trạng minh chứng |
|---|---|
| Correctness bộ chung | 27/27 PASS ở từng batch, ba lượt mỗi mẫu. B1/B2/P1–P5 exit 0 và marker đúng. E1 exit 10, E2 exit 20, cả hai vắng marker. |
| Runtime/module map | — Chờ TV3 cung cấp trace và collector status trên cùng SHA-256. |
| D1 và số liệu đánh giá | — Chờ TV4 xác nhận manifest/split, prediction và kết quả evaluator. |
| Ảnh và video demo | — Có ảnh bảng correctness từ CSV. Chờ ảnh và video phiên demo thật, kèm đúng build và run ID. |

## Kịch bản demo

1. Mở bằng mục tiêu và sơ đồ ba cơ chế. Hiện build ID chung và checksum đã xác minh để xác định bộ mẫu.
2. So sánh B1, B2 rồi P1 theo bảng. Dùng log imports đã công bố của B1/B2 như minh chứng **lịch sử**, ghi đúng build trên hình. Giải thích vì sao cùng một marker vẫn có thể tương ứng ba cơ chế khác nhau.
3. Trình bày P4 hoặc P5 để minh họa biến thể, rồi E1/E2 để giải thích điều kiện dừng và tiêu chí correctness. Trình bày log batch mới theo thứ tự này. Ảnh và video thử còn cần bổ sung.
4. Chốt bằng ba câu hỏi độc lập: binary có đúng phiên bản, mẫu có thực hiện đúng kịch bản và detector có dự đoán đúng cơ chế. Bổ sung bảng runtime/D1 khi nhóm có số liệu.

## Câu hỏi phản biện dự kiến

| Câu hỏi | Trả lời dự kiến |
|---|---|
| Cùng tạo marker, dựa vào đâu phân biệt B1/B2/P1? | Marker là điều kiện correctness. Phân biệt dựa trên cách tìm địa chỉ API và bằng chứng liên kết thao tác đó với API mục tiêu. |
| Thấy phép hash hoặc dynamic resolution đã đủ để kết luận chưa? | Cần quan hệ giữa dữ liệu được băm, việc chọn tên/API và bước resolve. B3–B6 giúp kiểm tra các trường hợp có dấu hiệu rời rạc. |
| E1/E2 không có marker thì vì sao vẫn có thể đạt correctness? | Mỗi mẫu có kịch bản mong đợi riêng. Điều kiện dừng và việc marker vắng mặt là một phần của kịch bản E1/E2 mặc định. |
| SHA-256 khớp chứng minh điều gì? | Bản kiểm tra có cùng byte với bản tham chiếu. Chứng cứ hành vi cần run trên môi trường đã ghi nhận. |
| Audit DJB2 có chứng minh không có collision ở mọi nơi? | Phạm vi chỉ gồm các hash mục tiêu và module được audit. Hồ sơ lịch sử còn thiếu log exit tiến trình. |
| Có thể báo kết quả detector hoặc D1 ngay không? | Chờ prediction, trace và kết quả evaluator tương ứng với manifest/split chính thức. Báo cáo hiện để trống các số liệu đó. |

Căn cứ nội dung: [hướng dẫn TV1](TV1-HUONG-DAN.md), [phản hồi review](TV1-REVIEW-RESPONSE.md) và [hồ sơ P1 lịch sử](../evidence/G1/TV1/G1-TV1-03/README.md).

## Minh chứng đã xác minh cho phần trình bày

Dùng log batch mới để minh họa marker, kèm run ID và manifest định danh bộ chung. Dùng bảng TV2 để minh họa khác biệt giữa dự đoán kỹ thuật và hành vi mẫu. D0 có một FP trên B5 và không có FN trong tám mẫu test do TV2 báo cáo. Các dự đoán này nhận diện kỹ thuật API hashing, với phạm vi đánh giá giới hạn ở bộ mẫu công bố. D1 vẫn chờ số liệu TV4. [Đầu ra đối chiếu](TV1-TV3-HANDOFF.md)

Luồng diễn giải: **B1** import có sẵn → ghi marker. **B2** tìm theo tên → ghi marker. **P1** chọn API theo hash → ghi marker. Với E1/E2, điều kiện dừng và việc marker vắng mặt thuộc tiêu chí correctness dự kiến. Chỉ đưa ảnh và video thực nghiệm vào bản cuối sau khi đối chiếu run ID, build, SHA-256 và phạm vi VM. Log checker bộ chung ghi rõ build con, SHA-256 và run ID.

## Kết quả correctness và trạng thái demo

Tỷ lệ PASS từng batch là **100% (27/27)**. Mọi lượt trong hai batch ghi `collector_status=not_collected`. Kết quả D1, ảnh và video demo vẫn chờ minh chứng. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
