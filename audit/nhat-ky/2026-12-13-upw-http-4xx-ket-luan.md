# 13/12/2026 — Unpaywall: HTTP 4xx dứt khoát chưa được tính là kết luận ⇒ 54/58 PMID kẹt ngoài làn Chrome

**Hiện tượng.** Sau PR #757 (cổng «kết nối máy trước» làn Chrome), gom OA 424 PMID hàng chờ ghi sổ `upw-da-thu.txt` 366 kết luận; 58 PMID không có kết luận nào. Đo nhật ký lượt gom: 45 chỉ vướng HTTPError, 9 HTTPError + từ chối nội dung, 3 URLError, 1 HTTPError + URLError (sciencedirect 12, hdl.handle.net 5, resmedjournal 4, findresearcher.sdu.dk 4).

**Nguyên nhân gốc.** `tang_unpaywall` coi MỌI ngoại lệ khi tải vị trí OA là lỗi tạm (`co_loi`) ⇒ không ghi sổ ⇒ cổng `ket_noi_may` không bao giờ thấy «Unpaywall đã hỏi» ⇒ PMID không bao giờ vào làn Chrome, dù máy chủ đã TỪ CHỐI MÁY dứt khoát (403/404/410/451). Trái lời bác sĩ: «làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn và toàn văn» — 4xx dứt khoát chính là «không thể».

**Sửa tại nguồn.** `tu_choi_http_dut_khoat(exc)`: 4xx trừ `HTTP_TAM = {408, 425, 429}` ⇒ kết luận `http_4xx` (thử vị trí kế, hết vị trí thì ghi sổ); 5xx, 408/425/429, URLError, hết giờ vẫn là TẠM (không ghi, lượt sau hỏi lại). Có bất kỳ lỗi tạm nào ở cùng PMID ⇒ không ghi (chiều an toàn: hỏi lại thay vì đẩy sớm sang Chrome).

**Phòng tái diễn.** 8 test mới trong `tools/test_lan_chrome_ket_noi_may_truoc_20261213.py` (phân loại mã; 403 → `http_4xx`; 404 + từ chối nội dung → `http_4xx`; 503/429/403+502 → không ghi; trọn vòng 4xx ⇒ cổng cho vào làn Chrome); kiểm đột biến 4/4 (4xx coi là tạm · 429 coi là dứt khoát · 5xx coi là dứt khoát · bỏ nhãn).
