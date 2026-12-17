# Collector freeze · TV3 G2-TV3-03 và G3-TV3-01

| Phạm vi | Trạng thái | Bằng chứng |
| --- | --- | --- |
| Historical capture của bộ chung TV2, batch-03/04/05 | `not_verified` | PR #7 ghi PMC được xuất sau capture. SHA-256 của file lưu là `9da9252c15816238ccce3cd57117532b4d28e6d0ea1c8e81a8ea28b38c7ffe`. Procmon version và SHA của binary Procmon thuộc ba batch còn thiếu. |
| Historical capture chín mẫu `trace_batch_20261206-050015` | `not_verified` | PR #7 đọc Procmon 4.12 từ metadata PML của batch này. PMC và filter gốc thiếu. |
| Future Procmon capture | `pending` | Cần PMC chốt trước capture, cấu hình gắn với snapshot và bản ghi preflight từng batch. |
| Runtime x64dbg TV3-auto-v2 | `locked_before_test` | Đối chiếu cấu hình, freeze, hash debugger/driver và timestamp của 39 lượt. |

## TV3-auto-v2 · Khóa trước tập test

Các giá trị dưới đây đọc từ ZIP bàn giao gốc và khớp byte với các bản ghi tương ứng trong ZIP đề xuất. [Nguồn và checksum](runtime-full/README.md)

| Mục | Giá trị đã ghi |
| --- | --- |
| Batch và session | `batch-06-auto-20261215-120716-409-cb5724`, session `auto-20261215-120716-409-cb5724` |
| Môi trường config | `Microsoft Windows NT 10.0.26300.0`, PowerShell `5.1.26100.9444`, `Pacific Standard Time`, offset log `-08:00` |
| Collector | `TV3-auto-v2`, x64dbg file version `0.0.2.5`, `C:\APIHashingLab\tools\release\x64\x64dbg.exe` |
| SHA-256 x64dbg | `68d6afc2cc5a5bfd74a1b4066c0651254661355a0e384524cd1a8772adb95092` |
| SHA-256 script collector | `659744c3cf5654a435ba9f9e94d7965b9821510b5ead4bb9a4ceb70cce0d8c0c` |
| SHA-256 full driver | `8dbb54f05b0e15a28a13611ee76fad1e7c894081ebcf1ddc428ac641104e3fe5` |
| SHA-256 driver resume pilot | `5a60b2c2aefabf72ad32fedff75320cd0e4edc7e5df657a633f69c9a1b161dd2` |
| SHA-256 manifest | `154c08672419d3be537b718536d774923d8d47d7d1277aab9294631a2c24a0a5` |
| SHA-256 config | `4a085b9fa9be3adbcfa72302ae1cff5704ccd7d1979fdb0754570b1d143d31fb` |
| SHA-256 full-freeze | `f4da12ee5fe764e9bedcf4971d6490dd79aa2e1f53985eeb7d2d76cb12a9dbf4` |
| Tập chạy | dev B1/B2/B3/B4/P1, test B5/B6/P2/P3/P4/P5, diagnostic E1/E2. Ba slot mỗi mẫu. |
| Điều kiện trong freeze | `generator_equal=true`, các adapter mạng down ở mỗi lượt, exit 0 kèm marker cho dev/test, exit 10 và 20 tương ứng E1/E2 và vắng marker. |

Config tạo lúc `2026-12-15T12:07:16.4496256-08:00`. Lượt dev cuối exit lúc `23:22:22.2096494-08:00`. Freeze ghi lúc `23:22:25.7663267-08:00`, trước mốc chuẩn bị test đầu tiên `23:22:26.1251981-08:00`. Đã đối chiếu 15 lượt dev trước freeze và 24 lượt test/diagnostic sau freeze. SHA debugger trước/sau trong metadata của 39 lượt khớp config. Hai lượt recovery ghi lần kiểm SHA sau muộn hơn exit gốc.

