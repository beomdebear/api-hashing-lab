# Các bước TV1 sau khi nhận bộ binary chung

## Git và phạm vi

Hồ sơ cập nhật trên `tv1` tại `1aadb9d`. Đối chiếu tài liệu TV2 tại `origin/TV2` (`3c87301`) và kết quả review trên PR #11. Hai batch và manifest được kiểm tra từ hiện vật đã lưu.

## Nhận và kiểm tra gói

TV1 đã nhận ZIP và xác minh tĩnh 13 EXE trên máy hiện tại ngày 08/12/2026. [Báo cáo SHA-256](TV1-COMMON-BINARY-CHECK.md) ghi từng mẫu và đối chiếu với manifest đề xuất ở PR #12. Các bước dưới đây áp dụng khi chuyển gói qua VM và chuẩn bị thực nghiệm.

Batch `20261209-091442-620` và `20261211-203259-830` đều đạt 27/27 PASS. Ảnh 11/12 ghi snapshot và adapter đã ngắt ở preflight. Đã đối chiếu hai ảnh PowerShell đọc lại CSV theo batch/run ID. R9 ở `WAITING_REVIEW`. Còn thiếu đầu ra tuyến mặc định đầy đủ và bằng chứng mạng gắn trực tiếp với lúc chạy. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md) · [Hồ sơ R9](../evidence/G1/TV1/G1-TV1-01/r9/20261211/REPORT.md)

