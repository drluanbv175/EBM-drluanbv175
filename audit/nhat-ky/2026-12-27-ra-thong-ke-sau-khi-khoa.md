# 27/12/2026 — Rà thống kê chỉ chạy trước khi ký kế hoạch phân tích, nên phải mở lại hai khâu đã khoá

**Hiện tượng.** Ngày 23/12/2026 lượt rà thống kê độc lập đầu tiên của một đề tài tìm ra nhiều điểm phải sửa. Một phần nằm
ở nội dung thiết kế (G1) và bộ biến (G3) đã khoá, nên phải mở lại cả hai khâu.

**Nguyên nhân.** Lượt rà xếp ngay trước khi ký G4. Đánh giá chéo ở G3 có mời `thong-ke-vien-phan-bien`, nhưng chỉ cho tài
liệu cỡ mẫu, không đọc cùng lúc đề cương, công thức biến phái sinh và kế hoạch phân tích. Lỗi giữa các phần vì thế lọt qua.

**Cách vá.**

- `.claude/agents/dieu-phoi-g3.md` mục 7: trước khi trình người xác nhận G3, giao một lượt rà thống kê trên cả bốn phần;
  còn lỗi Lớn thì chưa trình; phần nào đổi thì rà lại đúng phần đó. Hai kho cùng một nội dung.
- Chốt máy đã có từ 23/12/2026 ở repo y khoa: tài liệu cỡ mẫu in số người dự kiến của từng mục tiêu phụ, bộ tính kế hoạch
  phân tích có quy tắc cho tình huống ít người (`tests/test_quy_tac_sap_20261223.py`,
  `tests/test_quy_tac_sap_nhe_20261223.py`).

**Kiểm hồi quy.** 114 phép thử của hai tệp trên đạt ngày 27/12/2026.

**Bài học.** Phép rà nhìn xuyên nhiều khâu phải chạy trước khi khoá khâu đầu tiên mà nó có thể bắt lỗi, không phải trước
khâu cuối.
