# 28/12/2026 — Rào cấm agent có thể mất mà không ai báo

**Lời bác sĩ:** tự chạy lệnh bật rào lúc 04:00:59 ngày 28/12/2026 (QĐ-3, lựa chọn A), rồi khi nghe về chỗ hở này: «Thêm dòng canh».

**Chỗ hở:** rào (6 luật cấm và một chốt chặn lệnh Bash) nằm trong `settings.json`. Ứng dụng Claude từng ghi đè tệp đó ngày 17/08 và 21/08/2026
(`sync/cau-hinh-nguoi-dung.json`). Mất rào thì agent chạy tiếp như thường. `khoa_quyen_agent.py kiem` đo được, nhưng không công cụ nào gọi nó. Chưa đo
được ứng dụng bản hiện nay có còn ghi đè nữa không.

**Hai điều đo được sau khi bật, trên Mac:**
- Rào có hiệu lực ngay ở phiên đang mở. Công cụ thì in «có hiệu lực từ phiên mở sau», sai với bản Claude đang dùng.
- Cho chốt soi lại 40.760 lệnh Bash thật của các phiên gần đây: 25 lệnh sẽ bị chặn, không lệnh nào là ký cổng. Chặn nhầm gồm lệnh tìm chữ có nhắc tên
  thư mục khoá, và `git -c core.hooksPath=.githooks`, tức dạng bật chốt.

**Cách vá:**
- `khoa_quyen_agent.canh()` đo rào còn nguyên không ở mọi hồ sơ Claude có phiên chạy hoặc đã từng bật rào, kể cả khi `settings.json` đã mất. Nơi kia còn đủ
  không làm cả máy thành «còn nguyên».
- `giac_quan_rao_cam` ở bảng việc: mất hay thiếu ⇒ dòng 👤 (TQ-09) kèm đúng lệnh bật lại; tệp cài đặt hỏng ⇒ bảo khôi phục tệp trước, vì lệnh bật sẽ từ chối;
  kịch bản cũ hơn kho ⇒ việc nhẹ; không đo được ⇒ ⚪. Máy không tự bật lại.
- `--go` xoá luôn kịch bản đã chép ra, nên «bác sĩ đã gỡ» không bị đọc thành «bị mất».
- `--ap-dung` dựng lại được tệp cài đặt đã mất; câu báo hiệu lực nói đúng điều đã đo.

**Giới hạn:** bảng việc được làm mới khi đã cũ quá 6 giờ hoặc khi mã đổi, nên dòng báo có thể tới chậm vài giờ. Rào vẫn chỉ chống lỡ tay, không phải mật mã.

**Kiểm hồi quy:** `tools/test_canh_rao_cam_20261228.py`; 29 đột biến đều bị bắt. Bản đầu lọt một đột biến vì lệnh `kiem` đỏ do một thư mục khác trong máy
giả; phép thử phải để đúng một lý do đỏ.
