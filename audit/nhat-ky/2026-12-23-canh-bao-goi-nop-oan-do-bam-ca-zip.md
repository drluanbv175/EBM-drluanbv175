# 23/12/2026 — Hòm việc báo oan «đề cương trong gói nộp KHÁC bản hiện hành»

**Hiện tượng.** Dòng việc C1a cảnh báo đề cương Word trong `ho_so_hdd/ban_nop_20261222/` khác bản hiện hành và dặn dựng lại gói trước khi nộp Hội đồng Đạo đức.

**Đo lại.** So từng thành phần bên trong hai tệp `.docx`: 0 thành phần khác, 0 dòng chữ khác. Hai tệp chỉ khác giờ nén.

**Nguyên nhân gốc.** `tu_de_xuat_viec.goi_nop_irb` băm cả tệp. `.docx` là tệp zip có ghi giờ, nên dựng lại ở thời điểm khác là đổi byte dù nội dung y nguyên.

**Đã sửa.** Thêm `noi_dung_word()`: so mã băm của từng thành phần, bỏ qua giờ nén và giờ tạo/sửa ở `docProps/core.xml`. Tệp không phải zip thì vẫn so nguyên byte. Nội dung khác thật (chữ, tiêu đề) vẫn báo.

**Chốt.** Ba phép thử mới trong `tools/test_hom_viec_c1a_g2_theo_khau_20261203.py`; bốn đột biến đều bị bắt đúng chỗ.

**Bài học.** Tệp Office và PDF không so bằng băm cả tệp để kết luận «nội dung khác»: phải so phần nội dung.
