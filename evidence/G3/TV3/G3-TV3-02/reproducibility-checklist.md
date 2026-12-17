# G3-TV3-02 · Checklist tái lập trên Windows VM sạch

Trạng thái phiên tái lập là `pending`. Ghi thao tác thực tế vào [reproduction-log-template.md](reproduction-log-template.md) và cập nhật cột future VM trong [version-matrix.csv](../G3-TV3-03/version-matrix.csv).

[Hướng dẫn TV3-auto-v2](../G3-TV3-01/runtime-full/README.md) có gói tham chiếu, vị trí bàn giao, cấu hình x64dbg và quy trình thu 13 mẫu. Dùng evidence gốc làm mốc đối chiếu. TV4 đã xác nhận kỹ thuật D1 cho gói offline. Kết quả đó là mốc đối chiếu cho lần tái lập. Việc chốt archive còn `blocked` do thiếu ZIP phía TV4 để đối chiếu digest, và xác minh evaluator từ VM sạch còn `pending`. [Kết quả D1](../G3-TV3-01/runtime-full/results.md#nghiệm-thu-kỹ-thuật-d1-của-tv4)

## Tái lập bắt buộc · VM, công cụ và đầu vào

- [ ] Ghi URI và SHA-256 của bản ZIP TV4 đã dùng, xác nhận checksum nội bộ và ghép đúng `debugger.csv` với log theo `evidence_path`. Đối chiếu chênh lệch đã ghi trong [hồ sơ ZIP](../G3-TV3-01/runtime-full/README.md#đối-chiếu-zip-và-digest).

- [ ] Khôi phục snapshot sạch, ghi tên/ID snapshot và thời điểm restore. Ghi Windows edition, build/UBR, kiến trúc, timezone, CPU/vCPU, RAM, dung lượng và trạng thái nguồn của thư mục output. Lưu kết quả `Get-CimInstance Win32_OperatingSystem`, `Get-CimInstance Win32_ComputerSystem` và `Get-TimeZone`.
- [ ] Ghi commit và trạng thái cây nguồn bằng `git rev-parse HEAD` và `git status --short`. Ghi build ID, manifest, toolchain, phiên bản compiler và config build nếu có build lại.
- [ ] Ghi path, version và SHA-256 của x64dbg, script collector, driver, công cụ static và script export thực dùng. Đối chiếu với [version matrix](../G3-TV3-03/version-matrix.csv). Ghi phiên bản PowerShell/Python, quyền chạy, arguments, timeout, working directory và các biến môi trường ảnh hưởng tới kết quả.
- [ ] Đối chiếu SHA-256 của từng binary VM với manifest. Ghi sample ID, đường dẫn và hash quan sát được. Dừng batch nếu lệch SHA hoặc thiếu mẫu. Nếu build lại ra SHA khác, ghi build ID mới và tạo bộ bằng chứng tương ứng.
- [ ] Xác minh [cấu hình TV3-auto-v2 đã khóa](../G3-TV3-01/collector-freeze.md) và SHA-256 của gói tham chiếu. Ghi fixture kiểm tương thích x64dbg trong session mới, lưu freeze trước test, để fixture ngoài mẫu số 39 và ghi đúng split cho từng lượt.

## Tái lập bắt buộc · Runtime x64dbg

- [ ] Lưu nguyên văn lệnh đã thực thi và thứ tự thao tác theo [quy trình TV3-auto-v2](../G3-TV3-01/runtime-full/README.md), gồm pilot, điều kiện tiếp tục full, review và export. Ghi đường dẫn session, working directory, arguments, timestamp có offset và tham chiếu pilot đã xác nhận khi áp dụng.
- [ ] Mỗi lượt dùng working directory mới. Ghi batch ID, run ID, sample ID, PID mẫu, PID debugger, SHA-256, start/end có offset và exit code. Lưu raw log, capture/process metadata, review và hash từng file. Ghi riêng trạng thái thu và kết quả tiến trình. Đánh dấu `missing` nếu trường dự kiến thiếu.
- [ ] Ghi tình trạng `marker.txt` và hash file nếu có. Đối chiếu marker với thư mục của lượt, mã thoát với log và capture metadata. Ghi riêng kết quả E1/E2.
- [ ] Gắn log x64dbg với PID, run ID, SHA và timestamp của phiên debugger. Ghi riêng những quan sát API, indirect call và module map thực sự có bằng chứng. Giữ `not_measured` cho trường không có phép đo.
- [ ] Lưu kết quả verify, phiên bản đầu vào/đầu ra, hash và nơi truy cập bằng chứng. Ghi các sai khác, bước thử lại và kết luận có thể tái lập cho đúng build/config.

## Tái lập bắt buộc · Phiên bản TV4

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

### Mốc tích hợp và cổng chạy lại evaluator

Mốc đối chiếu hiện tại là dev [`27f74c5`](https://github.com/beomdebear/api-hashing-lab/commit/27f74c5) sau PR #15 và #16. Trên byte Git chuẩn LF, cả 12 tệp trong danh sách freeze tuần 7 khớp SHA-256, gồm split, evaluator, D1, cấu hình và schema. 13 binary ngoài Git cần đối chiếu riêng trên VM. Dùng `evidence/G2/TV4/G2-TV4-03/sha256-freeze-list.txt` cho phép kiểm này.

Danh sách bàn giao G3 `evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt` vẫn khác byte Git của dev ở 17 tệp, gồm runner tuần 8. SHA-256 được ghi cho `scripts/run_week8_eval.py` là `0acd31f69b06541748810875d96c4ff21d14fdcab3783ce0e5ba1dbb09d15e1d`. SHA-256 blob trên dev là `15da9f4d548688dc802c22cdd3de41db4e3f037d9126bae1232a1d6544f41f9a`. TV4 cần cung cấp commit/runner và danh sách SHA áp dụng cho lần chạy lại, cùng bundle TV3 có SHA đã đối soát.

Sau khi TV4 chốt đầu vào, dùng runner chính thức với `--debug-csv` trỏ tới bản export đã xác nhận và output root mới. Ghi TV2 per-sample/static, dynamic input nếu áp dụng, SHA của đầu vào, lệnh, exit code, SHA của predictions/metrics/per-sample và kết quả theo split/mode; dùng scoring rules đã khóa. Kết quả kỹ thuật D1 đã ghi riêng. Lần chạy chính thức với TV3 mới đang `blocked`. Tái lập VM sạch đang `pending`.

## Tái lập bắt buộc · Chạy và xác minh evaluator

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
