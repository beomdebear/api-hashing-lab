# API Hashing Lab Dashboard UI (`quyen-ui`)

Giao diện web trực quan phục vụ tổng hợp, tra cứu minh chứng và demo bảo vệ đồ án **D08 – Tái hiện và phát hiện API hashing trên Windows**.

## Điểm nổi bật
- **Chạy offline 100%, 0 dependency ngoài:** Chỉ dùng Python 3 standard library (`http.server`) và HTML/CSS/JS thuần — chạy ngay trên Windows VM cô lập đã tắt Internet.
- **Đọc trực tiếp dữ liệu thật từ nhánh `dev` (sau PR #8):**
  - `evaluation/manifest.csv` & `evaluation/ground-truth.csv` (13 binary chuẩn).
  - `evidence/G2/TV1/G2-TV1-03/.../correctness-summary.csv` (27/27 PASS).
  - `evidence/G2/TV2/...` & `evidence/G3/TV2/...` (`D0` vs `STATIC-ONLY` trên `dev`, `test`, `diagnostic`).
  - `evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv` (39 lượt chạy bộ chung từ PR #8) và `debug-reference.csv`.
  - Toàn bộ ảnh minh chứng `.png` trong `evidence/` (có hộp phóng to lightbox).

## Cách chạy

```powershell
python ui/server.py
```

Mở trình duyệt tại `http://127.0.0.1:8080` (hoặc đổi cổng bằng `--port 9000`, tắt tự mở trình duyệt bằng `--no-open`).

## Kiểm thử tự động

```powershell
python -m unittest discover -s ui -p "test_*.py" -v
```


## Dữ liệu G3 hiện tại

Dashboard đọc metrics.json và per-sample.csv chính thức trên ba tập, giữ SR-R1 riêng với nhánh tĩnh D1. Runtime hiển thị 39 Procmon và 39 x64dbg đã đối soát. Kết quả D1 đủ 13/13 phụ thuộc 18 hiệu chỉnh review offline. Giữ review ban đầu thì có 7 mẫu analysis_failed. Dữ liệu này là replay từ minh chứng đã lưu.
