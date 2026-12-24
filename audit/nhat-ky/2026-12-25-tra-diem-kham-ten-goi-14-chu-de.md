# 25/12/2026 — Thẻ có sẵn câu trả lời mà câu hỏi hay gõ không tới được

**Phát hiện.** Nạp thử 314 thẻ của 14 chủ đề mới trên bản sao sổ rồi hỏi tay 45 câu. 16 câu chưa đạt, trong khi sổ thử có thẻ trả lời cả 16:

- 5 câu không ra thẻ nào: «ngừng aspirin trước mổ», «bị mèo cào có cần tiêm vắc xin dại không», «cúm mùa dùng oseltamivir khi nào», «LADA chẩn đoán kháng thể GAD»,
  «methimazol trong thai kỳ».
- 4 câu ra thẻ lệch ý, có báo 🟡: «chấn thương đầu nhẹ có cần chụp CT» ra thẻ nốt gan; «hạch cổ to» ra thẻ viêm họng.
- 4 câu ra thẻ lệch ý mà không báo: «chó cắn tiêm phòng dại» ra thẻ khâu vết cắn; «ho kéo dài trên 8 tuần» ra thẻ ho khạc đờm.
- 3 câu ra đúng thẻ nhưng bị báo chưa chắc: «hội chứng buồng trứng đa nang», «buồng trứng đa nang», «xử trí hạ đường huyết glucagon».

**Nguyên nhân gốc.** Tiêu đề thẻ gọi việc ấy bằng tên khác («phơi nhiễm», «va đầu», «khối thượng thận», «MMI»). Riêng câu về liều insulin nền: mẫu nhận «thẻ có nêu liều»
đòi con số kèm đơn vị, nên bỏ qua «liều nền khởi đầu khoảng một phần ba».

**Cách vá** (`tools/y_dinh_diem_kham.py`). Thêm 15 dòng tên gọi vào `_TEN_KEM`; tên chỉ dùng để so, không in ra. Mẫu «thẻ có nêu liều» nhận thêm «liều … khởi đầu».

**Số đo.** 16/16 câu ra đúng thẻ đầu. 29 câu còn lại trong 45 câu không đổi. Bộ vàng 80/80 và 284 câu không đổi, trên cả sổ thật (5.287 thẻ) lẫn sổ thử (5.601 thẻ). 16/16 đột
biến bị bắt.

**Giới hạn.** Trên sổ thử, câu «rối loạn cương dương» trong bộ 284 câu bị chấm sai im lặng, có từ trước bản vá này: nhãn của câu còn trỏ thẻ cũ, phải đổi sau khi nạp. Phần lớn tên gọi chỉ có tác dụng sau khi bác sĩ duyệt nạp 14 chủ đề. Chín câu vẫn kèm lời 🟡 «sổ chưa có chủ đề riêng», vì tên bảng viết theo lý do tới khám chứ
không theo tên bệnh; thẻ hiện ra là đúng thẻ.
