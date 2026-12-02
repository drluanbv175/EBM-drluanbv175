# 03/12/2026 — Đối chiếu ba nơi báo TLTK 36 của C1a «chưa có trong EndNote» oan (bản ghi chỉ mang DOI)

**Phát hiện:** sau khi gộp PR #581, `doi_chieu_ba_noi.py --ghi` báo C1a «57 TLTK · có trong EndNote 55 · thiếu 2»
(DOI 10.1111/j.1467-9868.2007.00593.x và PMID 39944421). Chạy khô `nap_endnote_de_tai.py --study hai-long-benh-nhan-C1a-BVQY175`
trên cùng thư viện lại báo «đã có 56 · sẽ nhập 1». Hai công cụ đếm cùng một danh mục ra hai số khác nhau ⇒ một bên sai.

**Đo:** tra thẳng cơ sở dữ liệu EndNote (chỉ đọc): PMID 39944421 không khớp bản ghi nào; DOI 10.7759/cureus.77345 (cùng TLTK 36,
Mahajan 2025, Cureus) khớp bản ghi 6499, còn sống, có 1 tệp đính kèm. Bản ghi mang DOI nhưng Accession Number để trống.
DOI 10.1111/j.1467-9868.2007.00593.x (TLTK 25) không có bản ghi nào ⇒ thiếu thật.

**Nguyên nhân gốc:** `doi_chieu_ba_noi.doc_de_tai` rút mỗi TLTK về MỘT định danh (PMID, hoặc DOI khi không có PMID) rồi chỉ tra định
danh đó. Trong khi đó, `nap_endnote_de_tai.ma_ban_ghi` khớp PMID rồi mới tới DOI. TLTK mang cả hai định danh mà bản ghi EndNote chỉ có
DOI ⇒ bộ đối chiếu báo «thiếu» (đỏ giả), công cụ nạp coi là đã có. Lỗi lộ ra khi PR #581 đổi nguồn danh mục C1a sang đề cương nộp:
đề cương ghi cả PMID lẫn DOI cho nhiều TLTK, còn `study_meta.pmids` cũ chỉ có PMID.
Cùng mẫu hình ở vault: `xuat_obsidian.lap_tra` và `trich_theo_hub` dùng một khoá hub (PMID nếu có). Đo 03/12: 0 TLTK của hai đề tài rơi
vào trường hợp «hồ sơ chỉ có khoá DOI», nên vault chưa sai số nào, nhưng cùng lỗ hổng.

**ĐÍNH CHÍNH** cho nhật ký `2026-12-03-doi-chieu-tltk-de-tai-bao-0-xanh-gia.md` (không sửa tệp cũ): con số «C1a 55/57, 2 chưa có» là
sai. Đúng là **56/57, thiếu 1** (TLTK 25, DOI 10.1111/j.1467-9868.2007.00593.x). PMID 39944421 nằm trong EndNote qua DOI, ở bản ghi
thiếu PMID.

**Cách vá:**
- `doi_chieu_ba_noi.doc_de_tai` giữ `bi_danh` = {định danh chính: [DOI phụ]}. Hàm thuần `ids_can_tra` đưa cả định danh phụ vào lượt
  tra EndNote. `phan_loai_de_tai` tính TLTK là có khi BẤT KỲ định danh nào khớp bản ghi còn sống, cùng luật `ma_ban_ghi`. Khớp qua định
  danh phụ thì NÓI RA (`khop_dinh_danh_phu`, dòng «có trong EndNote qua DOI, bản ghi thiếu PMID ở Accession Number»), không im lặng.
- `xuat_obsidian.lap_tra`: không có hồ sơ khoá PMID thì thử khoá DOI (khoá PMID vẫn thắng). `trich_theo_hub` ghi cả khoá DOI phụ để
  hồ sơ chỉ có khoá DOI vẫn nhận liên kết ngược tới đề tài.

**Kiểm hồi quy:** `tools/test_doi_chieu_ba_noi_20261202.py` thêm 6 test (143), `tools/test_obsidian_nghien_cuu_20261202.py` thêm 2 (68).
Kiểm đột biến 14/14 bắt trên `doi_chieu_ba_noi` và `xuat_obsidian`, phục hồi xanh. Kiểm đột biến lộ thêm một dòng lọc `bi_danh` rỗng là
mã chết (không bao giờ có giá trị rỗng) ⇒ đã xoá dòng đó, không nới test. KN-02 thêm hai chốt (EndNote, Obsidian). Đo lại trên thư viện
thật bằng mã mới: C1a 56/57, thiếu TLTK 25, khớp phụ 39944421; BTM 62/62, khớp với `nap_endnote_de_tai.py`.

**Bài học:** hai công cụ cùng đếm «TLTK có trong EndNote» phải dùng cùng LUẬT KHỚP, không chỉ cùng danh mục. Rút một đối tượng nhiều
định danh về một khoá là mất thông tin. Khi hai phép đo cùng một tập hợp lệch nhau, tra thẳng nguồn trước khi tin bên nào.
