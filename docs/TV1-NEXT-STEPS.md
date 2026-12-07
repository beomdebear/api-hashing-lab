# Các bước TV1 sau khi nhận bộ binary chung

## Git và phạm vi

`tv1` tại `c6c7a7a` trùng `origin/tv1`, là nền cho bản sửa TV1 vì đây là commit TV2 review và các tệp TV1 liên quan cũng có tại `origin/main`. Sau fetch, `origin/main` ở `d55a18e` (PR #9, gồm minh chứng TV3), `origin/dev` ở `d90769d` (PR #3, thiếu 22 commit so với main) và `origin/TV2` ở `4e2fa6a` (biên bản nhóm mới hơn main). Dùng `origin/main` khi đối chiếu minh chứng tích hợp TV3 và `origin/TV2` khi đọc hồ sơ chốt bộ chung. Hai file untracked ban đầu `REVIEW-TV1-PR4-8.md` và `complete_tv1_pr3.ps1` được giữ nguyên.

## Nhận và kiểm tra gói

1. Nhận `tv2-binaries-20261118-094956.zip` qua kênh nhóm. Theo `origin/TV2:tv2/ban-giao/07-12-2026_08-31.md`, SHA-256 ZIP là `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Đối chiếu với TV2 nếu bản gửi khác. Tính bằng `Get-FileHash -Algorithm SHA256 -LiteralPath $zip`, với `$zip` là đường dẫn gói nhận được.
2. Chuyển gói và bản manifest đối chiếu vào Windows VM x64. Dùng snapshot sạch, ngắt mạng cho phiên thực nghiệm và giải nén vào thư mục lab mới. Lưu ZIP, `SHA256SUMS.csv`, `build-manifest.csv`, `build-manifest.json`, README và build logs nguyên bản.
3. Kiểm kê đúng 13 EXE, mỗi vai trò một file. Đối chiếu tên và SHA-256 của từng file bằng `Get-FileHash -Algorithm SHA256 -LiteralPath $exe`, với `$exe` là đường dẫn EXE đã giải nén. So với `SHA256SUMS.csv` và manifest chính thức TV4. Lưu bảng đối chiếu gồm role, sample ID, SHA mong đợi, SHA thực tế, đường dẫn và phiên bản manifest. Nếu bản chính thức chưa có, có thể đối chiếu sơ bộ với `origin/TV2:configs/tv2/manifest-provisional.csv`. Chờ TV4 để xác nhận bộ chính thức. Dừng nếu thiếu mẫu, trùng vai trò, sai hash hoặc có bất đồng giữa manifest.
4. Trong manifest provisional, cột `role` là tên mẫu, còn `sample_id` dạng `S-...`. Đường dẫn `binary` trỏ vào cây build TV2. Chọn đúng 13 vai trò dev/test, bỏ năm dòng `probe`. Dev gồm B1, B2, P1, TV2C-B3, TV2C-B4. Test gồm P2–P5, E1, E2, TV2C-B5, TV2C-B6. TV1 kiểm tra chín mẫu B1, B2, P1–P5, E1 và E2. Tập test chỉ dùng theo split đã chốt, không dùng để chỉnh detector.

## Dùng checker hiện có trong VM

Đặt `$build` trỏ đến thư mục chứa manifest dành cho checker và các đường dẫn dạng `B1/B1.exe`, `E2/E2.exe`. TV2 báo gói đã có bố cục này. Trước khi chạy, mở `build-manifest.csv` và xác nhận có đúng một dòng cho mỗi mẫu TV1 với `sample_id` là mã ngắn, `sha256` khớp bảng đã xác minh và `build_id=20261118-094956`. Checker chỉ nhận các mã ngắn đã định và tự ghép đường dẫn. Nếu phải chuyển đổi từ manifest `S-...`, tạo thư mục staging riêng trong VM, dùng `role` làm `sample_id` trong manifest staging, chép đúng byte đã xác minh vào đường dẫn checker và đối chiếu lại chín SHA-256. Giữ bảng ánh xạ từ mã ngắn tới ID chung. Checker không kiểm đủ chín vai trò trước khi chạy và không kiểm bốn mẫu TV2C. Bước kiểm kê trước khi chạy là phần TV1 thực hiện.

Tại thư mục repo trong VM, sau khi hoàn thành đối chiếu:

```powershell
.\scripts\tv1-check.ps1 -BuildDir $build -Sample All -Repeat 3
```

| Mẫu | Exit dự kiến | Marker |
|---|---:|---|
| B1, B2, P1–P5 | 0 | 16 byte ASCII gồm `D08 LAB MARKER` và CRLF |
| E1 | 10 | Không có |
| E2 | 20 | Không có |

Checker chạy E2 với đối số mặc định, kiểm từng SHA-256 trước khi chạy mẫu, dùng thư mục mới cho từng run và ghi stdout, stderr, JSON metadata và CSV tổng hợp trong `artifacts/runs/tv1/`. Xác nhận đủ 27 run, ba run mỗi mẫu, mỗi dòng có SHA đúng, `timeout=False` và `correctness_pass=True`. E1 exit 21 là lỗi fixture cần điều tra. Nếu tiến trình không khởi chạy hoặc batch dừng sớm, giữ lại mọi file đã sinh, gồm `runner-error.txt` nếu có, và ghi mã lỗi. Chỉ thử lại bằng batch mới sau khi xác định nguyên nhân. TV3 cung cấp trace riêng. Báo cáo correctness của TV1 kèm Windows build, SHA-256 và run ID.

## Checklist TV1 cần trực tiếp thực hiện

- [ ] Với VM dùng cho bộ chung, ghi phiên bản hypervisor, Windows edition/version và full build, kiến trúc, ngày chạy, tên snapshot, Windows SDK và phiên bản MSVC hoặc runtime thực tế trong VM. Ghi tách khỏi môi trường build TV2 và môi trường TV3.
- [x] Thu ảnh `winver`, System Information, cấu hình VMware và PowerShell của VM hiện tại. Xem [hồ sơ G1-TV1-01](../evidence/G1/TV1/G1-TV1-01/README.md).
- [ ] Bổ sung ảnh snapshot và trạng thái ngắt mạng, đối chiếu số CPU, ghi toolchain/SDK hoặc runtime nếu có. Với môi trường lịch sử, phục hồi ảnh hoặc thông tin gốc nếu còn.
- [x] Lưu và đối chiếu bản sao nguyên byte của các log lịch sử đã tìm thấy. Xem [phản hồi review](TV1-REVIEW-RESPONSE.md).
- [ ] Kiểm tra nơi lưu hồ sơ lịch sử khác nếu còn để tìm log strings B1/B2, log exit audit và nguồn/snapshot build lịch sử. Xem [checklist ảnh và môi trường VM](../evidence/G1/TV1/G1-TV1-01/README.md).
- [ ] Xác minh gói, kiểm 27 run trong VM và chụp ảnh checker, marker hợp lệ và thư mục E1/E2 không có marker. Lưu bảng đối chiếu, log và kết quả theo build ID, SHA-256 và run ID. Kiểm tra không ghi đè theo mục 7 của hướng dẫn bằng minh chứng riêng nếu cần nghiệm thu G2-TV1-03.
- [ ] Đối chiếu audit collision trên DLL thật của VM khi có tool audit phù hợp và hồ sơ riêng. Ghi DLL/Windows build, exit của audit và phạm vi ba hash mục tiêu. Không đưa audit vào dữ liệu chấm detector.
- [ ] Gửi kết quả đã có và lỗi phát hiện cho TV2, TV3 và TV4 kèm ID chung và SHA-256. Cập nhật checklist sau khi có minh chứng.

## Blocker theo thành viên

| Thành viên | Cần cung cấp hoặc xử lý |
|---|---|
| TV2 | Gói ZIP gốc, checksum và các manifest/log đi kèm. Xác nhận nguồn thực tế qua snapshot/diff và checksum input vì HEAD lúc build ghi dirty. Cung cấp static features theo cùng SHA-256. |
| TV3 | Runtime trên đúng bộ chung và hồ sơ VM, module base EXE, trace, dynamic features và tình trạng collector. Cung cấp tin xác nhận gốc cho hồ sơ nhóm nếu còn. |
| TV4 | Công bố manifest chính thức, SHA-256, nhãn và split. Chốt định dạng đầu vào D1 và cách xử lý null với TV2/TV3, rồi tích hợp D1 và evaluator. Cung cấp tin xác nhận gốc nếu còn. |

Phiên chuẩn bị chỉ đọc manifest và log, tính checksum trên file hiện có và cập nhật tài liệu. Chưa nhận ZIP, chưa xác minh byte của bộ chung và chưa có run correctness mới.
