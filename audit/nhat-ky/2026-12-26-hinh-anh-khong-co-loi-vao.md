# 26/12/2026 — Chẩn đoán hình ảnh đã nối đủ dữ liệu mà bác sĩ mở ra không thấy

**Bác sĩ, nguyên văn:** «Vấn đề chẩn đoán hình ảnh cho thực hành lâm sàng chưa thấy cập nhật động bộ vào hệ thống,Obsidian và Endnote,chưa có sự kết nối liền mạch với các vấn đề ,các chuyên khoa;Các tác vụ cập nhật đã bổ sung đồng bộ chưa rõ sao».

**Đo cùng ngày:** sổ độ phủ báo trục hình ảnh đủ 142/142, và đúng là 133 trang vấn đề đã có mục «Hình ảnh của vấn đề này». Nhưng:

| Nơi bác sĩ mở | Thấy gì |
|---|---|
| Trang đầu Obsidian | không dòng nào nói «hình ảnh»; chín bảng nằm lẫn trong chuyên khoa, tên là câu hỏi như một bệnh thường |
| 11 trang chuyên khoa, 220 thẻ khám, 47 trang lý do khám | 0 trang có đường tới hình ảnh |
| Thư mục «06 Hình ảnh» | 229 tệp ảnh, không trang nào dẫn |
| EndNote | chín nhóm đã vào bộ chuyên khoa, tên là câu hỏi, không thẻ chung |
| Nhóm bệnh trong EndNote | 388 lượt bài hình ảnh (127 bài) chưa nằm trong 120 nhóm bệnh đang dùng chúng |
| Mặt tiền `Antifacts.html` | bản dựng 21/12, trước khi có hình ảnh |
| Tác vụ | tháng nhắc «hình ảnh» trong danh sách chín mặt; tuần và rút bài không nhắc |

**Nguyên nhân:** trục đo «dữ liệu đã nối chưa», không đo «người đọc có đường tới không». Mọi phép thử đều xanh vì cùng hỏi một câu.

**Sửa tại nguồn:** tên chín bảng khai ở `sync/hinh-anh-theo-van-de.json` khoá `bang`, ba nơi dùng cùng tên; Obsidian có trang «00 Chẩn đoán hình ảnh» và đường đi hai chiều ở mọi loại trang; EndNote có thẻ «Chẩn đoán hình ảnh» cạnh thẻ chuyên khoa; mặt tiền có mục riêng; `tools/noi_hinh_anh_endnote.py` đo và thêm bài hình ảnh vào nhóm bệnh; sổ độ phủ thêm khối «bác sĩ mở được ở đâu»; ba tác vụ có phần hình ảnh theo chuẩn chung mục 1b. Chốt BH213.

**Bẫy:** đếm ảnh nhúng bằng mẫu `![[` cho 0 vì vault dùng dạng `![..](../06…)`; một phép đo cho 0 ở mọi trang thì nghi mẫu tìm trước. Menu Add References To của EndNote thụt đầu dòng tên nhóm và cắt tên dài bằng «…», nên bấm theo tên nguyên văn sẽ trượt.

**Bẫy khi thêm bài vào nhóm EndNote qua menu (đo 12:29 tới 12:43 cùng ngày):**
- EndNote nằm sau cửa sổ khác, hoặc tiêu điểm còn ở cột nhóm: System Events bấm được dòng menu, không báo lỗi, mà không bài nào được thêm. Phải đưa EndNote lên trước, chuyển tiêu điểm sang danh sách bài, và chỉ bấm khi dòng menu đang bật.
- Gọi AXPress lên mục cha «Add References To» khi EndNote ở nền để lại một phiên menu treo: EndNote ngừng nhận AppleScript, Escape và chuột thật đều không gỡ được. Bác sĩ cho đóng ép rồi mở lại; thay đổi trước đó đã nằm trên đĩa nên không mất.
