# 25/12/2026 — Vault Obsidian lộ mã neo, dấu sao và mã HTML ở chế độ soạn

Bác sĩ gửi ảnh trang «Chuyên khoa · Khớp» có `^vd-1` ở cuối dòng: «Lỗi định dạng,hãy kiểm tra những lỗi tương tự và sửa giúp tôi».

## Hiện tượng, đo trên cả vault (5.944 trang do hệ sinh)

- 29.124 mã neo `^item-…` và 265 mã neo `^vd-…` hiện ở cuối dòng.
- 19.040 dấu Markdown (`**`, `\[`…) lộ nguyên trong thẻ màu.
- 3.222 mã HTML lộ ngoài thẻ (`&lt;21 tuổi`).
- 140 chỗ hai dấu chấm liền, 85 dấu «<» bị hiểu là thẻ HTML, 33 cặp ngoặc rỗng.

## Nguyên nhân

Các chốt trước đọc tệp, hoặc xem ở chế độ đọc. Bác sĩ dùng chế độ soạn. Ở đó Obsidian in mã neo ra màn hình, và coi chữ trong `<span>` ở dòng thường là
HTML thuần nên không dịch dấu `**`. Trong khung màu và trong bảng thì cả hai chế độ giống nhau, nên lỗi chỉ thấy ở một số chỗ. Lần thử đầu cho thấy thêm:
một dấu «<» trần trước con số trong thẻ màu làm hỏng cách hiện của cả phần sau trang.

## Đã sửa

- `obsidian_trinh_bay.cua_ra_chu` đứng ở điểm ghi: trong thẻ màu đổi sang `<b>`, `<i>`, mã HTML; ngoài thẻ đổi ngược lại; bỏ dấu câu thừa.
- Mã neo giữ trong tệp vì liên kết trỏ tới; đoạn CSS `ebm-an-thuoc-tinh` ẩn nó, chỉ ở ghi chú do hệ sinh.
- `dien_giai_khoang_trong.bo_loi_kho` bỏ luôn cặp ngoặc rỗng còn lại sau khi bỏ câu dặn dành cho máy.

Ba cách xử lý mã neo đã so: ẩn bằng CSS (chọn); đổi chế độ xem mặc định sang đọc (đổi thói quen của bác sĩ, không chữa thẻ màu);
thay neo bằng liên kết tới tiêu đề (hàng nghìn liên kết phải viết lại, dễ gãy khi tiêu đề đổi).

## Kiểm

Vẽ thật trong Obsidian 1.15.1 các dòng đã sửa, ở chế độ soạn. Tệp test có 40 ca; 12 đột biến đều đỏ đúng ca. Chốt BH208 chạy hành vi trên mã sống.

## Bài học

Lỗi trình bày phải kiểm trên màn hình, đúng chế độ người đọc dùng. Tệp Markdown đúng cú pháp vẫn có thể hiện sai.
