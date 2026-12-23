# 23/12/2026 — Câu «tính trên 1.000 người» do máy viết nói ngược bài gốc

**Hiện tượng.** Bảy mục ở bảy bảng có câu «khoảng tin cậy của chênh lệch này còn chứa mức không khác nhau» trong khi chính
bài báo cáo có khác nhau. Ví dụ: GLP-1 và bệnh thần kinh thị thiếu máu, bài ghi thêm 3,0 ca/10.000 (0,4–5,7), câu máy viết
ghi thêm 0,1 ca/1.000 và «không khác»; dầu bạc hà có tăng biến cố bất lợi (RR 1,57; 1,04–2,37), câu máy viết ghi «không khác».

**Nguyên nhân.** Lượt tính tháng 12 lấy số ca thô của hai nhóm rồi tự tính khoảng tin cậy, không so lại với hiệu số đã hiệu
chỉnh, có trọng số hoặc có tính thời gian theo dõi của bài.

**Đã sửa.** Dùng số tuyệt đối đã hiệu chỉnh của bài khi bài có (GLP-1; thuốc ức chế bơm proton và bệnh thận mạn, ARIC);
bài không có thì ghi rõ đây là số ca thô và nêu kết luận theo hiệu số của bài.

**Khoá.** Luật C9 ở `tools/kiem_trinh_bay_dashboard.py` (cảnh báo, chạy trong bộ năm). Kho 194 bảng sau sửa: 0 chỗ C9.
Luật C4 thôi báo nhầm câu mở đầu «Nhóm A: …», «Nhóm nguy cơ cao: …» vì đó đã là việc cần làm.

**Giới hạn.** C9 chỉ thấy khi hiệu số đứng cùng câu hoặc ở ô `effect` dạng chênh nguy cơ. Hiệu số nằm ở câu khác thì phải đọc tay;
23/12 đã đọc tay 23 mục nghi, 5 mục sai, 18 mục đúng vì hai câu nói hai kết cục khác nhau.

Cần bác sĩ kiểm chứng.
