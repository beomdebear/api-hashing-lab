# G3-TV3-02 · Checklist tái lập trên Windows VM sạch

Trạng thái phiên tái lập là `pending`. Ghi thao tác thực tế vào [reproduction-log-template.md](reproduction-log-template.md) và cập nhật cột future VM trong [version-matrix.csv](../G3-TV3-03/version-matrix.csv).

## VM, công cụ và input

- [ ] Khôi phục snapshot sạch, ghi tên/ID snapshot và thời điểm restore. Ghi Windows edition, build/UBR, kiến trúc, timezone, CPU/vCPU, RAM, dung lượng và trạng thái nguồn của thư mục output. Lưu kết quả `Get-CimInstance Win32_OperatingSystem`, `Get-CimInstance Win32_ComputerSystem` và `Get-TimeZone`.
- [ ] Ghi commit và trạng thái cây nguồn bằng `git rev-parse HEAD` và `git status --short`. Ghi build ID, manifest, toolchain, phiên bản compiler và config build nếu có build lại.
- [ ] Ghi path, version và SHA-256 của Procmon, x64dbg, runner, script export và công cụ static đang dùng. Ghi phiên bản PowerShell/Python, quyền chạy, arguments, timeout, working directory và các biến môi trường ảnh hưởng tới kết quả.
- [ ] Đối chiếu SHA-256 của từng binary VM với manifest. Ghi sample ID, đường dẫn và hash quan sát được. Dừng batch nếu lệch SHA hoặc thiếu mẫu. Nếu build lại ra SHA khác, ghi build ID mới và tạo bộ bằng chứng tương ứng.
- [ ] Hoàn thành [collector freeze và preflight](../G3-TV3-01/collector-freeze.md). Test cấu hình bằng một lượt riêng, ghi Start/Exit và WriteFile marker theo PID, rồi dành output khác cho batch chính thức.

## Lệnh chạy và trace

- [ ] Lưu nguyên văn lệnh capture, lệnh runner và lệnh export đã thực thi, kèm working directory, arguments, timestamp có offset và thứ tự thao tác. Với runner 9 mẫu của PR #7, giao diện là `run_vm_batch.ps1 -BinaryRoot $binaryRoot -BuildManifest $manifest -BatchDirectory $batchDir -TimeoutSeconds $timeoutSeconds`. Lệnh và runner đã duyệt cho bộ 13 mẫu vẫn `pending`.
- [ ] Mỗi lượt dùng working directory mới. Ghi batch ID, run ID, sample ID, PID, SHA-256, start/end có timezone, stdout/stderr, `run_status` và `exit_code` runner. Đánh dấu `missing` nếu giá trị dự kiến thiếu.
- [ ] Ghi tình trạng file `marker.txt` và hash file nếu có. Đối soát sự kiện ghi marker với run path và PID trong CSV. Với E1/E2, ghi exit thực tế và trạng thái marker riêng.
- [ ] Lưu PML, CSV và SHA của từng file. Ghép `batch_id`, `run_id`, PID và SHA-256, rồi đối chiếu đúng một Process Start/Exit, Exit Status, event count và marker. Ghi `collector_status` riêng với trạng thái chạy. Nếu một lớp sự kiện bị thiếu, ghi rõ phạm vi ảnh hưởng.
- [ ] Gắn log x64dbg với PID, run ID, SHA và timestamp của phiên debugger. Ghi riêng những quan sát API, indirect call và module map thực sự có bằng chứng. Giữ `not_measured` cho trường không có phép đo.
- [ ] Lưu kết quả verify, phiên bản đầu vào/đầu ra, hash và nơi truy cập bằng chứng. Ghi các sai khác, bước thử lại và kết luận có thể tái lập cho đúng build/config.

## Phiên bản TV4 để tái lập

