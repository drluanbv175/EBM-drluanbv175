# 23/12/2026 — Thay chữ hàng loạt trên bảng chứng cứ làm sai nghĩa mà cổng vẫn xanh (BH201)

**Hiện tượng.** Chiều 23/12 một lượt mở 16.383 chữ viết tắt trên 169 bảng để người khám dễ đọc. 90 ô trên 35 bảng thành câu sai: «XẢY viêm khớp dạng
thấp NHIỀU HƠN», hệ phân loại CGA của KDIGO thành «đánh giá lão khoa toàn diện» ngay ở mục «Áp dụng». Cùng ngày 21 câu «trên 1.000 người» viết ngược
thêm và bớt. Các câu sai đã sửa trong ngày; chốt BH198 bắt chữ viết tắt sai nghĩa ở lúc xuất bộ năm.

**Nguyên nhân gốc.** Phép thay chỉ nhìn chữ, viết vội bằng kịch bản riêng, ghi thẳng rồi mới soát. Cổng liêm chính kiểm nguồn và cấu trúc, không so câu
trước với câu sau.

**Sửa.** `tools/thay_chu_hang_loat.py`: chỉ sửa trong chuỗi chữ của khối DATA; mỗi chỗ thay so dấu nghĩa (số, đơn vị, so sánh, phủ định, điều cấm, chiều,
điều kiện, loại khuyến cáo, định danh), cả câu chỉ được đổi đúng phần đã khai; đọc lại như trình duyệt và so từng lá với bản cũ; cổng liêm chính không được
xấu đi; ghi theo mã kế hoạch của lượt chạy khô; sao lưu và hoàn tác.

**Đo lại trên chính bản sao lưu trước lượt thay.** Ba quy tắc RA, CGA, HFrEF: 820 chỗ thay trên 60 bảng thì công cụ dừng ở 244 chỗ, gồm 147 chỗ «GLP-1 RA»,
15 chỗ «HFrEF EF», 11 chỗ tên thử nghiệm TRACE-RA. Chữ CGA của KDIGO chỉ bắt được khi cây có chốt BH198, vì ngữ cảnh đó không có từ viết hoa đứng sát.

**Bẫy đã gặp khi dựng.**
- Dải ký tự «À–Ỹ» của biểu thức chính quy gồm cả chữ thường tiếng Việt; phải dùng `str.isupper()`.
- Bộ đọc DATA của cổng không nhận chú thích `/* */` nằm giữa khối.
- Bảng tin ngày 22/12 có hai khoá `gradeSource` trong cùng một mục: trình duyệt lấy khoá sau, chữ ở khoá trước không bao giờ hiện.

**Kiểm.** 66 test; bộ tách chuỗi khớp bộ đọc của cổng trên 281.350 chuỗi của 190 bảng; 32 đột biến đều đỏ đúng chỗ, đối chứng xanh.
