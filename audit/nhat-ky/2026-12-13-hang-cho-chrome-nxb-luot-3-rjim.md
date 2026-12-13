# 13/12/2026 — Hàng chờ làn Chrome lượt 3: RJIM khớp theo đường dẫn tạp chí; De Gruyter vào bảng TDM

**Bối cảnh.** Tiếp `2026-12-13-hang-cho-chrome-nxb-chan-bot-luot-2.md`. Sau lượt 2, hàng chờ dashboard còn 18 bài: AUA 13 (cấm AI —
bác sĩ tự đọc) và 5 bài «✗ chưa kiểm điều khoản» hoặc chưa qua cổng nội dung.

**Đo trên Chrome của bác sĩ (13/12, 13:40–13:50).**
- Rom J Intern Med (PMID 39412516, `10.2478/rjim-2024-0029`): Europe PMC ghi giấy phép «cc by-nc-nd» nhưng bài không có trên PMC;
  máy tải thẳng bị 403. doi.org nay phân giải sang reference-global.com (Paradigm, trước đây sciendo.com). Trang tạp chí ghi «Open
  Access» kèm liên kết CC BY-NC-ND 3.0; trang bài in câu giấy phép, NXB N.G. Lupu Internal Medicine Foundation.
- CMA (PMID 43144860, yiigle): trang mở được nhưng chỉ cho đọc thử («试读结束»), toàn văn cần đăng nhập tài khoản thuê bao ⇒ ghi
  `--khong-truy-cap` (90 ngày).
- Ontario HTA (PMID 34055111): bản trên Europe PMC chỉ in «Copyright © Queen's Printer for Ontario, 2021», không giấy phép;
  ontariohealth.ca và hqontario.ca trả «Service unavailable» từ IP thoát hiện tại ⇒ chưa đọc được điều khoản.
- De Gruyter (PMID 39422050): degruyterbrill.com hiện ô «Let's confirm you are human» (AWS WAF); bác sĩ tự bấm qua rồi báo «Xong».
  General Terms and Conditions mục 7.6: 7.6.12 cho TDM theo § 44b UrhG chỉ với mục đích phi thương mại (TDM thương mại dành riêng
  cho De Gruyter); 7.6.10 cấm lưu vĩnh viễn trừ khi qua chức năng De Gruyter cung cấp; 7.6.9 cấm đưa bên thứ ba/lên mạng; không
  có điều về AI. Meta `dcterms.rights` của bài cũng chỉ bảo lưu TDM thương mại. Bài hiện toàn văn (div.body ~27,8 nghìn ký tự) và
  có `citation_pdf_url`.

**Nguyên nhân gốc (RJIM).** Bảng `GIAY_PHEP_MO_CAP_NXB` khớp theo MIỀN; `duong_dan` khớp theo nguyên ĐOẠN đường dẫn. Nền tảng dùng chung
(nhiều tạp chí, mỗi tạp chí một giấy phép) đặt DOI của bài làm MỘT đoạn (`/article/10.2478/rjim-2024-0029`), nên không có tiền tố
theo đoạn nào chỉ phủ đúng một tạp chí; khai cả miền hay cả tiền tố DOI 10.2478 thì phủ cả tạp chí không mang giấy phép mở.

**Hiệu chỉnh.** `_dung_duong_dan` nhận tiền tố kết thúc bằng «*» = khớp tiền tố thô trong đoạn cuối (sau khi chuẩn hoá «..»). Mục
RJIM khai reference-global.com kèm `/journal/rjim`, `/article/10.2478/rjim-*`, `/download/article/10.2478/rjim-*`; sciendo.com
chưa đọc nên không khai. Doctrine §2septies nêu tên, miền, đường dẫn.

**De Gruyter.** Cùng loại Cambridge (NXB tự cho TDM phi thương mại). Khoá cũ «De Gruyter ngoài MỌI bảng» (12/11) chờ lời bác sĩ;
lời bác sĩ 13/12 «Giải quyết hết hàng chờ Chrome» (hàng chờ có 39422050) ⇒ thêm vào `TDM_CHO_PHEP_LUU`: DOI `10.1515/`, CHỈ miền
degruyterbrill.com (degruyter.com cũ không khai), điều kiện 7.6.9/7.6.10/7.6.12. Hai test cũ đổi khoá thành «ngoài bảng cấm và
bảng mở». `phien_uy_quyen_chrome.kiem` in thêm điều kiện riêng của từng NXB bảng TDM (trước chỉ in điều kiện của Cambridge).

**Phòng tái diễn.** `tools/test_dieu_khoan_nxb_luot3_20261213.py`: đường dẫn RJIM khớp; tạp chí khác cùng nền tảng, «rjimx», leo «..»,
miền giả hậu tố, Europe PMC, sciendo.com không khớp; tiền tố không «*» giữ luật theo đoạn; không khai theo DOI; De Gruyter
chỉ ở bảng TDM (đủ trường, điều kiện, lời bác sĩ; nhận 10.1515/ + degruyterbrill.com, không nhận degruyter.com/Europe PMC/
10.2478; phiên in điều kiện riêng); phiên lưu bản sao nhận trang RJIM và từ chối tạp chí khác cùng miền. Đột biến 8/8 (RJIM) +
8/8 (De Gruyter) bị bắt.
