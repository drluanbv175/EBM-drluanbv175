# 22/12/2026 — Đưa lại nhịp tuần cho an toàn thuốc và gói duyệt chứng cứ

**Lời bác sĩ (22/12/2026, nguyên văn):** «An toàn thuốc hằng tuần: FDA, EMA, MHRA, Bộ Y tế; chỉ báo thuốc dùng ở ngoại trú.» · «Gói duyệt chứng cứ hằng tuần: tối đa 7 thẻ đã kiểm PMID/DOI và rút bài, dừng ở CANDIDATE chờ bác sĩ duyệt.» Lời này thay nhịp tháng ngày 13/11/2026 và chế độ «chỉ còn tác vụ tháng» khai ngày 17/12/2026.

**Đo trước khi làm:** lượt thu thập an toàn thuốc gần nhất là 21/12/2026 (PASS), không phải 13/12. Báo cáo thuốc nằm trong repo y khoa; Hòm thư và hòm việc không nơi nào đọc nó. Báo cáo cũ 540 dòng, lẫn thuốc bệnh viện. Sổ kỳ vọng ghi vắng gói tuần là «đúng thiết kế» nên có lỡ tuần nào cũng không ai báo.

**Đã làm:**
- Một tác vụ `goi-duyet-tuan-ebm`, thứ Hai 18:30, kỳ đầu 28/12/2026: tiền kiểm quyền → `weekly_safety.sh` → gói ≤7 thẻ. Không tạo lại `thu-thap-tuan-an-toan-thuoc`: gói cần cảnh báo của chính tuần đó, và hai tác vụ riêng giành nhau khoá quét. Mọi lệnh trùng quyền đã khai cho tác vụ tháng.
- `tools/an_toan_thuoc_tuan.py` đọc bản tóm tắt máy đọc của repo y khoa (PR y khoa 752) cho Hòm thư (khối riêng sau gói tuần) và hòm việc (chỉ nhắc khi nguồn hỏng hoặc báo cáo quá 10 ngày).
- Hạn báo cũ và hạn chạy bù về 10 ngày ở cả ba nơi. Tác vụ tháng không dựng gói thứ hai trong cùng tuần.
- Sổ nguồn thêm SRC-055 (Trung tâm DI&ADR Quốc gia đăng lại thông báo của Cục Quản lý Dược). SRC-021 vẫn «chưa phủ» cho phần Cục chỉ đăng trên trang của Cục.

**Luật rút ra:** đổi nhịp một việc thì đổi cùng lúc bốn nơi — SKILL, sổ kỳ vọng, hạn báo cũ và danh sách tác vụ đã bỏ; thiếu một nơi thì cảm biến báo sai hoặc im lặng.
