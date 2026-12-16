# Quyết định chung của nhóm ngày 07/12/2026

- Nguồn: người dùng (TV2) báo trong phiên làm việc rằng nhóm "đồng ý hết", sau khi gửi tin đề xuất cho TV3 và TV4. **Chưa lưu tin hoặc ảnh gốc của TV3, TV4.** Tin của TV1 ở [2026-12-07-tv1-chon-phuong-an-A.md](2026-12-07-tv1-chon-phuong-an-A.md).
- Bảng dưới chỉ gồm các đề xuất có sẵn phương án để đồng ý. Câu hỏi mở không được suy ra thành câu trả lời.

## Nội dung được báo là đã đồng ý

| # | Nội dung | Người đồng ý | Nguồn |
|---:|---|---|---|
| 1 | Bộ binary chung là build `20261118-094956` của TV2 (gói `tv2-binaries-20261118-094956.zip`, 13 mẫu). Không ai tự build lại trong giai đoạn đánh giá | TV1, TV3, TV4 | TV1: tin nhóm. TV3, TV4: người dùng báo lại |
| 2 | TV4 giữ manifest và SHA-256 chính thức | TV1 đề xuất, TV4 | Người dùng báo lại |
| 3 | Nhãn: P1–P5, E1, E2 có API hashing; B1–B6 không có | TV4 | Người dùng báo lại |
| 4 | Split: dev B1, B2, P1, B3, B4; test P2–P5, E1, E2, B5, B6 | TV4 | Người dùng báo lại |
| 5 | `TV2C-B3..B6` dùng làm B3–B6 | TV4 | Người dùng báo lại |
| 6 | Phân tích lỗi: D0 báo nhầm TV2C-B5 | TV4 | Người dùng báo lại |
| 7 | D1 do TV4 tích hợp; TV2 gửi static features, TV3 gửi dynamic features | TV1 nêu, TV4 | Người dùng báo lại |
| 8 | D0 là baseline riêng. Static-only chỉ dùng static features TV2 giao cho D1 (hiện là rule `SR-R1`), không dùng trace hay memory | TV1 nêu hướng tương tự, TV4 | Người dùng báo lại |
| 9 | TV3 chạy lại batch Procmon trên bộ chung, gửi binary của TV3 để so byte, ghi module base của chính file `.exe` | TV3 | Người dùng báo lại |

## Còn mở

- Định dạng đầu vào D1 (JSON từng mẫu hay bảng CSV) và cách xử lý giá trị null.
- Ngày kết thúc tuần 7.
- Nơi đặt nhãn và split chính thức (thư mục `evaluation/` trên `dev` đang trống).
- TV2 chưa nhận binary của TV3.
- TV1 chưa trả lời R1–R13 và ba câu trong `tv2/G1-TV2-01/static-checklist.md`.

## Ảnh hưởng tới lock

Nhãn, split và mẫu đối chứng được đồng ý đúng như bản TV2 đang dùng, nên kết quả của lock 1.0.1 vẫn ứng với quyết định này. `configs/tv2/ground-truth-provisional.csv` và manifest thuộc lock nên giữ nguyên; trường `label_status` vẫn ghi `provisional_tv2_not_approved_by_tv4`. Khi TV4 công bố bản chính thức, TV2 so lại. Nếu khác, TV2 tạo manifest và lock mới, giữ nguyên kết quả cũ.

## Cần bổ sung

Lưu tin hoặc ảnh gốc của TV3, TV4 vào thư mục này.
