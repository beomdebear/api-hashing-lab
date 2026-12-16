# Minh chứng G1-TV1-01

**WAITING_REVIEW.** R9 có chín ảnh ghi snapshot, cấu hình adapter, mạng preflight, CPU/RAM, hệ điều hành, runtime và hai bảng correctness đọc lại từ CSV. Đã đối chiếu theo batch/run ID. Còn thiếu đầu ra tuyến đầy đủ và bản ghi mạng gắn trực tiếp với lúc chạy. [Báo cáo R9 và kiểm kê ảnh](r9/20261211/REPORT.md)

## Môi trường lịch sử

- Manifest build B1, B2, P1 và audit DJB2 ghi MSVC `19.51.36260.0`, đích x64. [B1/B2](../G1-TV1-02/historical/) · [P1](../G1-TV1-03/historical/) · [Manifest audit](../G1-TV1-03/audit-build-manifest.csv)
- Run B1 ngày 02/11/2026 và B2/P1 ngày 03/11/2026 có timestamp UTC. Windows edition/build, SDK, hypervisor và snapshot của các run đó vẫn `missing`.
- Bốn ảnh cục bộ ngày 07/12 trong `current-vm/` gồm `01-winver.png`, `02-msinfo32.png`, `03-vm-settings.png` và `04-powershell.png`. Chúng ghi Windows 10 Home 22H2 build `19045.6456` x64, VMware, RAM 4 GB và PowerShell Desktop `5.1.19041.6456`. Ảnh có thông tin nhận diện và thuộc hồ sơ khảo sát trước phiên 11/12.
- Batch 09/12 có 27/27 PASS. Biên bản preflight cũ ghi Ethernet còn kết nối và có tuyến IPv4 mặc định. TV2 chưa chấp thuận ngoại lệ cho batch đó. [Preflight 09/12](../../../G2/TV1/G2-TV1-03/COMMON-BUILD-PREFLIGHT.md)

## Phiên 11/12/2026

Batch chính đề nghị nghiệm thu `20261211-203259-830` đạt 27/27 PASS trên build chung `20261118-094956`, build con `20261118-094958-476`. [Hai batch correctness](../../../G2/TV1/G2-TV1-03/CORRECTNESS-REPORT.md)
