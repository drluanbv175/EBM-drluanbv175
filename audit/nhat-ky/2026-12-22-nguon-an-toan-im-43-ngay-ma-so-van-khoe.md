# 22/12/2026 — Nguồn an toàn thuốc im 43 ngày mà sổ nguồn vẫn ghi «khoẻ»; EMA chưa từng được quét

**Hiện tượng.** `data/sources.json` ghi «EMA + MHRA» và Bộ Y tế là `active`, nhưng lần quét cuối đã cách 43 ngày. Bộ quét
chỉ đọc trang MHRA; không có connector nào cho EMA. Trang phác đồ của Bộ Y tế dừng ở 08/2024 nên làn cũ không thấy
Quyết định 3848/QĐ-BYT ngày 08/12/2026 về Sốt xuất huyết Dengue, đăng ở mục tin tức.

**Nguyên nhân.** Mục gộp hai cơ quan che việc một cơ quan không được quét. Sổ chỉ hỏi «trang có mở được không», không hỏi
«engine đã lấy dữ liệu từ nguồn này lần cuối khi nào». Nhịp khai theo tuần không khớp lịch thật theo tháng, nên quá hạn
cũng không ai tin.

**Vá.** Repo gốc: tách EMA, FDA, MHRA thành mục riêng; mốc chạy lấy từ `source_log` của engine; quá chu kỳ cộng ân hạn ⇒ 🔴
mã 1 và một dòng ở hòm việc. Repo y khoa (PR #752): nối EMA DHPC và FDA Drug Safety Communications, đọc cả mục tin tức
kcb.vn, bù các thu hồi mà RSS 20 mục đã đẩy ra, dùng loại sản phẩm do FDA ghi thay cho đoán bằng từ khoá.

**Kiểm.** `tools/test_nguon_qua_han_20261222.py`, 14/14 đột biến bị bắt. Phía y khoa: 22 đột biến cho phần an toàn thuốc và 9
cho phần Bộ Y tế.

**Bài học.** Một dòng sổ chỉ được đứng cho MỘT nguồn. «Mở được» khác «đã lấy dữ liệu»; cả hai phải đo riêng.
