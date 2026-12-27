# 27/12/2026 — Sáu mươi đề tài diễn tập mà không có bài nào so hai nhóm bằng một số đo

**Phát hiện.** Trước khi khoá hệ nghiên cứu, rà lại kho đề tài diễn tập thì thấy một khoảng trống: không thử nghiệm song song hay thuần tập nào lấy số đo (huyết áp, T-score) làm kết cục chính. Mọi phép thử và cổng đều xanh, nhưng loại đề tài phổ biến này chưa từng đi trọn mười một cổng.

**Cách làm.** Dựng ba đề tài mô phỏng ở repo y khoa: `rct_so_do`, `cohort_so_do` (kết cục chính là số đo) và `rct_song_con` (thử nghiệm có kết cục là thời gian đến biến cố, ô trống thứ hai tìm được khi rà). Chạy trọn vòng rồi đọc từng câu của bài như người phản biện. Lượt đầu không đề tài nào đạt.

**Lỗi có sẵn đã sửa**

- SAP được khoá dù chưa nêu cách xử lý khi giả định bị vi phạm. Chỉ G6 chặn, tức là khi dữ liệu đã khoá và không ai còn được chọn. Nay G4-AUTO-04 hỏi trước lúc khoá.
- SAP khuôn hứa «VIF < 5» mà bộ máy chưa bao giờ tính. Nay G6 tính VIF và bài in kết quả.
- Hình có số trích dẫn trong tên không vào được bản Word; cổng vẫn đạt vì chỉ đọc bản chữ. Lỗi này có ở năm bản diễn tập cũ.
- Bốn luật đọc chiều sai lệch dùng bốn mẫu khác nhau và không mẫu nào nhận «kéo hiệu số về phía 0».
- Câu văn gọi chênh lệch huyết áp là «β»; hiệu số của hai phân nhóm in khác số chữ số lẻ; bài thuần tập không có định nghĩa phơi nhiễm, nhóm so sánh và cách xử lý mất theo dõi.
- SAP hứa tỷ số nguy cơ cho kết cục phụ nhị phân mà đặc tả G6 chạy hồi quy logistic: bài báo OR 1,75 trong khi 47,5% so với 34,1% là RR khoảng 1,4. Nay đặc tả tính thước đo khác lời SAP thì bị từ chối.
- Bảng kiểm chuẩn báo cáo gửi tạp chí chấm đúng nhưng chỉ sai đoạn ở gần như mọi bài: STROBE mục 9 chỉ sang «Phân tích thống kê», CONSORT mục 19 chỉ sang «Giấu phân bổ». Nay chọn trước đoạn mà bài dành riêng cho chủ đề của mục.
- Khối «HR theo thời điểm, RMST» có từ 07/12/2026 nhưng chưa bài diễn tập nào rơi vào nhánh giả định nguy cơ tỷ lệ bị bác bỏ, nên chưa ai đọc nó trong một bài. Đề tài sống còn mới rơi vào đúng nhánh này và lộ ra: hiệu số RMST viết «1 − 0 = 0,94», HR không nói nhóm nào so với nhóm nào, Tóm tắt không có số người có biến cố, một đầu khoảng tin cậy in «< 0,1».

**Bài học.** Số lượng đề tài diễn tập không nói lên độ phủ. Phải lập bảng «thiết kế × loại kết cục × phép phân tích» rồi tìm ô trống. Sau ba đề tài này, bảng «thiết kế × thước đo» của kho đủ ô với 63 kịch bản. Bài học thứ hai: bảng kiểm xanh không có nghĩa người đọc tìm được chỗ báo cáo; phải đọc cả cột chỉ chỗ.

**Kiểm hồi quy.** Repo y khoa: `tests/test_ket_cuc_so_do_20261227.py`, `tests/test_thu_nghiem_song_con_20261227.py`, `tests/test_noi_bao_cao_20261227.py`, `tests/test_bai_song_con_nguy_co_khong_ty_le_20261227.py` và `config/dot_bien/ket-cuc-so-do-20261227.json`.
