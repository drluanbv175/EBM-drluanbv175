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

## Kiểm hồi quy

- `tools/test_obsidian_van_de_20261205.py`: 44 test.
- Kiểm đột biến 28 luật. Các luật gồm:
  - hai mức `cho_dut`;
  - `dat_ten`;
  - `chon_chuyen_khoa`;
  - màu sơ đồ;
  - sắp theo vần;
  - `da_cu`;
  - manifest.

  Kết quả: 28/28 đột biến bị bắt, phục hồi thì xanh.
- Nhãn căn cứ chuẩn mực được chốt khớp đúng 5 mã `NORMATIVE_BASES` của cổng (đọc bằng `ast`).
- Bộ test Obsidian cũ: 597 đạt.
- Vault thử dựng trên dữ liệu thật, ngoài OneDrive: exporter mã 0, 117 hồ sơ, 0 liên kết gãy thật.
