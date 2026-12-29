# 29/12/2026 — Kiểm chéo gán đa trị bằng R báo lệch oan ở sai số chuẩn khi ít cụm

**Phát hiện.** Chạy thử trên dữ liệu bịa, một dòng so Python với R bị báo «lệch»: hệ số khớp, khoảng tin cậy khớp, chỉ sai số
chuẩn chênh 2,5 % trong khi dung sai là 1,6 %. Đổi hạt giống của lượt kiểm chéo năm lần thì dòng ấy khớp lại bốn lần, và có lần
dòng khác lệch.

**Số đo** (323 người, 12 cụm, 15 hệ số, 53 bộ gán; sáu hạt giống cho mỗi phía, so mọi cặp, 540 phép so cho mỗi cách gán):

| | Gán theo loại biến | So khớp ở mọi biến (cách cũ) |
|---|---|---|
| Sai số chuẩn trung bình của R chia cho của lượt chính | 0,993 đến 1,018 | 0,988 đến 1,023 |
| Dòng vượt dung sai của sai số chuẩn | 10 (1,9 %) | 2 (0,4 %) |
| Dòng vượt dung sai của hệ số | 0 | 0 |
| Dung sai chia cho độ lệch chuẩn của hiệu hai phía | 1,2 đến 3,5 | 2,1 đến 4,2 |

Hai phía không lệch về một chiều, nên đây là dao động ngẫu nhiên. Cách gán cũ cũng bị, tức chỗ này có từ trước.

**Nguyên nhân.** Sai số chuẩn gộp gồm phần chênh giữa các bộ gán và phần sai số trong từng bộ. Dung sai ở
`cau_noi_r.dung_sai_mi` (repo y khoa) tính phần thứ nhất từ chính dữ liệu, còn phần thứ hai chỉ chừa cố định 1 %
(`MI_SAN_SE`). Khi sai số tính theo ít cụm, phương sai trong từng bộ dao động 6 đến 33 % giữa các bộ gán (đo ở cách cũ). Riêng phần này đã
làm sai số chuẩn gộp của mỗi phía xê dịch 0,4 đến 1,8 %. Phép thử độ phủ có sẵn mô phỏng 30 cụm nên không gặp.

**Chưa sửa.** Nới dung sai là đổi tiêu chí kiểm chéo, và một dòng lệch làm trục tái lập của khoá đề tài thành đỏ, nên cần lời bác
sĩ. Cách sửa đề nghị: mỗi phía ghi thêm độ lệch chuẩn của phương sai trong từng bộ, dung sai cộng phần dao động đo được ấy
thay cho 1 % cố định; dung sai của hệ số giữ nguyên.

**Khi gặp trước lúc sửa.** Đừng đổi hạt giống tới khi hết lệch rồi coi là khớp. Chạy nhiều hạt giống ở cả hai phía, ghi đủ mọi
lần: lệch đứng yên một chỗ, một chiều là lệch thật; lệch nhảy từ hệ số này sang hệ số khác là dao động.

**Bài học.** Dung sai của một phép so ngẫu nhiên phải tính từ mọi nguồn dao động của nó. Phần nào đặt bằng số cố định thì phải thử
ở tình huống dao động lớn nhất sẽ gặp, ở đây là ít cụm. Cần bác sĩ kiểm chứng.
