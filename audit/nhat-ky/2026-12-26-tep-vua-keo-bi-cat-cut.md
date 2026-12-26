# 26/12/2026 — Tệp mã vừa kéo về bị cắt cụt mà công cụ vẫn báo «khớp GitHub»

**Đo được.** 18:11 cây chính y khoa tua nhanh tới `860c7eac`. Ngay sau đó `git status` báo `tools/run_g7_auto.py` bị
sửa. Tệp trên đĩa còn 983.040 trên 1.092.981 byte, đúng 15 khối 64 KiB, mất 1.721 dòng cuối; so từng byte thì là phần
đầu nguyên vẹn của bản trong kho, tức không ai sửa. Giờ ghi tệp 18:11:12, HEAD đổi 18:11:13. Lấy lại bằng
`git checkout --` thì đủ, 20 giây sau vẫn đủ. Soát các tệp khác của hai cây và hồ sơ hai đề tài: không tệp nào cụt.

**Hại.** `tu_keo_repo.py` chỉ so HEAD với GitHub nên in «🟢 khớp GitHub». Tệp bị cụt là bộ sinh bản thảo của cổng G7:
gọi tới là hỏng cú pháp; nếu điểm cắt rơi đúng ranh giới hàm thì chạy được mà thiếu hàm.

**Nguyên nhân.** Chưa xác định được bên nào cắt (lần ghi của git hay OneDrive; lúc đó OneDrive đang ghi nhật ký dồn
dập, khoảng 21 MB mỗi phút). Bản vá không dựa vào giả định nào về việc này.

**Đã vá.** Sau khi kéo, và cả khi cây đã khớp (ở lần này tiến trình khác mới là bên kéo), công cụ soi các tệp mà lần
HEAD đổi gần nhất ghi ra. Lấy lại từ kho khi đủ ba điều: nội dung đang có là phần đầu nguyên vẹn của bản trong kho, chỉ
mục vẫn là bản trong kho, tệp không được ghi sau lần kéo. Ghi xong thì đọc lại từ đĩa để so. Không lấy lại được thì báo
🔴 và mã thoát 1; không đo được thì báo ⚪.

**Kiểm.** `tools/test_tu_keo_repo_cat_cut_20261226.py` 10 ca; 11 đột biến đều bị bắt, ca gốc đối chứng đạt. Phép thử cũ
giữ danh sách lệnh git được phép của công cụ này: lệnh ghi `checkout-index` chỉ được có đúng một lần, trong đúng hàm
lấy lại tệp.

**Giới hạn.** Tệp bị cắt sau lần kéo hơn 5 giây thì không phân biệt được với bản sửa của người khác, nên công cụ để
nguyên; `git status` vẫn báo tệp đó đang bị sửa.
