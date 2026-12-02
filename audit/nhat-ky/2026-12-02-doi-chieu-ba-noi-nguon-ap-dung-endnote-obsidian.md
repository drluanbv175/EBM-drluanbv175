# 02/12/2026 — Không giác quan nào so «nguồn của mục Áp dụng» với EndNote/Obsidian: thêm đối chiếu ba nơi

**Lời bác sĩ (nguyên văn).** «Kết nối sao thể hiện đồng bộ các trích dẫn áp dụng trong thực hành lâm sàng trong Endnote giúp tôi một cách tốt nhất;Xây dựng cơ chế đồng bộ tự động giữa hệ thống nghiên cứu y khoa và cập nhật chứng cứ với Endnote và Obsidian.»

**Đo.** Đường GHI đã đủ: bước ⑧ nạp EndNote, bước ⑩ làm mới Obsidian, `gan_tag_endnote.py` gắn thẻ ★ (289 bản ghi, thiếu 0). Nhưng không công cụ nào hỏi ngược «nguồn chính của mục Áp dụng trong dashboard hiện hành có THẬT trong EndNote không». Đo trên dữ liệu thật: 311 nguồn Áp dụng ở bản hiện hành · 307 có bản ghi · 4 chưa có (PMID 29368949, 35687369, 38033089, 39255973) · 1 có bản ghi nhưng chưa có toàn văn (28450343) · hồ sơ Obsidian 311/311 · đề tài BTM 63/63 tài liệu tham khảo, C1a 0.

**Nguyên nhân gốc.** Hệ chỉ có giác quan canh SỨC KHOẺ thư viện (`giac_quan_endnote`) và THẺ ★ (`giac_quan_gan_tag_endnote`), không có giác quan canh QUAN HỆ giữa các nơi; một nguồn không lấy được metadata chỉ in «KHÔNG nhập bản ghi đó» rồi rơi im lặng. Lần đo đầu còn đếm thừa vì `tang_uu_tien` lùi về bản cũ khi chỉ còn bản cũ (324 thay vì 311; «thiếu» 6 thay vì 4).

**Đã làm.** `tools/doi_chieu_ba_noi.py` (CHỈ ĐỌC; ảnh chụp `state/doi-chieu-ba-noi.json` ngoài git; khoá nền ngoài OneDrive); giác quan `giac_quan_doi_chieu_ba_noi` nối vào `tu_de_xuat_viec.main()` (rút bài ⇒ 👤 ưu tiên 0; thiếu EndNote ⇒ 🛎 chạy khô nạp theo từng dashboard; thùng rác ⇒ 👤; ảnh cũ ≥ 48 giờ ⇒ 🛎); mục làm mới nền ở `tu_sua_chua.VIEC_MAY` (không chạy ở Cloud). Mọi việc GHI vào EndNote vẫn qua công cụ có cổng, chạy khô, chỉ phiên có người (KN-04/KN-08) — công cụ này chỉ xếp việc.

**Chốt.** `tools/test_doi_chieu_ba_noi_20261202.py` 133 test (lõi phân loại · bộ đọc bằng đồ giả · ảnh chụp/khoá/CLI · giác quan + dây nối `main()`/`tu_sua_chua` · hợp đồng chỉ-đọc quét AST); đột biến **67/67** bắt, phục hồi xanh (lần đầu 61/65: bốn ca lọt — chuỗi đột biến sai, so sánh chỉ-metadata, khẳng định dòng «Hệ chứng cứ» bị dòng EndNote che, phòng thủ tầng hai ở giác quan — đã siết test); 1585 test liên quan đạt.

**Bẫy.**
(a) Worktree/CI không có `EBM-Dashboards` ⇒ «0 nguồn Áp dụng, 0/0 đồng bộ» là XANH GIẢ — công cụ báo «KHÔNG ĐO ĐƯỢC» và không ghi đè ảnh đo được bằng ảnh trống.
(b) Luật ★ xét cả chuỗi bản của chủ đề: truyền cho `dat_ap_dung_tin_cay` đủ ngữ cảnh, không cắt còn bản hiện hành.
(c) 22 nguồn Áp dụng không đạt ★ là KẾT QUẢ luật đã duyệt, không phải lỗi; muốn thẻ riêng cho nhóm này là quyết định của bác sĩ.
(d) Trong zsh, `$files` chứa nhiều đường dẫn không tách từ — dùng `xargs`; lệnh nền không giữ `cd`.
