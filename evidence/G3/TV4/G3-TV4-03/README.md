# G3-TV4-03 · Kiểm tra phiên bản và minh chứng

Đối chiếu [checklist](acceptance-checklist.md), [freeze G3](../../../../configs/tv4/experiment-freeze-g3-final.json), [SHA-256](final-sha256-list.txt) và [dàn ý 12 slide](../../../../docs/presentation-slides-outline.md).

Từ gốc repo chạy `python scripts/generate_freeze_manifest.py --verify`. Lệnh kiểm tra tệp văn bản theo LF và đối chiếu 13 tham chiếu binary trong manifest. Việc kiểm tra trực tiếp 13 tệp thực thi, tái lập VM và video được ghi riêng trong checklist.
