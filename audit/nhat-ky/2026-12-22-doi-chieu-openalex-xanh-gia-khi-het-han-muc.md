# 22/12/2026 — Làn đối chiếu OpenAlex báo «xong» khi chưa đối chiếu được chủ đề nào

**Hiện tượng.** Lượt gói duyệt tuần W52 chạy `doi_chieu_openalex.py --toan-bo`: OpenAlex trả 429 cho cả 145 chủ đề, công cụ vẫn kết thúc mã 0 và không in ứng viên nào. Đọc vào thì thành «OpenAlex không có bài mới», trong khi số chủ đề đối chiếu được là 0.

**Nguyên nhân.** OpenAlex tính hạn mức theo địa chỉ mạng khi không có khoá (đo 22/12/2026: 1.000 credit mỗi ngày, dùng chung với mọi máy cùng IP thoát), một lượt tìm đủ 145 chủ đề vượt hạn mức đó. Công cụ coi mỗi lỗi mạng là một dòng bỏ qua, không đếm số chủ đề đã đo, nên mã thoát không phân biệt «đã xem, không có gì» với «chưa xem».

**Đã sửa.**
- Gặp 429 thì dừng hẳn, không gọi tiếp.
- Mã 0 chỉ khi đối chiếu đủ mọi chủ đề; mã 1 khi có ứng viên; còn lại mã 2 kèm dòng «⚪ CHƯA ĐO ĐỦ: đối chiếu được x/145».
- Sổ `state/doi-chieu-openalex.json` xếp chủ đề lâu chưa đối chiếu lên trước, nên các lượt sau phủ dần phần còn thiếu.
- Đọc khoá `OPENALEX_API_KEY` khi máy có, gửi qua tiêu đề yêu cầu, không in ra và không nằm trong địa chỉ.
- SKILL gói tuần ở bước 1b dạy cách ghi mã 2 vào mục độ phủ.

**Chốt.** `tools/test_doi_chieu_openalex_han_muc_20261222.py` (8 test); đột biến 8/8 bắt.

**Còn lại.** Không có khoá thì mỗi ngày chỉ đối chiếu được một phần chủ đề. Khoá miễn phí do bác sĩ tự lấy ở trang cài đặt của OpenAlex rồi đặt vào kho secrets.
