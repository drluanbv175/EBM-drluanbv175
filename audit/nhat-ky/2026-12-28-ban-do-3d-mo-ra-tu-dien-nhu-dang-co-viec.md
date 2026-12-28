# 28/12/2026 — Bản đồ 3D: mở ra là tự diễn, nhìn như đang có việc chạy

Bác sĩ: «Kết hợp chỉnh sửa giao diện phông nền,giao diện,không gian bản đồ thể hiện sự sắc nét và trung thực».

## Trước đó sai ở đâu

1. Mở bản đồ là cảnh tự diễn một vòng: điều phối tổng đi lại, agent gõ máy, dù không có việc nào đang chạy. Chỉ một chữ nhỏ «Mô phỏng» phân biệt.
2. Có việc thật ở đề tài này thì cảnh và thẻ việc hiện cả khi đang xem đề tài khác.
3. Đề tài chưa đo mà tập hồ sơ vẫn nằm trên bàn, như thể đã biết đang ở bước nào.
4. Đo lại xong mà trên đầu điều phối tổng vẫn ghi «đang đo lại».
5. Thẻ ghim mở cả ngày vẫn vẽ 60 khung mỗi giây lúc không có gì đổi.

## Cách vá

- Mở ra là trạng thái thật, đứng yên. Hồ sơ nằm trước mặt đúng người đang phải làm; ai đang phải làm gì thì ghi trên đầu người đó. Chưa đo thì không bày hồ sơ và nói chưa đo.
- Mô phỏng chỉ chạy khi bấm; cả khung cảnh đổi viền, có nút về trạng thái thật, số trên tường vẫn là số đo thật.
- Máy chủ trả việc đang chạy theo từng đề tài; trang chỉ diễn việc của đề tài đang xem.
- Căn phòng dựng lại (`phong.js`): sàn gỗ, tường, cửa sổ, kệ sách; đồng hồ và trời ngoài cửa sổ theo giờ máy; bảng dán giấy, màn hình tiến độ, tờ sáu bước chép số đo thật.
- Tên cổng là chữ của trang nên nét ở mọi cỡ, hẹp dần thì gọn dần. Chỉ vẽ lại khi có gì đổi, máy đuối thì bớt nét lúc động.

## Kiểm hồi quy

- `tools/test_ban_do_3d_canh_20261227.py`: mười hai bài mới, trong đó có vị trí hồ sơ so với người phải làm, đồng hồ lúc 21 giờ 30, nhãn khi hồ sơ vừa đổi, số khung đã vẽ lúc đứng yên.
- 28 đột biến đều bị bắt. Hai cái lúc đầu lọt: bài kiểm chưa so vị trí hồ sơ, và một kiểu phá không tạo ra khác biệt nhìn thấy được; đã siết bài và thay kiểu phá.
