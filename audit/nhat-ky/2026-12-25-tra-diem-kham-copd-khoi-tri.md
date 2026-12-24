# 25/12/2026 — Câu «COPD điều trị khởi đầu» ra thẻ CPAP dù sổ có thẻ khởi trị

**Phát hiện.** Sau khi nạp nối tiếp 120 chủ đề, hỏi thử trên sổ thật (5.879 thẻ đã duyệt): «COPD điều trị khởi đầu» và «khởi trị COPD» ra thẻ CPAP, thẻ cai thuốc lá và
thẻ dupilumab, cả ba đều được coi là đúng ý nên không có dòng báo. «COPD nhóm E dùng thuốc gì» ra thẻ dapagliflozin.

**Nguyên nhân gốc.**
- Chín thẻ viết theo báo cáo GOLD không có chữ «COPD» ở tiêu đề, nên bộ khớp không thấy chúng.
- «Khởi trị», «điều trị khởi đầu» chưa được hiểu là hỏi thuốc đầu tay, nên thẻ khởi trị không được xếp trước.
- «Điều trị ban đầu» bị so từng chữ: «COPD điều trị ban đầu» ra thẻ «LAMA hít … tín hiệu ban đầu», «suy tim điều trị ban đầu» ra thẻ «ở tuyến ban đầu».
- Mẫu nhận «thẻ khởi trị» khớp cả câu «KHÔNG khởi trị chẹn beta».

**Cách vá** (`tools/y_dinh_diem_kham.py`). Tiêu đề có «GOLD 20xx», «nhóm ABE» hoặc «nhóm A, B, E» mà thiếu tên bệnh thì thêm «COPD» khi so, không in ra. «Khởi trị», «điều trị
khởi đầu», «điều trị ban đầu» đi cùng luật của «đầu tay». «Điều trị ban đầu» được so như «điều trị khởi đầu»; «tuyến ban đầu», «chăm sóc ban đầu» giữ nguyên. Thẻ nói «không khởi trị» không còn được cộng điểm.

**Số đo trên sổ thật.** Ba câu trên ra đúng thẻ đầu; «động kinh khởi trị», «khởi trị tăng huyết áp» và câu «điều trị ban đầu» của suy tim, tăng huyết áp, gút, động kinh cũng ra thẻ khởi trị hoặc thuốc đầu tay. Bộ vàng 80/80 và 284 câu giữ nguyên
(253 đúng, 9 nói rõ sổ không có, 22 sổ có mà nói chưa có, 0 sai mà không nói).

**Giới hạn.** Câu trần «điều trị COPD» vẫn ra thẻ CPAP trước. Bộ 284 câu không có câu nào về khởi trị COPD nên đã không bắt được lỗi này.
