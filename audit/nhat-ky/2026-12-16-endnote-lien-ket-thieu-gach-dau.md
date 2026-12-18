# 16/12/2026 — Liên kết tuyệt đối EndNote lưu thiếu «/» đầu ⇒ đối chiếu ba nơi báo mất tệp oan

**Hiện tượng:** `doi_chieu_ba_noi.py` báo «⚠ tệp đính kèm EndNote KHÔNG còn trên đĩa» cho 5 nguồn Áp dụng (PMID 41358882 · 41358894 · 41358900 · 41529914 · 42242835) ngay sau khi gắn PDF tóm tắt tiếng Việt; vault Obsidian mất dòng «🇻🇳 Tóm tắt tiếng Việt (PDF)» của 5 nguồn đó.

**Đo:** cả hai tệp (toàn văn `internal-pdf://…` và tóm tắt `…_TomTatChungCu.pdf`) đều CÒN trên đĩa. Trong `sdb.eni`, `file_res` của 5 liên kết (`file_type` 2) mang «Users/nguyenluan/…» — thiếu «/» đầu; 431 liên kết tóm tắt khác mang «/Users/…». AppleScript `File Attachments` (chỉ đọc) trả CẢ HAI kiểu là «file://localhost/Users/…» ⇒ EndNote mở được, lỗi chỉ ở cảm biến.

**Nguyên nhân gốc:** `endnote_suc_khoe.tra_dinh_danh` và `endnote_trung_lap.doc_tep_dinh_kem` đọc `file_path` nguyên văn, bỏ qua `file_type`; `doi_chieu_ba_noi.duong_tep` coi đường dẫn không «/» là tương đối và ghép vào `.Data/PDF/`.

**Khắc phục:** `endnote_suc_khoe.duong_dan_file_res(file_path, file_type)` — liên kết (`file_type` 2) không bắt đầu bằng «/», ổ đĩa Windows hay UNC ⇒ thêm «/»; `sql_tep_dinh_kem` đọc `file_type` (thư viện thiếu cột ⇒ NULL, giữ nguyên văn). Hai cảm biến dùng chung luật. Chốt `tools/test_endnote_lien_ket_thieu_gach_20261216.py` (9 test; đột biến 7/7 bắt).

**Phòng tái diễn:** không đoán kiểu lưu của EndNote theo dấu «/» — luôn đọc kèm `file_type`.
