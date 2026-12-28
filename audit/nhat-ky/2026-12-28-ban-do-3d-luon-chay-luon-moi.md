# 28/12/2026 — Bản đồ 3D: ghim vào Chrome thì phải luôn chạy và luôn đúng bản mới

Bác sĩ: «ghim bản đồ vào Chrome và đảm bảo bản đồ luôn được cập nhật ;Tất cả phải chi tiết và thực hiện tác vụ tại bản đồ».

## Trước đó hỏng ở đâu

1. Bản đồ chỉ sống khi có người bấm nút mở. Khởi động lại máy là thẻ đã ghim báo không kết nối được.
2. Mã Python nạp một lần lúc mở. Gộp bản sửa xong mà máy chủ vẫn chạy bản cũ tới khi có người tắt đi mở lại.
3. Thẻ nằm nền thì trang thôi hỏi máy chủ, nên số việc chờ trên biểu tượng của thẻ ghim đứng yên.

## Cách vá

- Tác vụ launchd của người dùng `vn.drluan.ebm-ban-do-3d`: chạy khi đăng nhập có màn hình, tắt thì mở lại. Địa chỉ đang bận thì đợi, không mở ở chỗ khác.
- Máy chủ so dấu nội dung của đúng những tệp nó đang giữ trong bộ nhớ (đọc từ bộ nạp mô-đun). Đổi, đứng yên một nhịp, không việc nào dở, chạy thử được thì
  tự mở lại, cùng số tiến trình, cùng địa chỉ, cùng mã phiên. Bản hỏng thì giữ bản đang chạy.
- Trang mang dấu của bản đã phát; thấy dấu đổi thì tự tải lại, trừ lúc đang gõ, đang đọc tài liệu, đang xác thực. Thẻ nằm nền vẫn hỏi, thưa hơn.

## Lỗi bài kiểm bắt được trước khi giao

- Sau một lần xác thực, trang coi như bận mãi nên không bao giờ tự tải lại nữa.
- Mở trang đúng lúc một lần xác thực đang chạy thì trang tự tải lại giữa chừng.

## Kiểm hồi quy

- `tools/test_ban_do_3d_thuong_truc_20261228.py`: có một bài chạy máy chủ thật, sửa tệp trên đĩa rồi xem nó tự lên bản mới; sửa thành mã hỏng thì bản đang chạy còn
  nguyên. Hai bài mới trong `test_ban_do_3d_canh_20261227.py` cho phần trang.
- 31 đột biến đều bị bắt. Hai đột biến lúc đầu lọt (thử bản mới khi đang kéo dở, thử khi đang bận) vì bài kiểm chỉ nhìn kết quả cuối; đã siết.