1. Nhận `tv2-binaries-20261118-094956.zip` qua kênh nhóm. Theo `origin/TV2:tv2/ban-giao/07-12-2026_08-31.md`, SHA-256 ZIP là `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Đối chiếu với TV2 nếu bản gửi khác. Tính bằng `Get-FileHash -Algorithm SHA256 -LiteralPath $zip`, với `$zip` là đường dẫn gói nhận được.
2. Chuyển gói và bản manifest đối chiếu vào Windows VM x64. Dùng snapshot sạch, ngắt mạng cho phiên thực nghiệm và giải nén vào thư mục lab mới. Lưu ZIP, `SHA256SUMS.csv`, `build-manifest.csv`, `build-manifest.json`, README và build logs nguyên bản.
3. Kiểm kê đúng 13 EXE, mỗi vai trò một file. Đối chiếu tên và SHA-256 của từng file bằng `Get-FileHash -Algorithm SHA256 -LiteralPath $exe`, với `$exe` là đường dẫn EXE đã giải nén. So với `SHA256SUMS.csv` và bảng đã xác minh. Lưu role, sample ID, SHA mong đợi, SHA thực tế, đường dẫn tương đối và phiên bản manifest. PR #12 còn mở. Dùng manifest TV4 sau khi TV4 công bố để chốt hồ sơ chính thức. Dừng nếu thiếu mẫu, trùng vai trò, sai hash hoặc có bất đồng giữa manifest.
4. Trong manifest provisional, cột `role` là tên mẫu, còn `sample_id` dạng `S-...`. Đường dẫn `binary` trỏ vào cây build TV2. Chọn đúng 13 vai trò dev/test, bỏ năm dòng `probe`. Dev gồm B1, B2, P1, TV2C-B3, TV2C-B4. Test gồm P2–P5, E1, E2, TV2C-B5, TV2C-B6. TV1 kiểm tra chín mẫu B1, B2, P1–P5, E1 và E2. Tập test chỉ dùng theo split đã chốt, không dùng để chỉnh detector.

## Dùng checker hiện có trong VM

Đặt `$build` trỏ đến thư mục `tv1/` đã giải nén. Dùng nguyên `tv1/build-manifest.csv`, đã xác nhận có đúng một dòng cho mỗi mã ngắn TV1, `sha256` khớp và `build_id=20261118-094958-476`. Checker tự ghép đường dẫn dạng `B1/B1.exe`. Cột `executable` không được đọc. Giữ build ID chung `20261118-094956` trong hồ sơ batch, còn metadata checker ghi build ID con từ CSV. Bước kiểm kê trước khi chạy bao phủ cả 13 mẫu. Checker chỉ xử lý chín mẫu TV1.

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

- [x] Ghi Windows 10 Home 64-bit, build cơ sở 19045, ngày chạy, snapshot và runtime hiện diện trong guest. Bản vá Windows đầy đủ và phiên bản VMware cùng phiên còn thiếu.
- [x] Thu ảnh `winver`, System Information, cấu hình VMware và PowerShell của VM hiện tại. Xem [hồ sơ G1-TV1-01](../evidence/G1/TV1/G1-TV1-01/README.md).
- [x] Lưu ảnh Snapshot Manager, adapter VMware, trạng thái mạng preflight và CPU/RAM VMware/guest. Hồ sơ R9 ghi phạm vi từng ảnh.
- [x] Lưu và đối chiếu bản sao nguyên byte của các log lịch sử đã tìm thấy. Xem [phản hồi review](TV1-REVIEW-RESPONSE.md).
- [x] Ghi giới hạn R8 theo TV2. Strings B1/B2, source commit và log exit audit lịch sử vẫn `missing`. Xem [checklist ảnh và môi trường VM](../evidence/G1/TV1/G1-TV1-01/README.md).
- [x] Đối chiếu 27 lượt mỗi batch, hai build ID và SHA-256 của bộ chung. [Báo cáo correctness](../evidence/G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
- [x] Đối chiếu hai ảnh đọc lại CSV theo batch và đủ 27 run ID.
- [ ] Tìm đầu ra đầy đủ về tuyến mặc định, bản ghi mạng gắn trực tiếp với thời điểm chạy và transcript console thực nghiệm nếu còn lưu.
- [ ] Đối chiếu audit collision trên DLL thật của VM khi có tool audit phù hợp và hồ sơ riêng. Ghi DLL/Windows build, exit của audit và phạm vi ba hash mục tiêu. Không đưa audit vào dữ liệu chấm detector.
- [ ] Gửi kết quả đã có và lỗi phát hiện cho TV2, TV3 và TV4 kèm ID chung và SHA-256. Cập nhật checklist sau khi có minh chứng.

## Blocker theo thành viên

| Thành viên | Cần cung cấp hoặc xử lý |
|---|---|
| TV2 | Xem xét hồ sơ R9 và giới hạn về bằng chứng mạng. Bàn giao static features cùng SHA-256 cho TV4. Snapshot/diff cây build chỉ cần khi tái lập đầy đủ build. |
| TV3 | Runtime trên đúng bộ chung và hồ sơ VM, module base EXE, trace, dynamic features và tình trạng collector. Cung cấp tin xác nhận gốc cho hồ sơ nhóm nếu còn. |
| TV4 | [PR #12](https://github.com/beomdebear/api-hashing-lab/pull/12) còn mở. 13 SHA-256 trong manifest đề xuất đã khớp ZIP. Chờ TV4 công bố manifest, nhãn và split chính thức và tích hợp D1/evaluator. |

## Minh chứng còn thiếu cho G1/G2

| Hạng mục | Minh chứng còn thiếu |
|---|---|
| G1-TV1-01 | Đầu ra mạng đầy đủ và bằng chứng gắn trực tiếp với lúc chạy. Chờ TV2 review R9. |
| G1-TV1-02 | Có ảnh bảng cờ marker theo run và marker gốc. Chưa có ảnh mở nội dung marker. Strings và commit lịch sử giữ `missing` theo R8. |
| G1-TV1-03 | Exit tiến trình audit gốc và hồ sơ kiểm tra đường lỗi. |
| G2-TV1-01 | Log chạy audit FNV-1a/CRC32 và phạm vi DLL/Windows build. |
| G2-TV1-02 | Ảnh thực nghiệm và trace nếu trình bày quan sát thứ tự resolve P5. |
| G2-TV1-03 | Audit collision, kiểm tra không ghi đè riêng và ký nhận bàn giao. |

TV2 đã đồng ý đóng R8 với giới hạn. Ghi kết quả R9 theo quyết định review khi có. [Phản hồi R1–R15](TV1-REVIEW-RESPONSE.md) · [Preflight batch 09/12](../evidence/G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md)
