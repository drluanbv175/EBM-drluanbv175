# 27/12/2026 — Cổng G4 báo «agent xong, chờ người ký» khi đặc tả phân tích còn 20 lỗi

**Thấy ở đâu.** Lúc soát phiếu đề xuất nâng cấp, agent phản biện độc lập chỉ ra rằng tiêu chí của lượt chạy thử đặc tả
chưa đủ. Lần theo thì gặp lỗ khác: `chay_sap_g6.py kiem` báo đặc tả của một đề tài thật còn 20 lỗi, nhưng sổ trách
nhiệm ghi G4 `AGENT_XONG_CHO_NGUOI` và chuẩn khoá trước khi ký ghi `DAT`. Nếu trình ký lúc đó, bác sĩ sẽ khoá một kế
hoạch phân tích mà máy đã biết là chưa chạy đúng được.

**Nguyên nhân.** Trục SAP ↔ đặc tả đặt mức «lệch mềm». Hai nơi đọc mức này đều đọc sai chỗ:

- sổ trách nhiệm coi mọi lệch mềm là «chờ chủ nhiệm quyết», trong khi lỗi đặc tả là việc agent sửa được;
- chuẩn khoá giao trục cho «khâu muộn nhất đã ghi». Tệp đặc tả dùng từ G4 tới G6, nên lỗi rơi vào G6 và G4 thành đạt.

**Cách vá.** Trục tự khai khâu có agent phải sửa (`khau_xu_ly`): SAP chưa khoá thì là G4, vì lỗi có thể nằm ở chính câu
SAP. SAP đã khoá thì là G6: tệp đặc tả thuộc gói G6, sửa nó không phá khoá G4, nên báo khoá G4 hỏng là báo oan. Sổ trách
nhiệm, chuẩn khoá, bảng kiểm chi tiết và gói ký cùng đọc trường này. Không nâng lên «lệch cứng», vì như vậy cả đề tài bị
báo «chưa tươi» dù tài liệu không cũ.

**Đo lại (chỉ đọc hồ sơ thật).** Đề tài có đặc tả còn lỗi: G4 chuyển sang `AGENT_CON_VIEC` và `CHUA_DAT`; G0–G3 và G5 giữ
nguyên. Đề tài kia không đổi ở cổng nào.

**Tiêu chí của lượt chạy thử đặc tả** (lời dặn `dieu-phoi-g4`) cũng đổi. Trước đây đạt khi máy tìm lại được mối liên quan
cài sẵn. Đo ngược lại: đặt lại cả năm lỗi đã sửa trong ngày, máy vẫn chạy hết và vẫn tìm lại được. Nay đạt khi cỡ mẫu,
tử số, mẫu số từng phân tích khớp bản đếm lại do một agent không viết đặc tả đếm từ câu chữ SAP.

**Kiểm hồi quy.** Kho y khoa: `test_phan_tich_20261115`, `test_nhat_quan_day_du_20261115`,
`test_nhat_quan_ton_trong_khau_mo_20261205`, tám đột biến `G4-DT-*`. Kho gốc: `test_doi_chieu_xuyen_cong_chan_dung_cho`.

Cần bác sĩ kiểm chứng.
