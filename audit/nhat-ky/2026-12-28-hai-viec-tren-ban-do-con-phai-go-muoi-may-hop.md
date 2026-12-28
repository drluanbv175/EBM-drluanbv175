# 28/12/2026 — Bản đồ 3D: ghi quyết định của Hội đồng và chốt đề tài mới còn phải gõ mười mấy hộp nối nhau

Bác sĩ: «Tất cả phải được thực hiện chi tiết trên bản đồ 3D và thực hiện các tác vụ trên đó».

## Trước đó hỏng ở đâu

1. Hai việc chỉ bác sĩ làm được (ghi quyết định của Hội đồng Đạo đức, chốt câu hỏi và đề cương lõi của đề tài mới) chạy bằng một chuỗi hộp của máy.
   Gõ sai một ô là làm lại từ đầu, và hộp không cho xem hồ sơ đang ghi gì.
2. Câu trả lời «sai» không có đường đi tiếp: bác sĩ phải tự mô tả lại chỗ sai cho agent.
3. Công cụ ký so phiên bản từng chữ. Hồ sơ ghi «1.0» mà gõ «v1.0» là bị từ chối, lý do lại nằm cuối một trang chữ.
4. Thẻ đã ghim chỉ sống khi máy chủ của bản đồ đang chạy; muốn nó tự chạy khi đăng nhập thì phải gõ lệnh.
5. Ghi phiếu của Hội đồng mà cảnh 3D lại kể «đang ghi lời xác thực».

## Cách vá

- Hai phiếu nằm ngay trên trang (`tools/phieu_ban_do.py`, `tools/ban_do_3d_thu_vien/phieu_dien.js`). Ô được dựng từ đúng các câu công cụ gốc sẽ hỏi; công cụ gốc
  vẫn hỏi đủ, kiểm và ghi. Trang không gửi lời đồng ý nào: bác sĩ đọc lại phiếu do máy kê rồi gõ lời đồng ý ở hộp của máy.
- Phiên bản thì chọn theo đúng chữ hồ sơ đang ghi. Đề xuất nào hỏi đúng hay sai thì chép ngay dưới câu; đề xuất đổi thì phải trả lời lại.
- Có câu sai thì phiếu không chốt được; một nút trả về cho điều phối tổng kèm đúng chỗ sai và các chỗ đã xác nhận.
- Công tắc «tự mở khi đăng nhập máy» nằm trên bản đồ, chỉ bác sĩ bật được, ở hộp của máy.
- Tên thứ đang được ghi lấy từ một bảng duy nhất theo loại gói (`LOI_GHI`), dùng chung cho khung bên và cảnh 3D.
- Vùng trống giữa phòng tính lại theo khung đang mở, và hai nhãn đang nói việc tự né nhau.

## Kiểm hồi quy

- Chạy trọn G0 tới G10 bằng nút thật trên hồ sơ giả, công cụ y khoa thật: tới «đã khoá gói phát hành».
- Phá thử 61 chỗ của phần phiếu: lần đầu 10 chỗ không bài nào bắt, đã thêm bài, nay đủ 61. Bốn chỗ của câu kể theo loại gói: đủ 4.
- Thử tay trong Chrome trên bản sao hồ sơ, với hộp hỏi giả và agent giả, ở khung máy tính và khung hẹp.
