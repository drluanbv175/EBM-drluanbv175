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
6. Máy đo một hai phút mà màn hình trống, cả ngay sau khi gõ đồng ý; xong không nói đã thông qua. Dòng chờ của máy in cả lý do kỹ thuật và lệnh máy cho chủ nhiệm đọc.
7. G8 còn việc của agent mà nút lại nói đang chờ người phản biện.
8. Khoảng 1 trong 7 gói không bao giờ trình được. Phiếu thẩm định bảy bước mang dấu băm của gói; bộ lọc định danh thấy 9 hoặc 12 chữ số liền nhau
   trong mã băm thì coi là số căn cước và từ chối phiếu. Màn hình chỉ báo «chưa có gì cần xác thực», và kẹt luôn vì dấu chỉ đổi khi hồ sơ đổi.
9. Nút và bản đồ 3D không đọc sổ câu hỏi đang chờ bác sĩ (`state/quyet-dinh-cho.json`), chỉ hòm việc đọc. Hồ sơ còn câu bác sĩ phải quyết trước
   mà nút ghi «chờ agent», bản đồ ghi «chờ thẩm định»; có phiếu thẩm định là nút sẽ mời khoá, trước khi bác sĩ trả lời câu có thể làm đổi gói.

**Nguyên nhân chung.** Bộ đo giả trả đúng thứ nút mong đợi, kể cả câu chữ mà công cụ thật không in. Phép thử vì vậy chỉ chứng minh nút khớp với bộ
giả, không chứng minh nút khớp với hệ. Riêng lỗi 8 còn phụ thuộc mã băm của từng lượt: hai lượt thử trọn vòng đầu đều đạt, lượt thứ ba mới dừng ở
G4. Lỗi kiểu này phải đo trên nhiều mã băm (đo 200.000 mã, 15,2% dính), không suy từ vài lượt chạy đạt.

**Sửa tại nguồn.**
- Xác thực và khoá sổ là một gói, gõ đồng ý một lần. Nhập xong quyết định của Hội đồng ở G2 thì khoá sổ luôn.
- Lời xác nhận của từng cổng viết bằng lời thường. Gói nêu điều cần biết (số dòng, ngày khoá, mục đích, nơi nhận) và tài liệu phải đọc kèm mã băm.
- Dấu bản thảo lấy từ báo cáo chấm sống của G7; không lấy được thì báo «không đo được», không mời.
- `dung_goi_ky.py` ở repo y khoa bỏ bản lưu khỏi danh sách tài liệu của cổng, và kê bản thảo, thư nộp bài khi gói phát hành có chúng. Gói ký Word
  dùng chung danh sách này nên cũng đúng theo.
- Bộ dò định danh dùng chung của repo y khoa (`pii_van_ban.che_ma_may`) che mã băm trước khi dò số. Trước đó bốn nơi đã vá riêng cùng lỗi này mà
  bộ dò chung vẫn chưa biết. Số định danh đứng cạnh mã băm vẫn bị bắt. Mã việc giao từ bản đồ dài 12 ký tự, 2% dính: nay không cấp mã có dãy số dài.
- Bác sĩ bấm nút thì việc còn của máy chỉ nêu tên; lý do kỹ thuật giữ lại cho lượt xem của agent.
- Hòm việc, nút và bản đồ đọc chung một sổ câu hỏi (`quyet_dinh_cho.cua_de_tai`). Câu có `truoc_cong` không đứng sau cổng cao nhất của gói thì
  gói chưa được thẩm định, chưa được mời; màn hình in đủ câu hỏi, lựa chọn, khuyến nghị và hạn. Sổ hỏng thì báo «không đo được», không coi là hết
  câu. Agent giao từ bản đồ bị cấm ghi lời quyết thay bác sĩ.

**Chốt.** `tools/thu_nut_tron_vong.py` chạy lại trọn vòng này: mỗi cổng chủ nhiệm xác thực đúng một lần, cổng chuyển sang đạt, màn hình không còn
lệnh máy hay mã tiêu chí. Hai kịch bản đã đạt: cắt ngang mô tả và thử nghiệm ngẫu nhiên. CI kho gốc không có repo y khoa nên phải chạy tay mỗi khi
sửa nút hoặc sửa bước ký của repo y khoa. Phép thử nhanh có thêm chốt cho từng lỗi, đột biến đều bị bắt.

Lỗi 9 không lộ ở lượt thử trọn vòng vì đề tài giả không có câu nào chờ bác sĩ; nó lộ khi mở màn hình của nút trên bản sao hồ sơ thật. Một đột
biến của phần sửa này từng lọt: bộ đo giả coi mọi cổng sau đã khoá, nên «bị giữ mà vẫn xét cổng sau» cho cùng kết quả. Phép thử phải để lại việc
ở cổng sau thì mới phân biệt được.

**Giới hạn.** Đề tài giả không đạt chuẩn khoá của đề tài thật, nên bước khoá sổ ở lượt này chỉ được ghi nhận là đã gọi. Bước đó và phép đo chuẩn
khoá đã thử trên bản sao hồ sơ hai đề tài thật. Lệnh ký với khoá thật chưa chạy: đó là việc của bác sĩ.
