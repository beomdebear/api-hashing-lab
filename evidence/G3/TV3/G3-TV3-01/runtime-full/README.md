# TV3-auto-v2 · Tái lập quy trình thu runtime

Phiên `batch-06-auto-20261215-120716-409-cb5724` có 13 mẫu × 3 lượt x64dbg. Kết quả gốc là 21 `success` và 18 `incomplete`. TV4 nghiệm thu kỹ thuật D1 trên gói review offline với 39/39 lượt hợp lệ và 382/382 checksum nội bộ hợp lệ. Nghiệm thu cuối của archive còn `blocked` và 18 hiệu chỉnh còn chờ xác nhận operator. [Báo cáo kết quả](results.md) và [giới hạn quan sát](observation-limits.md) dùng chung [chỉ mục 39 lượt](run-index.csv).

## Đối chiếu ZIP và digest

Hai ZIP và các file `.sha256` hiện có tại thư mục gốc checkout `D:\api-hashing-lab`, bên ngoài worktree PR #18. Đã băm trực tiếp byte của hai ZIP và kiểm CRC cùng toàn bộ danh mục `SHA256SUMS.txt`. Cả hai sidecar gốc khớp ZIP cục bộ. URI dùng chung cho hai gói full còn `pending`.

| Gói | SHA-256 cục bộ và sidecar gốc | Dữ liệu sử dụng | Checksum nội bộ | URI bàn giao dùng chung |
| --- | --- | --- | --- | --- |
| `handoff-export-20261215-233542-188-cf11b4.zip` | `94587e828772be3355e9dde771d1d99fa7b67b07d2b1d82a93bd735dd1634de0` | Bản bàn giao gốc, gồm raw log, metadata và bảng review gốc | 357/357 | `pending` |
| `TV3-full-offline-review-proposed.zip` | `64458e8fe1514c13de5331d60dbb1fe4950794a4042196da69a1d22b5688441d` | Review đề xuất, bảng đối soát, review trước hiệu chỉnh và bản sao evidence | 382/382 | `pending` |

TV4 báo SHA-256 `7022c9dca0d4dbdc748af3089f5b8b5d34de19613a37fddf6f3d3a93e3ee6276` cho ZIP đã nhận. Các ZIP tìm được ở checkout, worktree và thư mục bàn giao pilot đều có digest khác giá trị này. `evidence/G3/TV3.zip` có digest `61eee89fef64b11aaf37a32b6961d7235fd4e7cc6811c269576e4017a890e440` và chứa bản đóng gói tài liệu. Cần byte ZIP phía TV4 để xác định nguyên nhân chênh lệch. Giữ hai sidecar gốc vì cả hai đã khớp với ZIP cục bộ.

1. Dùng `Get-FileHash -Algorithm SHA256` cho từng ZIP và so với bảng trên. Đọc mục `SHA256SUMS.txt` của mỗi gói, đối chiếu SHA-256 trên byte của từng thành viên. Nếu cần xem file ngoài ZIP, giải nén mỗi gói vào một thư mục mới riêng.
2. Mở `run-index.csv`, tìm theo vai trò/slot hoặc `run_id`. Ghép `capture.json`, `process.json`, `debugger.csv` và log theo batch, run ID, SHA-256 và PID tiến trình mẫu. `debugger_pid` là PID của x64dbg. Join với manifest qua SHA-256 đầy đủ hoặc kiểm tra song song `manifest_sample_id`. `sample_id` trong `debugger.csv` chính là vai trò ngắn như B3.
3. Các cột `*_path` là đường dẫn nội bộ ZIP, phân biệt hoa thường. Raw, capture, process, marker và initial error có cùng đường dẫn trong hai gói. `review_path` trỏ đến nội dung review của gói đang đọc. `prior_review_copy_path` chỉ trỏ vào gói đề xuất khi review thay đổi. Ô đường dẫn trống nghĩa là hiện vật tương ứng vắng mặt hoặc mục lưu bản trước không áp dụng.
4. Đọc `offline-review-reconciliation.csv` để xem dòng log và căn cứ của từng cặp đề xuất. So SHA log với `capture.json` và so review cũ với `review-history/` và `review.before-offline-reconciliation.json`. Dùng `attempt-audit.csv` và `full-summary.csv` của đúng gói khi tổng hợp trạng thái. Fixture nằm riêng dưới `fixture/` và nằm ngoài mẫu số 39.

## Hồ sơ bàn giao trong PR #18

