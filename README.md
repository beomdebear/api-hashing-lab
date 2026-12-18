# API Hashing Lab · Đồ án D08

Nhóm đánh giá khả năng phát hiện API hashing trên 13 chương trình Windows x64 trong phòng lab. Kết luận chỉ mô tả kỹ thuật. Mọi lần chạy binary phải ở trong VM Windows cô lập, ngắt mạng và có snapshot để khôi phục.

## Chấm lại từ minh chứng có sẵn

Chạy từ thư mục gốc bằng PowerShell 5.1 và Python 3.10 trở lên. Phần chấm lại chỉ cần thư viện chuẩn, không cần binary hay kết nối mạng. Đã kiểm tra với Python 3.12.10.

```powershell
python scripts/generate_freeze_manifest.py --verify
python scripts/run_week8_eval.py --g3
Get-Content artifacts/g3-replay/test-eval/metrics.json
Import-Csv artifacts/g3-replay/test-eval/per-sample.csv | Format-Table role,mode,predicted_status,outcome
```

Đầu ra nằm trong `artifacts/g3-replay/{dev,test,diagnostic}-eval/`, kèm `inputs.json` và `mode-comparison.svg`. Đối chiếu theo `split, mode, sample_id, sha256` với các bảng [dev](evidence/G2/TV4/G2-TV4-03/dev-eval/per-sample.csv), [test](evidence/G3/TV4/G3-TV4-01/test-eval/per-sample.csv) và [diagnostic](evidence/G3/TV4/G3-TV4-01/diagnostic-eval/per-sample.csv). So sánh trạng thái, outcome, ma trận nhầm lẫn, coverage và metric. Thời gian đo, thời điểm tạo và đường dẫn đầu ra thay đổi theo lần chạy.

| Tập | Kết quả cần khớp |
|---|---|
| dev | D1 chấm 5/5, TP 1, TN 4 |
| test | D1 và SR-R1 chấm 6/6, TP 4, TN 2. D0 báo nhầm B5. Dynamic-only có 4 FN |
| diagnostic | E1 và E2 đều là TP của D0, SR-R1 và D1. Dynamic-only trả `not_detected` cả hai |

Cả bốn chế độ có coverage 100% và 0 lỗi phân tích. [Bảng đầy đủ và giới hạn](evidence/G3/TV4/G3-TV4-01/evaluation-summary-and-limitations.md) giải thích các mẫu số bằng 0.

### Đầu vào và quy tắc chấm

- [Manifest](evaluation/manifest.csv) của build `20261118-094956` ghi nhận B3–B6 là `accepted_control`. [Split](evaluation/split.json) tách 5/6/2 mẫu. Chỉ evaluator dùng [nhãn chuẩn](evaluation/ground-truth.csv) để chấm.
- `d0` và `static-only` lấy từ ba bảng `per-sample.csv` của TV2 ghi trong [inputs.json](evidence/G3/TV4/G3-TV4-01/inputs.json). **Static-only chính thức là SR-R1 của TV2**. Nhánh `static-only` nội bộ của D1 yêu cầu thêm `resolve_to_pointer_use` và nhận mức `heuristic` ngoài lõi. Kết quả nhánh này nằm riêng tại `d1-out/predictions.csv`. Xem [đối chiếu TV2](evidence/G2/TV2/G2-TV2-03/d1-tv4-check.md).
- JSON của TV2 nằm trong `evidence/G2/TV2/G2-TV2-03/d1-input-dev/`, `evidence/G2/TV2/G2-TV2-03/d1-input-test/` và `evidence/G2/TV2/G2-TV2-03/d1-input-diagnostic/`.
- [Procmon](evidence/G2/TV3/G2-TV3-03/dynamic-features-tv2-common-13.csv) và [x64dbg](evidence/G3/TV4/G3-TV4-01/tv3-input/debugger.csv) mỗi nguồn có 39 lượt. Các đường dẫn `runs/...` trong CSV trỏ vào gói TV3 ngoài Git. [Biên bản đối soát](evidence/G3/TV4/G3-TV4-01/README.md) ghi nguồn và SHA-256.
- D1 v1.3.0 ghép theo SHA-256, kiểm tra định danh lượt và cần tối thiểu hai lượt hợp lệ. Chạy `python scripts/run_week8_eval.py --g3 --procmon-only --out-root artifacts/g3-procmon` để đối chứng. Thiếu phép đo thì D1 trả `analysis_failed`. Kết quả tĩnh vẫn chấm riêng.

### Kiểm thử công cụ

```powershell
python -m unittest discover -s scripts -p "test_*.py"
python -m unittest discover -s evaluation -p "test_*.py"
python -m unittest discover -s detectors/d1 -p "test_*.py"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-week2-runner.ps1
```

