# TV3-auto-v2 · Tái lập quy trình thu runtime

Phiên `batch-06-auto-20261215-120716-409-cb5724` có 13 mẫu × 3 lượt x64dbg. Kết quả gốc là 21 `success` và 18 `incomplete`. TV4 nghiệm thu kỹ thuật D1 trên gói review offline với 39/39 lượt hợp lệ và 382/382 checksum nội bộ hợp lệ. TV3 đã đối chiếu SHA-256 ZIP với freeze G3 tại `9b7ac87`. Operator TV3 đã xác nhận 18/18 hiệu chỉnh. [Báo cáo kết quả](results.md) và [giới hạn quan sát](observation-limits.md) dùng chung [chỉ mục 39 lượt](run-index.csv).

## Đối chiếu ZIP và digest

Hai ZIP và các file `.sha256` hiện có tại thư mục gốc checkout `D:\api-hashing-lab`, bên ngoài worktree PR #18. Đã băm trực tiếp byte của hai ZIP và kiểm CRC cùng toàn bộ danh mục `SHA256SUMS.txt`. Cả hai sidecar gốc khớp ZIP cục bộ. ZIP review đã nghiệm thu nằm trong gói VMware. URI dùng chung của bản gốc còn `pending`.

| Gói | SHA-256 cục bộ và sidecar gốc | Dữ liệu sử dụng | Checksum nội bộ | URI bàn giao dùng chung |
| --- | --- | --- | --- | --- |
| `handoff-export-20261215-233542-188-cf11b4.zip` | `94587e828772be3355e9dde771d1d99fa7b67b07d2b1d82a93bd735dd1634de0` | Bản bàn giao gốc, gồm raw log, metadata và bảng review gốc | 357/357 | `pending` |
| `TV3-full-offline-review-proposed.zip` | `64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d` | Review đề xuất, bảng đối soát, review trước hiệu chỉnh và bản sao evidence | 382/382 | Nằm trong gói VMware G3-TV3-02 |

TV4 chốt ZIP review SHA-256 `64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d` trong `configs/tv4/experiment-freeze-g3-final.json`. TV3 băm lại ZIP cục bộ, xác minh 382/382 mục và đối chiếu đủ 39 dòng `debugger.csv` với đầu vào đã khóa. Giá trị `7022c9dc…` thuộc lần đối chiếu trước khi TV4 chốt digest. [Biên bản replay](../../G3-TV3-02/tv4-g3-replay-9b7ac87.md)

1. Dùng `Get-FileHash -Algorithm SHA256` cho từng ZIP và so với bảng trên. Đọc mục `SHA256SUMS.txt` của mỗi gói, đối chiếu SHA-256 trên byte của từng thành viên. Nếu cần xem file ngoài ZIP, giải nén mỗi gói vào một thư mục mới riêng.
2. Mở `run-index.csv`, tìm theo vai trò/slot hoặc `run_id`. Ghép `capture.json`, `process.json`, `debugger.csv` và log theo batch, run ID, SHA-256 và PID tiến trình mẫu. `debugger_pid` là PID của x64dbg. Join với manifest qua SHA-256 đầy đủ hoặc kiểm tra song song `manifest_sample_id`. `sample_id` trong `debugger.csv` chính là vai trò ngắn như B3.
3. Các cột `*_path` là đường dẫn nội bộ ZIP, phân biệt hoa thường. Raw, capture, process, marker và initial error có cùng đường dẫn trong hai gói. `review_path` trỏ đến nội dung review của gói đang đọc. `prior_review_copy_path` chỉ trỏ vào gói đề xuất khi review thay đổi. Ô đường dẫn trống nghĩa là hiện vật tương ứng vắng mặt hoặc mục lưu bản trước không áp dụng.
4. Đọc `offline-review-reconciliation.csv` để xem dòng log và căn cứ của từng cặp đề xuất. So SHA log với `capture.json` và so review cũ với `review-history/` và `review.before-offline-reconciliation.json`. Dùng `attempt-audit.csv` và `full-summary.csv` của đúng gói khi tổng hợp trạng thái. Fixture nằm riêng dưới `fixture/` và nằm ngoài mẫu số 39.

## Hồ sơ bàn giao trong PR #18

