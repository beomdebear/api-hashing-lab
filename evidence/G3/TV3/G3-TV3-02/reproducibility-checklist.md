# G3-TV3-02 · Checklist tái lập trên Windows VM sạch

Replay evaluator trên snapshot sạch `clean-api-hashing-lab` đã đạt. [Biên bản và ZIP evidence](tv4-g3-replay-9b7ac87.md#kết-quả-trên-vmware) ghi môi trường, exit code và đối chiếu với TV4. Kiểm SHA trực tiếp và kiểm chứng marker B1/B2 cũng đã đạt. Phiên tái thu trace x64dbg vẫn mở.

[Hướng dẫn TV3-auto-v2](../G3-TV3-01/runtime-full/README.md) có gói tham chiếu, vị trí bàn giao, cấu hình x64dbg và quy trình thu 13 mẫu. Dùng evidence gốc làm mốc đối chiếu. TV4 đã xác nhận kỹ thuật D1 cho gói offline. Kết quả đó là mốc đối chiếu cho lần tái lập. TV3 đã xác minh archive và chấm lại G3 trên host và VMware. [Kết quả D1](../G3-TV3-01/runtime-full/results.md#nghiệm-thu-kỹ-thuật-d1-của-tv4)

## Replay evaluator · Đã đạt trên VMware

- [x] Xác nhận snapshot, mốc `9b7ac87`, môi trường VM và exit code 0.
- [x] Log xác nhận freeze 62/62, checksum ZIP runtime 382/382 và 39 dòng debugger khớp đầu vào đã khóa.
- [x] Đối chiếu đầu ra ZIP VMware với TV4 đạt 52/52 kết quả và 12/12 tổng hợp split/chế độ.

## Kiểm binary và marker B1/B2 · Đã đạt trên VMware

- [x] Kiểm SHA-256 trực tiếp của 13/13 binary theo manifest `9b7ac87`.
- [x] Thực thi một lượt cho mỗi mẫu B1/B2. Exit 0, marker 2/2 khớp R9. [Báo cáo và ZIP evidence](vmware-marker-verification.md)
- [x] Xác minh sidecar, CRC và 17/17 checksum thành viên của ZIP evidence.

## Tái thu trace x64dbg · VM, công cụ và đầu vào

- [ ] Ghi URI và SHA-256 của bản ZIP TV4 đã dùng, xác nhận checksum nội bộ và ghép đúng `debugger.csv` với log theo `evidence_path`. Đối chiếu chênh lệch đã ghi trong [hồ sơ ZIP](../G3-TV3-01/runtime-full/README.md#đối-chiếu-zip-và-digest).

- [ ] Khôi phục snapshot sạch, ghi tên/ID snapshot và thời điểm restore. Ghi Windows edition, build/UBR, kiến trúc, timezone, CPU/vCPU, RAM, dung lượng và trạng thái nguồn của thư mục output. Lưu kết quả `Get-CimInstance Win32_OperatingSystem`, `Get-CimInstance Win32_ComputerSystem` và `Get-TimeZone`.
- [ ] Ghi commit và trạng thái cây nguồn bằng `git rev-parse HEAD` và `git status --short`. Ghi build ID, manifest, toolchain, phiên bản compiler và config build nếu có build lại.
- [ ] Ghi path, version và SHA-256 của x64dbg, script collector, driver, công cụ static và script export thực dùng. Đối chiếu với [version matrix](../G3-TV3-03/version-matrix.csv). Ghi phiên bản PowerShell/Python, quyền chạy, arguments, timeout, working directory và các biến môi trường ảnh hưởng tới kết quả.
- [ ] Đối chiếu SHA-256 của từng binary VM với manifest tại phiên thu trace. Ghi sample ID, đường dẫn và hash quan sát được. Dừng batch nếu lệch SHA hoặc thiếu mẫu. Nếu build lại ra SHA khác, ghi build ID mới và tạo bộ bằng chứng tương ứng.
- [ ] Xác minh [cấu hình TV3-auto-v2 đã khóa](../G3-TV3-01/collector-freeze.md) và SHA-256 của gói tham chiếu. Ghi fixture kiểm tương thích x64dbg trong session mới, lưu freeze trước test, để fixture ngoài mẫu số 39 và ghi đúng split cho từng lượt.

## Tái lập runtime · Thu mới bằng x64dbg

- [ ] Lưu nguyên văn lệnh đã thực thi và thứ tự thao tác theo [quy trình TV3-auto-v2](../G3-TV3-01/runtime-full/README.md), gồm pilot, điều kiện tiếp tục full, review và export. Ghi đường dẫn session, working directory, arguments, timestamp có offset và tham chiếu pilot đã xác nhận khi áp dụng.
- [ ] Mỗi lượt dùng working directory mới. Ghi batch ID, run ID, sample ID, PID mẫu, PID debugger, SHA-256, start/end có offset và exit code. Lưu raw log, capture/process metadata, review và hash từng file. Ghi riêng trạng thái thu và kết quả tiến trình. Đánh dấu `missing` nếu trường dự kiến thiếu.
- [ ] Ghi tình trạng `marker.txt` và hash file nếu có. Đối chiếu marker với thư mục của lượt, mã thoát với log và capture metadata. Ghi riêng kết quả E1/E2.
- [ ] Gắn log x64dbg với PID, run ID, SHA và timestamp của phiên debugger. Ghi riêng những quan sát API, indirect call và module map thực sự có bằng chứng. Giữ `not_measured` cho trường không có phép đo.
- [ ] Lưu kết quả verify, phiên bản đầu vào/đầu ra, hash và nơi truy cập bằng chứng. Ghi các sai khác, bước thử lại và kết luận có thể tái lập cho đúng build/config.

## Phiên bản TV4 đã xác minh

Dùng [PR #22 tại 9b7ac87](https://github.com/beomdebear/api-hashing-lab/commit/9b7ac87e96de95e440a8d5f7053c01468ac6707b), freeze `configs/tv4/experiment-freeze-g3-final.json` và ZIP runtime đã khớp SHA-256. Replay trên host đã đạt freeze 62/62, handover 132 tệp và 13 tham chiếu binary, cùng 52/52 kết quả theo mẫu. [Biên bản và lệnh VMware](tv4-g3-replay-9b7ac87.md)

## Quy trình đối chiếu evaluator cho phiên sau

- [ ] Chuẩn bị manifest, split, ground truth và predictions đúng phiên bản. Để sinh lại predictions cho cả bốn chế độ, kiểm kê thêm kết quả per-sample của TV2, static features và telemetry API-resolution/debug của TV3 theo cấu hình đã chốt. Ghi path/URI, nguồn, SHA-256 và input có chủ ý để trống theo baseline TV4. Ghép telemetry với binary theo SHA-256 đầy đủ và lưu run ID/PID liên quan.
- [ ] Chạy từ thư mục gốc của checkout TV4 đã xác minh. Ví dụ chấm lại CSV predictions của TV4 bằng PowerShell với biến trỏ đến tệp và thư mục thực tế. Ghi lệnh sau khi điền giá trị, kể cả lệnh sinh predictions theo README hoặc runner TV4 nếu tái lập đầu-cuối.

```powershell
python evaluation/evaluate.py --split $split --predictions $predictionsPath --out-dir $evalOutput --manifest evaluation/manifest.csv --ground-truth evaluation/ground-truth.csv --split-file evaluation/split.json --modes d0 d1 static-only dynamic-only
$evalExitCode = $LASTEXITCODE
```

- [ ] Dùng thư mục output mới cho từng lượt/split. Lưu stdout/stderr, thời gian bắt đầu/kết thúc có offset và exit code của từng lệnh. Thu predictions CSV đã chấm hoặc sinh mới, JSON dự đoán D1 nếu có, `metrics.json` và `per-sample.csv`, kèm path/URI và SHA-256. Kiểm tra đủ output và trường dữ liệu theo phiên bản đã chốt.
- [ ] Đối chiếu từng dòng theo `split`, `mode` và SHA-256 binary. Kiểm tra sample ID, status, outcome, lý do và bằng chứng. Ghi dòng thiếu, thừa hoặc trùng. Đối chiếu theo split/mode các số đếm TP/TN/FP/FN, `analysis_failed`, coverage và metrics với tệp kỳ vọng của cùng cấu hình và đầu vào. Ghi sai khác có giải thích như thời gian chạy hoặc đường dẫn, cùng bằng chứng và kết luận đối soát. Chấm lại predictions đã lưu chỉ xác minh bước evaluator. Ghi kết quả tái lập đầu-cuối sau khi sinh lại predictions từ đầu vào đã xác nhận.
- [ ] Ghi lỗi tái lập khi có lỗi thực thi, output bắt buộc bị thiếu hoặc kết quả lệch kỳ vọng với cùng đầu vào đã xác minh. Ghi `blocked` nếu thiếu điều kiện để bắt đầu lượt tương ứng. `analysis_failed` là trạng thái dự đoán D1 cho từng SHA khi thiếu telemetry API-resolution phù hợp, ví dụ SHA không khớp hoặc `api_resolution_status=not_measured`. Nếu khớp baseline, lượt evaluator có thể tái lập thành công với trạng thái này. Báo riêng trong coverage và giữ nguyên quy tắc tính metric của TV4. Nếu thu được telemetry mới, ghi phiên và bộ đầu vào mới để TV4 xác nhận kết quả kỳ vọng tương ứng.

## Thu lại Procmon · Khi tiêu chí nghiệm thu yêu cầu

Áp dụng nếu tiêu chí đã thống nhất yêu cầu capture Procmon mới để xác minh filesystem hoặc Process/Thread coverage. Ghi `not_applicable` cho mục này khi tiêu chí đã chốt chỉ yêu cầu runtime x64dbg và evaluator.

- [ ] Ghi phiên bản và SHA-256 của Procmon, runner và PMC. Làm [preflight PMC](../G3-TV3-01/collector-freeze.md#preflight-pmc-trước-mỗi-batch) với một lượt riêng. Kiểm Process Start/Exit và WriteFile marker theo PID, rồi dùng thư mục khác cho batch chính thức.
- [ ] Ghi lệnh capture, runner và export. Runner PR #7 có giao diện `run_vm_batch.ps1 -BinaryRoot $binaryRoot -BuildManifest $manifest -BatchDirectory $batchDir -TimeoutSeconds $timeoutSeconds` cho batch chín mẫu. Khi tiêu chí yêu cầu đủ 13 mẫu, xác nhận runner và phạm vi riêng trước khi thu.
- [ ] Lưu PML, CSV và SHA-256. Đối chiếu Start/Exit, Exit Status, event count và WriteFile marker theo batch ID, run ID, PID, SHA-256 và đường dẫn lượt. Ghi phạm vi event còn thiếu và lưu báo cáo Procmon với provenance của batch này.
