# 16/12/2026 — Làn Chrome đưa bác sĩ tới trang hiệp hội/máy chủ nền tảng bị từ chối: chuẩn hoá URL theo NXB của DOI (BH192)

**Hiện tượng (phiên uỷ quyền 20261216-063443 và 20261216-080326):** hàng chờ làn Chrome đã chạy hết, chỉ còn các NXB cấm AI.
Trong lúc chạy, hai lỗi định tuyến URL làm bác sĩ bấm Cloudflare VÔ ÍCH trên 8 trang hiệp hội:

1. **Elsevier qua doi.org/linkinghub tới trang HIỆP HỘI.** Ứng viên khoảng trống mang URL `https://doi.org/<DOI>`. Với DOI
   Elsevier (10.1016/…), doi.org → linkinghub → trang hiệp hội `…/retrieve/pii/<PII>` hoặc `…/article/<PII>/fulltext`. Các
   miền gặp: strokejournal.org, heartandlung.org, eu-focus.europeanurology.com, oarsijournal.com, dldjournalonline.com,
   arthroplastyjournal.org, www.jtcvs.org. Các miền này không có trong bảng miền Elsevier (`DIEU_KHOAN_NXB`) lẫn cấu hình làn
   (`tools/lan_chrome/cau_hinh.json`), nên `lan_chrome.py toan-van` trả mã 3 SAU KHI bác sĩ đã qua Cloudflare. Cùng bài mở trên
   `https://www.sciencedirect.com/science/article/pii/<PII gọn>` (bỏ gạch và ngoặc: `S0022-5223(24)00361-1` → `S0022522324003611`)
   đi cấu hình `sciencedirect` đã kiểm và lưu được: PMID 38878052, 39343691, 37394226, 40912974 (URL ghi trong dấu phiên của
   `EBM-Dashboards/toan_van_oa/PMID-*_CHR.html`).
2. **Wiley trên máy chủ nền tảng Atypon.** Phiếu toàn văn của dashboard ghi URL `dom-pubs.pericles-prod.literatumonline.com/doi/<DOI>`
   (đích DOI đăng ký ở doi.org), nằm ngoài miền Wiley. Bản `dom-pubs.onlinelibrary.wiley.com/doi/<DOI>` thuộc cấu hình `wiley`
   và lưu được: PMID 38922731, 32700442.

**Nguyên nhân gốc:** `lan_chrome.py` lấy URL ứng viên nguyên trạng từ phiếu hoặc từ `doi.org/<DOI>`, không có bước nào đưa URL
về nền tảng CHÍNH của NXB. Phép kiểm phạm vi (`phien_uy_quyen_chrome.pham_vi_trang`) chặn đúng: DOI chỉ cho biết NXB của bài,
không cho biết điều khoản của trang bên thứ ba. Vì vậy URL bị từ chối ở bước cuối, sau khi bác sĩ đã bấm xác minh.

**Cách vá (`tools/lan_chrome.py`):** thêm `chuan_hoa_url(url, doi)`, áp dụng ở `toan-van` (TRƯỚC `--kiem`), `nhan`, `hang-cho`
và `hang-cho --khoang-trong`. Hàm CHỈ đổi URL khi NXB nhận theo DOI khớp:
- **Elsevier:** trang hiện tại CHƯA có cấu hình làn đã kiểm, và rút được PII hợp lệ (đã kiểm số kiểm ISSN) từ đường dẫn URL hoặc
  từ DOI kiểu cũ ⇒ chuyển sang ScienceDirect. Trang hiệp hội đã có cấu hình (vd www.ajkd.org) được giữ nguyên. Nếu URL chưa mang
  PII (doi.org với DOI kiểu `j.xxx`), hàm giữ URL và trả lời nhắc: đọc `location.href` ngay khi trang hiệp hội hiện, KHÔNG để
  bác sĩ bấm Cloudflare ở đó, rồi chạy `toan-van --url <href>` để công cụ tự chuyển sang ScienceDirect.
- **Wiley:** `*.pericles-prod.literatumonline.com` ⇒ `*.onlinelibrary.wiley.com`, giữ nguyên đường dẫn và truy vấn.
- `hang-cho` nhóm theo miền MỚI, in dòng «↪ URL đã chuẩn hoá — mở ĐÚNG URL dưới» kèm từng URL và ghi `url_goc` vào JSON.
- KHÔNG mở rộng `DIEU_KHOAN_NXB` hay cấu hình làn cho miền hiệp hội, vì mỗi miền có điều khoản riêng (vd uroweb.org cấm AI).
  `hang-cho` vẫn ngoại tuyến: không tra PII qua mạng.

**Kiểm hồi quy:**
- `tools/test_lan_chrome_chuan_hoa_url_20261216.py`: 48 test. Chạy trên bảng điều khoản THẬT và cấu hình làn THẬT; phát lại
  đúng 6 URL đã lưu được và dùng phép kiểm phạm vi thật của `--kiem`.
- Đột biến 12/12 bị bắt (gỡ bước chuẩn hoá · bỏ số kiểm ISSN · bỏ điều kiện NXB theo DOI của Elsevier/Wiley · bỏ điều kiện
  «trang chưa có cấu hình» · `toan-van`/`nhan`/hàng chờ dashboard/hàng chờ khoảng trống không chuẩn hoá · không in URL chuẩn hoá
  ở hai chế độ · `_hang_cho_khoang_trong` không tự dựng bộ chuẩn hoá). Phục hồi xong, test xanh và băm khớp.
- Chốt **BH192** trong `tools/chot_hoi_quy_bai_hoc.py`: kiểm hành vi trên mã sống, chạy 0,04 giây, đột biến 5/5 bị bắt.

**Việc còn ngoài phạm vi:** phiếu toàn văn của dashboard (`doc_toan_van_co_nguoi.duong_doc`) vẫn ghi URL đích DOI nguyên trạng,
vd pericles-prod. Làn Chrome đọc phiếu qua `hang-cho` (đã chuẩn hoá), nên chỉ người đọc tay phiếu `.md` mới còn thấy URL gốc.
