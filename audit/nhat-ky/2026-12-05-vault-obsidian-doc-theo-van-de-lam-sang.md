# 05/12/2026 — Vault Obsidian «rối, không thể hiện tư duy hệ thống»: kho xếp theo sản phẩm của máy, không theo vấn đề lâm sàng

**Bối cảnh.** Bác sĩ mở vault rồi phản hồi, nguyên văn ngày 05/12/2026:

> «Mở Obsidian với với vấn đề nôi dung trong đó chưa thể hiện được vấn đề gì,rất là rối ,không thể hiểu được và không thể hiện
> được vấn đề tư duy hệ thống ở đây»

Ba ảnh chụp kèm theo cho thấy cây thư mục toàn biểu tượng, «Phiếu tháng», «Nhóm 01–14».

## Nguyên nhân gốc

Mỗi lớp của bản sao (chủ đề, nguồn, chỉ mục, bản đồ khoảng trống, chuyên khoa EndNote, dòng chảy) được thêm đúng luật của riêng
nó. Nhưng mỗi lớp **xếp theo sản phẩm của máy**: tệp dashboard, PMID, mã khoảng trống K01–K15, nhóm EndNote. Không lớp nào trả
lời câu hỏi của người đọc: «với vấn đề X, chứng cứ đi từ nghiên cứu tới người bệnh thế nào, đứt ở đâu». Trang «00 Bắt đầu» mở
đầu bằng số liệu kho và danh sách công cụ.

Chỗ yếu của quy trình: các chốt kiểm đúng/sai từng lớp, nhưng **không chốt nào hỏi "người đọc có hiểu không"**.

## Cách vá (PR nhánh `feat/obsidian-ho-so-van-de-20261205`)

- Thêm lớp `tools/obsidian_van_de.py`, thư mục `00 Vấn đề lâm sàng`: MỘT trang cho mỗi vấn đề (chủ đề hiện hành). Trang đọc
  theo sáu khâu: ① nghiên cứu → ② độ tin cậy → ③ khuyến cáo → ④ phòng khám → ⑤ người bệnh → ⑥ câu hỏi còn mở, rồi quay lại ①.
  Trang có:
  - sơ đồ sáu ô ghi số đo thật;
  - «Hôm nay ở phòng khám»;
  - mỗi khuyến cáo một thẻ đi ①→⑤, chữ chép nguyên văn dashboard;
  - «Chuỗi bị đứt ở đâu»;
  - câu hỏi còn mở → hướng nghiên cứu.
- Trang «00 Bắt đầu» nay mở bằng sơ đồ sáu bước, «Muốn làm gì?» và bảng vấn đề theo chuyên khoa (cây nhóm EndNote). Số liệu
  kho và công cụ dời xuống «Phụ lục kỹ thuật».
- Tên trang là tên vấn đề (từ câu hỏi lâm sàng), không phải tên tệp. Tên duy nhất trong cả vault, gần trùng thì thêm đoạn câu
  hỏi.

## Bài học khi đo trên kho thật (117 vấn đề)

1. **Gộp «chờ bác sĩ» vào «đứt» làm tín hiệu mất nghĩa.** Lần dựng đầu, nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» và «sổ cái 0 thẻ» bị
   tính là đứt ⇒ khâu ④ cam ở 105/117 vấn đề. Hai thứ đó không phải dữ liệu thiếu; đó là việc chờ thẩm quyền bác sĩ. Vá: hai
   mức tách riêng:
   - DUT = đứt, ô cam;
   - CHO = chờ bác sĩ, ô vàng viền đứt.

   Sau vá, số vấn đề đứt theo khâu: ① 3 · ② 25 · ③ 27 · ⑤ 25. Chờ bác sĩ: ④ 105.
