# Tracker TV1 — D08 API Hashing Lab

TV1 phụ trách chín nhiệm vụ. Vai trò review theo từng phần cần xác nhận trong hồ sơ ký nhận. Xem [checklist nghiệm thu](TV1-CHECKLIST.md), [hướng dẫn TV1](TV1-HUONG-DAN.md) và [các bước còn lại](TV1-NEXT-STEPS.md).

Batch `20261209-091442-620` và `20261211-203259-830` đạt **27/27 PASS từng batch** trên build chung `20261118-094956`, build con `20261118-094958-476`. R8 đã đóng với giới hạn, R9 ở `WAITING_REVIEW`. [So sánh hai batch](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)

| Nhiệm vụ | Trạng thái | Minh chứng đã có | Còn thiếu để nghiệm thu |
|---|---|---|---|
| [G1-TV1-01](../evidence/G1/TV1/G1-TV1-01/README.md) | WAITING_REVIEW | Có chín ảnh phiên 11/12, gồm preflight và hai ảnh đọc lại CSV khớp theo batch/run ID. | Thiếu đầu ra tuyến đầy đủ và chứng cứ mạng khi chạy. Chờ TV2 xem xét. |
| [G1-TV1-02](../evidence/G1/TV1/G1-TV1-02/README.md) | IN_PROGRESS | B1/B2 6/6 PASS mỗi batch. Có logs, marker, imports lịch sử và strings TV2 cùng SHA-256 bộ chung. | Lưu `missing` cho strings/source commit lịch sử theo R8. Đã có bảng ảnh cờ marker theo run và marker gốc. Ảnh mở nội dung marker và review nhiệm vụ còn thiếu. |
| [G1-TV1-03](../evidence/G1/TV1/G1-TV1-03/README.md) | IN_PROGRESS | P1 3/3 PASS mỗi batch. CSV audit DJB2 lịch sử có ba dòng kết quả. | Exit gốc của tiến trình audit, hồ sơ kiểm tra đường lỗi, review TV2. Trace cùng SHA-256 nếu dùng minh họa. |
| [G2-TV1-01](../evidence/G2/TV1/G2-TV1-01/README.md) | IN_PROGRESS | P2/P3 6/6 PASS mỗi batch. Có nguồn/cấu hình, bảng hash và đầu ra build audit lịch sử. | Log chạy audit FNV-1a/CRC32, phạm vi DLL/Windows build và review TV2. |
| [G2-TV1-02](../evidence/G2/TV1/G2-TV1-02/README.md) | IN_PROGRESS | P4/P5/E1/E2 12/12 PASS mỗi batch. P4/P5 exit 0, marker đúng. E1/E2 exit 10/20, vắng marker. | Có ảnh bảng exit code/cờ marker của bốn mẫu. Ảnh nội dung marker, ảnh thư mục E1/E2 và review còn thiếu. Trace cùng SHA-256 từ TV3 nếu trình bày thứ tự resolve P5 theo quan sát. |
| [G2-TV1-03](../evidence/G2/TV1/G2-TV1-03/README.md) | IN_PROGRESS | 27/27 PASS mỗi batch, đủ ba lượt mỗi mẫu. Đã đối chiếu hai build ID và SHA-256. | Audit collision, kiểm tra không ghi đè riêng, quyết định R9 và ký nhận bàn giao với TV2/TV4. |
| [G3-TV1-01](../evidence/G3/TV1/G3-TV1-01/README.md) | IN_PROGRESS | Có bảng bất thường và đối chiếu 12 dấu hiệu từ minh chứng TV2. 0 FAIL, 0 timeout, 0 lỗi runner ghi nhận. | Trace/collector TV3 cùng SHA-256, prediction và kết quả D1 của TV2/TV4 khi có. |
| [G3-TV1-02](../evidence/G3/TV1/G3-TV1-02/README.md) | IN_PROGRESS | Bản thảo báo cáo và demo đã dùng kết quả riêng từng batch. Có ảnh bảng correctness 11/12. | Video thử và ảnh của buổi demo, review và số liệu detector được duyệt nếu trình bày. |
| [G3-TV1-03](../evidence/G3/TV1/G3-TV1-03/README.md) | IN_PROGRESS | Checklist ký nhận đã bổ sung hai batch, checksum và nguồn/cấu hình đã xác minh. | R9, ngoại lệ build lại nếu áp dụng, manifest/split/evaluator, runtime cùng SHA-256 và review ký nhận. |

TV3 cần cung cấp telemetry và trạng thái collector trên đúng SHA-256 bộ chung. TV4 cần chốt manifest, nhãn, split và evaluator. Phạm vi review PR #11 hiện là hồ sơ TV1 và các minh chứng đính kèm.

## Rà soát kiểm tra bổ sung

Phạm vi kiểm kê gồm `artifacts/`, các minh chứng TV1 và fixture có trong repo. Các EXE audit chỉ được tính SHA-256.

| Hạng mục | Hiện có | Còn thiếu |
|---|---|---|
| Audit DJB2 lịch sử | CSV và build log công bố khớp byte bản lưu. Cả ba dòng ghi `matches=1`, `name_equal=1`, `address_equal=1`, `status=0`. | Transcript hoặc log exit của tiến trình audit và thông tin phiên/DLL được audit. `status=0` là kết quả từng dòng. [Hồ sơ DJB2](../evidence/G1/TV1/G1-TV1-03/README.md) |
| Audit FNV-1a, CRC32 và DJB2 seed 1337 | Các build log, EXE và manifest cục bộ của build `20261103-082456-391`. SHA-256 của cả bốn EXE audit trong build khớp manifest. | Log chạy, exit và kết quả đối chiếu collision trên DLL/Windows build được ghi cụ thể cho từng cấu hình. |
| Kiểm tra không ghi đè | Batch có thư mục riêng cho từng run và marker hợp lệ ở lượt thành công. | Kết quả thử với marker tồn tại trước, exit đúng kỳ vọng và đối chiếu byte trước/sau. |
| Đường lỗi | Hai batch có E1/E2 mặc định, mỗi mẫu ba lượt/batch, exit 10/20, vắng marker. | Hồ sơ các đường lỗi bổ sung ngoài E1/E2 mặc định, ví dụ lỗi tạo marker khi tệp đã tồn tại. |
| Demo và ký nhận | Có bản thảo demo, ảnh bảng correctness theo run và checklist ký nhận. | Video thử, ảnh buổi demo và xác nhận ký nhận theo đúng build/SHA-256. |

## Phần việc theo thành viên

| Thành viên | Phần việc còn lại |
|---|---|
| TV1 | Tìm lại transcript hoặc bản ghi mạng gốc của phiên 11/12 nếu còn, rà phần minh chứng lịch sử và hoàn thiện kịch bản demo. Audit, thử không ghi đè/đường lỗi và quay demo là phần TV1 có thể tự thực hiện trong đợt thực nghiệm được phép sau. |
| TV2 | Xem hồ sơ R9 và quyết định về giới hạn mạng lúc chạy. Xác nhận các mục TV2 phụ trách review/ký nhận và cung cấp đầu ra tĩnh cho TV4 theo SHA-256 bộ chung. |
| TV3 | Bàn giao trace, dynamic features và trạng thái collector trên đúng SHA-256 bộ chung. Bổ sung định danh phiên, PID, module và RVA khi có. |
| TV4 | Chốt manifest, nhãn và split. Cung cấp tích hợp D1, prediction và kết quả evaluator. |
