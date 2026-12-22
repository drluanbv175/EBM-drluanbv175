# 22/12/2026 — Bộ canh lịch không thấy lượt bị dừng giữa chừng và tệp tác vụ biến mất

**Hiện tượng.** Kỳ 20/12/2026 lỡ vì ứng dụng báo «start_failed · task_file_missing»: chiều hôm đó thư mục cấu hình đổi sang
`~/.claude-sach`, trong đó chưa có `scheduled-tasks`, nên mọi tác vụ trỏ tới một tệp `SKILL.md` không tồn tại. Lượt quét thư mời
hội thảo ngày 21/12 bị dừng giữa chừng. Bộ canh không nói được hai lý do này vì nó chỉ đọc dấu vết đầu ra của tác vụ đã khai.

**Vá.** `tools/kiem_lich_nen.py` đọc thêm sổ lượt của ứng dụng cho MỌI tác vụ đang bật, kể cả tác vụ chưa khai: kỳ lỡ, lượt trễ,
lượt không trọn, tệp tác vụ vắng trên đĩa; lý do lấy nguyên từ sổ ứng dụng. Bộ đọc cron nhận khoảng, bước và nhiều giờ.
`tools/dong_bo_tac_vu_lich.py --ap-dung` tự chép lại tệp đang vắng từ nguồn git vào đúng đường dẫn ứng dụng trỏ tới, không ghi
đè tệp đã có; `tu_sua_chua.py` vốn gọi công cụ này mỗi phiên nên lỗi tự lành.

**Đính chính số đo.** «29 tác vụ» là số THƯ MỤC, gồm cả xác tác vụ đã xoá. Sổ ứng dụng ngày 22/12/2026 có 8 tác vụ, 6 bật định kỳ;
cả 6 đã khai và có nguồn git.

**Kiểm.** `tools/test_kiem_lich_nen_so_luot_app_20261222.py`, 38 test, 38/38 đột biến. Chạy trên dữ liệu thật: xét đủ 6 tác vụ, nêu
đúng lượt hội thảo bị dừng.

**Bài học.** Danh sách khai tay không được là giới hạn của bộ canh. Đếm tác vụ theo sổ ứng dụng, không theo thư mục.
