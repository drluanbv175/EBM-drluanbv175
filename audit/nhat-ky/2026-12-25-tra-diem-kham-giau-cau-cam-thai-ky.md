# 25/12/2026 — Tra điểm khám ra thẻ khuyên thuốc bị cấm khi mang thai mà không cảnh báo

**Phát hiện.** Hỏi tay «thuốc huyết áp khi mang thai» trên sổ thật (5.287 thẻ): thẻ đầu khuyên ức chế men chuyển cho người đái tháo đường, không một lời cảnh báo. Bộ câu
vàng và 284 câu chấm máy không có câu nào hỏi về người mang thai nên không bắt được.

**Nguyên nhân gốc.**

1. Thẻ ấy CÓ câu «Đang mang thai…: không dùng», nhưng màn hình cắt khuyến cáo ở 420 ký tự và câu cấm nằm sau chỗ cắt. Dấu «…» không cho biết thứ bị giấu là một chống
   chỉ định. Đo toàn sổ: 554 thẻ có khuyến cáo dài hơn 420 ký tự, 26 thẻ mất câu an toàn, trong đó 14 thẻ «Áp dụng».
2. Bộ xếp hạng coi thẻ «có nhắc thai kỳ» là thẻ trả lời cho người mang thai, kể cả khi thẻ nhắc để LOẠI nhóm ấy ra («trừ… thai kỳ»).
3. «Bà bầu», «thai phụ», «cho bú» không được nhận là cách gọi nhóm này.

**Cách vá** (`tools/y_dinh_diem_kham.py`, `tools/tra_diem_kham.py`).

- Câu hỏi về người mang thai hay cho con bú mà thẻ đầu không viết riêng cho họ ⇒ dòng 🔴 đứng TRƯỚC thẻ. Dưới mỗi thẻ in nguyên văn câu thẻ viết về nhóm ấy; thẻ không nói
  gì thì ghi «chưa biết», không để hiểu thành «dùng được».
- Với MỌI câu hỏi: phần khuyến cáo bị cắt có câu chống chỉ định, «không dùng», «ngừng ngay» thì in câu ấy ra.
- Thẻ viết riêng cho nhóm và đúng bệnh đứng trước thẻ của người bệnh chung. Thẻ của bệnh khác chỉ vượt lên khi điểm không kém xa, và khi đó có lời báo «chủ đề khác».

**Hai lần tự làm sai trong lúc vá, ghi lại để khỏi lặp.**

- Lượt hỏi thử chạy bằng lệnh thật nên ghi 45 dòng vào nhật ký tác động và 21 dòng vào sổ câu hỏi chưa giám sát. Đã gỡ đúng các dòng ấy, có sao lưu. Hỏi thử phải gọi
  `in_quick_view(…, ghi=False)`.
- Mẫu tách câu dùng khoảng `à-ỹ` nuốt cả «Đ» và «Ư» nên không cắt được câu mở đầu bằng «Đang». Nay dùng `isupper()`.

**Số đo (25/12/2026).** Bộ vàng 80/80 trước và sau. 284 câu: 247 đúng thẻ đầu, 12 nói rõ sổ không có, 25 sổ có mà nói chưa có, 0 sai mà không nói; y hệt trước khi vá. Test
mới 22 ca, 25/25 đột biến bị bắt (bản gốc xanh trước khi thử).

**Giới hạn.** Công cụ chỉ in lại chữ của thẻ, không tự biết thuốc nào cấm khi mang thai. Thẻ im lặng thì màn hình nói «chưa biết»; bác sĩ vẫn phải đọc nhãn thuốc.
