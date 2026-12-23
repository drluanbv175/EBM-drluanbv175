# 23/12/2026 — Tra điểm khám: năm câu trả lời sai mà không nói, nay còn 0

**Hiện tượng.** Trên sổ 4.304 thẻ, bộ 280 câu thử của công cụ tra điểm khám có năm câu mà thẻ đứng đầu sai nhưng máy vẫn coi là đúng ý. Đây là lỗi nguy hiểm nhất của công cụ: người đọc không có dấu hiệu nào để nghi ngờ.

| Người hỏi viết | Thẻ từng đứng đầu | Vì sao |
|---|---|---|
| suy giáp, liều levothyroxin bắt đầu | suy giáp dưới lâm sàng ở người cao tuổi | hai chữ đứng SAU tên bệnh đổi hẳn bệnh, máy chỉ xét chữ đứng trước |
| viêm khớp dạng thấp, không dùng được methotrexat | thất bại với methotrexat | «không dùng được» và «thất bại» cần hai cách xử trí khác nhau |
| viêm phổi cộng đồng, kháng sinh ngoại trú | kháng sinh ít nhất 3 ngày | hỏi chọn thuốc nào, thẻ chỉ nêu dùng bao lâu |
| LDL mục tiêu sau đột quỵ | đích LDL chung | mẫu nhận «đích» không đọc được số thập phân «<1,8 mmol/L» |
| TSH tăng nhẹ, FT4 bình thường | không dùng hormone giáp thường quy | máy đọc thành «tăng FT4», nên loại mất thẻ «lặp lại xét nghiệm» |

**Sửa.** Chỉ `tools/y_dinh_diem_kham.py`. Dashboard, sổ cái, `decision`, `gradeLevel` không đổi.

| Phép đo | Trước | Sau |
|---|---|---|
| Bộ câu vàng (80) | 80 | 80 |
| 280 câu: đúng | 232 | 236 |
| 280 câu: nói rõ là không có | 12 | 13 |
| 280 câu: có thẻ mà nói chưa có | 31 | 31 |
| 280 câu: sai mà không nói | 5 | 0 |

**Bài học.**
- Bộ 280 câu đã sạch mà bản sửa vẫn còn lỗi. Mười sáu câu MỚI viết sau khi sửa lộ ra bốn chỗ luật quá rộng: thẻ azithromycin dự phòng trả lời câu «đợt cấp COPD, kháng sinh mấy ngày»; thẻ chống chỉ định của một thuốc khác được cộng điểm; thẻ theo dõi men gan của thuốc hiếm chen vào câu «ALT tăng nhẹ». Sửa luật tra cứu thì phải thử câu chưa từng thấy trước khi coi là xong.
- Luật thứ sáu (ưu tiên thẻ cùng bối cảnh) bỏ đi mà không câu nào đổi, nên không giữ.
- Công cụ chỉ nhận «amoxicillin», bỏ sót cách viết «amoxicilin», «cefuroxim», «cephalexin» của Dược điển Việt Nam.
- Câu về viêm phổi nay báo «chưa có bản riêng» vì sổ thật sự chưa có thẻ nào nêu tên kháng sinh cho viêm phổi cộng đồng ngoại trú; câu levothyroxin nay ra thẻ có liều, nhưng thẻ ấy viết cho người có bệnh cơ tim. Hai chỗ này cần thẻ mới, không sửa được bằng công cụ.

**Chốt.** `tools/test_tra_diem_kham_khong_sai_im_lang_20261223.py`, 18 phép thử; 22 đột biến, mỗi đột biến làm đỏ đúng phép thử của nó. Kết quả tra vẫn cần bác sĩ kiểm chứng.
