# 23/12/2026 — Tra điểm khám chưa nói thuốc có được bảo hiểm trả và Bộ Y tế có hướng dẫn nào (BH202)

**Hiện tượng.** `tra_diem_kham.py` chỉ trả khuyến cáo từ sổ, phần lớn của hội chuyên khoa quốc tế. Hai câu quyết định việc kê đơn ở Việt Nam phải tự dò
từng lượt: thuốc có được quỹ bảo hiểm y tế trả ở tuyến mình không, Bộ Y tế đã có hướng dẫn cho bệnh đó chưa. Trường `vn` của bảng chứng cứ viết chung
chung vì không có dữ liệu để tra.

**Sửa.**
- `sync/danh-muc-bhyt-thuoc.json`: Phụ lục I Thông tư 20/2022/TT-BYT, 1.133 dòng, đủ số thứ tự 1–1037, kèm tuyến, đường dùng, tỷ lệ và điều kiện;
  212 tên thuốc hay gặp trong kho đã dò và không có trong Phụ lục.
- `sync/van-ban-byt.json`: 134 hướng dẫn chẩn đoán, điều trị của Bộ Y tế, ghi rõ bản nào thay bản nào.
- `tools/tra_bhyt_byt.py` in hai khối ngay dưới câu trả lời, kèm ngày kiểm hiệu lực; mỗi 7 ngày tự hỏi cổng văn bản Chính phủ và kcb.vn xem có văn bản mới.

**Hiệu lực, kiểm ngày 23/12/2026.** Thông tư 20/2022 vẫn là danh mục hiện hành: khoản 4 Điều 20 Thông tư 37/2024 chỉ bãi bỏ các Điều 3–6; đã đọc tiêu đề mười một
thông tư năm 2026 của Bộ Y tế (gồm 57, 58, 59, 60 tháng 12), không bản nào là danh mục thuốc bảo hiểm. Bộ Y tế ngày 01/10/2026 cho biết đang soạn bản thay.

**Bẫy đã gặp khi dựng.**
- So tên thuốc bỏ dấu làm «khoảng», «diễn giải», «huyết tương», «còn 70» thành tên thuốc. Tên có dấu tiếng Việt chỉ nhận theo danh sách cụm và so đúng dấu.
- «MRA» vừa là nhóm thuốc kháng aldosteron vừa là chụp mạch cộng hưởng từ.
- Thẻ suy tim nhắc «giảm liều sulfonylurea» làm hiện cả bốn thuốc sulfonylurea: tên nhóm chỉ được mở ra khi nằm trong câu hỏi.
- Bản chữ của Phụ lục trên mạng có 12 tên gõ sai («Ifraconazol», «Ciopidogrel»); đã sửa, giữ chữ gốc ở `ten_goc`.
- Số quyết định đánh lại mỗi năm: 3312/QĐ-BYT có cả bản 2015 (nhi khoa) và 2024 (đột quỵ não). Định danh phải kèm năm, nếu không bản mới trùng số bị bỏ qua.
- Trang nguồn đổi cấu trúc trả về rỗng trông giống «không có văn bản mới». Mỗi làn phải thấy lại ít nhất một văn bản đã biết mới được tính là dò được.

**Giới hạn.** Máy trích, chưa qua người kiểm. Từ khoá bệnh do máy gán; năm sách gồm nhiều bệnh đã đọc mục lục, các sách chung khác chỉ in kèm lời nhắc tìm chương
tương ứng.

**Kiểm.** 64 test; 39 đột biến đều đỏ đúng chỗ, đối chứng xanh; soi nhận tên thuốc trên 5.128 thẻ của sổ. Phần tra thêm mất 0,03 giây ở câu đầu. Lượt dò văn bản mới
chạy thật 9 giây, không còn văn bản lạ.
