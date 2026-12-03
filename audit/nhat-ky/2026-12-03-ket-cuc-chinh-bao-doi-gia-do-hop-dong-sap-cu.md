# 03/12/2026 — Kết cục chính BTM bị báo «đổi kết cục» giả vì hợp đồng SAP cũ; governor xếp việc của chủ nhiệm vào «việc hệ»

**Bối cảnh.** Bác sĩ giao các việc đang chờ mình quyết cho Research Governor:
> «Các vấn đề chờ tôi quyết bây giờ đã giao cho Research Governor Agent; Research Governor Agent đã được hoàn thiện cả về nguyên tắc ,yêu cầu và chức năng.»

Governor xử lý từng việc theo hiến chương. Việc đầu tiên là «kết cục chính BTM G0/G1/G2 khác nhau — chủ nhiệm giải trình».

**Sự cố.**
- `nhat_quan_xuyen_cong` báo `lech_mem: Kết cục chính` cho BTM và đòi chủ nhiệm giải trình đổi kết cục (outcome switching). Lý do nó đưa ra: xác nhận gắn với tập mô tả KHÁC (dấu hiện tại 8b6abf40…), tức mô tả đã đổi sau khi xác nhận.
- Đo lại thì không có chữ nào đổi:
  - Chủ nhiệm đã xác nhận ngày 15/11/2026 rằng G0, G1/TRDS 19 và SAP §2 là CÙNG MỘT kết cục. Xác nhận gắn dấu `be7a10ba02e38f7d` của tập 4 nơi.
  - Ba mô tả G0, G1, TRDS 19 hiện nay trùng nguyên văn với câu trong lời xác nhận.
  - SAP §2 hiện tại trùng từng chữ với SAP §2 lưu trong hợp đồng.
  - Tính dấu với đủ 4 nơi ra đúng `be7a10ba02e38f7d`.
- Governor xếp dòng này vào «🤖 hệ làm tiếp», nên hòm việc ghi «hệ còn 1 việc». Nhưng mọi lối ra của lệch này đều là lời của chủ nhiệm (xác nhận «cùng kết cục» hoặc khai sửa đổi đề cương), máy không có đường nào làm.

**Nguyên nhân gốc.**
1. SAP BTM được sửa ngày 02/12 ở chỗ KHÁC §2, nhưng hợp đồng SAP không được lập lại. Lý do: G4 thuộc diện «chưa được làm tiếp», nên lập lại hợp đồng là việc ⏳ chờ tới lượt (PR y khoa #485, #486).
2. Từ 24/11, hợp đồng SAP không dùng được thì mọi trục coi như «chưa có SAP». Tập kết cục chính rơi từ 4 nơi xuống 3, dấu vân tay đổi theo. Một nơi tạm không đọc được bị coi như mô tả đã đổi.
3. Lệch kết cục chính không mang thông tin «ai giải quyết», nên governor xếp mặc định vào việc hệ.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#488):
- `nhat_quan_xuyen_cong`: hàm mới `nguon_kc_kem_sap_khi_hop_dong_cu`.
  - Chỉ chạy khi hợp đồng SAP không dùng được và tập chưa có nguồn G4.
  - Hàm đọc SAP §2 HIỆN TẠI qua bộ đọc SAP duy nhất (`hop_dong_sap.rut_noi_dung`), rồi kiểm lời xác nhận với tập ĐỦ.
  - Xác nhận chỉ còn hiệu lực khi dấu của tập đủ trùng ĐÚNG dấu đã ký. SAP §2 hiện tại khác dù một chữ thì vẫn lệch mềm, vì hàm đọc SAP hiện tại chứ không đọc bản trong hợp đồng cũ.
  - Trục `hop_dong_sap` vẫn báo hợp đồng cũ như trước, không bị che.
  - `noi` của nguồn SAP dùng chung một hằng số `NOI_KET_CUC_SAP`, vì dấu vân tay tính cả `noi`.
- Lệch kết cục chính thật: NQ khai `vai_giai_quyet: "PI"`. Governor xếp lệch có trường này vào 👤 chờ người đúng vai, không xếp vào 🤖.
- Agent `dieu-phoi-nghien-cuu` được dạy cùng lúc (PR này).

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_nq_ket_cuc_hop_dong_sap_cu_20261203.py`: 11 ca.
  - Đúng sự cố BTM: hợp đồng cũ, SAP §2 không đổi, xác nhận vẫn hiệu lực.
  - Vẫn lệch khi: SAP §2 hiện tại đổi; G1 đổi; xác nhận sai dấu.
  - Chưa xác nhận thì khai vai PI. Hàm tập đủ chỉ áp khi hợp đồng không dùng được.
  - Governor: lệch có vai thì 👤, lệch không có vai thì vẫn là 🤖, kết luận CHO_NGUOI. Có ca nối JSON NQ thật sang governor.
- Đột biến 12/12 bị bắt (gồm ca «đọc hợp đồng CŨ thay SAP hiện tại»), tệp phục hồi đúng byte. 799 test liên quan đạt (2 bỏ qua). ruff sạch. Dự báo phá khoá 🟢.
- Đo thật (03/12, bản vá trên dữ liệu cây chính, chỉ đọc):
  - BTM: trục kết cục chính chuyển sang khớp với 4 nơi, dấu `be7a10ba02e38f7d`, đúng lời xác nhận ngày 15/11. Governor ghi 🤖 0 · ⏳ 2 · 👤 3, kết luận CO_VIEC_HE ⇒ CHO_NGUOI.
  - C1a: không đổi (🤖 0 · ⏳ 6 · 👤 5, CHO_NGUOI).

**Bài học.**
- Một nguồn TẠM KHÔNG ĐỌC ĐƯỢC không phải là mô tả ĐÃ ĐỔI. Chốt gắn dấu vân tay phải phân biệt «thiếu nguồn» với «nguồn khác đi». Không phân biệt thì một trạng thái ⏳ (hợp đồng chờ lập lại) lan thành cờ liêm chính giả, và vô hiệu hoá lời ký thật của người có thẩm quyền.
- Việc mà chỉ lời của người giải quyết được thì công cụ đo phải khai vai, để bên điều phối không xếp nhầm vào «việc hệ».

Cần bác sĩ kiểm chứng.
