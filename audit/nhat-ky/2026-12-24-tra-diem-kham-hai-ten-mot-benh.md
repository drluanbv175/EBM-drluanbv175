# 24/12/2026 — Tra điểm khám lạc thẻ khi một bệnh có hai cách gọi

**Phát hiện.** Trước khi trình bác sĩ duyệt nạp thẻ của mười dashboard mới (386 thẻ), chạy thử nạp trên BẢN SAO sổ cái rồi chấm lại công cụ tra. Bộ vàng 80 câu tụt
xuống 78 và «sai mà không nói» từ 0 lên 2. Câu nguy hiểm nhất: «hạ kali máu» ra thẻ về thuốc hạ kali để chữa TĂNG kali, tức ngược chiều. Sổ thật chưa đổi, nên lỗi được chặn
trước khi tới phòng khám.

**Nguyên nhân gốc.**

1. Bộ khớp so từng chữ. «Hạ kali» vừa là tên bệnh vừa là tác dụng của thuốc; sổ cũ chưa có thẻ nào về hạ kali nên lỗi không lộ.
2. Người hỏi và thẻ gọi một bệnh bằng hai tên: «đái máu» và «tiểu máu», «đạm niệu» và «protein niệu», «ống cổ tay» và «hội chứng ống cổ tay».
3. Câu có gõ dấu mà lẫn một chữ ngắn trùng nhiều nghĩa khi bỏ dấu («máu») thì bộ khớp bỏ cả câu, nên «ho ra máu», «đái máu vi thể» báo «chưa giám sát» dù sổ có thẻ.
4. Phòng khám người lớn hỏi «phản vệ xử trí adrenalin» lại gặp hai thẻ liều cho trẻ em trước thẻ người lớn.

**Cách vá.** `tools/y_dinh_diem_kham.py`: bảng đóng `_TEN_KEM` thêm tên thứ hai, chỉ dùng để so, không in ra và không sửa thẻ; `rieng_tre_em()` xếp thẻ riêng cho trẻ em
đứng sau khi câu hỏi không nhắc trẻ em (xếp lùi, không giấu). `tools/tra_diem_kham.py`: câu có dấu mà lẫn chữ ngắn mơ hồ thì đòi khớp đúng chữ ấy thay vì bỏ cả câu.

**Phép chấm có đổi, nói rõ.** Nhãn bác sĩ duyệt trong `bo-vang.json` giữ nguyên từng chữ. `cham_tra_diem_kham.py::loi_vang` không còn tính là lỗi khi thẻ thuộc mẫu CẤM
mà tiêu đề viết nguyên cụm được hỏi: thẻ «Trước khi điều trị viêm gan C: thử viêm gan B» là câu trả lời đúng cho «viêm gan C». Bộ thẻ đầu do máy soạn đổi mẫu dashboard của
hai câu về kali, lý do ghi ở `sua_nhan`.

**Số đo (24/12/2026).**

| Sổ | Bản mã | Bộ vàng /80 | Đúng thẻ đầu /280 | Sổ có mà nói chưa có | Sai mà không nói |
|---|---|---|---|---|---|
| Sổ thật | trước | 80 | 236 | 31 | 0 |
| Bản sao đã nạp 386 thẻ | trước | 78 | 237 | 29 | 2 |
| Sổ thật | sau | 80 | 237 | 30 | 0 |
| Bản sao đã nạp 386 thẻ | sau | 80 | 241 | 27 | 0 |

**Kiểm hồi quy.** `tools/test_tra_diem_kham_ten_khac_20261224.py` 15 ca; mỗi mẫu trong bảng và mỗi nhánh mới có một đột biến, cả 18 đột biến đều làm chốt đỏ.

**Bài học.** Nạp một chủ đề MỚI vào sổ cái có thể làm câu cũ lạc thẻ. Trước khi nạp: chạy `ingest_dashboard.py --hub <bản sao>` rồi `cham_tra_diem_kham.py` trên bản sao đó.