`full-approval.json` lưu tham chiếu TV4 đã duyệt **pilot** `handoff-export-20261215-122350-816-e879b7` trên D1 v1.3.0. SHA-256 `a83882f8eca0ea340ab72c8ff0ce67531fb3d01b52300010f0f981f756031c32` khớp trường `approval_sha256` trong freeze. TV4 đã nghiệm thu kỹ thuật D1 cho gói full. `full-approval.json` ghi tham chiếu pilot. Nghiệm thu cuối theo digest của archive còn `blocked` và xác nhận operator cho 18 hiệu chỉnh còn `pending`. [Đối chiếu ZIP full](runtime-full/README.md#đối-chiếu-zip-và-digest)

ID snapshot, log adapter độc lập và bộ byte EXE để băm trực tiếp chưa có trong các ZIP full. Hai driver cục bộ khớp SHA trong hồ sơ. Giá trị timeout mặc định của full driver là 60 s. Giá trị truyền thực tế cho từng lượt chưa được lưu trong capture metadata.

## Rà soát script và cấu hình Procmon

- PR #7 `3e38ac8`, dưới `evidence/G2/TV3/G2-TV3-02`, có `run_vm_batch.ps1` dành cho 9 mẫu. Runner kiểm tra binary SHA-256, dùng working directory riêng cho từng lượt, ghi PID, timestamp có offset, timeout và kết quả runner. Giá trị mặc định 30 s của runner này là tham chiếu. `collector-config.json` ở cùng thư mục có kế hoạch replay 9 mẫu. Phải xác minh phạm vi 13 mẫu riêng trước khi dùng cho G3-TV3-01.
- `tv2-common-13/collector-config.json` mô tả ba batch lịch sử và hash PMC xuất sau capture. Archive có bản `run-13.ps1` lịch sử với thư mục batch cụ thể và logic chờ tiến trình. `verify_tv2_common.py` đối soát dữ liệu đã có và có thể kiểm tra byte binary nếu được cung cấp.
- PR #8 `46634a2`, dưới `evidence/G2/TV3/G2-TV3-03`, có `export_features.py`, schema `0.2.0-draft` và `source-references.json`. Exporter chuẩn hóa dữ liệu sau capture, giữ trạng thái thiếu và tách phiên debugger. `collector_status=success` trong export ghi nhận lifecycle đã đối soát.

## Checklist xác minh trên Windows VM

| Kiểm | Giá trị chốt cho future capture | Cách lấy bằng chứng |
| --- | --- | --- |
| ☐ Snapshot và Windows | `pending` | Ghi ID snapshot từ hypervisor. Chạy `Get-CimInstance Win32_OperatingSystem \| Select-Object Caption,Version,BuildNumber,OSArchitecture` và `Get-TimeZone`. Lấy UBR bằng `(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion').UBR`. |
| ☐ Procmon | `pending` | Đặt `$procmonPath` theo file thật. Đọc `(Get-Item -LiteralPath $procmonPath).VersionInfo \| Select-Object FileVersion,ProductVersion` và `Get-FileHash -LiteralPath $procmonPath -Algorithm SHA256`. |
| ☐ PMC và SHA-256 | `pending` | Chốt cấu hình trong Procmon, lưu PMC trước capture, chạy `Get-FileHash -LiteralPath $pmcPath -Algorithm SHA256` và ghi hash được duyệt vào manifest freeze. Lưu PMC cùng manifest. |
| ☐ Filter và event classes | `pending` | Ghi danh sách rule đầy đủ với field/relation/value/action, thứ tự, phạm vi process của đúng bộ mẫu, event classes và trạng thái Drop Filtered Events. Mở đúng PMC đã chốt rồi kiểm tra lại trong UI. Lưu ảnh hoặc bản ghi thao tác có thời điểm. Xác nhận lớp File System và Process/Thread cho lượt kiểm tra. |
| ☐ Backing file và export | `pending` | Ghi chế độ backing file và đường dẫn tuyệt đối PML sẽ dùng, quyền ghi, dung lượng trống, phạm vi save PML và phạm vi export CSV. Kiểm tra đường dẫn trỏ đúng batch, kiểm tra header CSV và sự kiện kỳ vọng trong lượt kiểm tra riêng. |
| ☐ Runtime config | `pending` | Ghi runner path/commit/SHA, PowerShell bằng `$PSVersionTable`, manifest build và SHA, binary root, bộ mẫu và thứ tự, arguments, timeout, cleanup timeout, working directory, stdout/stderr, biến môi trường liên quan, quyền chạy và timezone. Băm config và runner bằng `Get-FileHash -Algorithm SHA256`. |
| ☐ Thư mục output | `pending` | Chốt root tuyệt đối, batch ID duy nhất và tên PML, CSV, summary, log, marker. Chạy `Test-Path -LiteralPath $batchDir`; runner PR #7 tự tạo batch directory. Dùng thư mục metadata có sẵn riêng cho preflight để giữ batch directory mới. |
| ☐ Gắn với từng batch | `pending` | Ghi log preflight, đường dẫn PMC vừa nạp, bằng chứng filter đang áp dụng, thời điểm bắt đầu/dừng collector và SHA của PML/CSV xuất ra. Kiểm tra lại nếu thay đổi file, tool hoặc snapshot. |

## Preflight PMC trước mỗi batch

Điền biến từ manifest đã duyệt. Lưu `$preflightLog` vào thư mục metadata có sẵn, với tên riêng theo batch. Chạy trong cùng phiên PowerShell dùng để chuẩn bị capture.

```powershell
$batchId = 'pending'
$pmcPath = 'pending'
$expectedPmcSha256 = 'pending'
$preflightLog = 'pending'

if ($batchId -in @('', 'pending') -or $preflightLog -in @('', 'pending') -or
    $expectedPmcSha256 -notmatch '^[0-9a-fA-F]{64}$' -or
    (-not [IO.Path]::IsPathRooted($pmcPath)) -or
    (-not [IO.Path]::IsPathRooted($preflightLog))) {
    throw 'Set batch ID, approved PMC path and SHA-256, and absolute preflight log path.'
}
if (Test-Path -LiteralPath $preflightLog) {
    throw "Preflight log already exists: $preflightLog"
}
$pmc = Get-Item -LiteralPath $pmcPath -ErrorAction Stop
if ($pmc.PSIsContainer) { throw 'PMC path must name a file.' }
$actual = (Get-FileHash -LiteralPath $pmc.FullName -Algorithm SHA256 -ErrorAction Stop).Hash
$matches = $actual -ieq $expectedPmcSha256
[ordered]@{
    batch_id = $batchId
    checked_at = [DateTimeOffset]::Now.ToString('o')
    pmc_path = $pmc.FullName
    expected_pmc_sha256 = $expectedPmcSha256
    actual_pmc_sha256 = $actual
    pmc_hash_matches = $matches
} | ConvertTo-Json | Set-Content -LiteralPath $preflightLog -Encoding UTF8 -ErrorAction Stop
if (-not $matches) { throw "PMC SHA-256 mismatch: $($pmc.FullName)" }
```

Sau preflight, nạp chính file đã băm, kiểm tra filter và backing file đang áp dụng, rồi ghi bằng chứng trước khi bắt đầu collector. Kết quả hash khớp xác minh byte của PMC. Trạng thái freeze của batch phụ thuộc cả bằng chứng cấu hình thực tế, snapshot, phiên bản tool và log capture. Với ba batch lịch sử, giữ `not_verified`.
