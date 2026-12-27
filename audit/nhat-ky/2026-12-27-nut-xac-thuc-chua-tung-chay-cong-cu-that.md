# 27/12/2026 — Nút xác thực đạt mọi phép thử nhưng chưa từng chạy với công cụ thật ở G4–G10

**Vì sao lộ ra.** Hơn 60 phép thử của nút «Xac Thuc Thong Qua» dùng một bộ đo giả. Cho một đề tài giả lập chạy G0–G10 bằng công cụ thật của repo y
khoa, mọi chữ ký của chủ nhiệm đi qua nút, thì lộ các lỗi dưới đây mà bộ đo giả không thấy.

**Lỗi.**
1. Ký xong, nút hỏi đồng ý thêm một lần chỉ để khoá sổ. Trái lời dặn «xác thực một lần».
2. Ở G5, G9, G10 nút bảo chủ nhiệm «đọc» một dòng lệnh máy và liệt kê mã tiêu chí, không nêu tài liệu phải đọc.
3. Hai lời xác nhận không thành câu khi đứng sau chữ «tôi».
4. Ở G7 nút dò dấu bản thảo trong câu chữ của bước. Dữ liệu thật không có câu ấy, nên chủ nhiệm đọc xong bản thảo vẫn không xác nhận được.
5. Danh sách phải đọc có cả bản lưu cũ `.bak-…` mà máy để lại khi ghi lại tài liệu. Gói phát hành G10 để nộp tạp chí thì chỉ kê đề cương, không
   kê bản thảo và thư nộp bài.
6. Máy đo một hai phút mà màn hình trống, xong không nói đã thông qua. Dòng chờ của máy in cả lý do kỹ thuật và lệnh máy cho chủ nhiệm đọc.
7. G8 còn việc của agent mà nút lại nói đang chờ người phản biện.

**Nguyên nhân chung.** Bộ đo giả trả đúng thứ nút mong đợi, kể cả câu chữ mà công cụ thật không in. Phép thử vì vậy chỉ chứng minh nút khớp với bộ
giả, không chứng minh nút khớp với hệ.

**Sửa tại nguồn.**
- Xác thực và khoá sổ là một gói, gõ đồng ý một lần. Nhập xong quyết định của Hội đồng ở G2 thì khoá sổ luôn.
- Lời xác nhận của từng cổng viết bằng lời thường. Gói nêu điều cần biết (số dòng, ngày khoá, mục đích, nơi nhận) và tài liệu phải đọc kèm mã băm.
- Dấu bản thảo lấy từ báo cáo chấm sống của G7; không lấy được thì báo «không đo được», không mời.
- `dung_goi_ky.py` ở repo y khoa bỏ bản lưu khỏi danh sách tài liệu của cổng, và kê bản thảo, thư nộp bài khi gói phát hành có chúng. Gói ký Word
  dùng chung danh sách này nên cũng đúng theo.
- Bác sĩ bấm nút thì việc còn của máy chỉ nêu tên; lý do kỹ thuật giữ lại cho lượt xem của agent.

**Chốt.** `tools/thu_nut_tron_vong.py` chạy lại trọn vòng này: mỗi cổng chủ nhiệm xác thực đúng một lần, cổng chuyển sang đạt, màn hình không còn
lệnh máy hay mã tiêu chí. Hai kịch bản đã đạt: cắt ngang mô tả và thử nghiệm ngẫu nhiên. CI kho gốc không có repo y khoa nên phải chạy tay mỗi khi
sửa nút hoặc sửa bước ký của repo y khoa. Phép thử nhanh có thêm chốt cho từng lỗi, đột biến đều bị bắt.

**Giới hạn.** Đề tài giả không đạt chuẩn khoá của đề tài thật, nên bước khoá sổ ở lượt này chỉ được ghi nhận là đã gọi. Bước đó và phép đo chuẩn
khoá đã thử trên bản sao hồ sơ hai đề tài thật. Lệnh ký với khoá thật chưa chạy: đó là việc của bác sĩ.
