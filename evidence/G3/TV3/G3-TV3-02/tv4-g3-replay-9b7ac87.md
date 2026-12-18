# G3-TV3-02 · Replay G3 trên host và VMware

## Đối chiếu trên host ngày 18/12/2026

PR #18 ở `9c7eb86`. Đã fetch hai PR và chạy ở worktree riêng `D:/api-hashing-lab/.tv3-review/g3-tv4-9b7ac87` với HEAD `9b7ac87e96de95e440a8d5f7053c01468ac6707b`. [PR #22](https://github.com/beomdebear/api-hashing-lab/pull/22)

| Kiểm tra trên host | Kết quả |
| --- | --- |
| Môi trường | Windows NT 10.0.26300.0, PowerShell 5.1.26100.10248, Python 3.12.10 |
| ZIP evidence runtime | SHA-256 `64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d`, 382/382 checksum nội bộ, 39 dòng debugger khớp CSV đã khóa theo LF |
| `python -B scripts/generate_freeze_manifest.py --verify` | Exit 0, freeze 62/62, handover 132 tệp, 13 tham chiếu SHA binary |
| `python -B scripts/run_week8_eval.py --g3 --out-root "$env:TEMP/g3-tv3-9b7ac87-replay"` | Exit 0, dev 5, test 6, diagnostic 2 mẫu trong mỗi chế độ |
| Đối chiếu với TV4 | Khớp 52/52 dự đoán và kết quả theo mẫu, 12/12 tổng hợp split/chế độ, provenance và biểu đồ. Khi so kết quả, bỏ timestamp tạo, thời gian đo và đường dẫn tham chiếu đầu ra |
| Sai khác khi chạy | CIM trên host trả `Access denied` khi đọc OS. Phiên bản OS lấy từ `[Environment]::OSVersion`. Freeze và evaluator đều đạt |

Coverage 100%, 0 `analysis_failed`. D1 test có TP=4, TN=2, FP=0, FN=0, F1=1,0. D0 có một FP (B5). Dynamic-only có bốn FN trên test. Đây là replay sau test theo freeze G3.

Gói `D:/api-hashing-lab/.tv3-review/TV3-G3-VMware-9b7ac87.zip` có SHA-256 `02b04d06481d0971c3d5e802158fde9171b4c4c276e252519e83589d6d13d115`. Trên VMware, khôi phục snapshot sạch, giải nén gói và chạy `python -B .\replay-g3.py .\replay` theo `START-HERE-G3.md`. Lưu log, thư mục `replay` và ID snapshot vào [nhật ký tái lập](reproduction-log-template.md).

Host chỉ đọc evidence và chạy Python evaluator.

## Kết quả trên VMware

| Hạng mục | Giá trị ghi trong evidence |
| --- | --- |
| Snapshot và mốc nguồn | `clean-api-hashing-lab`, `9b7ac87` |
| Mốc ghi môi trường | `2026-12-17T21:31:34.5631427-08:00` |
| Môi trường | Microsoft Windows NT 10.0.26300.0, Python 3.12.10, PowerShell 5.1.26100.9444 |
| Lệnh replay | `python -B .\replay-g3.py .\replay` theo gói bàn giao, output `C:\TV3-G3-Replay\replay` |
| Kết quả theo log | `G3 REPLAY OK`, exit 0, freeze 62/62, 382/382 checksum của ZIP runtime đã khóa và 39 dòng debugger khớp đầu vào |
| Đối chiếu kết quả | Predictions và per-sample khớp TV4 trên 52/52 dòng (20 dev, 24 test, 8 diagnostic). Khớp 12/12 tổng hợp split/chế độ, metrics JSON, provenance và biểu đồ. Coverage 100%, 0 `analysis_failed` |

[ZIP evidence VMware](TV3-G3-reproduction.zip) được lưu nguyên byte, SHA-256 `19243af71fbbe667f1b67b564efb49a371bc9658744468b4a5ecbb2d3b6b8532`. Đã đọc đủ 56 mục và kiểm CRC toàn gói. `environment.txt` ghi snapshot, phiên bản và exit code. `vm-g3-replay.log` ghi stdout. `replay/` chứa đầu ra đối chiếu, dùng mốc chuẩn `9b7ac87` với trường thời gian đo, thời điểm tạo và đường dẫn tham chiếu đầu ra thay đổi theo phiên.

Phiên VMware xác minh evaluator trên telemetry đã lưu. [Kiểm SHA 13 binary và chạy marker B1/B2](vmware-marker-verification.md) đã đạt trong phiên riêng. Tái thu trace x64dbg vẫn mở. 39 lượt x64dbg có sẵn đã được TV4 nghiệm thu kỹ thuật. Operator TV3 đã xác nhận 18/18 hiệu chỉnh. Demo vẫn còn mở.
