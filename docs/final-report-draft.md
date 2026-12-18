# Bản thảo báo cáo đồ án D08: Tái hiện và phát hiện API hashing trên Windows (`G3-TV4-02`)

> **Ghi chú ghép báo cáo:** Bản thảo này tổng hợp khung toàn bài và hoàn chỉnh phần tích hợp, dữ liệu, đánh giá và giới hạn của TV4; các mục đánh dấu `[TV1]`, `[TV2]`, `[TV3]` dẫn thẳng tới minh chứng trên nhánh tương ứng để các thành viên điền ảnh chụp và hoàn thiện văn phong trước khi chốt Tuần 10.

## Chương 1. Tổng quan bài toán và phạm vi an toàn
- **Bản chất kỹ thuật:** API hashing che giấu tên hàm Windows API bằng giá trị số (hash) và phân giải lúc chạy bằng cách duyệt Export Directory của DLL, tính hash từng tên hàm, so khớp giá trị mục tiêu rồi truyền tên tìm được cho `GetProcAddress` và gọi qua con trỏ hàm.
- **Ranh giới kết luận:** Phát hiện API hashing là phát hiện *kỹ thuật che giấu*, không phải kết luận mã độc.
- **An toàn phòng lab:** Mọi mẫu PoC chỉ ghi chuỗi vô hại `D08 LAB MARKER` trong thư mục lab; chỉ thực nghiệm trong Windows VM có snapshot/rollback và ngắt kết nối Internet.

## Chương 2. Bộ mẫu kiểm thử và phân chia dữ liệu
- Nhóm thống nhất bộ binary chung 13 mẫu (Phương án A, build `20261118-094956`, MSVC `cl.exe 19.44.35221.0`, Windows x64) tại `evaluation/manifest.csv`.
- **Phân chia tập đánh giá (`evaluation/split.json`, giải thích tại `evidence/G2/TV4/G2-TV4-01/split-rationale.md`):**
  - `dev` (5 mẫu): `B1`, `B2`, `B3`, `B4`, `P1` (DJB2).
  - `test` (6 mẫu giữ lại): `B5`, `B6`, `P2` (FNV-1a), `P3` (CRC32), `P4` (đổi seed), `P5` (đổi thứ tự resolve).
  - `diagnostic` (2 mẫu tách riêng): `E1` (hash sai), `E2` (dừng sớm).
- `[TV1]` Chèn sơ đồ cơ chế resolver, bảng hash mục tiêu và ảnh đối chiếu marker `B1`/`B2`/`P1` từ `origin/tv1:evidence/G2/TV1/G2-TV1-03/`.

## Chương 3. Phân tích tĩnh, quan sát lúc chạy và kiến trúc D1
- `[TV2]` Chèn ảnh Ghidra decompile có chú thích cho `B1`, `B2`, `P1` và mô tả rule `D0` vs chuỗi 6 bước `SR-R1` từ `origin/TV2:evidence/G1/TV2/G1-TV2-03/`.
- `[TV3]` Chèn sơ đồ collector, bảng ánh xạ `module + RVA` và nhận xét giới hạn Procmon/x64dbg từ `origin/tv3/g2-tv3-03`.
  - G3-TV3-02 trên VMware tại `9b7ac87` đạt kiểm SHA trực tiếp 13/13 và marker B1/B2 2/2 (exit 0). Tái thu trace x64dbg thuộc phiên riêng. [Báo cáo kiểm chứng marker](../evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md)
- **Kiến trúc tích hợp D1 (`detectors/d1/d1_detector.py`, `configs/tv4/d1-config.json`):**
  - Khớp nhánh tĩnh (JSON từng mẫu của TV2) và nhánh động/bộ nhớ (CSV của TV3) tuyệt đối theo `sha256`.
  - Xuất 4 trạng thái chuẩn (`api_hashing_detected`, `dynamic_resolution_observed`, `not_detected`, `analysis_failed`) kèm danh sách bằng chứng cụ thể; xử lý `null` là `analysis_failed`; gộp đa số `>= 2/3` lượt chạy; không đọc `ground-truth.csv`.

## Chương 4. Thực nghiệm và đánh giá định lượng
- **Khóa cấu hình trước khi mở `test`:** Mốc Tuần 7 (`configs/tv4/experiment-freeze-week7.json`, tag `v0.7-g2-freeze`).
- **Kết quả chính thức trên tập `test` (6 mẫu, nguồn `evidence/G3/TV4/G3-TV4-01/test-eval/metrics.json`):**
  - `d0`: `TP=4, TN=1, FP=1 (B5), FN=0` → `Precision = 0.800`, `Recall = 1.000`, `F1 = 0.889`, `FPR = 0.500`.
  - `static-only`: `TP=4, TN=2, FP=0, FN=0` → `Precision = 1.000`, `Recall = 1.000`, `F1 = 1.000`, `FPR = 0.000`.
  - `d1` và `dynamic-only`: `analysis_failed = 6/6` (`coverage = 0.0`) do telemetry TV3 hiện có chưa trùng SHA-256 bộ chung `20261118-094956` (báo cáo trung thực, không quy về negative).
- **Phân tích lỗi (`evaluation/error-analysis.md`):** Giải thích chi tiết FP của `D0` trên `B5` (dấu hiệu rời rạc không có luồng dữ liệu) và kết quả nhóm `diagnostic` (`E1`/`E2`: `TP=2/2` ở nhánh tĩnh).

## Chương 5. Giới hạn và hướng phát triển
- Nêu rõ 4 giới hạn cốt lõi trong `evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md`: kích thước tập mẫu nhỏ (13 mẫu), độ nhạy với cờ tối ưu compiler/obfuscation, thiếu độ bao phủ telemetry động trùng SHA-256 ở thời điểm hiện tại, và ranh giới không kết luận mã độc.
- Hướng mở rộng: bổ sung trace TV3 trên bộ chung cho `D1`, thử nghiệm đa compiler (`/O2`, GCC), và phát hiện kỹ thuật gọi trực tiếp địa chỉ hàm từ Export Address Table không qua `GetProcAddress`.

