# 28/12/2026 — Bản đồ 3D chỉ xem và giao việc: bác sĩ muốn làm trọn thì vẫn phải rời bản đồ

Bác sĩ (nguyên văn): «Các tác vụ được thực hiện một cách đầy đủ trên bàn đồ 3D».

**Sót đo được.** Bản đồ báo «chờ bác sĩ» nhưng chỉ đo và giao việc được tại chỗ: không đọc được gói, không trả lời được câu hỏi, không
mở được hồ sơ hay nút xác thực. Đóng bản đồ là mất câu trả lời của điều phối tổng, nên không nói tiếp được. Cổng mạng tự chọn mỗi lần
mở, nên tab đã ghim hỏng sau mỗi lần khởi động lại.

**Ranh giới giữ nguyên.** Agent trên máy cũng gọi được máy chủ bản đồ, nên một cú bấm trên trang không chứng minh có bác sĩ. Vì vậy câu
trả lời chỉ vào sổ khi có người bấm hộp xác nhận của hệ điều hành (hết giờ, bấm huỷ, máy không có hộp đều là không ghi), còn DONG-Y vẫn
gõ ở cửa sổ của nút «Xac Thuc Thong Qua». Việc giao cho agent từ bản đồ bị chặn gọi máy chủ, hộp xác nhận và hàm ghi lời.

**Sửa tại nguồn.** `ban_do_3d_bac_si.py` (đọc, mở, trả lời, mở nút, địa chỉ cố định); `ky_mot_lan.py --cho-tham-dinh` trả luôn đúng gói mà
nút sẽ in, nên hai nơi không lệch; `quyet_dinh_cho.ghi_loi_bac_si` ghi nhiều câu một lần, một câu sai thì không ghi câu nào.

**Lỗi bắt được nhờ viết bài kiểm, trước khi tới bác sĩ.** (1) Hồ sơ vừa đổi mà trang vẫn mời xác thực gói cũ. (2) Việc xong dưới một giây
thì mở lại báo lỗi: số giây bằng 0 bị coi là chưa có. (3) Câu chỉ có hạn đọc thành «Cần hạn 15/01/2027».

**Lỗi chỉ lộ ở mục Windows của CI.** Đường dẫn tài liệu hiện bằng dấu gạch ngược, lệch với gói xác thực và sổ câu hỏi luôn ghi «/». Mac không
thấy vì ở đó hai cách viết trùng nhau; nay có bài kiểm dùng đường dẫn kiểu Windows, chạy được trên mọi máy.

**Kiểm hồi quy.** `test_ban_do_3d_bac_si_20261228.py` và năm bộ liên quan; 86 đột biến đều bị bắt. Lượt đầu lọt mười, trong đó có liên kết
tên `.md` trỏ sang tệp chạy lệnh: bài kiểm thiếu trường hợp, không phải chốt thiếu.
