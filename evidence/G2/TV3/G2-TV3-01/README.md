# G2-TV3-01 · Module map và RVA

Hai file JSON dùng schema v1. `source` cho biết công cụ quan sát, `evidence_source` là đường dẫn ảnh Memory Map từ repo root tại `source_commit`. `verification_status=observed` áp dụng cho module base được chụp. Trạng thái xác minh từng lời gọi nằm trong `api_addresses`. CSV là phép làm phẳng từng API, giữ toàn bộ trường session và API. File dữ liệu dùng UTF-8 không BOM.

| Phiên | Nguồn ghim | Module base | RVA CreateFileW |
|---|---|---|---|
| B2 PID 8560 | PR #4 · `586e8b4ca0360832874434df52017cd5375c23ad` | `0x00007FF8252C0000` | `0x570B0` |
| P1 PID 8356 | PR #5 · `54a4d77c84dad3e34ebdd7d6591f8c48eecf0bff` | `0x00007FFD3D140000` | `0x570B0` |

P1 có DLL version từ metadata PML PR #7, ghép theo PID 8356, đường dẫn image và kernel32 base trùng ảnh debug. Commit và đường dẫn nguồn version nằm trong hai trường `dll_version_evidence_*`. B2 thiếu DLL version. Hai phiên thiếu run ID gốc và SHA VM. Timestamp trên ảnh có độ phân giải phút, múi giờ chưa xác minh. Kết quả call target B2 PID 8088 được giữ ở PR #4 vì module map B2 ở đây thuộc PID 8560.

Mỗi RVA được tính bằng `returned_address - module_base`. B2 có thêm WriteFile `0x57580` và CloseHandle `0x56E00`. P1 có call target CreateFileW đã xác minh. Memory Map cho biết module và base. Memory snapshot, bytes vùng nhớ và chuỗi trong snapshot chưa thu, trạng thái `not_measured`.

Chạy `python -B evidence/G2/TV3/G2-TV3-01/validate_module_maps.py` sau khi fetch commit nguồn. Script kiểm tra phép trừ, đường dẫn Git phân biệt chữ hoa/thường và đồng bộ JSON/CSV. Sau khi các PR nguồn được merge, đối chiếu lại đường dẫn ở `dev` với các commit đã ghim.

## Đo độ ổn định

Trên Windows VM, chạy lại cùng một binary trong ba phiên mới, mỗi phiên ghi run ID, PID, timestamp có múi giờ, SHA-256 của EXE, Windows build, đường dẫn kernel32 thực tế, SHA và version DLL. Dùng `Get-FileHash -LiteralPath $dll -Algorithm SHA256` và `(Get-Item -LiteralPath $dll).VersionInfo.FileVersion`. Lưu ảnh Memory Map và kết quả API cho từng phiên. Tính RVA theo từng base, so sánh theo cùng SHA EXE, SHA DLL và tên API, đồng thời ghi riêng sự thay đổi địa chỉ tuyệt đối. Hai phiên hiện tại thuộc hai mẫu và chỉ minh họa phép chuẩn hóa. Độ ổn định cùng binary đang `requires_vm_capture`.
