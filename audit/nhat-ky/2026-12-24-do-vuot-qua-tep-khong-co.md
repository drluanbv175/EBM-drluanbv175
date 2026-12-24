# 24/12/2026 — Phép dò «chứng cứ mới hơn» báo sạch khi tên tệp gõ sai

**Phát hiện.** Dựng chín bảng chủ đề mới, tôi gọi `tools/kiem_chung_cu_vuot_qua.py --file WebDashboard_….html` mà quên thư mục `EBM-Dashboards/`. Công cụ in «0 mục» và thoát
mã 0, giống hệt một bảng không có nguồn nào bị vượt qua. Không bảng nào được dò, mà người đọc tưởng đã dò.

**Nguyên nhân gốc.** Vòng đọc tệp bỏ qua mọi tệp không mở được. Cách đó đúng khi quét cả kho (một tệp hỏng không được làm hỏng cả lượt), nhưng sai khi người gọi chỉ đích danh
một tệp: «không đo được» bị in thành «không có vấn đề».

**Cách vá.** `chon_tep()` nhận đường dẫn đã gõ, rồi thử `EBM-Dashboards/<tên>`. Khi có `--file` mà tệp không có, không đọc được hoặc không có khối `DATA`, công cụ dừng mã 2 với
lý do `KHONG_CO_TEP`, `KHONG_DOC_DUOC_TEP`, `KHONG_CO_DU_LIEU`. Quét cả kho giữ nguyên cách cũ.

**Kiểm.** `tools/test_vuot_qua_tep_khong_co_20261224.py`: 6 ca đạt; 6/6 đột biến bị bắt, phục hồi thì xanh lại.

**Đi kèm trong cùng lượt.** Chín chủ đề mới có tên gọi và lý do khám, để tra điểm khám và kho Obsidian tìm thấy: `sync/ten-goi-van-de.json`, `sync/ly-do-kham.json`. «Táo bón» nay
trỏ về bảng táo bón riêng thay vì bảng rối loạn tương tác não–ruột. «Bệnh gamma đơn dòng» tách thành mục chờ, vì bảng giảm tiểu cầu không bàn tới. Sổ nhãn thuốc thêm tám
thuốc, đều lấy từ nhãn của hãng sản xuất; ba nhãn chọn lần đầu (fluconazol, ulipristal, levonorgestrel) là nhãn của nơi đóng gói lại, ngày mới mà chữ cũ, nên đã thay.
