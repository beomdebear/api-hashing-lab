# G1-TV3-03 · Phân tích động P1

Hai phiên ngày 06/12/2026 trên Windows 11 x64 trong VMware được ghi riêng trong [sessions.csv](sessions.csv). Run ID gốc của cả hai phiên còn `missing`. Đường dẫn trong CSV tính từ repo root.

## Procmon

[P1_procmon_trace.PML](P1_procmon_trace.PML) ghi Process Start của PID **8120** lúc `2026-12-06T12:01:19.9702377Z` và Exit 0 lúc `2026-12-06T12:02:21.1944981Z`. CreateFile tại `12:02:20.9005405Z` trên TID 1088 khớp ảnh Event Properties hiển thị `04:02:20.9005405` giờ VM. Ảnh và PML ghi CreateFile, WriteFile (16 byte) và CloseFile thành công với `C:\APIHashingLab\samples\P1\marker.txt`. CloseFile là sự kiện hệ thống file. PML ghi Process Monitor 4.12 qua metadata image. File PMC, cấu hình đầy đủ, và SHA đã đo trong VM của phiên này `missing` hoặc `not_verified` vì trace và ảnh thiếu những trường đó.

## x64dbg

PID **8356**, TID **1992**, nhãn x64dbg May 27 2026 (TitanEngine). Ảnh `P1_GetProcAddress_CreateFileW.png` cho thấy caller return address `0x00007FF7A2FD13B7` lúc 04:16 theo đồng hồ VM. Ảnh `P1_CreateFileW_return.png` ghi giá trị API trả về `0x00007FFD3D1970B0`. Base `0x00007FFD3D140000` lấy từ Memory Map, cho RVA `0x570B0`. Cặp ảnh indirect call và call target chứng minh RIP tới CreateFileW sau lệnh gọi tại `0x00007FF7A2FD15B1`. WriteFile và CloseHandle hiện diện dưới dạng con trỏ có nhãn trong ảnh stack. Call target và giá trị GetProcAddress trả về riêng cho chúng vẫn là `not_verified`. Các ảnh ghi nhận API resolution và đích gọi CreateFileW. Vòng DJB2 chưa được đo.

Metadata tiến trình trong `evidence/G2/TV3/G2-TV3-02/batch-procmon.PML` tại commit PR #7 `4da9605eaf6add9a73f25f6de4d1e3d6da905e4a` cũng ghi P1 PID 8356, đúng image path và kernel32.dll base trong ảnh. Parent PID 8188 là `x64dbg.exe`. Metadata ghi thời điểm tạo tiến trình `2026-12-06T12:10:44.7649092Z` và DLL version `10.0.26100.9278 (WinBuild.160101.0800)`. Mốc UTC lấy từ trường `start_time` của bản ghi trong bảng process của PML (FILETIME `134410326447649092`). Đây là thời điểm Windows tạo tiến trình và được ghi ở `process_created_utc`. `observed_at` và `evidence_path` trỏ giờ quan sát trên ảnh GetProcAddress. PML cung cấp metadata nhận dạng tiến trình và DLL, còn ảnh x64dbg cung cấp bằng chứng quan sát API. Ảnh chụp lúc 04:16 theo đồng hồ VM và lượt batch P1 mang PID 8100. X64dbg config và SHA VM của PID 8356 vẫn thiếu.

## Nguồn build và tái lập

Manifest local `artifacts/builds/tv1/20261206-183911-669/build-manifest.csv` ghi SHA host `B8C61E6461F768D32717E3C3CD8B6BE29254527DE1B784379F05C2B6B2F757A4`, MSVC 19.44.35208.0, x64, `/Od /MD /W4 /TC`. SHA khớp file EXE host. Manifest thiếu source commit của lần build. Source tham khảo tại `samples/api_hashing/P1_djb2/main.c` ở `c6c7a7a2ea82d588b7151cf6b6dd7cecd352e574`. SHA host chỉ là tham chiếu để đối chiếu riêng với từng phiên.

Trên VM, xác nhận SHA với `Get-FileHash -LiteralPath $exe -Algorithm SHA256`, tạo thư mục sạch và ghi run ID, PID, image path, timestamp có múi giờ. Với Procmon, bắt đầu capture trước khi launch, lọc Process Name = P1.exe, giữ Process/Thread và File System, tắt Drop Filtered Events, lưu PMC, phiên bản, PML và CSV. Mở phiên x64dbg mới với thư mục và ID riêng. Lưu ghi chú breakpoint GetProcAddress, ảnh caller, RAX khi quay về, Memory Map và ảnh step-into xác minh đích gọi cho phiên đó.
