# 14/12/2026 — Khoá Cochrane của làn Chrome: lọt bài tường phí «Unlock the full», báo nhầm khoá vì «get access» trong văn xuôi

- **Phát hiện (phiên làn Chrome 20261214-172156):**
  - (a) PMID 42677885 (CD004152.pub5, 2026) chỉ hiện tóm tắt + «Unlock the full…» (IP hiện tại không có quyền), thân
    `article` dài 12 959 ký tự > `min` 12 000 và không chứa cụm khoá nào ⇒ bộ lưu sẽ coi là đọc được. Bắt bằng mắt trước khi bấm tải;
    đã ghi «không có quyền đọc» 90 ngày.
  - (b) PMID 33662147 (CD013498.pub2, 233 851 ký tự thân bài, đọc được) bị báo «khoá trong thân bài: get access» vì câu văn xuôi
    «we did not get access to the full CSR» — cùng kiểu lỗi với «purchase» (13/12, PMID 37702300).
- **Nguyên nhân gốc:** khoá Cochrane khớp chữ trần «Get access» ở bất kỳ đâu trong thân bài (cờ `i`), và thiếu cụm tường phí kiểu mới
  «Unlock the full».
- **Vá:** `tools/lan_chrome/cau_hinh.json` → `nxb.cochrane_library.khoa`: thêm `Unlock the full`; «Get access» chỉ khớp khi đứng
  riêng một dòng (nút) — cùng khuôn với «Purchase». Ghi chú cấu hình ghi số đo.
- **Kiểm hồi quy:** `tools/test_lan_chrome_dau_tai_khoan_20261110.py::test_cochrane_purchase_chi_khop_tu_rieng` thêm 5 ca (2 câu văn
  xuôi «get access» ⇒ không khoá; nút «Get access» riêng dòng ⇒ khoá; «Unlock the full review» ⇒ khoá). Đột biến (python -B):
  trả khoá bản cũ ⇒ 3 đỏ; bỏ «Unlock the full» ⇒ 1 đỏ; bỏ nhánh «Get access» riêng dòng ⇒ đỏ đúng ca nút; phục hồi ⇒ 17/17 xanh.
- **Việc sau gộp:** chạy lại làn Chrome cho PMID 33662147 ở phiên kế (phiên 14/12 đã đủ 20 bài Cochrane).
