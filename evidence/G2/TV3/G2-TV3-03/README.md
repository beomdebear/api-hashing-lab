# G2-TV3-03 · Đặc trưng động cho TV4

[dynamic-features.csv](dynamic-features.csv) chứa chín record Procmon của `trace_batch_20261206-050015`. [debug-reference.csv](debug-reference.csv) chứa năm quan sát x64dbg thuộc các PID 8560, 8088 và 8356. Phiên debugger và batch có provenance riêng. Script xuất hai bảng độc lập, với `run_id`, PID, SHA, build, timestamp và nguồn chứng cứ ở nơi có dữ liệu. Giữ `run_id=missing` và `binary_sha256_vm=not_verified` cho phiên debugger chưa có liên kết đáng tin cậy. SHA host báo cáo có cột riêng. Kể cả khi trùng tên mẫu hoặc hash, việc nối hai nguồn vẫn cần chứng cứ cùng run và build.

## Phạm vi đề nghị approve PR #8

Phạm vi bàn giao gồm schema `0.2.0-draft`, exporter và 39 dòng lifecycle của 13 binary bộ chung TV2. Nghiệm thu đầy đủ G2-TV3-03 và runtime D1 vẫn mở. [Review TV4 trên PR #8](https://github.com/beomdebear/api-hashing-lab/pull/8#issuecomment-7653125686)

## Schema đề xuất

[dynamic-features-schema.json](dynamic-features-schema.json) mô tả thứ tự cột, kiểu và enum của CSV `0.2.0-draft`. Trạng thái schema TV3 là `needs_reviewer`. [Quy tắc đầu vào D1 ở PR #16](https://github.com/beomdebear/api-hashing-lab/blob/4130b20c5ff24dd6a19b59748fc54eac96067d3f/evidence/G2/TV4/G2-TV4-02/scoring-rules.md) mô tả đầu vào tĩnh JSON từng mẫu (`tv2-d1-static-input/1.0`) và đầu vào động CSV với `debug-reference.csv` tùy chọn.

- `missing` dùng khi trường hoặc bằng chứng dự kiến còn thiếu, như exit code từ runner hoặc số sự kiện ghi marker trong CSV của batch-03.
- `not_measured` dùng khi nguồn của lượt chạy chưa đo đặc trưng.
- `not_verified` dùng khi có tài liệu liên quan nhưng tài liệu chưa đủ để xác minh, như PMC xuất sau capture.
- `analysis_failed` dùng khi phân tích gặp lỗi, dữ liệu mâu thuẫn hoặc thiếu đầu vào bắt buộc theo quy tắc của bộ phân tích.
- `false` và `0` là giá trị có bằng chứng. Khi đọc CSV, giữ nguyên các token trạng thái. Nếu chuyển sang JSON, cần giữ lý do đi kèm `null`.

Procmon cung cấp vòng đời tiến trình và hoạt động file. Raw CSV còn chứa thống kê bộ nhớ tiến trình trong Process Exit, nhưng export hiện chưa trích các counter đó. Quan sát Memory Map x64dbg cung cấp tên module, base và RVA cho các API được ghi. Snapshot bytes, chuỗi trong bộ nhớ và nội dung vùng nhớ ở các PID batch chưa đo. Nhãn sample, marker và trường thiếu telemetry không dùng để suy ra API hashing.

Mốc P1 PID 8356 lúc `2026-12-06T04:16` lấy từ ảnh GetProcAddress theo đồng hồ VM. `process_created_utc=2026-12-06T12:10:44.7649092Z` lấy từ bảng process của PML lịch sử ở PR #7. PID 8356 chạy image P1 dưới parent 8188 là `x64dbg.exe` và có kernel32 base trùng ảnh. `timestamp_path` trỏ đến ảnh. `process_metadata_path` và commit tương ứng trỏ tới PML. PML ghi lúc tạo tiến trình. Ảnh ghi quan sát API. Batch Procmon lịch sử dùng P1 PID 8100 và phiên Procmon độc lập ở PR #5 dùng PID 8120.

## Nguồn và tái lập

[source-references.json](source-references.json) ghim commit nguồn PR #4, #5 và #7. #6 là tài liệu chuẩn hóa RVA liên quan. Đường dẫn lịch sử tính từ repo root tại commit đi kèm. Git xác minh đúng chữ hoa/thường khi đọc đối tượng. Bảng mặc định dùng runner summary và coverage lịch sử từ PR #7 để tái tạo chín record đã được review, còn script đối soát ở PR #7 kiểm tra hai nguồn đó bằng CSV gốc. Khi các PR nguồn lên `dev`, kiểm tra lại đường dẫn từ các commit đã ghim trước khi đổi provenance.

```powershell
$task = 'evidence/G2/TV3/G2-TV3-03'
python -B "$task/export_features.py"
python -B "$task/export_features.py" --check
python -B "$task/test_export_features.py"
```

Với batch VM mới, dùng runner, cấu hình replay và quy trình capture trong README PR #7. Giữ ba thư mục output và chạy cho từng batch sau đối soát:

```powershell
python -B "$task/export_features.py" --verified-summary "$batch/verified-run-summary.csv" --batch-id 'batch-01' --build-id $buildId --output-dir $batch
```

Chế độ batch mới chỉ tạo `dynamic-features.csv`. Debugger lịch sử chỉ xuất qua chế độ mặc định. Nếu thư mục output của batch mới có sẵn `debug-reference.csv`, exporter báo lỗi và giữ file đó. Dùng thư mục output riêng nếu cần giữ bản export cũ. `--batch-id` phải khớp tên thư mục chứa summary và tên thư mục batch trên VM. Đặt `batch-procmon.PML` và `batch-procmon.CSV` cạnh summary với đúng chữ hoa/thường. Dùng đúng batch ID khi chạy PR #7 với `--trace-prefix`. Export ghi `run_status` riêng với `collector_status`, và nhận token `missing` cho exit code hoặc marker khi runner thiếu dữ liệu. Với batch local mới, các đường dẫn tính từ thư mục cha của batch và `source_commit=missing` cho đến khi minh chứng thuộc một commit. Nếu đã xác nhận source commit của build, truyền `--build-commit`.

| Hạng mục nghiệm thu | Trạng thái | Đầu vào | Đầu ra | Phụ trách |
|---|---|---|---|---|
| Ba capture độc lập của bộ chung TV2 | `lifecycle_verified` | Ba CSV và runner summary được đối soát ở PR #7 | 39 feature record trong file riêng | TV3 |
| Collector khóa | `not_verified` | PMC lưu sau capture | PMC và SHA PMC ở PR #7 | TV3 |
| Repeatability lifecycle và Exit Status | `verified` | Ba batch cùng build, đối soát theo run/PID/SHA | 39/39 lifecycle, 13/13 cặp sample/SHA có Exit Status nhất quán | TV3 |
| Kiểu dữ liệu và enum D1 | `needs_reviewer` | Schema draft và quy tắc D1 PR #16 | Bộ nạp đọc được CSV. TV4 cần xác nhận hợp đồng chính thức | TV4 |
| Phạm vi memory features bổ sung | `needs_reviewer` | Module map hiện có và counter Process Exit nếu dùng | Danh sách phép đo được TV4 chọn và provenance cần thu | TV3/TV4 |

## Bộ chung TV2 · 39 lượt

[dynamic-features-tv2-common-13.csv](dynamic-features-tv2-common-13.csv) chứa 13 mẫu mỗi batch cho `batch-03`, `batch-04` và `batch-05`. Bảng lịch sử 9 mẫu và hồ sơ x64dbg nằm trong các export riêng.

- Đã đối chiếu 39/39 dòng theo `batch_id`, `run_id`, PID và SHA-256. TV4 xác nhận 39/39 lượt khớp SHA-256 của 13/13 binary trong manifest. Xem [bảng đối soát PR #7 tại `3e38ac8`](https://github.com/beomdebear/api-hashing-lab/blob/3e38ac8c1a97f0644f3d7863d0230b5ec818f052/evidence/G2/TV3/G2-TV3-02/tv2-common-13/reconciled-runs.csv). `run_status` ánh xạ Exit Status của Procmon thành 33 lượt `exit_zero` và 6 lượt `exit_nonzero`. Cả 39 `exit_code` là `missing` vì runner không ghi giá trị này. Exit Status do Procmon ghi ở sự kiện Process Exit, được giữ tại `trace_exit_code` trong bảng đối soát và chỉ dùng để suy ra `run_status` trong export. Trường `exit_code` dành riêng cho giá trị runner ghi.
- `collector_status=success` biểu thị vòng đời đã xác minh. Collector lock vẫn là `not_verified` vì PMC được xuất sau capture. Kết quả xác minh được repeatability của vòng đời và Exit Status. Repeatability của số sự kiện dưới cùng cấu hình collector còn chưa xác minh.
- CSV của `batch-03` thiếu telemetry `WriteFile`. Cả 13 lượt của batch giữ `marker_write_events=missing`. Việc thiếu telemetry để ngỏ hành vi ghi marker. `marker_created` lấy từ runner và được đối chiếu với sự hiện diện của tệp marker trong ZIP.
- Cả 39 lượt ghi `api_resolution_status`, `indirect_call_status`, `module_map_status` và `memory_snapshot_status` là `not_measured`. Bằng chứng debugger lịch sử thuộc các phiên khác.
- Theo [provenance PR #7](https://github.com/beomdebear/api-hashing-lab/blob/3e38ac8c1a97f0644f3d7863d0230b5ec818f052/evidence/G2/TV3/G2-TV3-02/tv2-common-13/provenance.json), ZIP gốc lưu tại `D:\api-hashing-lab\TV3-13samples-3runs.zip` với SHA-256 `cc6619e910124e607dc27520af57357801385ec4972dda671c7ae1ef5ca21213` và trạng thái `local_only`. Ba PML gốc nằm trong ZIP. TV1 xác nhận đã nhận và kiểm tra ZIP gốc, gồm SHA-256, kích thước và inventory 126/126 file. Provenance vẫn ghi `shared_uri: null`, nên đường dẫn truy cập ổn định cho cả nhóm còn chờ. [Final review TV1 trên PR #7](https://github.com/beomdebear/api-hashing-lab/pull/7#issuecomment-7642055357)
- `source_path`, `trace_path` và `trace_csv_path` là đường dẫn thành viên tính từ gốc ZIP, nên `source_commit=missing`. Commit `3e38ac8` ghim audit và bảng đối soát. `build_commit=missing` vì manifest ghi cây nguồn có thay đổi. Tham chiếu `0620b59` và HEAD của manifest được lưu riêng trong provenance.

Chạy từ worktree PR #8 khi worktree PR #7 nằm cạnh nó. Exporter xác minh SHA-256 của bảng đối soát theo provenance, rồi so sánh CSV tái tạo theo từng byte.

```powershell
$task = 'evidence/G2/TV3/G2-TV3-03'
$auditPath = 'evidence/G2/TV3/G2-TV3-02/tv2-common-13'
$auditCommit = '3e38ac8c1a97f0644f3d7863d0230b5ec818f052'
$audit = Join-Path '../pr7' $auditPath
foreach ($file in @('provenance.json', 'reconciled-runs.csv')) {
    $expected = git rev-parse --verify "${auditCommit}:$auditPath/$file"
    if ($LASTEXITCODE -ne 0) { throw "Missing audit blob for $file" }
    $actual = git hash-object --no-filters -- (Join-Path $audit $file)
    if ($LASTEXITCODE -ne 0 -or $actual -ne $expected) { throw "Audit file differs from PR #7 at $file" }
}
python -B "$task/export_features.py" --tv2-common $audit --check
```

## Đối chiếu đầu vào TV4 D1

Đã kiểm tra CSV 39 dòng với [bộ nạp và bộ gộp D1 ở PR #16, commit `4130b20`](https://github.com/beomdebear/api-hashing-lab/blob/4130b20c5ff24dd6a19b59748fc54eac96067d3f/detectors/d1/d1_detector.py). D1 ghép theo SHA-256 và chuẩn hóa về chữ hoa. Bộ nạp đọc được hash chữ thường trong export, tạo đúng 13 nhóm với 3 lượt mỗi nhóm và giữ `run_id` trong bằng chứng từng lượt. Với CSV động, D1 đọc `sha256`, `run_id`, `collector_status`, `api_resolution_status`, `indirect_call_status`, `module_map_status` và `trace_path`. Bộ nạp hiện chưa dùng `memory_snapshot_status`.

Theo [cấu hình D1 ở PR #16](https://github.com/beomdebear/api-hashing-lab/blob/4130b20c5ff24dd6a19b59748fc54eac96067d3f/configs/tv4/d1-config.json), mỗi mẫu cần ít nhất 2 lượt hợp lệ đồng thuận. Lượt hợp lệ cần collector thành công và API resolution được đo. D1 trả `analysis_failed` cho 13/13 mẫu, mỗi mẫu có 0/3 lượt hợp lệ (`excluded_failed` trong đánh giá nhị phân). Cấu hình D1 tắt fallback sang static-only. CSV đọc được qua giao diện hiện tại, còn schema TV3 giữ trạng thái `needs_reviewer`.

## Deferred work

- Đo API-resolution và indirect-call trên đúng 13 binary của bộ chung. Ghi `binary_sha256_vm` khớp manifest và `run_id` riêng từng lượt để nối quan sát resolve với đích gọi và loại trùng phiên.
- Chốt hợp đồng schema và tích hợp D1 với TV4. TV4 đã đồng ý bốn token của draft và giữ lý do trong `evidence[]` khi xuất JSON. Còn cần chốt phiên bản chính thức, bằng chứng tối thiểu cho module map và memory snapshot, và đồng bộ cách D1 phân biệt âm tính có phép đo với trường hợp đã quan sát resolve nhưng thiếu bằng chứng indirect call.
- Future collector freeze ở trạng thái `pending`. Trước capture mới, kiểm tra cấu hình Procmon, lưu PMC và ghi SHA-256 của PMC trước khi bắt đầu lượt đầu tiên.
- Chia sẻ ZIP gốc qua URI ổn định cho cả nhóm và công bố SHA-256 kèm theo.
- Nghiệm thu G3 dựa trên evidence đã đối soát và các giới hạn runtime, collector và khả năng truy cập archive còn mở.
