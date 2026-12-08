# Bàn giao bộ binary chung giữa TV1, TV2, TV3 và TV4

Ngày 07/12/2026, nhóm chốt phương án A dùng nguyên 13 EXE của TV2, build `20261118-094956`. Biên bản `origin/TV2:evidence/TV2-shared/team/2026-12-07-nhom-dong-y.md` ghi lựa chọn của TV1 và xác nhận của TV3, TV4 do TV2 báo lại. Tin gốc của TV3 và TV4 còn thiếu.

TV1 đã nhận gói và [đối chiếu SHA-256 của 13 EXE](TV1-COMMON-BINARY-CHECK.md). Correctness trên bộ chung chưa thực hiện. Xem [quy trình VM](TV1-NEXT-STEPS.md).

| Thành viên | Bàn giao |
|---|---|
| TV2 | Gói gốc, checksum, manifest, provenance nguồn, build log và static features. |
| TV1 | Correctness theo từng run và SHA-256 của B1, B2, P1–P5, E1, E2. |
| TV3 | Runtime và dynamic features trên cùng bộ. Ghi SHA-256, run ID, PID, Windows build, module base của EXE, module chứa đích gọi và RVA nếu thu được, cùng trạng thái collector. |
| TV4 | Manifest, nhãn, split chính thức, tích hợp D1 và evaluator. |

TV2 ghi nhận PE linker timestamp của B1 trùng thời điểm build. Build lại có thể tạo SHA-256 khác dù dùng cùng compiler. Mọi thành viên dùng nguyên gói đã chốt và ghép bằng chứng theo SHA-256 của từng mẫu.

## Correctness lịch sử của TV1

| Mẫu | Build ID | SHA-256 |
|---|---|---|
| B1 | `20261102-071051-495` | `8BC030497FBF144C3A6A0BDA35EC8E474111686A687FD9A660B97B5DDE88F327` |
| B2 | `20261103-075931-423` | `546C2B771087AD12A470632AD6CA83B1960BCD4901D02DFD3EBAEFDBB22AB183` |
| P1 | `20261103-081901-822` | `DDFB2A2903D6D63C822831BF8650B57F56A2CAA710585154BF14DBE46E04B215` |

Mỗi mẫu có một run PASS với `collector_status=not_collected`. SHA-256 của cả ba EXE lịch sử đã được đối chiếu lại ở workspace. Source commit lúc build và thông tin VM còn cần xác minh. PR #3 chứa source, bản tóm tắt correctness và audit. Binary và log cục bộ nằm trong `artifacts/`.
