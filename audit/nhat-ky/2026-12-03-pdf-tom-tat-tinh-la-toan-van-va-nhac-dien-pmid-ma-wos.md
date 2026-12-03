# 03/12/2026 — EndNote: PDF tóm tắt tiếng Việt bị tính là «có toàn văn» (xanh giả); bộ đối chiếu nhắc «điền PMID» mãi cho bản ghi mang mã Web of Science

**Phát hiện:** bác sĩ giao «Việc kết nối Endnote và Obsidian tiếp tục nâng cấp tốt nhất giúp tôi». Trước khi xây lối mở toàn văn
từ vault, tôi đo bảng `file_res` của `sdb.eni` (đọc chế độ ro) và thấy EndNote lưu HAI kiểu tệp đính kèm:
- `file_type 1`: tệp CHÉP vào thư viện, đường dẫn TƯƠNG ĐỐI trong `<thư viện>.Data/PDF/` (vd «9972781639/PMID-10023943.pdf»);
- `file_type 2`: tệp LIÊN KẾT, đường dẫn TUYỆT ĐỐI. Bản tóm tắt tiếng Việt `…/EndNote/TomTatChungCu/PMID-n_TomTatChungCu.pdf` gắn THAY
  liên kết Word theo §6.2 thuộc kiểu này.

**Hai lỗi (đo 03/12/2026):**
1. **Xanh giả toàn văn.** `endnote_suc_khoe.tra_dinh_danh` trả `so_tep = COUNT(file_res)`, và `doi_chieu_ba_noi` coi `so_tep > 0` là
   «có toàn văn». Một bản ghi chỉ có PDF tóm tắt, hay tệp đã mất trên đĩa, vì thế báo «đồng bộ». Đo lại theo luật mới (chỉ tệp toàn văn
   CÒN trên đĩa): 310/311 nguồn Áp dụng có toàn văn, 298 có PDF tóm tắt, 0 tệp mất. Trạng thái tổng không đổi (lần này chưa có bản ghi
   nào CHỈ có PDF tóm tắt), nhưng luật cũ không phân biệt được trường hợp đó.
2. **Nhắc việc không bao giờ đóng.** `in_bang` coi mọi nguồn «chỉ khớp qua DOI» là việc «xét điền PMID». Trong 5 nguồn như vậy có 3 bản
   ghi mang mã Web of Science ở Accession Number. `dien_pmid_endnote.py` (#589) KHÔNG BAO GIỜ ghi đè ô có mã, nên lời nhắc lặp vô hạn.
   Thực tế chỉ rec 6499 (C1a, PMID 39944421) có ô trống.

**Nguyên nhân gốc:** cảm biến chỉ đếm tệp, không trả đường dẫn hay Accession Number, nên tầng trên không có dữ kiện để phân biệt.
Lỗi 1 là «con số của TẬP HỢP được đọc như của MỘT phần tử» (§0.2). Lỗi 2: luật của công cụ ghi (chỉ ô trống) không được dạy lại cho
tầng nhắc việc («thêm luật ở cổng thì dạy agent cùng lúc»).

**Cách vá (PR mở toàn văn EndNote từ Obsidian):**
- Cảm biến trả `tep` (theo `file_pos`) và `acc`. `doi_chieu_ba_noi.kiem_tep_tren_dia` tách `tep` (toàn văn còn trên đĩa), `tom_tat_pdf`
  (đuôi `_TomTatChungCu`) và `tep_mat`. Tên tương đối có `..`/ổ đĩa/thành phần rỗng thì không ghép.
- `can_dien_pmid` chỉ đúng khi ô Accession Number TRỐNG. Mã khác in MỘT dòng thông tin, không chỉ lệnh. Ảnh chụp cũ không có khoá `acc`
  ⇒ vẫn là việc (tương thích ngược, không im). Hòm việc thêm 🛎 «điền PMID» chỉ cho ô trống; ảnh cũ thì im.
- Vault: hồ sơ nguồn «Áp dụng» có dòng «Mở nhanh» (liên kết `file://` tới toàn văn, PDF tóm tắt tiếng Việt, số bản ghi EndNote). Ghi chú
  đề tài có cột EndNote theo từng TLTK. Không chép PDF vào vault, không in giờ đo (chạy lại 0 tệp đổi).

**Kiểm hồi quy:** `tools/test_mo_toan_van_endnote_20261203.py` (61 test). Đột biến bắt 55/55 trên 5 tệp
(`endnote_suc_khoe`, `doi_chieu_ba_noi`, `obsidian_dong_bo`, `xuat_obsidian`, `obsidian_nghien_cuu`) và 6/6 ở giác quan hòm việc.
Hai đột biến lọt ở lượt đầu là điều kiện THỪA (đột biến tương đương), đã gọn mã thay vì giữ dòng không chốt nào đo được.
Ma trận KN gắn chốt mới vào KN-02, KN-06, KN-07, KN-10, KN-11.
