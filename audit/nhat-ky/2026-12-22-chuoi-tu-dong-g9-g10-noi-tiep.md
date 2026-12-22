# 22/12/2026 — Diễn tập trọn chuỗi, lượt nối tiếp: mười chỗ đứt ở G7–G10

**Bối cảnh.** Tiếp `2026-12-22-chuoi-tu-dong-g0-g10.md`. Đề tài BTM trên bản sao đã chạy trọn G5→G10 tới «mọi cổng đã khoá»
(dữ liệu giả, khoá ký giả). C1a lộ thêm các chỗ đứt mà BTM không có, vì C1a từng loại 12 tài liệu không lấy được toàn văn và còn một CAPA mở.

| Chỗ đứt | Nguyên nhân gốc | Cách vá |
|---|---|---|
| Gói G10 hỏi lại giả thuyết, kế hoạch phổ biến, tài liệu tiếng Việt | đề cương lắp cuối không đọc G0 và đề cương nộp do người viết | `quyet_dinh_da_chot.py` lấy từ hai nguồn đó; bản máy sinh không được làm nguồn |
| Sửa ở nguồn rồi chạy lại vẫn báo G10 chưa đạt trên gói cũ | bước lắp gói chỉ canh ba tệp | canh mọi tài liệu và mã mà bộ lắp đọc |
| Bài chủ nhiệm đã loại ngày 03/12 quay lại danh mục của bản thảo G7 và đề cương G10 | hai bộ sinh lấy hạt giống thẳng từ kết quả tìm G0, không đọc danh sách loại | một bộ lọc chung `danh_muc_trich_dan.bo_pmid_da_loai`; A12 không đạt từ G7 khi bản thảo hoặc bản diễn giải còn dẫn bài đã loại |
| Ký xong G9 mới biết biên nhận kiểm trích dẫn thiếu 20 bài | G9 không đòi phủ đề cương nộp, G10 thì đòi | G9 đòi đúng tập mà G10 sẽ đòi |
| Một lượt kiểm rút bài gặp HTTP 429 ghi «không biết» đè lên kết luận đã có | tệp kết quả bị ghi đè trọn vẹn mỗi lượt | giữ kết luận cũ kèm giờ cũ (`kiem_luc`); hạn tính theo giờ đó |
| Một lần HTTP 429 là đủ để một DOI không có kết luận | bộ hỏi Crossref không thử lại | 429, 5xx, mất mạng: chờ rồi hỏi lại tối đa ba lần, theo `Retry-After` có trần; 404 là câu trả lời thật |
| Mời ký G10 trong khi CAPA còn khắc phục dở, lệnh ký từ chối | chuỗi chỉ xét chuẩn của cổng, lệnh ký còn xét ba trục | `chay_xuyen_suot.py` hỏi đúng phép kiểm của lệnh ký trước khi mời; còn thiếu thì trả bước `GN.ba_truc` cho agent |
| Sửa bản thảo sau khi lập gói bình duyệt, gói vẫn nhúng bản cũ | bước dựng G8 chỉ dựa vào biên nhận của lượt trước | so băm bản thảo và bản nhận xét nhúng trong gói với bản đang có |
| G8 ký lại nhưng bộ khai báo G9 vẫn là bản cũ hơn | bước dựng G9 không xét công cụ ký nêu G9 | công cụ ký nêu G9 thì dựng lại G9 |
| Bản thảo có danh mục in DOI bị chặn ở G7 vì «nghi thông tin định danh» | phép dò dãy 9–12 chữ số đọc cả số trong DOI | bỏ chuỗi DOI trước khi dò; số đứng cạnh DOI vẫn bị dò |

**Vì sao chuyện ghi đè kết luận rút bài quan trọng.** Cùng một đường ghi đè, tín hiệu ĐÃ RÚT cũng sẽ biến thành «không biết» chỉ vì mạng hỏng một
lượt, trái luật gộp bất đối xứng: tín hiệu dương từ bất kỳ nguồn nào là nhận.

**Kiểm hồi quy.** Sổ đột biến `config/dot_bien/g10-lay-tu-de-cuong-nop-20261222.json`,
`bai-da-loai-va-ket-luan-rut-bai-20261222.json`, `chay-xuyen-suot-20261222.json` (repo y khoa). Chỗ DOI bị nhận nhầm do ba kịch
bản giả lập trên CI bắt được, không phải do diễn tập trên máy.

**Bài học.** Quyết định LOẠI phải được đọc ở mọi nơi SINH danh sách, không chỉ ở nơi KIỂM; và điều kiện của cổng sau phải nằm
trong điều kiện của cổng ký trước nó, nếu không chữ ký trước sẽ phải ký lại.
