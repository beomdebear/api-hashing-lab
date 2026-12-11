# G2-TV3-03 · Đặc trưng động cho TV4

[dynamic-features.csv](dynamic-features.csv) chứa chín record Procmon của `trace_batch_20261206-050015`. [debug-reference.csv](debug-reference.csv) chứa năm quan sát x64dbg thuộc các PID 8560, 8088 và 8356. Phiên debugger và batch có provenance riêng. Script xuất hai bảng độc lập, với `run_id`, PID, SHA, build, timestamp và nguồn chứng cứ ở nơi có dữ liệu. Giữ `run_id=missing` và `binary_sha256_vm=not_verified` cho phiên debugger chưa có liên kết đáng tin cậy. SHA host báo cáo có cột riêng. Kể cả khi trùng tên mẫu hoặc hash, việc nối hai nguồn vẫn cần chứng cứ cùng run và build.

## Schema đề xuất

[dynamic-features-schema.json](dynamic-features-schema.json) mô tả schema CSV `0.2.0-draft`, thứ tự cột, kiểu và enum. `origin/dev` tại `d90769da59f84426b3a48214c7e3facc94d00987` có placeholder rỗng `schemas/features.schema.json`, `schemas/telemetry.schema.json` và `schemas/prediction.schema.json`. Nhánh `origin/TV2` tại `dc9887b638fde0d7825d5056927a6c338e41550f` có `schemas/tv2/d1-static-input-1.0.schema.json` với `sha256`, `analysis_id`, `features_content_sha256`, `analysis_status`, `values` và mảng `missing`. Đó là đề xuất đầu vào tĩnh. Chưa tìm thấy schema động được TV4 duyệt. Trạng thái đề xuất TV3 là `needs_reviewer`. TV4 cần chốt cách nối SHA-256 với phân tích tĩnh, giữ `run_id` để phân biệt nhiều lượt động, ánh xạ token thiếu sang `null` và lý do trong JSON, cùng quy tắc sử dụng record collector lỗi.

- `missing` dùng khi trường hoặc tài liệu dự kiến còn thiếu.
- `not_measured` dùng khi nguồn chưa đo đặc trưng.
- `not_verified` dùng khi bằng chứng hiện có chưa xác minh được.
- `analysis_failed` dùng khi đã phân tích và gặp lỗi hoặc xung đột.
- `false` dành cho giá trị boolean âm tính có nguồn. Ô số có token `missing` chỉ khi schema cột cho phép.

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
| Ba capture độc lập | `requires_vm_capture` | VM Windows, manifest và binary đã đối chiếu SHA, runner PR #7 | Ba PML/CSV, runner summary, verified summary và export riêng | TV3 |
| Collector khóa | `requires_vm_capture` | Phiên bản Procmon, config replay và PMC xuất từ VM | PMC, SHA PMC, SHA Procmon và runner, ghi cấu hình cho từng lượt | TV3 |
| Repeatability và tỷ lệ success | `requires_vm_capture` | Ba verified summary dùng chung build và cấu hình | Bảng theo batch và sample/SHA, số success trên số lượt thử, phân bố event count và nguyên nhân lỗi | TV3 |
| Kiểu dữ liệu và enum D1 | `blocked` | Schema draft và hai export mẫu | Quyết định có ghi nhận về key, version, enum và cách dùng feature | TV4 |
| Phạm vi memory features bổ sung | `needs_reviewer` | Module map hiện có và counter Process Exit nếu dùng | Danh sách phép đo được TV4 chọn và provenance cần thu | TV3/TV4 |

Repo có một batch chứng minh lifecycle 9/9. Hai ảnh batch runner cũ chỉ ghi kết quả kiểm tra runner và thiếu cặp minh chứng độc lập cần cho repeatability.
