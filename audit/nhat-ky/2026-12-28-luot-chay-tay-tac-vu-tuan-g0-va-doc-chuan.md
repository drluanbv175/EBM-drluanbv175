# 28/12/2026 — Chạy tay lượt đầu của tác vụ tuần: G0 dựng nền chứng cứ từ câu tìm lạc đề, lời dặn rà chuẩn không làm được

**Vì sao chạy tay.** Ứng dụng không lưu chế độ quyền «Auto» khi tác vụ được tạo từ một lượt không do tin gõ mở đầu, nên lượt thử của
`bao-tri-va-loi-he-nghien-cuu-tuan` (BH217) làm trong phiên, từng bước đúng lời dặn. Không ghi dòng BẮT ĐẦU/KẾT THÚC: đó không phải lượt của lịch.

**Việc K4 của báo cáo kiểm tháng 12: máy dịch chủ đề tiếng Việt thành câu tìm lạc đề.** Đo trên tám chủ đề của canary:

| Chỗ sai | Đo được | Nguyên nhân gốc |
|---|---|---|
| G0 vẫn tra và dựng nền chứng cứ | «thuốc ức chế bơm proton kéo dài và nguy cơ gãy xương…» còn đúng «treatment» | từ điển chỉ nhận ra chữ chung mà bộ dựng câu tìm không phân biệt với chữ nói chủ đề |
| Đề tài định tính lọt G0-AUTO-08 | «diabetes mellitus insulin therapy treatment» cho «trải nghiệm, rào cản khi bắt đầu tiêm insulin» | kết cục được tính là phủ nhờ chữ insulin mượn của quần thể |
| Chữ tiếng Việt lọt vào câu tìm | «Hen phế quản…» thành «asthma Hen» | luật giữ từ tiếng Anh nhận mọi chữ viết hoa đầu câu không dấu |
| Chạy thẳng `run_g0_auto.py` bỏ qua `query_en` trong `study_meta.json` | tra bằng câu máy dịch mà cổng coi là câu người viết | chỉ `run_pipeline.py` đọc trường đó |
| Canary báo lỗi máy cho cả tám kịch bản mọi tháng | không phân biệt câu cổng đã bắt với câu lọt cổng | so chuỗi với câu tìm của kịch bản, luôn khác |

Vá ở kho y khoa, chia hai PR. PR cặp của bản ghi này sửa bốn chỗ còn lại: chưa dịch được thì G0 dừng TRƯỚC khi tra và nói «CHƯA TRA PubMed» (hai trong tám chủ đề), chữ tiếng Việt không còn lọt
vào câu tìm, chạy thẳng cũng dùng câu tìm đã khai, canary chỉ báo lỗi khi cổng để lọt. Chỗ thứ hai trong bảng là đổi CÁCH CHẤM của cổng G0 (G0-AUTO-08 không tính chữ mượn của quần thể hay can thiệp là
phủ kết cục), mà phạm vi bác sĩ duyệt cho tác vụ này không cho tự gộp loại đó: để ở PR riêng, ghi vào sổ quyết định. Hai đề tài thật không đổi kết quả ở cả hai PR vì đã có câu tìm do người viết.

**Rà chuẩn: lời dặn bảo mở trang bằng WebFetch.** Phiên lịch không có công cụ đó và lời dặn lại cấm agent con; PDF thì trình duyệt của ứng dụng không đọc được. Nặng hơn: 10 trong 121
chuẩn ghi nguồn là tệp PDF của đúng một phiên bản, đọc lại lần nào cũng thấy phiên bản cũ nên lần nào cũng «còn hiệu lực». ICH E6(R3) đã lộ đúng lỗi này: đầu tháng 12 rà vẫn đạt, trong khi
ICH đã gộp Annex 2 vào bản hợp nhất từ 16/06/2026 và chỉ để bản rời tới hết 2026.

- `bao_tri_he_nghien_cuu.py doc-chuan --ma <MÃ>`: đọc trang web, PDF, JSON, DOI; in các dòng nói phiên bản và ngày; trang chặn máy ra mã 2. Đo thật: 29 trong 34 nguồn không phải DOI đọc
  được; năm trang còn lại (hai trang vbpl.vn, Bộ Quốc phòng, FDA, COPE) phải mở bằng trình duyệt của ứng dụng.
- Sổ quy chuẩn có thêm `trang_theo_doi` (trang cho biết bản hiện hành) cho sáu chuẩn; đọc tệp của một phiên bản thì công cụ nhắc tìm trang của nơi ban hành.
- Chuẩn công bố trên tạp chí: hỏi Crossref và PubMed bản sửa, thay, rút, rồi tìm bài tự nhận là bản mới. Lượt dò tự động hằng tuần (`do_chuan_moi.py`) chỉ thấy bản có tên kèm năm mới hơn.

**Bẫy.** `needs_input` của G0 ở lượt đầu luôn có vì chờ PICO: muốn biết G0 dừng vì câu tìm thì phải đọc `reason_code`. Thử G0-AUTO-08 mà quên `pico_confirmed` thì luôn ra PASS.

Số đo là ảnh chụp ngày 28/12/2026. Cần bác sĩ kiểm chứng.
