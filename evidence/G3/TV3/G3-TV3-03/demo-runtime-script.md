# G3-TV3-03 · Kịch bản demo runtime 4 phút

Trạng thái demo là `pending`. Dùng binary B1, B2, P1 có sẵn của lab. Các mẫu thao tác với `marker.txt` trong thư mục làm việc. Dùng working directory riêng cho từng mẫu. Trước khi quay, ghi SHA-256 trên VM, snapshot, phiên bản công cụ, đường dẫn đến output static và thông tin phiên xem runtime. Điền [version matrix](version-matrix.csv) với các giá trị đã xác minh.

[Chỉ mục runtime full](../G3-TV3-01/runtime-full/run-index.csv) giúp tra đúng run ID, SHA-256, PID và log B1/B2/P1 khi chuẩn bị demo. Ở P1, review offline đề xuất link CreateFileW trong ba slot. Quan sát trực tiếp đường chọn API bằng hash vẫn cần bằng chứng riêng khi trình diễn. Giữ trạng thái demo `pending` đến khi thực hiện và lưu hiện vật.

| Thời gian | Trình chiếu | Lời dẫn và bằng chứng cần thu |
| --- | --- | --- |
| 0:00–0:25 | Hiện ba binary đã đối chiếu manifest và hai cửa sổ static/runtime. | “Static đọc cấu trúc của file PE. Runtime quan sát tiến trình cụ thể. Ba mẫu cùng dùng thao tác marker để so sánh cách gọi API.” |
| 0:25–1:15 | B1. Hiện import của API thao tác marker trong báo cáo PE. Trong phiên debugger của B1, quan sát lời gọi API tương ứng và đối chiếu với marker thực tế của lượt. | “Ở B1, PE khai báo API trong import. Khi chạy có thể đối chiếu lời gọi đã quan sát với API được khai báo.” Lưu mục import và quan sát runtime cùng SHA của B1. |
| 1:15–2:10 | B2. Hiện mục import liên quan đến `GetProcAddress`, sau đó cho thấy tên API yêu cầu và giá trị địa chỉ trả về trong phiên runtime. Nếu quan sát được, cho thấy đích của lần gọi gián tiếp cùng phiên. | “B2 tra API theo tên bằng GetProcAddress. Giá trị trả về là địa chỉ mà lời gọi gián tiếp sử dụng.” Ghi tên API, địa chỉ, module và PID khi các trường hiện trong debugger. |
| 2:10–3:20 | P1. Hiện báo cáo static của đúng binary và mô tả mẫu P1. Chuyển sang phiên runtime P1 đã xác minh SHA. Trình chiếu quan sát thật về việc nhận diện API bằng hash và đối chiếu địa chỉ resolve với đích lời gọi tiếp theo trong cùng tiến trình. | “P1 dùng hash trong đường chọn API. Quan sát runtime nối bước resolve với việc sử dụng địa chỉ API.” Nếu còn thiếu một mắt xích, ghi `not_measured` cho quan sát đó. |
| 3:20–4:00 | Đặt ba kết quả static cạnh ba quan sát runtime. Nếu có trace cùng lượt, hiện marker và PID. | “B1 khai báo import, B2 tra theo tên, P1 chọn theo hash. Module và địa chỉ gọi là quan sát của từng phiên runtime. Marker giúp đối chiếu tác động ra file.” |

Mỗi ảnh hoặc đoạn ghi hình thực tế cần sample, SHA-256, run ID, PID, timestamp có offset và tham chiếu tệp bằng chứng. Ghi tên module và RVA khi có để đối chiếu qua các phiên. Gắn bằng chứng x64dbg theo phiên của nó. Báo cáo Procmon lịch sử của bộ 39 lượt giữ `not_measured` cho API/memory. File demo và các phép đo trên VM còn `pending`.