Mốc đối chiếu tích hợp là dev `27f74c5` sau [PR #15](https://github.com/beomdebear/api-hashing-lab/pull/15) và [PR #16](https://github.com/beomdebear/api-hashing-lab/pull/16). Commit và checksum TV4 dùng khi nghiệm thu kỹ thuật full vẫn chờ TV4 cung cấp.

- [debugger.csv](debugger.csv) và [offline-review-reconciliation.csv](offline-review-reconciliation.csv) là bản sao nguyên byte từ ZIP review đề xuất. [review-history/](review-history/) giữ các bảng gốc, danh mục SHA-256 của bản gốc và digest ZIP nguồn. Danh sách `review-history/SHA256SUMS.txt` áp dụng cho gốc ZIP ban đầu.
- Các đường dẫn trong bảng và chỉ mục được tính từ gốc ZIP tương ứng. Ví dụ, mở `runs/B1_20261215-120735-834_a3905ed0/x64dbg.log.txt` trong ZIP bàn giao để tìm log của B1 slot 1. Cây raw và 18 bản review JSON trước hiệu chỉnh nằm trong archive nguồn. URI dùng chung do TV4 và TV3 chốt sau khi đối chiếu digest.
- Đối chiếu độc lập đã kiểm 39/39 đường dẫn log và SHA của từng log từ cả hai ZIP, 39 khóa run ID giữa hai bảng debugger, reconciliation, run-index và timing, 18 bản JSON trước hiệu chỉnh, cùng bản sao bốn tệp gốc trong `review-history/`. Phân bố lượt là dev 15, test 18, diagnostic 6.
- TV4 cần cung cấp ZIP đã băm và URI bàn giao. So digest toàn ZIP trước, rồi đối chiếu tên mục và SHA-256 theo thành viên với ZIP đề xuất để xác định khác biệt ở nội dung hay cách đóng gói. Các file sidecar cục bộ giữ theo archive tương ứng.

## Trình tự thu lại trên VM

Quy trình dưới đây dựa trên giao diện script đã lưu và hồ sơ của phiên ngày 15/12/2026. Nhật ký lần tái lập trên snapshot sạch vẫn đang chờ [G3-TV3-02](../../G3-TV3-02/reproducibility-checklist.md).

1. Chuẩn bị Windows VM x64 ngắt mạng, Windows PowerShell 5.1, x64dbg và bộ binary TV2 `20261118-094956`. Đối chiếu SHA của manifest, 13 binary, x64dbg và driver với [cấu hình đã khóa](../collector-freeze.md#tv3-auto-v2--khóa-trước-tập-test). Ghi phiên bản, snapshot, múi giờ và đường dẫn. Dùng session mới, mỗi lượt có working directory riêng.
2. Dùng `TV3-auto-v2.zip` từ checkout gốc. Bản `TV3-Auto.ps1` trong gói khớp byte với `collector.ps1` trong handoff. Theo README trong gói, chạy `TV3-Auto.ps1 -Action Collect` trong VM để tạo session, thu fixture và pilot B1/B2/P1 × 3. Giữ lại lỗi và phiên đã thu nếu collector dừng. Khi cần phục hồi sau lỗi đóng debugger, đối chiếu bản `TV3-Resume.ps1` và điều kiện trong hồ sơ phục hồi trước khi tiếp tục phiên.
3. Dùng `TV3-Auto.ps1 -Action Review -Session $session` và `-Action Pack -Session $session` sau khi thu pilot. Xác nhận đúng session và chỉ ghi trạng thái có căn cứ từ log. `TV3-Full.ps1` yêu cầu các slot pilot hợp lệ và đa số kết quả pilot theo từng mẫu. Khi đã có tham chiếu nghiệm thu pilot thực tế của TV4, dùng `TV3-Full.ps1 -Action Collect -Session $session -TV4Approval $pilotAcceptanceReference`. Driver thu phần dev còn lại, ghi freeze rồi mới thu test và diagnostic. Đối chiếu timestamp với freeze trước khi tổng hợp.
4. Dùng `TV3-Full.ps1 -Action Review -Session $session` và `-Action Pack -Session $session` cho lượt mới. Driver review bỏ qua file `review.json` đã tồn tại. Với hiệu chỉnh offline, giữ gói gốc và ghi lý do, log hash, dòng log và bản review trước hiệu chỉnh trong gói riêng. Bàn giao ZIP cùng SHA-256. Ghi xác nhận TV4 cho đúng digest gói full khi có.

Ba batch Procmon lịch sử có [bộ báo cáo riêng](../README.md). Nếu cần tái lập filesystem coverage theo Procmon, dùng [quy trình PMC](../collector-freeze.md#preflight-pmc-trước-mỗi-batch) và provenance tương ứng.
