# 24/12/2026 — Nhãn thuốc đóng gói lại trông mới mà chữ cũ

**Sự cố.** Bảng chăm sóc mắt ghi «nhãn Ozempic của FDA bản 30/07/2026 chưa nêu bệnh thần kinh thị thiếu máu cục bộ». Mã nhãn đó là của
A-S Medication Solutions, một hãng chia lẻ thuốc. Nhãn của hãng Novo Nordisk là mã khác, bản 01/06/2026. Phiên khác phát hiện, phiên này kiểm lại
trên DailyMed rồi sửa.

**Đo.** 81/234 thuốc trong sổ câu an toàn (`sync/an-toan-thuoc-nhan.json`) cũng dựa trên nhãn đóng gói lại hoặc nhãn openFDA không khai hãng.
Ngày hiệu lực của loại nhãn này là ngày hãng chia lẻ nộp hồ sơ, không phải ngày sửa chữ, nên chọn «nhãn mới nhất» là chọn trúng nó. So 81 câu với
nhãn hãng: 80 câu còn đủ căn cứ, 1 câu lỗi thời. Simvastatin ghi chống chỉ định khi mang thai và bệnh gan tiến triển; nhãn hiện hành chỉ còn
suy gan cấp và xơ gan mất bù, với thai thì ngừng thuốc khi biết có thai. Câu này chưa được chép vào bảng nào.

**Vì sao openFDA dễ dẫn nhầm.** Nhãn chính của Novo Nordisk không có khối `openfda`, nên tìm theo tên thương mại hay theo hãng đều không thấy, chỉ thấy
nhãn đóng gói lại.

**Vá.**
- `o_an_toan_thuoc.py --nhan-goc`: biệt dược về nhãn cùng số đăng ký, thuốc gốc về nhãn hãng mới nhất. Câu mất căn cứ thì báo để đọc, không lùi về nhãn cũ hơn.
- `--chot-nhan` từ chối nhãn đóng gói lại; hòm việc nêu tên thuốc còn dùng loại nhãn này; màn hình tra thuốc cảnh báo.
- 80 thuốc đã đổi mã nhãn, không câu nào đổi chữ.
- Câu simvastatin: bác sĩ 24/12/2026 «Duyệt câu simvastatin». Vế «chống chỉ định khi bệnh gan tiến triển, mang thai hoặc có thể mang thai,
  cho con bú» thay bằng «chống chỉ định khi suy gan cấp, xơ gan mất bù; ngừng khi có thai; không nên cho con bú», theo nhãn NorthStar
  (0376351b, 16/12/2026), khớp nhãn ZOCOR (8f55d5de, 28/03/2025). Không bảng nào đang chép câu cũ. Cả 234 thuốc nay dùng nhãn hãng.

**Bài học.** Trước khi viết «nhãn hiện hành nêu/chưa nêu…», đọc tên hãng trên nhãn. Ngày mới nhất không phải là bản mới nhất.
