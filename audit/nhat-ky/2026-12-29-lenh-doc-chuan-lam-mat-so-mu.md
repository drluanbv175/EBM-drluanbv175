# 29/12/2026 — Lệnh đọc nguồn chuẩn của tác vụ tuần làm mất số mũ (BH215)

**Triệu chứng.** BH215 đỏ, nêu tên `tools/bao_tri_he_nghien_cuu.py`: lệnh `doc-chuan` rút chữ PDF bằng `extract_text()`, nên «10⁹/L» thành «109/L».

**Nguyên nhân gốc.** Lệnh này được thêm ngày 28/12/2026 (PR gốc 1021), đọc PDF trong một tiến trình con chạy `-I`, không thấy thư mục `tools/` nên không dùng bộ đọc chung `so_mu.py`.
Nhánh đọc trang web trong cùng hàm cũng bỏ thẳng thẻ `<sup>`; chốt không thấy chỗ này vì chỉ dò `extract_text(` và `itertext(`. Hậu quả riêng của lệnh này: năm dính số chú thích
(«2019³» thành «20193») thì mẫu tìm năm bỏ sót đúng dòng nói phiên bản.

**Vá.** Tiến trình con nhận đường dẫn `tools/` qua tham số, thêm vào cuối `sys.path`, rồi đọc bằng `so_mu.chu_trang`. Trang web đi qua `so_mu.doi_sup_html`. Mẫu tìm năm dò trên chữ
đã bỏ số chú thích.

**Kiểm.** Hai phép thử mới đi trọn đường thật, một bằng PDF dựng tại chỗ có số in nhỏ nhô lên, một bằng trang web có `<sup>`; bốn lỗi cài đều bị bắt. So bản cũ với bản mới trên 24
PDF thật ở máy (bốn trang đầu mỗi tệp): không mất chữ nào, ký tự mũ từ 5 lên 660, số dòng mang phiên bản hay năm giữ nguyên 318, thời gian đọc một tệp từ 0,30 lên 0,36 giây. Số đo
là ảnh chụp ngày 29/12/2026. Cần bác sĩ kiểm chứng.
