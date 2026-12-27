# 27/12/2026 — Kết luận của điều phối tổng tới bác sĩ mà không ai biết đã thẩm định hay chưa

Bác sĩ (nguyên văn): «Điều phối tổng khi đưa ra bất kỳ kết luận hoặc khuyến nghị nào, phải thực hiện quy trình thẩm định độc lập gồm: xác định vấn đề,
kiểm chứng dữ liệu, đánh giá chất lượng bằng chứng, phản biện giả thuyết, phân tích các phương án thay thế, nhận diện rủi ro và kiểm tra tính nhất quán
của lập luận. Chỉ đề xuất giải pháp sau khi đã so sánh các phương án theo tiêu chí khách quan, phù hợp với mục tiêu và điều kiện thực tế.»

**Sót đo được.** Luật bảy bước có từ 24/12/2026 nhưng chỉ là chữ trong tệp agent. Nút xác thực, hòm việc và bản đồ 3D trình kết luận mà không nơi nào biết
kết luận đó đã qua bảy bước hay chưa.

**Sửa tại nguồn.** Điều phối tổng ghi bảy bước thành phiếu bằng `tools/tham_dinh_ket_luan.py` (kho y khoa). Máy đòi đủ bước, căn cứ có thật, có phương án
hoãn hoặc không làm, mọi phương án chấm cùng sáu tiêu chí, phương án được khuyến nghị không hỏng an toàn và không thua hẳn phương án khác, một agent
khác đã thử bác bỏ. Phiếu gắn dấu của đúng gói: gói đổi thì phiếu hết hiệu lực. Ba nơi gặp bác sĩ đều đòi phiếu:
- nút «Xac Thuc Thong Qua» không mời khi gói chưa có phiếu, và in nguyên phiếu cho bác sĩ đọc khi có;
- hòm việc chuyển lời mời thành việc của hệ;
- việc giao từ bản đồ 3D bị trả về làm tiếp một lần; vẫn thiếu thì trang nói rõ kết luận chưa thẩm định đủ. Cổng ở trạng thái này hiện «Chờ thẩm định»
  thay cho «Chờ người quyết».

**Giới hạn.** Máy chỉ biết phiếu đủ bước, có căn cứ và so phương án đúng luật. Nội dung từng ô đúng hay sai thì máy không biết, nên mới cần agent thứ hai
và cần bác sĩ đọc.

**Agent thật lộ ra một chỗ hở.** Lượt đầu trên đề tài giả lập, phiếu ghi giờ đo «00:00» cho phép đo làm lúc 19:38: khuôn chỉ ghi «ISO-8601» nên agent điền
mỗi ngày. Nay khuôn nói rõ giờ theo đồng hồ máy và phiếu mới có ngày thì không qua.

**Kiểm hồi quy.** Phiếu: `tests/test_tham_dinh_ket_luan_20261227.py` ở kho y khoa. Nơi đòi phiếu: `test_ky_mot_lan_20261227.py`,
`test_quyet_dinh_cho_20261226.py`, `test_ban_do_3d_giao_viec_20261227.py`, `test_ban_do_3d_nghien_cuu_20261227.py`. Mọi đột biến đều bị bắt.
