# 03/12/2026 — Đối chiếu ba nơi báo đề tài C1a «0 TLTK · thiếu 0» (xanh giả); vault chỉ thấy 9/60 TLTK

**Phát hiện:** ngay sau khi gộp PR #577, lượt `python3 tools/doi_chieu_ba_noi.py --ghi` trên cây chính in
«Đề tài hai-long-benh-nhan-C1a-BVQY175: 0 TLTK · có trong EndNote 0 · thùng rác 0 · thiếu 0», và trang vault
`01 Chỉ mục/Đồng bộ ba nơi.md` hiện hàng «| C1a | 0 | 0 | 0 | 0 |». Trông như đã đồng bộ đủ, trong khi C1a có danh mục 60 TLTK.

**Nguyên nhân gốc (hai lớp):**
1. `doi_chieu_ba_noi.doc_de_tai` gọi `NC.doc_tham_khao(<thư mục>, None)`: truyền `meta=None` nên đường lùi `study_meta.pmids`
   không bao giờ chạy, và bỏ qua `_loi` (nguồn rỗng). Không đọc được ⇒ in thành «0 TLTK · thiếu 0» thay vì «không đo được».
2. `obsidian_nghien_cuu.doc_tham_khao` chỉ đọc `DANH_MUC_TRICH_DAN_<mã>.json` rồi `study_meta.pmids`. C1a không có DANH_MUC
   ⇒ lớp «Nghiên cứu» của vault chỉ thấy 9 PMID của `study_meta`. Trong khi đó, danh mục THẬT đã nộp là mục «TÀI LIỆU THAM KHẢO» của
   `DE_CUONG_NOP_HOI_DONG_<mã>.md` — cũng chính là danh mục `nap_endnote_de_tai.py` nạp vào EndNote. Hai nơi đọc hai danh sách khác nhau.

Đo 03/12/2026 (đề cương nộp): C1a 60 TLTK = 42 PMID · 15 chỉ DOI · 3 không định danh (sách, văn bản quy phạm); BTM 62 (DANH_MUC
63 — dư 1 mục T60 không có trong đề cương). Giác quan hòm việc còn gợi `nap_endnote_chu_de.py --de-tai`, lệnh đọc DANH_MUC mà C1a
không có.

**Hậu quả che giấu:** sau khi sửa, đo trên thư viện thật: C1a 55/57 TLTK có PMID/DOI nằm trong EndNote, **2 chưa có**
(DOI 10.1111/j.1467-9868.2007.00593.x và PMID 39944421 — chưa tìm thấy theo định danh); BTM 62/62.

**Cách vá:**
- `obsidian_nghien_cuu.doc_danh_muc_tltk`: một chỗ đọc chung, thứ tự ① mục TLTK của đề cương nộp, đọc bằng CHÍNH
  `nap_endnote_de_tai.doc_tltk` (nạp lười) → ② DANH_MUC_TRICH_DAN → ③ `study_meta.pmids` (`meta=None` ⇒ tự đọc). Đề cương có mà đọc
  hỏng hay mục rỗng ⇒ cảnh báo rồi mới lùi nguồn. TLTK không định danh được đếm riêng (`khong_dinh_danh`).
- `doi_chieu_ba_noi.doc_de_tai`: dùng chỗ đọc chung. Không đọc được ⇒ `do_duoc=False` + lý do; `phan_loai_de_tai` giữ số ở `None`.
  Mỗi hàng mang `nguon_danh_muc`, `khong_dinh_danh`, `lenh_nap` đúng công cụ (`lenh_nap_de_tai`: đề cương ⇒
  `nap_endnote_de_tai.py --study`; DANH_MUC ⇒ `nap_endnote_chu_de.py --de-tai`; khác ⇒ lệnh xem).
- Trang vault: «⚪ không đọc được danh mục» thay cho «0»; ghi nguồn danh mục, cảnh báo lùi nguồn, số TLTK không định danh và lệnh
  nạp khi có thiếu. Số đọc từ ảnh chụp đi qua `_so` (KN-09).
- Ghi chú đề tài trong vault: cảnh báo lùi nguồn và dòng «Ngoài ra N tài liệu không có PMID/DOI».
- Giác quan `giac_quan_doi_chieu_ba_noi`: 🛎 khi không đọc được danh mục; lệnh nạp lấy `lenh_nap` của ảnh chụp.

**Kiểm hồi quy:** `tools/test_obsidian_nghien_cuu_20261202.py` (+4), `tools/test_doi_chieu_ba_noi_20261202.py` (+4, có một test dùng
`obsidian_nghien_cuu` thật đọc đề cương giả), `tools/test_dong_bo_ba_noi_vault_20261202.py` (+3). Kiểm đột biến 26/26 bắt trên 4 tệp
(`obsidian_nghien_cuu`, `doi_chieu_ba_noi`, `obsidian_dong_bo`, `tu_de_xuat_viec`), phục hồi xanh.

**Bài học:** «0» trên một bảng đếm là KẾT LUẬN, không phải giá trị mặc định. Hàm trả `(dữ liệu, nguồn)` mà bên gọi vứt `nguồn`
thì mất luôn khả năng nói «không đo được». Hai công cụ cùng nói về «TLTK của đề tài» phải đọc cùng một bộ đọc.
