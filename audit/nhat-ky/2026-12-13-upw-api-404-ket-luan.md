# 13/12/2026 — Unpaywall: API trả 404 («không có DOI») chưa được tính là kết luận ⇒ 8/13 PMID dòng ① kẹt ngoài làn Chrome

**Hiện tượng.** Sau PR #760, dòng ① của `lan_chrome.py hang-cho` vẫn còn 13 PMID «chưa hỏi kết nối máy». Chạy lại gom hai lượt liền (19:15 do Claude, 19:40 do bác sĩ tự chạy) cùng kết quả: 9 PMID in «HTTPError — chưa lấy được, lần sau thử lại» không kèm mã. Đo trực tiếp: 8 PMID nhận **HTTP 404 từ chính `api.unpaywall.org/v2/<doi>`** (DOI 10.19540 CNKI · 10.3760 Chin Med J · 10.26355 Eur Rev Med Pharmacol Sci · 10.23785 Praxis · 10.15036 Arerugi); PMID 41930660 trả 200, chỉ kho `hdl.handle.net` không tới được (lỗi tạm đúng).

**Nguyên nhân gốc.** PR #760 chỉ phân loại lỗi ở bước TẢI VỊ TRÍ OA; lời gọi API Unpaywall nằm trong khối `except Exception` chung ⇒ 404 của API («Unpaywall không biết DOI này» — câu trả lời dứt khoát về BÀI) bị xếp như lỗi mạng tạm ⇒ sổ `upw-da-thu.txt` không bao giờ ghi ⇒ cổng `ket_noi_may` giữ bài ngoài làn mãi, trái lời bác sĩ «làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn và toàn văn».

**Sửa tại nguồn.** `upw_khong_co_doi(exc)`: chỉ HTTP 404 ở API ⇒ kết luận `khong_co_trong_upw` (ghi sổ, không hỏi lại 30 ngày). Mã 4xx KHÁC ở API (422 email/định dạng yêu cầu, 429) nói về YÊU CẦU của máy, không về bài ⇒ vẫn ném ra nhánh lỗi tạm; 5xx cũng vậy.

**Phòng tái diễn.** 7 test mới trong `tools/test_lan_chrome_ket_noi_may_truoc_20261213.py` (404 → `khong_co_trong_upw`; 422/429/500/503 → không ghi, in «lần sau thử lại»; phân loại hàm; trọn vòng 404 ⇒ cổng cho vào làn Chrome); kiểm đột biến 4/4 (404→410 · bỏ ghi sổ · mọi 4xx là kết luận · 404 vẫn ném). 1072 test gom/Unpaywall/làn Chrome xanh.

**Bài học.** Phân loại «dứt khoát vs tạm» phải áp cho MỌI lời gọi mạng trong một tầng, không chỉ lời gọi vừa gây sự cố; khi vá lỗi phân loại ở một bước, rà các bước gọi mạng cùng khối `except` chung.
