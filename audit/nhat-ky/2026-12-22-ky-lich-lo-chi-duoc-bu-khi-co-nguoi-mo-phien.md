# 22/12/2026 — Kỳ lịch bị lỡ chỉ được chạy bù khi có người mở phiên

**Hiện tượng.** Kỳ quét thư mời hội thảo 20/12 không ra danh sách; lượt chạy muộn dừng ở một câu hỏi quyền mà không ai bấm. Lưới
chạy bù chỉ được gọi từ hook đầu phiên trong thư mục dự án. Hạn của lượt an toàn thuốc vẫn là 10 ngày dù việc này đã gộp vào
tác vụ tháng từ 13/11/2026, nên lưới coi giữa kỳ là trễ.

**Vá.** `tools/nhip_tu_keo_nen.py` hỏi `tu_khoi_dong.py` mỗi 6 giờ, chỉ khi cây khớp GitHub và đồng bộ không đỏ. Mặc định TẮT ở
`sync/luoi-chay-bu-nen.json`; bật là đổi cài đặt lịch nền (TQ-09), cần lời bác sĩ ghi nguyên văn. Bác sĩ duyệt cùng ngày: «Bật lưới chạy bù». Hạn an toàn thuốc đổi 10 → 35
ngày. `kiem_lich_nen.py` nói rõ khi kỳ đã có tệp bù.

**Kiểm.** `tools/test_luoi_chay_bu_nen_20261222.py`, 30 test, 22/22 đột biến.

**Bài học.** Gộp hai lịch thì phải đổi cả hạn của lưới đỡ. Tác vụ lịch không được dừng ở câu hỏi quyền: quyền phải khai trước.
