# 24/12/2026 — Lượt điều phối chứng cứ: máy giao việc cho agent, năm lỗi lộ ra khi chạy khô trên dữ liệu thật

Bác sĩ duyệt nguyên văn «Duyệt đợt 1 và 2» cho phương án agent tự động của hệ chứng cứ: tối đa ba agent cùng lúc, trần 1 triệu token mỗi tuần, chạy thử hai kỳ 28/12/2026 và 04/01/2027, chỉ ra báo cáo.

## Phát hiện
Trước đợt này, các phép dò (an toàn thuốc, hướng dẫn có bản mới, nghiên cứu bị ghi lệch, thẻ tuần) đều chạy tự động nhưng chỉ in danh sách. Không ai đọc nguồn rồi viết thành việc để quyết, nên bác sĩ nhận danh sách thay vì nhận câu hỏi.

Lượt chạy khô 2026-W52 trên dữ liệu thật (5 mục, 3 agent soạn, 1 agent chấm) lộ ra năm lỗi mà phép thử giả lập không thấy:

1. **Đếm trùng token.** App báo số cộng dồn của một agent; máy cộng nguyên số ở lần sửa, nên một việc sửa một lần bị trừ trần hai lần.
2. **Ước tính thấp hơn thật khoảng một nửa.** Mỗi agent tốn khoảng 160.000 token trước khi đọc nguồn; số ước ban đầu là 45.000.
3. **Phiếu giao thiếu luật mà cổng có.** Cổng chặn quá tám căn cứ và quá 460 từ, phiếu không nói rõ, nên hai trong ba agent phải sửa.
4. **Câu cài sẵn đoán được mà không cần đọc nguồn.** Tám trong 21 câu đổi điều kiện có chữ «chỉ», câu đúng thì không câu nào có; một câu dựa vào chữ không nằm trong đoạn nguồn.
5. **Lệnh phần thử có thể làm dừng cả lượt tuần.** Tiền kiểm quyền dừng lượt khi thiếu một lệnh bất kỳ, kể cả lệnh của phần chạy thử.

## Nguyên nhân gốc
Phép thử giả lập dùng số tự đặt và agent giả, nên chỉ kiểm được luật đã nghĩ tới. Lỗi 1 và 2 nằm ở chỗ nối với app; lỗi 3 và 4 chỉ hiện khi một agent thật đọc phiếu thật.

## Cách vá
- `ghi_token` chỉ ghi phần tăng thêm; giao lần sửa cho agent khác thì thêm `--agent-moi`.
- Số ước trong hiến chương lấy từ số đo; thiếu trần thì rút bớt mục cho vừa, việc ưu tiên thấp không chen lên trước.
- Phiếu giao nói đủ các luật của cổng, kể cả cách đếm từ.
- Sửa 22 câu của ngân hàng câu, thêm phép kiểm «một chữ làm lộ đáp án».
- Khoá riêng `lenh_thu`: thiếu quyền thì chỉ bỏ phần thử, lượt tuần vẫn chạy và hòm việc nhắc.
- Đề xuất bị người chấm giữ lại có mục riêng trong gói; lý do quay về agent soạn ở kỳ sau.

## Số đo lượt chạy khô 2026-W52

| Phép đo | Kết quả |
|---|---|
| Câu sai cài sẵn bắt được | 3/3 |
| Câu đúng bị bắt nhầm | 0/3 |
| Câu của agent soạn được chấm | 39, không câu nào bị loại |
| Đề xuất bị giữ lại vì nói rộng hơn căn cứ | 1 trên 5 |
| Quyết định, mức chứng cứ, sổ quyết định bị đổi | 0 |
| Token các agent con | 807.279 trên trần 1.000.000 |

Một lượt chỉ đủ khoảng năm tới tám mục, vì phần nạp ngữ cảnh của mỗi agent chiếm phần lớn token. Đây là số phải cân nhắc trước khi gắn hẳn vào lượt tuần.

## Kiểm hồi quy
BH205; 11/11 đột biến bị bắt. Phép thử `tools/test_dieu_phoi_chung_cu_20261224.py`.

## Bài học
- Quy trình có agent thật thì phải chạy khô bằng agent thật trước khi giao; phép thử giả lập không đo được chỗ nối.
- Cổng chặn theo luật nào thì phiếu giao phải nói đúng luật đó, kèm con số.
- Bộ câu dùng để đo người chấm cũng phải bị soi: câu nào đoán được mà không cần đọc nguồn thì không đo được gì.
