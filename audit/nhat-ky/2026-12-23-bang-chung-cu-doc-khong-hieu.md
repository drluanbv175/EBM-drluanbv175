# 23/12/2026 — Bảng chứng cứ qua đủ cổng mà người khám đọc không hiểu (BH196)

**Bác sĩ báo:** «Phải giải quyết vấn đề chứ không để cần nguồn bổ sung», «Với cách trình bày vấn đề này sẽ không hiểu được chứng cứ đó, không thể hiểu là đang trình bày gì và khi đọc vào thì thông tin rất mù mờ».

**Nguyên nhân gốc.** Mọi cổng hỏi «nguồn có thật không, mức có đúng không»; không cổng nào đọc CHỮ. Lỗi chữ vì thế đi thẳng vào cả năm sản phẩm. Rà 183 bảng hiện hành ngày 23/12:

| Lỗi | Số đo lúc rà | Sinh ra từ đâu |
|---|---|---|
| Câu «trên 1.000 người» ghi ngược «thêm/bớt» | 21 mục, 17 bảng | Bộ sinh in khoảng tin cậy của LỢI ÍCH như số người gặp biến cố |
| Hàng «Lợi ích», «Tác hại» trống trên màn hình | 3 bảng | Khai `benefits`/`harms`, mẫu bảng đọc `desirable`/`undesirable` |
| Câu «Mạnh cho …» hiện ra thành «Có điều kiện» | 31 bảng | `etd.strength` viết thành câu, mẫu chỉ so `=== 'strong'` |
| Nhãn «[CẦN …]» đứng thay kết quả, chữ nội bộ của máy trong câu | hàng trăm chỗ | Soạn cho máy đọc, không cho người khám đọc |

Hai dòng giữa có chung một cơ chế: dữ liệu sai tên ô hay sai dạng thì mẫu bảng bỏ qua im lặng, nên phải đối chiếu khoá của DATA với khoá mẫu đọc.

**Cách vá.** Sửa tại nguồn cho bảng hiện hành; sửa bộ sinh câu (`trich_hieu_qua_tuyet_doi.cau_de_xuat`, `_khoang_chu`); thêm `tools/kiem_trinh_bay_dashboard.py` vào bộ năm ở bước ①-ter: bảy loại lỗi làm bộ năm dừng mã 3 trước khi sinh tệp, bảy loại cảnh báo chỉ nêu. Mức chặn đặt SAU khi đo trên cả 183 bảng: bản thử đầu báo nhầm hàng trăm chỗ ở nhật ký truy vết và ở câu nói rõ bảng khác, đã thu hẹp phạm vi rồi mới chặn.

**Kiểm hồi quy.** `tools/test_kiem_trinh_bay_dashboard_20261223.py`, ba phép ở `tools/test_xuat_goi_cap_nhat_20260926_ngoai_tuyen.py`, chốt BH196 chạy `main()` thật của bộ năm. Mẫu đọc câu 1.000 người được thử trên câu do CHÍNH bộ sinh viết, nên đổi một đầu mà quên đầu kia là đỏ.

**Còn lại (cảnh báo, không chặn).** Ô an toàn của mục «Áp dụng ngay» còn thiếu ở nhiều bảng; chốt đếm và nêu tên từng mục. Cần bác sĩ kiểm chứng.
