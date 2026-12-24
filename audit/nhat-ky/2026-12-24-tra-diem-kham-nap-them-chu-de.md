# 24/12/2026 — Nạp thêm chủ đề thì câu xử trí ra thẻ tiên lượng, câu trước phơi nhiễm ra thẻ sau phơi nhiễm

**Phát hiện.** Thử nạp ba bậc dashboard chưa từng vào sổ trên BẢN SAO sổ cái (mười chủ đề mới; thêm 13 chủ đề; thêm 42 bảng «Tiên lượng …») rồi chấm công cụ tra sau
từng bậc. Số câu sai mà không nói tăng theo bậc: 0, 4, 9. Hỏi tay thêm 32 câu phòng khám thì thấy ba lỗi bộ câu chấm không bắt được, nặng nhất là «dự phòng HIV trước
phơi nhiễm» ra thẻ SAU phơi nhiễm. Sổ thật chưa đổi.

**Nguyên nhân gốc.**

1. Thẻ của bảng tiên lượng trùng tên bệnh với thẻ điều trị nên chen lên đầu câu hỏi xử trí.
2. Chữ quyết định nghĩa lại là chữ quá thường gặp nên bộ khớp bỏ qua: «trước/sau phơi nhiễm», «dự phòng KHÔNG kháng sinh», «KHÔNG đạt mục tiêu».
3. Tên bảng nhắc một thuốc («semaglutide») làm mọi thẻ của bảng ấy được coi là thẻ về thuốc.
4. Thẻ gọi tên ceftriaxon không được tính là thẻ về «kháng sinh».
5. «Phối hợp chế độ ăn và vận động» có ở cuối khuyến cáo của thẻ thuốc, nên «ăn uống cho người đái tháo đường» ra thẻ orforglipron (lỗi có sẵn trên sổ thật).

**Cách vá** (`tools/y_dinh_diem_kham.py`). Trừ điểm thẻ của bảng «Tiên lượng …» khi câu không hỏi tiên lượng, TRỪ thẻ «Áp dụng»: bốn thuốc nền của suy tim nằm ở bảng
tiên lượng, trừ cả nó thì câu «suy tim … điều trị nền» ra ivabradine. Thêm `nguoc_phoi_nhiem()`; luật cho câu hỏi đích, kháng sinh dự phòng, kháng sinh nào, thuốc gọi đích
danh; «tăng cân lại» gắn thành một từ ở cả hai phía. Câu hỏi ăn uống hay tập luyện thì thẻ phải nêu việc ấy ở tiêu đề.

**Hai lần tự làm sai trong lúc vá, ghi lại để khỏi lặp.**

- Kịch bản đột biến báo «bắt» hết trong khi bản gốc đang ĐỎ vì fixture sai: mọi kết quả ấy vô nghĩa. Kịch bản nay đòi bản gốc xanh trước rồi mới thử đột biến.
- Mẫu thay «cân quay lại» → «tăng cân» chỉ thử trên câu mới, làm câu vàng «tăng cân» ra thẻ lạc trên sổ thật. Sửa luật khớp xong phải chấm lại SỔ THẬT, không chỉ sổ thử.

**Số đo (24/12/2026).**

| Sổ | Bản mã | Bộ vàng /80 | Đúng thẻ đầu /280 | Sổ có mà nói chưa có | Sai mà không nói |
|---|---|---|---|---|---|
| Sổ thật | trước | 80 | 237 | 30 | 0 |
| Sổ thật | sau | 80 | 237 | 30 | 0 |
| Thêm mười chủ đề mới | trước | 80 | 241 | 27 | 0 |
| Thêm mười chủ đề mới | sau | 80 | 241 | 27 | 0 |
| Thêm tiếp 13 chủ đề | trước | 78 | 241 | 26 | 4 |
| Thêm tiếp 13 chủ đề | sau | 79 | 245 | 26 | 0 |
| Thêm tiếp 42 bảng «Tiên lượng …» | trước | 78 | 236 | 26 | 9 |
| Thêm tiếp 42 bảng «Tiên lượng …» | sau | 79 | 242 | 25 | 4 |

Câu vàng còn lại ở ba dòng cuối là «viêm họng liên cầu kháng sinh»: nhãn ghi «chưa giám sát» vì khi soạn sổ chưa có thẻ; nạp xong thì có thẻ đúng. Nhãn là của bác sĩ,
nên trình bác sĩ quyết chứ không tự sửa.

Nhãn bác sĩ duyệt trong `bo-vang.json` giữ nguyên từng chữ. Bộ thẻ đầu do máy soạn đổi mẫu tên dashboard của một câu (thiếu cách viết «ĐTĐ»), lý do ghi ở `sua_nhan`.

**Kiểm hồi quy.** `tools/test_tra_diem_kham_bang_tien_luong_20261224.py` 15 ca; 23 đột biến đều làm chốt đỏ.

**Bài học.** Bộ câu chấm chỉ bắt được câu nó có. Trước khi nạp một chủ đề, hỏi thêm vài câu phòng khám về chính chủ đề ấy và đọc thẻ đầu bằng mắt.