TV4 đã công bố bản chốt trước review tại commit [`e6675234e102d45c9f0c34bca0523160958341e4`](https://github.com/beomdebear/api-hashing-lab/commit/e6675234e102d45c9f0c34bca0523160958341e4). Dùng mốc này để tra cứu và ghi riêng phiên bản thực dùng trong nhật ký. Nghiệm thu đầu-cuối trên VM sạch đang `blocked` theo các phụ thuộc dưới đây.

| Hạng mục | Tham chiếu tại commit TV4 | Trạng thái và thông tin cần xác nhận |
| --- | --- | --- |
| README TV4 | `README.md`, mục 3 bước 4 | Có bản trước review. Ghi path, phiên bản/commit và SHA-256 của bản thực dùng. |
| Commit bàn giao | `e6675234e102d45c9f0c34bca0523160958341e4` (`origin/quyen-g3` khi đối chiếu) | Mốc tham chiếu. Commit/tag dùng để nghiệm thu là `pending` đến khi xác nhận bàn giao. |
| Gói bàn giao TV4 | `evidence/G3/TV4/G3-TV4-03/handover-minutes.md`, `acceptance-checklist.md`, `final-sha256-list.txt` | Có hồ sơ trước review. `blocked` khi chưa xác nhận được URI/bản dùng để nghiệm thu hoặc checksum tệp cần chạy. |
| Manifest, nhãn và split | `evaluation/manifest.csv`, `evaluation/ground-truth.csv`, `evaluation/split.json` | Ghi SHA-256 từng tệp và kết quả đối chiếu ZIP ngoài Git `tv2-binaries-20261118-094956.zip` cùng SHA-256 từng binary. Xác nhận ZIP trên VM còn `pending`. |
| Schema và cấu hình D1 | `schemas/prediction.schema.json`, `schemas/run-profile.schema.json`, cấu hình `configs/tv4/d1-config.json` và schema telemetry TV3 được tham chiếu trong `configs/tv4/experiment-freeze-week7.json` | Ghi path, version nếu được khai báo và SHA-256 từng tệp thực dùng. |
| Evaluator và công cụ sinh predictions | `evaluation/evaluate.py`, `detectors/d1/d1_detector.py`, `scripts/run_week8_eval.py` | Ghi commit, SHA-256 từng tệp và phiên bản Python. Xác minh manifest checksum trước khi chạy nghiệm thu. |
| Kết quả kỳ vọng | `evidence/G3/TV4/G3-TV4-01/{test-eval,diagnostic-eval}/` | Có predictions, metrics và per-sample tham chiếu. Việc đối chiếu từ VM sạch còn `pending`. |

- [ ] Xác nhận với TV4 bộ tệp và quy ước byte dùng để kiểm SHA-256. Tại mốc trên, SHA-256 của `scripts/run_week8_eval.py` chưa khớp `final-sha256-list.txt` sau khi đối chiếu cả LF/CRLF và BOM UTF-8. Một số checksum khóa tuần 7 của split, evaluator, D1, cấu hình và schema prediction cũng khác danh sách cuối. TV4 cần xác nhận bộ checksum áp dụng và cung cấp script hoặc checksum tương ứng. Ghi cả SHA kỳ vọng và SHA quan sát được.
- [ ] Nếu README hoặc gói bàn giao chính thức chưa có, ghi `blocked` cho bước phụ thuộc, kèm đầu mục, người phụ trách và URI nếu đã biết. Để commit/tag chính thức, exit code và kết quả chưa xác minh ở `pending`.

## Chạy và xác minh evaluator

- [ ] Chuẩn bị manifest, split, ground truth và predictions đúng phiên bản. Để sinh lại predictions cho cả bốn chế độ, kiểm kê thêm kết quả per-sample của TV2, static features và telemetry API-resolution/debug của TV3 theo cấu hình đã chốt. Ghi path/URI, nguồn, SHA-256 và input có chủ ý để trống theo baseline TV4. Ghép telemetry với binary theo SHA-256 đầy đủ và lưu run ID/PID liên quan.
- [ ] Chạy từ thư mục gốc của checkout TV4 đã xác minh. Ví dụ chấm lại CSV predictions của TV4 bằng PowerShell với biến trỏ đến tệp và thư mục thực tế. Ghi lệnh sau khi điền giá trị, kể cả lệnh sinh predictions theo README hoặc runner TV4 nếu tái lập đầu-cuối.

```powershell
python evaluation/evaluate.py --split $split --predictions $predictionsPath --out-dir $evalOutput --manifest evaluation/manifest.csv --ground-truth evaluation/ground-truth.csv --split-file evaluation/split.json --modes d0 d1 static-only dynamic-only
$evalExitCode = $LASTEXITCODE
```

- [ ] Dùng thư mục output mới cho từng lượt/split. Lưu stdout/stderr, thời gian bắt đầu/kết thúc có offset và exit code của từng lệnh. Thu predictions CSV đã chấm hoặc sinh mới, JSON dự đoán D1 nếu có, `metrics.json` và `per-sample.csv`, kèm path/URI và SHA-256. Kiểm tra đủ output và trường dữ liệu theo phiên bản đã chốt.
- [ ] Đối chiếu từng dòng theo `split`, `mode` và SHA-256 binary. Kiểm tra sample ID, status, outcome, lý do và bằng chứng. Ghi dòng thiếu, thừa hoặc trùng. Đối chiếu theo split/mode các số đếm TP/TN/FP/FN, `analysis_failed`, coverage và metrics với tệp kỳ vọng của cùng cấu hình và đầu vào. Ghi sai khác có giải thích như thời gian chạy hoặc đường dẫn, cùng bằng chứng và kết luận đối soát. Chấm lại predictions đã lưu chỉ xác minh bước evaluator. Ghi kết quả tái lập đầu-cuối sau khi sinh lại predictions từ đầu vào đã xác nhận.
- [ ] Ghi lỗi tái lập khi có lỗi thực thi, output bắt buộc bị thiếu hoặc kết quả lệch kỳ vọng với cùng đầu vào đã xác minh. Ghi `blocked` nếu thiếu điều kiện để bắt đầu lượt tương ứng. `analysis_failed` là trạng thái dự đoán D1 cho từng SHA khi thiếu telemetry API-resolution phù hợp, ví dụ SHA không khớp hoặc `api_resolution_status=not_measured`. Nếu khớp baseline, lượt evaluator có thể tái lập thành công với trạng thái này. Báo riêng trong coverage và giữ nguyên quy tắc tính metric của TV4. Nếu thu được telemetry mới, ghi phiên và bộ đầu vào mới để TV4 xác nhận kết quả kỳ vọng tương ứng.