2. **Tên từ câu hỏi lâm sàng sinh lỗi mà tên tệp không có.** Ba lỗi gặp phải và cách vá:
   - Ngoặc hở («(hô hấp»): tách đoạn ngoài ngoặc, cắt lùi trước dấu mở ngoặc.
   - Chữ dính («2/2026» → «22026»): thay «/» bằng «-».
   - Ba tên khác nhau mà người đọc thấy là MỘT («Viêm khớp dạng thấp», «… (RA)», «… (VKDT)»): khoá gần trùng bỏ phần trong
     ngoặc, thêm đoạn câu hỏi cho cả cụm.
3. **Sổ cái không đo được ≠ 0 thẻ.** `the_so_cai=None` không sinh dòng «chờ» nào và hiện «⚪ chưa đo được» (§0.2).

## Góp ý vòng 2 của bác sĩ — trình bày (05/12/2026, sau bản xem trước)

Nguyên văn: «Trình bày phải rõ ràng đúng chuẩn hàng không ra hàng,phải thể hiện sự chuyên nghiệp;Với những vấn đề trong bảng
Vấn đề phải rõ ràng,áp dụng ghi như vậy sao hiểu;đứt ở gì ,chờ gì,câu hỏi gì;Tất cả các nguyên tắc đã xây dựng cho hệ thống mà đưa
ra cách trình bày như vậy thực sự không tốt».

**Nguyên nhân.** Bản đầu vi phạm đúng tiêu chí «rõ cho người đọc» của các nguyên tắc hệ thống, theo hai cách:

1. Bảng trang đầu chỉ có số trơn («7 · 25 · 1») và ký hiệu khâu («②», «④»). Người đọc phải tra chú thích mới hiểu.
2. Thẻ khuyến cáo là một khối trích dẫn nối liền ①→⑤. Trình xem Markdown chuẩn (và Obsidian khi bật «strict line breaks») gộp các
   dòng đó thành MỘT đoạn văn.

Chốt cũ chỉ kiểm nội dung đúng hay sai. Không chốt nào kiểm «ô có chữ giải nghĩa» hay «mỗi trường một hàng».

**Cách vá.**

- Mỗi khuyến cáo có tiêu đề có số, kèm bảng «Khâu | Nội dung», mỗi khâu một hàng; trường trống thì không sinh hàng.
- Trang hồ sơ đánh số mục 1–8:
  - «Thông tin chung» là bảng;
  - có chú giải màu;
  - bảng tóm tắt khuyến cáo đặt trước phần chi tiết;
  - «Chuỗi chứng cứ còn thiếu» là bảng: khâu · thiếu gì · mức · người xử lý;
  - «Câu hỏi nghiên cứu còn mở» là bảng: thứ hạng · khuyến cáo · vì sao còn mở và cần loại nghiên cứu nào.
- Bảng trang đầu:
  - có bảng «Cách đọc bảng»;
  - mọi ô ghi bằng lời, ví dụ «6 áp dụng ngay», «**Độ tin cậy:** 2 khuyến cáo áp dụng dựa chứng cứ thấp», «3 khuyến cáo cần xác
    nhận điều kiện tại đơn vị», «9 câu hỏi — 6 còn bất định…»;
  - ngày ghi dd/mm/yyyy.
- Chốt mới `_bang_chuan` trong test:
  - mọi hàng đều cột với tiêu đề;
  - không ô dữ liệu nào chỉ có số, ký hiệu ①–⑥ hay gạch;
  - miễn đúng ba thứ: cột «Số», cột «Thứ hạng», và ô ngày.

## Kiểm hồi quy

- `tools/test_obsidian_van_de_20261205.py`: 47 test (sau vòng 2).
- Kiểm đột biến 35 luật (sau vòng 2). Các luật gồm:
  - hai mức `cho_dut`;
  - `dat_ten`;
  - `chon_chuyen_khoa`;
  - màu sơ đồ;
  - sắp theo vần;
  - `da_cu`;
  - manifest;
  - luật trình bày: ô bằng lời, thoát «|», ngày dd/mm/yyyy, đứt xếp trước chờ, không hàng rỗng.

  Kết quả: 35/35 đột biến bị bắt, phục hồi thì xanh.
- Nhãn căn cứ chuẩn mực được chốt khớp đúng 5 mã `NORMATIVE_BASES` của cổng (đọc bằng `ast`).
- Toàn bộ test Obsidian: 644 đạt.
- Vault thử dựng trên dữ liệu thật, ngoài OneDrive: exporter mã 0, 117 hồ sơ, 0 liên kết gãy thật.

## Góp ý vòng 3 của bác sĩ — chuẩn quốc tế, văn phong, liên kết (05/12/2026)

Nguyên văn: «Trình bày này không đúng chuẩn quốc tế và đảm bảo văn phong;Tạo Hyperlink để truy cập nhanh;». Hai ảnh kèm theo:
một khối «[!tip] Kết luận» hiện thô thành bức tường chữ (lẫn mã ITEM và câu biên tập), và bảng trang đầu có liên kết `[[…]]` thô.

**Nguyên nhân.**

1. Callout `> [!…]` là cú pháp riêng của Obsidian. Trình xem Markdown chuẩn hiện nguyên chữ `[!tip]` và gộp mọi dòng thành một đoạn.
2. Kết luận dashboard là MỘT chuỗi dài: câu cốt lõi, rồi các câu «Bản …/Sửa theo toàn văn … <ngày>» nối đuôi theo thời gian. Hồ
   sơ chép nguyên chuỗi, nên câu mới nhất nằm cuối đoạn.
3. Liên kết `[[…]]` chỉ bấm được trong Obsidian. Mã «ITEM-NN» trong chữ không trỏ tới đâu.

**Đo trước khi sửa.**

- Liên kết Markdown chuẩn trong Obsidian 1.15.1, đo bằng `obsidian eval`: phân giải được đường dẫn tương đối `../`, chữ mã hoá `%20`, và
  neo `#Tiêu%20đề`. Neo chỉ trúng khi chữ neo khớp ĐÚNG chữ tiêu đề, nên tiêu đề mục chỉ dùng chữ, số, dấu chấm, khoảng trắng.
- Trên 249 dashboard: mọi mục có `id`; `id` khác vị trí ở 1995/7190 mục; kết luận nhắc ITEM-NN 776 lần. Vì vậy thẻ phải mang mã gốc
  (ITEM-NN), không đánh số lại.
- Trên 117 hồ sơ: chữ một bản cập nhật trung vị 575, p90 2308, tối đa 4948 ký tự. Nhét vào ô bảng thì thành bức tường chữ mới.

**Cách vá.**

- Bỏ mọi callout. Chỉ dùng tiêu đề, danh sách đánh số, bảng, và trích dẫn MỘT dòng.
- Thuật ngữ theo GRADE: «Mức chắc chắn của bằng chứng (GRADE)», «Quyết định thực hành»; khâu ② đổi tên «Độ chắc chắn».
- Kết luận tách câu (không cắt trong ngoặc, sau chữ viết tắt hay chữ cái đơn), đánh số theo thứ tự gốc. Câu «Cần bác sĩ kiểm chứng»
  bỏ khỏi kết luận vì trang đã có lời nhắc đầu và cuối.
- Các bản cập nhật tách theo ngày, MỚI NHẤT trước, mỗi bản một nhãn ngày, mỗi câu một dòng — như mục «What's new» của tổng quan
  Cochrane. Ghép lại thì đủ nguyên văn, không rơi chữ nào; có test chốt điều này.
- Thẻ khuyến cáo mang tiêu đề «Khuyến cáo ITEM-NN». Mã quá xấu cho neo thì lùi về «Khuyến cáo số N», không bịa mã.
- Mỗi «ITEM-NN» trong chữ thành liên kết tới thẻ CÙNG trang, khớp theo số. Mã không có thẻ giữ chữ thường.
- Liên kết ngoài: PubMed và doi.org (DOI mã hoá ngoặc). Mục lục bấm được ở đầu trang hồ sơ và trang đầu. Có dòng «Liên kết nhanh».
- Exporter đổi mọi `[[…]]` của hồ sơ và trang đầu sang liên kết Markdown tương đối (`[chữ](../thư%20mục/tệp.md)`). Tên trùng nhiều tệp
  hoặc không có trong vault thì GIỮ `[[…]]`, không đoán đường dẫn. Khối mã không bị đụng.

**Bẫy gặp khi đo trên dữ liệu thật.**

- Chữ gốc «[ITEM-12: …]» sau khi gắn liên kết thành «[[ITEM-12](…)», và Obsidian đọc «[[» là mở liên kết vault. Vá: thoát «[»
  đứng trước, thành «\[».
- Fixture test thiếu `id` nên tiêu đề thẻ thành «Khuyến cáo số 2». Vá fixture cho giống dữ liệu thật (0 mục thiếu id), không nới
  assertion.

**Kiểm.**

- Test lớp: 55. Toàn bộ test Obsidian đạt.
- Kiểm đột biến vòng 3: 23 luật mới, cộng 35 luật cũ đã chỉnh mốc.
- Vault thử trên dữ liệu thật, ngoài OneDrive: 117 hồ sơ, 19 951 liên kết Markdown, 0 gãy tệp, 0 gãy neo.
