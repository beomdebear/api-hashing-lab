# G1-TV3-02 · Phân tích động B1/B2

Windows 11 x64 trong VMware, ngày 22/11/2026. [sessions.csv](sessions.csv) ghi từng phiên. [api-resolution.csv](../api-resolution.csv) lưu các quan sát debugger. `source_commit` ghim commit chứa minh chứng và `evidence_path` tính từ repo root. Mốc CreateFile lấy từ Event Properties. Mốc debugger lấy từ đồng hồ trong ảnh, độ phân giải phút. Múi giờ và thời điểm bắt đầu chưa xác minh. Hai ID Procmon lấy từ tên thư mục xuất hiện cả trong ảnh PowerShell và đường dẫn marker. Ảnh Procmon hiển thị TID. PID Procmon và run ID gốc của các phiên debugger còn thiếu.

| Mẫu | Build host và SHA-256 theo manifest local | SHA-256 VM | Build TV1 ban đầu và SHA-256 |
|---|---|---|---|
| B1 | `20261122-173007-790` · `E6278FF506CC69CCACA40FCF0A67BAC369540213B4B7422C7843E22FDF2EDFAC` | `not_verified` | `20261102-071051-495` · `8BC030497FBF144C3A6A0BDA35EC8E474111686A687FD9A660B97B5DDE88F327` |
| B2 | `20261122-173128-341` · `6AB1B272F73766EEA3DB8015EBDA6CEF2D4698CDA1198AC4D29829706317FF09` | `not_verified` | `20261103-075931-423` · `546C2B771087AD12A470632AD6CA83B1960BCD4901D02DFD3EBAEFDBB22AB183` |

Nguồn host là `artifacts/builds/tv1/<build_id>/build-manifest.csv` và `artifacts/runs/tv1/` trong workspace gốc. Correctness PASS thuộc lượt host `20261122-173106-409-B1-1` và `20261122-173202-757-B2-1`. Manifest host thiếu source commit. Nguồn bàn giao là `evidence/G1/TV1/G1-TV1-02/{B1,B2}-correctness-summary.csv` tại commit `c6c7a7a2ea82d588b7151cf6b6dd7cecd352e574`. Xác minh SHA VM cần log hoặc bản sao binary liên kết được với đúng phiên.

- Ảnh Procmon ghi CreateFile và WriteFile của B1/B2. Ảnh PowerShell ghi exit 0 cho hai thư mục tương ứng.
- PID 8560 ghi ba giá trị RAX sau phân giải theo tên. PID 8088 xác minh riêng đích gọi gián tiếp CreateFileW qua RIP sau Step Into. Địa chỉ đích và base của 8088 lấy từ ảnh của chính PID đó. RVA bằng địa chỉ API trừ module base. `not_verified` thể hiện thiếu xác minh. `false` dành cho kết quả âm tính có bằng chứng.
- Exit 30 được ghi trong README gốc tại commit nguồn với trạng thái `not_verified`. Code tham chiếu `samples/benign/B2_dynamic_name/main.c` tại `c6c7a7a2ea82d588b7151cf6b6dd7cecd352e574` gán 30 khi tạo file trả về `INVALID_HANDLE_VALUE`. Ảnh `B2_CreateFileW_indirect_call.png` cũng hiển thị nhánh mã sau kiểm tra handle. PID của lần thoát 30, timestamp, log thực thi và giá trị `GetLastError` còn `missing`, nên nguyên nhân cụ thể của lần chạy vẫn chưa xác minh.
- PML, CSV thô, PMC, phiên bản Procmon, log debugger và cấu hình gốc đều `missing` trong cây Git và artifacts local đã kiểm tra. Ảnh x64dbg hiển thị May 27 2026 (TitanEngine).

## Thu lại trên VM

Dùng `Get-FileHash -LiteralPath $exe -Algorithm SHA256` đối chiếu manifest. Tạo thư mục sạch riêng cho mỗi run. Trong Procmon, lọc Process Name theo B1.exe hoặc B2.exe, bật File System và Process/Thread, tắt Drop Filtered Events, lưu PMC và ghi phiên bản. Bắt đầu capture trước khi mở tiến trình. Dừng sau khi thoát, lưu toàn bộ PML và xuất CSV với Process Start/Exit cùng sự kiện marker. Lưu thư mục chạy, timestamp kèm múi giờ, PID, SHA và exit code. Với mỗi phiên x64dbg, lưu PID, SHA, timestamp, Memory Map, kết quả resolve và ảnh đích gọi cùng hồ sơ.
