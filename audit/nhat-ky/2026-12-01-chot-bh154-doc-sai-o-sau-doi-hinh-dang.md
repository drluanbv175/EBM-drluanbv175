# 01/12/2026 — Chốt BH154 báo tái phát giả: đọc ô cố định sau khi PR #546 đổi hình dạng kết quả

**Mã:** BH154 (hòm việc một cửa · PR chờ gộp · PR xếp chồng).

**Hiện tượng (đo 01/12/2026 16:41, lượt chốt hồi quy nền):** 🔴 1 bài học tái phát — «PR xếp chồng không được nêu —
bác sĩ có thể gộp sai thứ tự».

**Nguyên nhân gốc:** PR #546 (nguyên tắc duyệt NTD-00) đổi mỗi việc của `giac_quan_pr_cho_gop` từ (ưu tiên, nội dung,
lệnh) thành (ưu tiên, người làm, nội dung, lệnh) để tách PR hệ thống (🤖 máy tự gộp) với PR y khoa (👤). Phép thử đơn vị
`tools/test_hom_viec_mot_cua_20261003.py` được sửa theo, nhưng chốt bài học vẫn đọc `ra[0][1]` — nay là ô «🤖». Hành vi
thật vẫn đúng (nội dung vẫn có «XẾP CHỒNG (gộp PR nền trước): #93→…»); chốt đỏ GIẢ. CI gốc chạy `pytest tools/` mà KHÔNG
chạy bộ chốt bài học, nên #546 xanh trong khi chốt đã mục.

**Cách vá:** chốt đọc ô nội dung theo chữ (ô nêu số PR), không theo chỉ số cứng. Thêm
`tools/test_chot_bh154_doc_dung_o_noi_dung_20261201.py` đưa CHÍNH chốt BH154 vào `pytest tools/` của CI, kèm phép kiểm
dòng thi hành không còn đọc `ra[0][1]`.

**Kiểm hồi quy:** chốt BH154 xanh trên mã sống; đột biến 1 (tắt nêu PR xếp chồng trong `tu_de_xuat_viec.py`) ⇒ chốt đỏ
đúng câu, phục hồi xanh; đột biến 2 (khôi phục đọc `ra[0][1]`) ⇒ 2 phép thử mới đỏ, phục hồi xanh. Trọn 184 chốt trên
worktree 01/12: 0 tái phát · 37 ⚪ (thiếu dữ liệu ngoài git) · 36 giây.

**Bài học:** đổi hình dạng giá trị trả về của một hàm thì tìm MỌI nơi đọc nó, kể cả chốt bài học (`grep -rn <tên hàm>
tools/`), không chỉ phép thử đơn vị.
