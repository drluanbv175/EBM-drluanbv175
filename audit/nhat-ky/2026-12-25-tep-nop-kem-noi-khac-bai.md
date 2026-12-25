# 25/12/2026 — Bảng kiểm chuẩn báo cáo và thư gửi tạp chí nói khác bài

**Phát hiện.** Mở hồ sơ nộp của 59 bài giả lập như một biên tập viên: đọc bài, rồi bảng kiểm, rồi thư. Ba tệp nói ba điều khác nhau trong khi mọi cổng đều xanh.

| Lỗi | Vì sao không chốt nào thấy |
|---|---|
| Bảng kiểm ghi «đã báo cáo» cho mục mà bản gửi đi không còn dòng nào nói tới | Bộ chấm đọc bản làm việc; dòng máy ghi cho người soạn đã làm mục đó «đạt», rồi bản gửi đi bỏ dòng ấy |
| Bảng kiểm thiếu mọi chuẩn áp thêm của thiết kế | Bộ dựng bảng chỉ lấy chuẩn đầu tiên |
| Lời ở bảng kiểm viết như đề cương: «Lên kế hoạch báo cáo…» | Dùng lại chữ của đề cương cho bài đã xong |
| Thư lẫn hai thứ tiếng, lộ tên cổng nội bộ, ghi bài có 0 bảng | Thư là khuôn chữ cố định, đếm bảng trên tệp khác |
| Thư cam đoan «mọi tác giả đã đồng ý», «chưa nộp nơi khác» khi chưa ai xác nhận | Câu có sẵn trong khuôn; không nối với cờ người xác nhận |

**Nguyên nhân gốc.** Hai tệp nộp kèm lấy dữ kiện từ bản làm việc, bài thì lấy từ bản gửi đi. Phép thử chỉ hỏi «có tệp không».

**Cách vá** (repo y khoa, [PR 783](https://github.com/drluanbv175/medical-ebm-automation/pull/783)). Bài, bảng kiểm và thư cùng đọc một hàm dựng bản gửi đi. Bảng kiểm ghi chương và đoạn báo cáo từng mục.
Thư chỉ in lời cam đoan khi người đã xác nhận, còn lại là ô chờ. Cổng G9 so băm và báo khi bảng kiểm hoặc thư cũ hơn bài.

**Tiêu chí chấm từng đọc sai, tìm ra khi chấm trên bản gửi đi.**

| Mục | Đọc sai |
|---|---|
| STROBE 15 (bệnh–chứng) | Đạt nhờ lời chú của Bảng 1, không có số ở hai nhóm |
| TRIPOD+AI 23a | Đạt nhờ số thứ tự của bảng, không có hệ số nào |
| STROBE 13a | Không nhận mẫu, lượt khám, cửa sổ thời gian là đơn vị phân tích |
| CONSORT 26 | Đòi hiệu ứng tương đối của kết cục mà bài đã nói rõ là không phân tích |

**Những lần tự làm sai trong lúc vá.**

- Mục CONSORT 26 siết đúng ý nhưng quên bài khai «không phân tích kết cục phụ»: 72 phép thử và 1.779 đột biến đều xanh, chỉ lượt giả lập trọn 59 bài mới chặn một bài. Siết một tiêu chí chấm thì phải giả lập đủ bài trước khi đẩy, không chỉ chạy phép thử.
- Thư đếm số từ, số bảng trên bản chưa áp thể lệ của tạp chí đích, nên bài rút gọn xong thì số trong thư sai theo. Con số nói về một tệp phải đếm trên chính tệp đó, vào lúc cuối.

**Kiểm hồi quy.** 72 phép thử mới; 58 đột biến mới và 1.779 đột biến cũ của các tệp vừa đổi đều bị bắt; 59/59 bài giả lập khoá gói G10.
