# 14/12/2026 — Bộ năm gọi Claude API kiểm chủ đề mà không cần lời duyệt của bác sĩ

**Hiện tượng.** Khi chuẩn bị xuất bộ năm cho bản nối tiếp Suy thượng thận 20261214, phiên đọc mã và thấy
`tools/xuat_goi_cap_nhat.py --online` LUÔN truyền `--check-topic` cho cổng liêm chính. Cờ này gọi Claude API tính phí
(`check_topic_relevance.py`, đọc khoá từ kho bí mật). Thế là mỗi lần xuất gói đều tốn một lượt API, trong khi chính sách
`sync/api-khi-can.json` → `tu_chay.chu_de = false` (bác sĩ 22/11/2026: «gọi Claude API khi tôi duyệt»). Cờ `--khong-api`
cũng không tắt được bước này. Ghi chú bộ nhớ ngày 12/12 đã nêu bẫy nhưng chưa vá tại nguồn. Lượt 14/12 chưa gọi API: phiên
dừng lại trước khi chạy bộ năm.

**Nguyên nhân gốc.** PR #402 (17/11) cho `--check-topic` đi kèm `--online` để công cụ không «tồn tại mà không ai gọi»
(doctrine §6.4). Năm ngày sau (22/11), chính sách API đổi sang «chỉ khi bác sĩ duyệt». Lúc đó mới chỉ `api_khi_can.py` đọc
`tu_chay.chu_de`; bộ năm vẫn tự quyết nên đi vòng qua chính sách.

**Cách vá.** `quyet_kiem_chu_de()` trong `xuat_goi_cap_nhat.py` quyết theo thứ tự sau:
- ngoại tuyến hoặc có `--khong-api` ⇒ không gọi;
- có lời duyệt `--duyet-api` ⇒ gọi;
- chính sách `tu_chay.chu_de = true` ⇒ gọi;
- còn lại ⇒ không gọi.

Tệp chính sách vắng, hỏng hoặc sai kiểu thì coi như TẮT. Khi không gọi, bộ năm in và ghi
`result["kiem_chu_de"] = ["⚪ … CHƯA CHẠY — <lý do> …"]`. Dòng đó nói rõ đây không phải «đều khớp» và in sẵn lệnh để
chạy khi bác sĩ duyệt. Công cụ vẫn có đường gọi qua lời duyệt nên không rơi lại lỗi §6.4. Chốt:
`tools/test_xuat_goi_kiem_chu_de_theo_chinh_sach_20261214.py` (9 ca); kiểm đột biến 6/6 ca làm chốt đỏ đúng chỗ.

**Phòng tái diễn.** Mỗi lần đổi chính sách gọi API phải liệt kê MỌI chỗ gọi API tính phí, gồm cả cờ đi kèm của dây chuyền,
và nối từng chỗ vào cùng một nguồn chính sách. Một bẫy đã ghi vào bộ nhớ thì phải sửa tại nguồn, không dừng ở việc ghi nhớ.
