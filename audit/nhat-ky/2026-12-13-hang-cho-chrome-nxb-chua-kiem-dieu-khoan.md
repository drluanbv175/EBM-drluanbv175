# 13/12/2026 — Hàng chờ làn Chrome: 5 NXB «chưa kiểm điều khoản» chặn bài; MMWR ngoài bảng vì miền rộng hơn câu khai

**Bối cảnh.** Bác sĩ: «Giải quyết hết hàng chờ Chrome». Sau các lượt lưu sáng 13/12, `python3 tools/lan_chrome.py hang-cho` còn 35
bài; ngoài 13 bài AUA (cấm AI riêng) phần lớn mang cột phạm vi «✗ chưa kiểm điều khoản» — NXB chưa có ở bảng nào của
`tools/doc_toan_van_co_nguoi.py`, nên `phien_uy_quyen_chrome.py --kiem` từ chối và tầng Unpaywall cũng không lưu.

**Đo.** Một agent đọc trang điều khoản của 19 NXB trong hàng chờ; trang nào agent đọc được thì phiên chính đọc lại nguyên văn trên
Chrome của bác sĩ (13/12, 12:40):
- CDC — trang About MMWR: mọi tài liệu của MMWR Series thuộc phạm vi công cộng. Doctrine 11/11/2026 đã để MMWR ngoài bảng vì
  bảng `GIAY_PHEP_MO_CAP_NXB` chỉ khớp theo MIỀN mà cdc.gov rộng hơn câu khai.
- Verduci (europeanreview.org) — CC BY-NC-SA 4.0 từ 01/2025, CC BY-NC-ND trước đó. Bài thường không có DOI trong PubMed ⇒ tầng
  Unpaywall (cần DOI) không với tới; chỉ làn Chrome lưu được, mà làn Chrome chưa nhận NXB giấy phép mở.
- WHO — ấn phẩm WHO mang CC BY-NC-SA 3.0 IGO; bốn bài trong hàng chờ là bản trên NCBI Bookshelf/Europe PMC (không phải who.int).
- Clinica Terapeutica — Open Access, tải miễn phí nhưng không khai giấy phép ⇒ «không rõ ⇒ xử như cấm».
- Il Pensiero Scientifico (G Ital Cardiol) — cấm sao chép nơi khác khi chưa có văn bản cho phép ⇒ «cấm».
- 9 NXB khác agent không đọc được trang điều khoản (chặn bot/403) — giữ «chưa kiểm», đọc trên Chrome của bác sĩ ở lượt sau.

**Nguyên nhân gốc.** (1) Bảng giấy phép mở cấp NXB chỉ có khoá MIỀN — không diễn tả được câu khai phủ một PHẦN miền (MMWR).
(2) Làn Chrome chỉ nhận NXB có uỷ quyền đọc hoặc NXB cho phép TDM; nội dung mang giấy phép mở mà không có DOI rơi vào khoảng hở
giữa tầng Unpaywall (cần DOI) và làn Chrome (không nhận giấy phép mở).

**Sửa.**
- `GIAY_PHEP_MO_CAP_NXB` thêm trường tuỳ chọn `duong_dan` (tiền tố đường dẫn, chuẩn hoá «..» và mã %) — CDC khai `/mmwr/`;
  thêm CDC (MMWR Series), Verduci, WHO.
- `DIEU_KHOAN_NXB` thêm hai NXB «cấm»: Clinica Terapeutica (`10.7417/`), Il Pensiero Scientifico Editore (`10.1714/`).
- `phien_uy_quyen_chrome.py`: NXB của `GIAY_PHEP_MO_CAP_NXB` thuộc phiên lưu bản sao như mục TDM — khớp theo URL TRANG (miền +
  tiền tố đường dẫn), kho khác (Bookshelf, Europe PMC) không hưởng; thông điệp `--kiem` nêu «giấy phép mở».
- Doctrine §2septies cập nhật (tên + tiền tố + phạm vi phiên); câu «MMWR chưa khai cấp NXB» sửa thành đã khai kèm `/mmwr/`.

**Phòng tái diễn.** `tools/test_dieu_khoan_nxb_hang_cho_20261213.py` chốt: khuôn mục, khớp DOI/miền, đường dẫn đi vòng («..»,
«%2F..», «/mmwrx»), bản WHO ở Bookshelf không khớp, tầng Unpaywall, phạm vi phiên (bài không DOI), NXB «cấm» vẫn cần uỷ quyền,
doctrine. Hai test cũ đổi theo luật mới (fixture «cdc.gov/mmwr» → trang cdc.gov ngoài MMWR; danh sách NXB không cần uỷ quyền có
thêm bảng giấy phép mở) — bất biến giữ nguyên chiều chặt.
