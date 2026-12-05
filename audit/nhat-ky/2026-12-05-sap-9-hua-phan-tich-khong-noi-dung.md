# 05/12/2026 — SAP §9 hứa phân tích «định nghĩa thay thế» không nội dung — cổng G6 chặt hơn (G6-AUTO-13) làm lộ

**Phát hiện:** CI giả lập `cross_sectional_doi_chung` của PR y khoa #522 (khối 1 cổng G6, phương án (b) bác sĩ duyệt
05/12/2026) đỏ: G6 = DRAFT ⇒ G7–G10 BLOCKED. Đo tại máy cùng ngày: đặc tả G6 của kịch bản có đúng một mục
`CHO_LAM_TAY_1` (§9) neo vào dòng «Định nghĩa thay thế của phơi nhiễm/kết cục, khai trước khi xem dữ liệu».

**Nguyên nhân gốc:** khuôn SAP §9 (`run_g4_auto`) in dòng chung đó và `dinh_nghia_thay_the.thay_dong_chung` chỉ thay
bằng định nghĩa cụ thể khi ma trận mục tiêu–biến G3 có dòng `dinh_nghia_thay_the`. Kịch bản đối chứng phân tích dữ liệu
thật đã công bố, không có biến nào cho định nghĩa thay thế ⇒ dòng chung còn nguyên ⇒ hợp đồng SAP coi là phân tích bắt
buộc ⇒ đặc tả chỉ ghi được «chờ làm tay». Trước khối 1 cổng G6 bỏ qua mục chờ làm tay; G6-AUTO-13 (chạy TRỌN SAP,
NTC-G6-1) nay chặn đúng — lỗi tiềm ẩn ở khâu G4, không phải ở cổng.

**Cách vá (tại khâu sinh SAP, không nới cổng, không bịa định nghĩa cho kịch bản):** ma trận G3 CÓ MẶT mà không khai định
nghĩa thay thế ⇒ §9 thay dòng chung bằng một dòng THƯỜNG nói rõ không có phân tích loại này (không gạch đầu dòng ⇒
`hop_dong_sap.muc_sap_bat_buoc` không đòi phủ); ma trận vắng/chưa đạt ⇒ giữ dòng chung như cũ. SAP đã khoá của đề tài
thật không bị sinh lại.

**Kiểm hồi quy:** chốt `test_ma_tran_co_mat_khong_khai_thi_sap_ghi_khong_co_05_12` (repo y khoa); đột biến 5/5 bị bắt,
phục hồi xanh; giả lập đối chứng chạy lại tại máy.

**Bài học:** một cổng chặt hơn sẽ làm lộ mọi «lời hứa không nội dung» ở khâu trước — khi cổng mới đỏ trên giả lập, tìm
khâu sinh ra mục đó trước khi nghĩ tới nới cổng hay bịa dữ kiện cho kịch bản.