Runner dùng tiến trình thử nghiệm và cần quyền truy vấn CIM `Win32_Process`. Lưu log kiểm thử kèm phiên bản Python và PowerShell trong biên bản tái lập.

## Tái lập trong VM sạch

1. Chụp snapshot Windows 10/11 x64, ghi ID, phiên bản công cụ và mã commit đã nhận. Ngắt mạng. Kiểm tra `Get-FileHash .\tv2-binaries-20261118-094956.zip -Algorithm SHA256` phải bằng `9B3E511707870102A36C5562C5CB185318B1C665B673E382E48593E798F19769`. Giải nén gói chung ngoài Git, đối chiếu `handoff_path` và đặt mỗi tệp vào `binary_path` của manifest.
2. Nếu cần kiểm tra build từ nguồn, xem [hướng dẫn TV1](README-TV1.md) và [TV2](README-TV2.md). Trên VM đã có Visual Studio C++ x64, Windows SDK và GCC MinGW tại `C:\msys64\mingw64\bin\gcc.exe`, chạy `powershell -NoProfile -File scripts/tv2-build.ps1`. Ghi build ID mới và giữ tách biệt với 13 binary chuẩn. Không ghép trace của bản build mới vào kết quả trên.
3. Với bộ chuẩn, xác minh đủ 13 tệp trước khi chạy runner B1/B2. Ghi log đầu ra của từng lượt.

```powershell
$manifest = Import-Csv evaluation/manifest.csv
if ($manifest.Count -ne 13) { throw 'Manifest phải có 13 mẫu' }
foreach ($row in $manifest) {
    if ((Get-FileHash -LiteralPath $row.binary_path -Algorithm SHA256 -ErrorAction Stop).Hash -ne $row.sha256) {
        throw "Sai SHA-256 $($row.role)"
    }
}
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-week2.ps1
```

4. Giữ `run.json`, `stdout.log`, `stderr.log` và marker nếu có tại `artifacts/runs/tv4/week2/`. Đối chiếu [batch correctness R9](evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/correctness-summary.csv) và [metadata P1](evidence/G2/TV1/G2-TV1-03/correctness/20261211-203259-830/20261211-203259-830-P1-1/run-metadata.json). TV3 lưu riêng cấu hình collector, log, PID, run ID và SHA-256 của từng lượt. Khác ID thì chỉ đối chiếu cùng binary. Chạy lại quy trình chấm đầu trang và ghi mọi sai lệch trước khi rollback.

## Kiểm tra phiên bản và checksum

Bản [freeze G3](configs/tv4/experiment-freeze-g3-final.json) và [danh sách SHA-256](evidence/G3/TV4/G3-TV4-03/final-sha256-list.txt) dùng LF chuẩn cho tệp văn bản. Checksum binary là giá trị tham chiếu từ manifest. Bản tuần 7 là mốc lịch sử trước khi cập nhật trạng thái B3–B6. Chỉ khi chủ động cập nhật minh chứng, TV4 chạy `python scripts/run_week8_eval.py --g3 --write-evidence`, đối chiếu lại báo cáo rồi chạy `python scripts/generate_freeze_manifest.py --g3` và `--verify`.

[Báo cáo](docs/final-report-draft.md) · [Demo 10 phút](docs/demo-script-10min.md) · [Dàn ý slide](docs/presentation-slides-outline.md) · [Danh mục minh chứng](evidence/evidence-index.csv) · [Checklist](evidence/G3/TV4/G3-TV4-03/acceptance-checklist.md) · [Tracker](docs/task-tracker.csv) · [Kiến trúc](docs/architecture.md) · [Hướng dẫn thực nghiệm](docs/experiment-guide.md)

### Tái lập độc lập trên VMware

TV3 đã tái lập theo commit 9b7ac87 của PR #22 trên snapshot clean-api-hashing-lab. TV4 review evidence tại 8b30091 của PR #18, xác nhận 52/52 dòng kết quả và 12/12 tổ hợp split/mode khớp, bảng SHA binary 13/13, hai lượt B1/B2 exit 0 và marker khớp. [Biên bản VMware](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/tv4-g3-replay-9b7ac87.md) và [kiểm chứng binary](https://github.com/beomdebear/api-hashing-lab/blob/8b300914783d5b8843cf0dc158270526f3535698/evidence/G3/TV3/G3-TV3-02/vmware-marker-verification.md) lưu minh chứng. G3-TV3-02 đủ điều kiện nghiệm thu trong phạm vi này. Demo runtime và video dự phòng còn mở.