PR #18 ghi hồ sơ TV3 tại `9c7eb86`. Freeze cuối và kết quả chấm chuẩn ở [PR #22 tại 9b7ac87](https://github.com/beomdebear/api-hashing-lab/commit/9b7ac87e96de95e440a8d5f7053c01468ac6707b).

- [debugger.csv](debugger.csv) và [offline-review-reconciliation.csv](offline-review-reconciliation.csv) là bản sao nguyên byte từ ZIP review đề xuất. [review-history/](review-history/) giữ các bảng gốc, danh mục SHA-256 của bản gốc và digest ZIP nguồn. Danh sách `review-history/SHA256SUMS.txt` áp dụng cho gốc ZIP ban đầu.
- Các đường dẫn trong bảng và chỉ mục được tính từ gốc ZIP tương ứng. Ví dụ, mở `runs/B1_20261215-120735-834_a3905ed0/x64dbg.log.txt` trong ZIP bàn giao để tìm log của B1 slot 1. Cây raw và 18 bản review JSON trước hiệu chỉnh nằm trong archive nguồn. Gói VMware chứa ZIP review đã xác minh.
- Đối chiếu độc lập đã kiểm 39/39 đường dẫn log và SHA của từng log từ cả hai ZIP, 39 khóa run ID giữa hai bảng debugger, reconciliation, run-index và timing, 18 bản JSON trước hiệu chỉnh, cùng bản sao bốn tệp gốc trong `review-history/`. Phân bố lượt là dev 15, test 18, diagnostic 6.
- Giữ các sidecar cục bộ theo archive tương ứng.

## Trình tự thu lại trên VM

Quy trình dưới đây dựa trên giao diện script đã lưu và hồ sơ của phiên ngày 15/12/2026. Nhật ký lần tái lập trên snapshot sạch vẫn đang chờ [G3-TV3-02](../../G3-TV3-02/reproducibility-checklist.md).

1. Chuẩn bị Windows VM x64 ngắt mạng, Windows PowerShell 5.1, x64dbg và bộ binary TV2 `20261118-094956`. Đối chiếu SHA của manifest, 13 binary, x64dbg và driver với [cấu hình đã khóa](../collector-freeze.md#tv3-auto-v2--khóa-trước-tập-test). Ghi phiên bản, snapshot, múi giờ và đường dẫn. Dùng session mới, mỗi lượt có working directory riêng.
2. Dùng `TV3-auto-v2.zip` từ checkout gốc. Bản `TV3-Auto.ps1` trong gói khớp byte với `collector.ps1` trong handoff. Theo README trong gói, chạy `TV3-Auto.ps1 -Action Collect` trong VM để tạo session, thu fixture và pilot B1/B2/P1 × 3. Giữ lại lỗi và phiên đã thu nếu collector dừng. Khi cần phục hồi sau lỗi đóng debugger, đối chiếu bản `TV3-Resume.ps1` và điều kiện trong hồ sơ phục hồi trước khi tiếp tục phiên.
3. Dùng `TV3-Auto.ps1 -Action Review -Session $session` và `-Action Pack -Session $session` sau khi thu pilot. Xác nhận đúng session và chỉ ghi trạng thái có căn cứ từ log. `TV3-Full.ps1` yêu cầu các slot pilot hợp lệ và đa số kết quả pilot theo từng mẫu. Khi đã có tham chiếu nghiệm thu pilot thực tế của TV4, dùng `TV3-Full.ps1 -Action Collect -Session $session -TV4Approval $pilotAcceptanceReference`. Driver thu phần dev còn lại, ghi freeze rồi mới thu test và diagnostic. Đối chiếu timestamp với freeze trước khi tổng hợp.
4. Dùng `TV3-Full.ps1 -Action Review -Session $session` và `-Action Pack -Session $session` cho lượt mới. Driver review bỏ qua file `review.json` đã tồn tại. Với hiệu chỉnh offline, giữ gói gốc và ghi lý do, log hash, dòng log và bản review trước hiệu chỉnh trong gói riêng. Bàn giao ZIP cùng SHA-256. Ghi xác nhận TV4 cho đúng digest gói full khi có.

Ba batch Procmon lịch sử có [bộ báo cáo riêng](../README.md). Nếu cần tái lập filesystem coverage theo Procmon, dùng [quy trình PMC](../collector-freeze.md#preflight-pmc-trước-mỗi-batch) và provenance tương ứng.
