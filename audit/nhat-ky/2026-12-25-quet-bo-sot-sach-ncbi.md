# 25/12/2026 — Bộ quét chứng cứ bỏ sót sách và chuyên khảo trên NCBI Bookshelf

**Hiện tượng.** Lượt quét cả danh sách giám sát (179 chủ đề, 08:52) trả PARTIAL. Chủ đề «Rượu và thuốc lá — tiên lượng (tử vong, ung thư,
hồi phục, lợi ích cai)» suy giảm ở cả hai lượt liền nhau, cùng một câu: «esummary: 1/n PMID không có tóm tắt — ứng viên bị bỏ».

**Nguyên nhân gốc.** PMID 43050555 là chuyên khảo của Viện Ung thư Quốc gia Hoa Kỳ (10/2026). Với tài liệu loại sách, NCBI trả `title` và
`source` rỗng, tên nằm ở `booktitle`, nơi xuất bản ở `publishername`. `summarize()` chỉ đọc `title`, nên coi bản ghi là không có tên và bỏ.
Quét lại không giúp gì: lỗi lặp lại ở mọi lượt, con trỏ của chủ đề không tiến và tài liệu không bao giờ tới hàng ứng viên.

**Sửa.** `summarize()` đọc `title` rồi tới `booktitle`, `source` rồi tới `publishername`, ở cả hai bản git của `surveillance_scan.py`; bản
chạy ở `EBM-Dashboards/tools/` đẩy bằng `tools/dong_bo_scanner_giam_sat.py --ap-dung`. Bản ghi không có tên ở cả hai ô vẫn báo suy giảm.

**Phòng tái diễn.** Ba phép thử trong `tools/test_surveillance_scan_20260921_dich_va_suy_giam.py`: sách được giữ kèm tên và nhà xuất bản, bài
có tên riêng không bị tên sách đè, bản ghi trống cả hai ô vẫn báo. Năm đột biến đều bị bắt.
