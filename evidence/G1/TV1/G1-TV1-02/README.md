# Minh chứng G1-TV1-02 - B1/B2

**Trạng thái:** B1 và B2 đạt **3/3 PASS mỗi mẫu trong từng batch** trên bộ chung. Hồ sơ nghiệm thu đang hoàn thiện. Chưa có independent dynamic API trace.

- Người thực hiện: TV1; người review: TV2 (chưa phê duyệt).
- Mẫu: B1 static imports, B2 dynamic name via GetProcAddress.
- Cách build/check: `scripts/tv1-build.ps1`, `scripts/tv1-check.ps1` (checker v2 - direct .NET Process).
- Source commit: **chưa xác minh commit đúng thời điểm build**; các lần build diễn ra trước commit bộ kit.

| Sample | Build ID | Run ID | SHA-256 (.exe) | Exit | Marker | Correctness |
|---|---|---|---|---|---|---|
| B1 | `20261102-071051-495` | `20261102-071845-521-B1-1` | `8BC030497FBF144C3A6A0BDA35EC8E474111686A687FD9A660B97B5DDE88F327` | 0 | True / content_ok=True | True |
| B2 | `20261103-075931-423` | `20261103-080051-392-B2-1` | `546C2B771087AD12A470632AD6CA83B1960BCD4901D02DFD3EBAEFDBB22AB183` | 0 | True / content_ok=True | True |

## Evidence đã commit
- `B1-correctness-summary.csv`, `B2-correctness-summary.csv`: exit=0, timeout=False, marker đúng nội dung.
- Đã bổ sung log dumpbin imports lịch sử dạng bản công bố đã che đường dẫn cho [B1](publication-redacted/B1/build/20261102-071051-495/imports.txt) và [B2](publication-redacted/B2/build/20261103-075931-423/imports.txt). B1 có CreateFileW, WriteFile và CloseHandle. B2 có LoadLibraryW và GetProcAddress. Log strings B1/B2 vẫn thiếu.

## Vị trí log / marker thực tế trên VM (không commit trong Git)
Đường dẫn tính từ gốc repo.
- B1 binary: `artifacts/builds/tv1/20261102-071051-495/B1/B1.exe`
- B1 build log: `artifacts/builds/tv1/20261102-071051-495/B1/build.log`
- B1 manifest: `artifacts/builds/tv1/20261102-071051-495/build-manifest.csv`
- B1 run folder: `artifacts/runs/tv1/20261102-071845-521/20261102-071845-521-B1-1/`: `stdout.txt`, `stderr.txt`, `run-metadata.json`, `marker.txt`
- B1 run summary: `artifacts/runs/tv1/20261102-071845-521/correctness-summary.csv`
- B2 binary: `artifacts/builds/tv1/20261103-075931-423/B2/B2.exe`
- B2 build log: `artifacts/builds/tv1/20261103-075931-423/B2/build.log`
- B2 manifest: `artifacts/builds/tv1/20261103-075931-423/build-manifest.csv`
- B2 run folder: `artifacts/runs/tv1/20261103-080051-392/20261103-080051-392-B2-1/`: `stdout.txt`, `stderr.txt`, `run-metadata.json`, `marker.txt`
- B2 run summary: `artifacts/runs/tv1/20261103-080051-392/correctness-summary.csv`

Binary và log lịch sử tại các đường dẫn này đã được đối chiếu trên bản cục bộ. G1-TV1-02 chưa nghiệm thu.

## Giới hạn và TV3
- `collector_status=not_collected` trong CSV: correctness không phải dynamic API trace.
- TV3 phải tự ghi API trace/module map; xem `docs/TV1-TV3-HANDOFF.md`.
- Chưa xác minh Windows full build, snapshot và strings đầy đủ trên binary.
- Trong checker v2 marker chuẩn là 16 byte ASCII `D08 LAB MARKER\r\n`.
- Bản Linux `docs/TV1-VALIDATION.txt` chỉ là kết quả thử hash tại lúc tạo kit, không phải kiểm thử MSVC.

## Đối chiếu bộ chung

Hai run trên đây là lịch sử. B1/B2 bộ chung đã khớp SHA-256 và build con `20261118-094958-476` theo [hồ sơ checksum](../../../../docs/TV1-COMMON-BINARY-CHECK.md). TV2 đã đồng ý đóng R8 với giới hạn. Dùng [export strings TV2 cùng SHA-256 bộ chung và input TV1 khớp `0620b59`](../../../../docs/TV1-REVIEW-RESPONSE.md#strings-tv2-dùng-cho-bộ-chung-trong-r8). Strings B1/B2, commit build và log exit audit lịch sử vẫn `missing` theo [R8](../../../../docs/TV1-REVIEW-RESPONSE.md). Ảnh bảng CSV cho thấy cờ marker theo run ID B1/B2 và tệp marker gốc sẵn có. Ảnh mở nội dung marker vẫn chưa có. [Ảnh chi tiết 11/12](../G1-TV1-01/r9/20261211/publication-redacted/09-correctness-details.png)

## Kết quả bộ chung

Hai batch `20261209-091442-620` và `20261211-203259-830` đều ghi B1 và B2 mỗi mẫu 3/3 PASS, exit 0 và marker đúng ở cả sáu lượt mỗi batch. [Báo cáo correctness TV1](../../../../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
