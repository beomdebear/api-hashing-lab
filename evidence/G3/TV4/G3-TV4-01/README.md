# G3-TV4-01 · Đối soát đầu vào và chấm lại ngày 17/12/2026

TV4 đã chạy D1 v1.3.0 và evaluator trên ba tập. [inputs.json](inputs.json) chỉ ra đúng ba lần chạy TV2 theo split. [Tổng hợp](evaluation-summary-and-limitations.md) dẫn đến kết quả theo mẫu và biểu đồ.

## Đối soát gói TV3

| Minh chứng | Kết quả |
|---|---|
| `TV3-full-offline-review-proposed.zip` | SHA-256 `64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d` khớp sidecar. 382/382 tệp khớp `SHA256SUMS.txt` ở gốc |
| [debugger.csv](tv3-input/debugger.csv) | Bản gốc trong ZIP có SHA-256 `094a967c8338921e85d906572b9f26673101bfb52cc41cc9c8710a41a0b0ac74` trước chuẩn hóa LF. Đọc CSV ở gốc ZIP, giữ bảng cũ trong `review-history/` để truy vết |
| [Đối soát theo log](tv3-input/log-review.csv) | Trích cột từ `offline-review-reconciliation.csv`. 21 lượt được giữ nguyên và 18 lượt trước đó incomplete được đối soát lại trên log gốc. Tổng cộng 39 lượt, không cộng thêm lượt chạy |
| Định danh | 39 run ID và 39 bộ (SHA-256, batch, PID) riêng biệt. Mỗi mẫu có ba lượt success khớp SHA trên VM và manifest |
| Log gốc | Đối chiếu 39 SHA log, mốc ARMED, READY theo PID, exit và số đích khớp địa chỉ trả về trên cùng luồng. 21 lượt có một đích, 6 lượt có ba đích, 12 lượt không quan sát thấy đích liên kết |

Các đường dẫn `runs/...` tính từ gốc ZIP. ZIP và log gốc nằm ngoài Git. Một liên kết xác thực đủ cho nhận xét có phân giải động trong phạm vi theo dõi. Có lượt chỉ thu được một trong ba giá trị trả về. Không suy ra đã thu đủ mọi lời gọi hay đã chứng minh API hashing chỉ từ log.

## Cách kiểm tra

Từ gốc repo chạy `python scripts/run_week8_eval.py --g3`. Mỗi thư mục `*-eval` chứa `predictions-<split>.csv` cho bốn chế độ, `metrics.json`, `per-sample.csv` và các JSON của D1 tại `d1-out/`. Kết quả tĩnh SR-R1 chính thức lấy từ TV2. [Hướng dẫn tái lập](../../../../README.md) có lệnh chạy đối chứng chỉ dùng Procmon.

D1 chấm đủ 13/13 mẫu sau khi 18 lượt x64dbg được hiệu chỉnh trạng thái qua đối soát raw log và được operator TV3 xác nhận. Nếu giữ bảng review ban đầu (21 success, 18 incomplete), D1 trả analysis_failed ở 7/13 mẫu. Đây là hiệu chỉnh cách diễn giải evidence đã có, không phải 18 lượt chạy mới. Các bản review gốc vẫn nằm trong review-history để truy vết.
