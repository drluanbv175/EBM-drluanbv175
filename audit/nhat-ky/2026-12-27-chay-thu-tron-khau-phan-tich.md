# 27/12/2026 — Chạy thử trọn khâu phân tích lộ lỗi tính toán mà mọi chốt vẫn xanh

**Cách tìm ra:** dựng dữ liệu giả theo đúng từ điển của một đề tài cắt ngang, chạy đủ các phân tích của đặc tả G6, dựng bản thảo G7 rồi đọc từng dòng như một phản biện. Trước đó mọi phép thử và cổng đều xanh.

**Lỗi làm sai con số:**

| Lỗi | Vì sao chốt cũ không thấy | Sửa |
|---|---|---|
| Tỷ lệ «đạt từ mức 2» đếm cả người mang mã 9 «không phân loại được» | mã 9 lớn hơn mọi bậc của thang, dữ liệu thử cũ không có mã 9 | kiểm đặc tả báo lỗi, bộ máy dừng trước khi tính; tỷ lệ của một mức dùng `ty_le_khau` |
| Biến còn mã 9 «không trả lời» khai là hiệp biến dạng số hay kết cục thứ tự thì 9 thành điểm cao nhất | luật khai biến chỉ hỏi «phân loại hay là số», không hỏi các mã có phải một bậc của thang | kiểm đặc tả và bộ máy đều dừng; khai mã là thiếu, loại ở bộ lọc, hoặc `bo_ma` |
| Bảng đồng thuận hai người trích ghi «khớp 1/39» ở trường hầu như ai cũng để trống | pandas đổi `None` trong cột số thành `NaN`, `NaN` khác chính nó, nên hai ô cùng trống bị đếm là lệch | chuẩn hoá từng ô bằng vòng lặp; form lặp so theo ngày; bỏ cột máy tính |
| Cùng một tỷ lệ in 52,1% ở bảng này, 52,2% ở bảng kia | làm tròn bốn chữ số rồi mới đổi sang phần trăm: làm tròn hai lần | lưu sáu chữ số |
| Độ nhạy trên ca đủ dữ liệu in tỷ số biến cố trên tham số của toàn mẫu | lấy lại số của phân tích chính | đếm lại trên đúng người của phân tích đó |

**Lỗi làm người đọc hiểu sai:** một mức 2 đến 4 người làm gần hết bảng thành «không nêu» mà vẫn tính ngược ra được; đường cong dùng thước đo khác bảng; hình dữ liệu thiếu đếm cả người ngoài phân tích chính; bảng không nói so với mức nào, cho mỗi bao nhiêu đơn vị.

**Nguyên nhân gốc:** phép thử của từng công cụ dùng dữ liệu «đẹp»: không có mã ngoài thang, không có mức vài người, không có cột gần trống. Chốt xanh chỉ nói từng mảnh chạy đúng trên dữ liệu đó.

**Phòng tái diễn:** luật mới có phép thử với đúng loại dữ liệu xấu và có đột biến canh (mảnh `dien-tap-tinh-toan-ban-thao-20261227` của repo y khoa); đã dạy `phan-tich-thong-ke`, `bien-so-nghien-cuu`, `viet-ban-thao`. `dieu-phoi-g4` nay phải cho chạy thử trọn đặc tả trên phiếu giả có dữ liệu xấu trước khi trình ký G4: lỗi nằm ở đặc tả thì sửa lúc đó còn rẻ.

**Bẫy khi sửa:**
- Bỏ hình trùng mà viết luật theo VAI («độ nhạy thì không vẽ») là quá rộng: độ nhạy có phơi nhiễm khác vẫn cần hình. Phép thử cũ bắt được. Luật đúng: chỉ bỏ khi đầu vào trùng hẳn.
- Sổ đột biến không nhận phần thay thế rỗng; muốn «xoá dòng» thì thay bằng `pass` hoặc biểu thức trung tính.
- Đọc bản thảo mới thấy lỗi câu chữ và thứ tự; không chốt nào thay được bước này.
- Điền sẵn câu kết quả vào Tóm tắt theo luật «câu có khoảng tin cậy gặp trước tiên» là sai: câu đó hay là ước lượng chưa hiệu chỉnh, câu tả cách tính hoặc thống kê F của biến công cụ. Soi cả 55 bài thử mới thấy, không cổng nào bắt. Luật đúng: chỉ điền khi chắc đó là ước lượng chính và một câu đủ nghĩa; còn lại để ô chờ.
- Chép thư mục đề tài để chạy tiếp phải giữ giờ tệp (`cp -Rp` hoặc `cp -Rc`). Cổng G6 và phép kiểm độ tươi của G10 dựa vào giờ tệp; chép bằng `cp -R` thì cổng chặn giả.

**Giới hạn còn lại:** che ô nhỏ xét từng bảng. Trừ hai bảng cùng nhóm người vẫn có thể ra một nhóm dưới ngưỡng, nên trước khi công bố phải trừ thử bằng tay.
