# 16/12/2026 — Vault Obsidian trình bày khó tiếp cận, không theo chuẩn khoa học

**Bác sĩ (kèm ảnh trang «Chuyên khoa · Khớp»):** «Với cách trình bày vấn đề ,chứng cứ như vậy thật sự rất khó để tiếp cận và không
đúng chuẩn khoa học;Hãy kiểm tra và chỉnh sửa lại tốt nhất cho tôi» · «Rà soát lại toàn bộ các vấn đề trình bày trong Obsidian đảm
bảo cho việc tiếp cận chứng cứ một cách dễ dàng và khoa học nhất» · «Việc hoàn thiện này phải cập nhật bàn giao vào hệ thống».

## Số đo trước khi sửa (vault thật, mã cũ, 16/12/2026)
- Liên kết chủ đề hiện MÃ slug («HoiChungDauVungPhucHop_CRPS_20261216»): 14.115 ô ở «04 Bằng chứng», 3.063 ở trang chuyên khoa,
  1.727 ở «03 Chủ đề», hàng trăm ở trang chỉ mục.
- Chữ bị cắt giữa từ («chu…», «m…»): trang chuyên khoa 1.467, «03 Chủ đề» 1.880, «04 Bằng chứng» 956.
- Dòng bảng ≥ 7 cột: trang chuyên khoa 1.418; ô mang chuỗi mã biểu tượng đếm số («📚 7 · ✅ 2 · 🕳 3») phải tra chú giải: 622.
- Thuật ngữ vận hành trong chữ cho người đọc: «phiếu tháng», «trục», «lượt», «theo luật», «hạng toàn kho», «(gắn)».
- Nguồn gốc vấn đề con trong trang chuyên khoa: khoảng trống gắn 808 · chung nguồn 371 · CHỈ qua một tài liệu 104 (8%);
  khuyến cáo 237 · 261 · 70 (12%). Mục chỉ-qua-một-tài-liệu thường vẫn liên quan lâm sàng ⇒ GIỮ, gắn nhãn, xếp sau.

## Nguyên nhân gốc
Mỗi bộ sinh `obsidian_*` tự viết chữ hiển thị: in thẳng slug làm chữ liên kết, cắt `t[:n]`, nén thông tin bằng mã biểu tượng để
bảng vừa nhiều cột, dùng từ vận hành của máy. Không có MỘT chỗ chuẩn cho chữ hiển thị như §6.7 đã làm cho chữ hoa/ngày.

## Cách vá
- `xuat_obsidian.ten_hien_chu_de` + `gan_ten_lien_ket` ở cửa ra cuối `dung_ban_sao`: mọi liên kết chủ đề mang tên đọc được
  (bản cũ kèm «(bản dd/mm/yyyy)»), đích giữ nguyên; luỹ đẳng; không đụng YAML/khối mã/mã nội dòng/nhúng; thoát `\|` trong bảng.
- `_cat_tu` một luật, đồng nhất ở 8 mô-đun (cắt ở khoảng trắng).
- Trang chuyên khoa (`obsidian_chuyen_khoa.py`) viết lại phần trình bày: tóm tắt · mục đánh số · Bảng 1 vấn đề (liên kết khối) ·
  Bảng 2 khuyến cáo áp dụng được · Bảng 3 khoảng trống ưu tiên (lý do bằng lời + mức chứng cứ) · Hình 1 · chi tiết từng vấn đề ·
  vấn đề gợi ý · «Phương pháp và định nghĩa» (GRADE — Guyatt 2008, PMID 18436948; khung khoảng trống — Robinson 2011,
  PMID 21937195; hai PMID tra PubMed 16/12/2026). Mô hình nối nhóm↔chủ đề KHÔNG đổi.
- Lớp khoảng trống (`obsidian_khoang_trong.py`): lý do bằng lời (`chu_loai`), bảng ≤ 7 cột, ma trận tiêu đề bằng chữ.
- `PHIEN_BAN_KHUON` 5 → 6 (ép sinh lại toàn vault).

## Kiểm hồi quy
`tools/test_obsidian_trinh_bay_khoa_hoc_20261216.py` (23 test; đột biến 18/18 bắt, phục hồi xanh); bộ test Obsidian cũ cập nhật
khẳng định theo bố cục mới (kiểm ĐÍCH liên kết qua `_tran`, tên hiển thị có chốt riêng). Không đổi `decision`/`gradeLevel`/nội dung.
