# 27/12/2026 — Research Governor nói sai ai đang giữ việc và in xanh một chỉ tiêu chưa đạt

**Hiện tượng.** Báo cáo ghi «Hệ làm tiếp, sửa tại nguồn» cho khâu mà phần máy đã xong, chỉ còn chờ chủ nhiệm xác nhận.
Ô chờ chữ ký Hội đồng Đạo đức bị kể là phép đo hệ còn nợ. Cùng báo cáo in «0 lần mở khoá do lỗi hệ thống: đạt» ngay
cạnh con số 10 lần. Ở một đề tài khác, lệnh kiểm trước khi ký báo «cổng đang chặn, hệ còn việc» dù hồ sơ đã sửa xong.

**Nguyên nhân.**

- Governor xếp mọi khâu đang mở theo phiếu khắc phục (CAPA) vào nhóm việc của hệ, không hỏi khâu đó đang chờ gì.
- Dòng hiệu lực khoá dùng một màu cho hai chỉ tiêu khác nhau. Chỉ tiêu «đóng vòng» (cơ chế hỏng nào cũng đã có biện pháp)
  thì đạt; chỉ tiêu gốc bác sĩ duyệt (không còn lần mở khoá nào do lỗi hệ thống) thì không.
- Phiếu CAPA của đề tài kia vẫn ở trạng thái vừa mở suốt bốn ngày, trong khi nội dung đã sửa. Lệnh trước khi ký đọc trạng
  thái phiếu nên chặn đúng luật; cái sai là phiếu không được cập nhật.

**Cách vá.** Repo y khoa:

- `tools/governor_nghien_cuu.py`: khâu mở mà phần máy đã xong, hoặc còn đứng sau một khâu khác, thì vào nhóm chờ tới lượt
  và nói rõ đang chờ gì. Thiếu trường, không đo được hay còn việc máy thì vẫn là việc của hệ.
- Hai chỉ tiêu in riêng, mỗi chỉ tiêu một kết luận kèm số thật.
- `tools/nhat_quan_xuyen_cong.py`: cảnh báo của ma trận mục tiêu mang tên khâu của nó, để không mời làm sớm.
- Phiếu CAPA cập nhật theo việc đã làm; bước chủ nhiệm xác nhận rồi khoá do sổ khoá theo dõi, và phiếu không đóng được khi
  khâu chưa khoá lại.

**Kiểm hồi quy.** `tests/test_governor_ai_giu_viec_20261227.py` (repo y khoa, 34 phép thử); 14 đột biến mới và ba đột biến
cũ của cùng công cụ đều bị bắt.

**Bài học.** Báo cáo nói «ai đang giữ việc» phải đo, không suy từ trạng thái mở hay đóng. Sửa xong nội dung thì cập nhật
phiếu ngay trong lượt đó, nếu không gói đưa người ký tự mâu thuẫn với lệnh kiểm. Hai chỉ tiêu thì hai dòng, không gộp màu.

**Cùng loại, ở hòm việc của kho gốc.** Một đề tài có quyết định chờ bác sĩ mà đồng ý là sửa kế hoạch phân tích. Trong lúc đó
hòm việc vẫn ghi «hệ còn việc, máy chạy được ngay» cho việc khớp đặc tả phân tích với kế hoạch ấy. Phiên nào làm theo sẽ sửa
một đặc tả bác sĩ đã duyệt, theo một văn bản sắp cũ. `tools/quyet_dinh_cho.py::hoan_dong_dac_ta` nay ghi ⏳ kèm đúng quyết
định đang chờ; còn việc khác của hệ thì giữ nguyên dòng. Phép thử: `tools/test_quyet_dinh_cho_20261226.py`, năm đột biến đều
bị bắt.
