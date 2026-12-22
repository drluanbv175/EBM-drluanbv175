# 22/12/2026 — Diễn tập trọn chuỗi, lượt nối tiếp: năm chỗ đứt ở G9–G10

**Bối cảnh.** Tiếp `2026-12-22-chuoi-tu-dong-g0-g10.md`. Đề tài BTM trên bản sao đã chạy trọn G5→G10 tới «mọi cổng đã khoá»
(dữ liệu giả, khoá ký giả). C1a lộ thêm hai chỗ đứt mà BTM không có, vì C1a từng loại 12 tài liệu không lấy được toàn văn.

| Chỗ đứt | Nguyên nhân gốc | Cách vá |
|---|---|---|
| Gói G10 hỏi lại giả thuyết, kế hoạch phổ biến, tài liệu tiếng Việt | đề cương lắp cuối không đọc G0 và đề cương nộp do người viết | `quyet_dinh_da_chot.py` lấy từ hai nguồn đó; bản máy sinh không được làm nguồn |
| Sửa ở nguồn rồi chạy lại vẫn báo G10 chưa đạt trên gói cũ | bước lắp gói chỉ canh ba tệp | canh mọi tài liệu và mã mà bộ lắp đọc |
| Bài chủ nhiệm đã loại ngày 03/12 quay lại danh mục của bản thảo G7 và đề cương G10 | hai bộ sinh lấy hạt giống thẳng từ kết quả tìm G0, không đọc danh sách loại | một bộ lọc chung `danh_muc_trich_dan.bo_pmid_da_loai`; A12 không đạt từ G7 khi bản thảo hoặc bản diễn giải còn dẫn bài đã loại |
| Ký xong G9 mới biết biên nhận kiểm trích dẫn thiếu 20 bài | G9 không đòi phủ đề cương nộp, G10 thì đòi | G9 đòi đúng tập mà G10 sẽ đòi |
| Một lượt kiểm rút bài gặp HTTP 429 ghi «không biết» đè lên kết luận đã có | tệp kết quả bị ghi đè trọn vẹn mỗi lượt | giữ kết luận cũ kèm giờ cũ (`kiem_luc`); hạn tính theo giờ đó |

**Vì sao chỗ cuối quan trọng.** Cùng một đường ghi đè, tín hiệu ĐÃ RÚT cũng sẽ biến thành «không biết» chỉ vì mạng hỏng một
lượt, trái luật gộp bất đối xứng: tín hiệu dương từ bất kỳ nguồn nào là nhận.

**Kiểm hồi quy.** Sổ đột biến `config/dot_bien/g10-lay-tu-de-cuong-nop-20261222.json`,
`bai-da-loai-va-ket-luan-rut-bai-20261222.json` (repo y khoa).

**Bài học.** Quyết định LOẠI phải được đọc ở mọi nơi SINH danh sách, không chỉ ở nơi KIỂM; và điều kiện của cổng sau phải nằm
trong điều kiện của cổng ký trước nó, nếu không chữ ký trước sẽ phải ký lại.
