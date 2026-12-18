# Xác nhận operator · 18 hiệu chỉnh offline của batch x64dbg

Đã rà soát 18/18 review đổi từ `incomplete / not_measured / not_measured` sang `success` với cặp resolution/indirect call ở bảng dưới. Đã so byte review cũ và log gốc giữa hai ZIP, khóa run/PID/SHA, lifecycle, exit và marker. Với link dương tính, đã kiểm thứ tự entry → return → target, cùng thread, khớp địa chỉ và site. 12 lượt có link quan sát được, gồm chín lượt chỉ ghi được một trong ba return. Sáu lượt còn lại chỉ có entry từ CRT trong phạm vi probe. [Nguồn và SHA-256 hai ZIP](README.md#đối-chiếu-zip-và-digest)

Đánh dấu từng dòng hoặc phản hồi “xác nhận cả 18” nếu đồng ý. Với dòng cần sửa, ghi số thứ tự và lý do. Đường dẫn raw log, SHA-256 đầy đủ và lý do gốc theo run ID nằm trong [bảng đối soát](offline-review-reconciliation.csv) và [chỉ mục](run-index.csv). Mọi ô hiện chờ operator.

| # | Mẫu / slot | Run ID | PID | Resolution / indirect | Căn cứ raw log (dòng từ 1) | Xác nhận |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | B2 / 3 | `B2_20261215-121332-290_9f596964` | 1548 | `observed` / `true` | 3/3/3 entry/return/link. TID 6148, CreateFileW 33/35/42, WriteFile 36/38/43, CloseHandle 39/41/44. | ☐ |
| 2 | B3 / 1 | `B3_20261215-232003-399_ecd092d1` | 1232 | `observed` / `true` | 3/1/1 entry/return/link. TID 8364, CreateFileW 34/36/41. | ☐ |
| 3 | B3 / 3 | `B3_20261215-232049-601_22bb3073` | 5812 | `observed` / `true` | 3/1/1 entry/return/link. TID 1412, CreateFileW 33/35/40. | ☐ |
| 4 | B4 / 2 | `B4_20261215-232144-865_66394464` | 4684 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 28/29/40. Exit 0, marker có. | ☐ |
| 5 | B4 / 3 | `B4_20261215-232206-372_4bc6dbbd` | 4872 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 28/29/40. Exit 0, marker có. | ☐ |
| 6 | B5 / 1 | `B5_20261215-232226-082_0fa789f7` | 6236 | `observed` / `true` | 3/3/3 entry/return/link. TID 8828, CreateFileW 34/36/43, WriteFile 37/39/44, CloseHandle 40/42/45. | ☐ |
| 7 | B5 / 3 | `B5_20261215-232339-121_f84a2208` | 2912 | `observed` / `true` | 3/3/3 entry/return/link. TID 8448, CreateFileW 33/35/42, WriteFile 36/38/43, CloseHandle 39/41/44. | ☐ |
| 8 | B6 / 2 | `B6_20261215-232418-266_4780dc2e` | 8796 | `observed` / `true` | 3/1/1 entry/return/link. TID 5628, CreateFileW 33/35/40. | ☐ |
| 9 | P2 / 2 | `P2_20261215-232514-574_99b1dd7c` | 8636 | `observed` / `true` | 3/1/1 entry/return/link. TID 5660, CreateFileW 33/35/40. | ☐ |
| 10 | P3 / 1 | `P3_20261215-232606-394_04c750da` | 3996 | `observed` / `true` | 3/1/1 entry/return/link. TID 6060, CreateFileW 34/36/41. | ☐ |
| 11 | P3 / 3 | `P3_20261215-232656-479_e6dccedd` | 6008 | `observed` / `true` | 3/1/1 entry/return/link. TID 2440, CreateFileW 33/35/40. | ☐ |
| 12 | P4 / 2 | `P4_20261215-232734-830_865c7e57` | 4644 | `observed` / `true` | 3/1/1 entry/return/link. TID 8788, CreateFileW 33/35/40. | ☐ |
| 13 | P5 / 1 | `P5_20261215-232811-963_7612d98e` | 8476 | `observed` / `true` | 3/1/1 entry/return/link. TID 5296, WriteFile 34/36/42. | ☐ |
| 14 | P5 / 3 | `P5_20261215-232849-847_32b2635f` | 1572 | `observed` / `true` | 3/1/1 entry/return/link. TID 3800, WriteFile 33/35/41. | ☐ |
| 15 | E1 / 2 | `E1_20261215-232939-598_d27e23a5` | 8780 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 28/29/37. Exit 10, marker vắng. | ☐ |
| 16 | E1 / 3 | `E1_20261215-232957-308_c6d06095` | 5456 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 28/29/37. Exit 10, marker vắng. | ☐ |
| 17 | E2 / 1 | `E2_20261215-233015-326_2a255cbf` | 7796 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 29/30/38. Exit 20, marker vắng. | ☐ |
| 18 | E2 / 2 | `E2_20261215-233041-239_8018840a` | 8308 | `not_observed` / `false` | 3 entry CRT, 0 entry từ mẫu. Armed/ready/exit 28/29/37. Exit 20, marker vắng. | ☐ |
