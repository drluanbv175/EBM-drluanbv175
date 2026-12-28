# 28/12/2026 — Đồng ý xong một câu hỏi, bác sĩ vẫn phải tự chạy hai lệnh ký rời

Bác sĩ (nguyên văn): 27/12/2026 «xác thực để thông qua», một lần cho cả gói; 28/12/2026 «Các tác vụ được thực hiện một cách đầy đủ trên
bàn đồ 3D».

**Sót đo được.** Một đề tài còn hai phê duyệt cũ ghi khi các cổng trước chưa khoá. Chúng hết hiệu lực chỉ vì tài liệu đã sửa sau đó; đặt
lại đúng bản cũ là có hiệu lực trở lại. Việc đóng chúng nằm trong sổ câu hỏi, và phần «khi đồng ý» ghi: người có vai tự chạy hai lệnh
`approve_gate.py`. Trả lời được câu hỏi ngay trên bản đồ rồi thì việc vẫn chưa xong, còn hai lệnh gõ tay ở cửa sổ dòng lệnh.

**Nguyên nhân gốc.** Câu này được lập trước khi có nút xác thực một lần, và không có gì đưa nó vào gói khi nút ra đời.

**Sửa tại nguồn.** `ky_mot_lan.py` tự đo phê duyệt cũ còn «ngủ» bằng bộ giải trình sổ cái có sẵn, rồi thu hồi trong cùng gói với một lần
gõ đồng ý. Chỉ nhận bản ghi vừa còn «ngủ» vừa ghi trái thứ tự: phê duyệt đúng lượt mà tài liệu đổi sau đó thì xác thực lại là đủ. Không
đo được thì báo không đo được, không coi là không có. Phê duyệt của vai khác thì nêu tên vai đó, chủ nhiệm không thu hồi thay. Thu hồi
không làm cổng nào đạt thêm, nên một mình nó không kéo theo bước khoá sổ. Thẩm quyền không đổi: vẫn phải có người gõ đồng ý ở nút.

**Kiểm hồi quy.** `test_ky_mot_lan_20261227.py`; `thu_nut_tron_vong.py` gửi lệnh thu hồi qua công cụ ký thật với khoá giả trên hồ sơ giả
(sổ cái thêm đúng một dòng mỗi cổng, cổng đóng lại); 17 đột biến đều bị bắt.
