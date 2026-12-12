# 12/12/2026 — Định danh ổn định + hồ sơ vault cho TLTK không có PMID/DOI (nhóm F)

**Lời bác sĩ (nguyên văn):** «Làm cả A đến F» (12/12/2026 08:46). Nguồn đề xuất: phiên cloud rà cổng kết nối 12/12.

## Vấn đề (đo 12/12/2026, chỉ đọc)
- Nhật ký 05/12 (`2026-12-05-ket-noi-endnote-obsidian-hoan-thien.md`, «Giới hạn còn lại») tự khai: hồ sơ TLTK chỉ nối được tài
  liệu có PMID/DOI; sách, văn bản quy phạm chỉ được ĐẾM ở trang đề tài («Ngoài ra N tài liệu…»), không có hồ sơ, không nối hai chiều.
- Đo trên đề cương nộp thật: C1a 59 TLTK, trong đó 3 không định danh (Quyết định 56/QĐ-BYT năm 2024, Quyết định 3869/QĐ-BYT năm 2019,
  sách WHO Lwanga & Lemeshow 1991 không ghi ISBN); BTM 62/62 có định danh.

## Cách vá (`tools/obsidian_nghien_cuu.py`, không đổi `xuat_obsidian.py`)
- `doc_danh_muc_tltk` giữ thêm danh sách TLTK không định danh (`ds_khong_dinh_danh`: số [n] + nguyên văn); số đếm
  `khong_dinh_danh` và danh mục có định danh KHÔNG đổi.
- `khoa_on_dinh_kdd(nguyen_van)` — khoá tất định, ưu tiên: `isbn:<ISBN-13>` (ISBN-10 đổi sang 13, sai số kiểm tra ⇒ bỏ) ·
  `vb:<số hiệu (năm)>` (số hiệu không mang năm như «56/QĐ-BYT» lặp lại mỗi năm ⇒ lấy năm ở «ngày dd/mm/yyyy»/«năm yyyy» ngay sau;
  không thấy năm ⇒ KHÔNG dùng khoá VB để tránh gộp nhầm) · `url:<băm 12>` (scheme/host chữ thường) · `tl:<băm 12 của nguyên văn
  chuẩn hoá>` (NFC, chữ thường, chỉ giữ chữ-số — đổi dấu câu/khoảng trắng không đổi khoá, đổi CHỮ thì đổi khoá).
  Khoá `tl:` là phần MỞ RỘNG so với đề xuất (isbn/vb/url): không có nó thì sách WHO của C1a — không ISBN, không URL — vẫn không có hồ sơ.
- `gom_ho_so_kdd` + `render_ho_so_kdd`: hồ sơ `02 Nghiên cứu/Tài liệu tham khảo/TLTK · <LOẠI> <giá trị>.md` (CÙNG thư mục và tiền tố
  với hồ sơ PMID/DOI sẵn có, để tên duy nhất và một nơi tra); hai đề tài trích cùng văn bản ⇒ một hồ sơ. Hồ sơ chỉ chép nguyên văn
  mô tả thư mục của chính đề cương; ⚪ «CHƯA kiểm rút bài / hiệu lực theo định danh được» — không bao giờ «chưa bị rút»/«còn hiệu lực».
- Trang đề tài (cờ bật): bảng «Tài liệu không có PMID/DOI (n)» [n] · tài liệu · [[hồ sơ]] thay câu đếm; tiêu đề «Tài liệu tham
  khảo của đề tài (N)» và `so_tltk` KHÔNG đổi. Hồ sơ nối ngược về trang đề tài.

## Cờ — TẮT mặc định
`EBM_TLTK_KHONG_DINH_DANH` = `bat`/`1` · `tat`/`0`; giá trị lạ ⇒ tắt + lời báo. Biến môi trường vắng ⇒ đọc khoá
`"tltk_khong_dinh_danh": true` (đúng kiểu boolean) trong `~/.ebm-obsidian-vault.json`: lượt nền launchd (`vn.drluan.ebm-canh-dia`)
KHÔNG thấy biến môi trường của shell — nếu chỉ có biến môi trường, lượt nền sẽ gỡ hồ sơ mà lượt chạy tay vừa sinh. Bật bền vững
cần lời bác sĩ ghi vào lời khai vault (thẩm quyền của bác sĩ).

## Kiểm
- `tools/test_tltk_khong_dinh_danh_20261212.py` — 8 test: khoá theo loại/ưu tiên (cùng số khác năm ⇒ khác khoá; ISBN-10 = ISBN-13;
  ISBN sai số kiểm ⇒ không dùng; URL không phân biệt hoa host; số hiệu không năm ⇒ không VB); khoá `tl:` ổn định với dấu cách/hoa
  thường; cờ (mặc định tắt, biến môi trường thắng lời khai, chuỗi "true" không phải true); tắt cờ ⇒ lớp y hệt bản cũ; bật cờ ⇒ 3
  hồ sơ, nối hai chiều, hồ sơ PMID/DOI + chỉ mục y hệt, số TLTK không đổi; hai đề tài một hồ sơ, tất định; tích hợp ghi vault:
  bật ⇒ tệp vào manifest, chạy lại 0 đổi (KN-11), tắt ⇒ manifest gỡ đúng các tệp đã sinh.
- Kiểm đột biến 24/24 (lần đầu 22/24: ISBN-10 bỏ số kiểm lọt ⇒ thêm ca thật; một đột biến trùng chuỗi ⇒ sửa phép đột biến).
- Bộ Obsidian/đối chiếu cũ: 884 passed. `python3 tools/nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅ · 0 🔴 · 146 chốt · 160 passed.
- 6 chốt thêm vào KN-11·obsidian (bánh cóc chỉ thêm).
- Đo dữ liệu thật (chỉ đọc): C1a 3/3 TLTK không định danh có khoá — `vb:56/QĐ-BYT (2024)`, `vb:3869/QĐ-BYT (2019)`, `tl:9f806e719bb0`.

## Hoàn tác
Cờ tắt (mặc định) ⇒ không sinh gì; đang bật thì tắt rồi chạy `python3 tools/xuat_obsidian.py --ap-dung` ⇒ manifest gỡ các hồ sơ đã
sinh (sửa tay được lưu `_ban-sua-tay/` như mọi tệp sinh). Hoặc revert commit.

## Giới hạn còn lại
- Khoá `tl:` đổi khi chữ của TLTK trong đề cương đổi ⇒ hồ sơ cũ bị gỡ, hồ sơ mới sinh (không mất dữ liệu của bác sĩ).
- Chưa nối bản ghi EndNote của TLTK không định danh (biên nhận `ENDNOTE_TLTK_<mã>.json → khong_dinh_danh.ids` đã có recNum) vào hồ sơ.
