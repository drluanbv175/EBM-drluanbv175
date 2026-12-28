# 29/12/2026 — Nút «Xác thực» đã ẩn mà vẫn hiện trên bản đồ 3D

**Chuyện gì.** Mở căn cứ của một câu hỏi trên bản đồ 3D, cạnh nút «Đóng» có một ô tròn đen không chữ, bấm được. Đó là nút «Xác thực» đang mang thuộc tính `hidden`.

**Nguyên nhân gốc.** Lớp `chinh` đặt `display:inline-flex`. Luật hiển thị của một lớp thắng luật mặc định của trình duyệt cho `hidden`, nên nút vẫn hiện. Các bài kiểm trước chỉ xem mã có đặt `hidden` đúng lúc không, không xem trang có thật sự ẩn không.

**Đã sửa.** Khuôn trang có luật chung `[hidden]{display:none!important}`; bài kiểm chặn cả việc bỏ luật này lẫn việc đặt một `display` khác mang `!important`. Đo trong trình duyệt: trước khi sửa có một thứ đã ẩn mà vẫn hiện, sau khi sửa không còn.

**Bài học.** Lớp nào đặt `display` cũng làm `hidden` mất tác dụng. Muốn biết đã ẩn hay chưa thì đo `getComputedStyle`, đừng đọc thuộc tính.
