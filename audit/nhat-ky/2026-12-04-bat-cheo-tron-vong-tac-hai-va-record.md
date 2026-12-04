# 04/12/2026 — Thử nghiệm bắt chéo: kịch bản trọn vòng lộ năm khoảng hở (K10, n chẵn, RECORD cho RCT, tác hại theo điều kiện)

**Bối cảnh.** Bác sĩ (04/12/2026, nguyên văn): «Thực hiện nâng cấp hệ thống tốt nhất theo đề xuất». Việc (b) của đề
xuất: thêm biến thể thử nghiệm ngẫu nhiên bắt chéo 2×2 (AB/BA) và chạy kịch bản trọn vòng `rct_bat_cheo` trên CI
gia-lap-16. Kịch bản: uống thuốc hạ áp buổi tối so với buổi sáng, 2 trình tự × 2 giai đoạn 8 tuần, rửa thải 2 tuần.
Bộ tính Julious 2004 (PMID 15195324) cho 66 người phân tích được, tuyển 74. Chuẩn báo cáo là CONSORT mở rộng cho thử
nghiệm bắt chéo (Dwan 2019, PMID 31366597). Nền tảng xây trước (repo y khoa, commit 5b5f301a), gồm sổ biến thể
«crossover», bộ tính, 14 mục CONSORT bắt chéo cho K17 và nhánh bắt chéo của đề cương nộp.

## Khoảng hở 1 — K10: một trích dẫn cho cả câu nhiều mệnh đề

- **Triệu chứng (lượt trọn vòng 2):** đề cương nộp, mục 3.2, còn một lỗi K10. Câu bằng chứng nền nối hai mệnh đề bằng
  «;». Chỉ mệnh đề đầu có PMID nên mệnh đề ước lượng Cochrane (RR 0,89 …) bị tính là số liệu không có nguồn.
- **Nguyên nhân gốc:** K10 tách câu ở «;» nằm ngoài ngoặc (`_menh_de`). Mỗi mệnh đề có số kết quả phải tự mang trích
  dẫn. Lời khai của kịch bản viết theo thói quen «một trích dẫn cuối câu».
- **Vá (repo y khoa, 6ea7f630):** lời khai nhắc lại PMID 38353289 ở từng mệnh đề. Test áp đúng `_menh_de` +
  `_SO_KET_QUA_RE` của K10 lên lời khai. Đột biến bỏ PMID làm test đỏ (KC-BC-KB-K10).

## Khoảng hở 2 — luật «n chẵn» bị lỗi «thiếu lực» che khuất

- **Triệu chứng:** sổ đột biến định kỳ báo KC-BC-G3-CHAN sống sót. Bỏ điều kiện `or n % 2` mà test vẫn xanh.
- **Nguyên nhân gốc:** ca kiểm n = 61 vốn đã thiếu lực (bộ tính cần 66), nên lỗi «thiếu lực» luôn bật trước và che
  luật «n chẵn». Test không bao giờ đi tới luật cần kiểm (luật §0.8: đột biến không bắt được có thể do phép thử nhầm
  nhánh).
- **Vá (ce7b289d):** thêm ca n = 67 (lẻ, ĐỦ lực). `tinh` phải báo lỗi «chẵn» và `luc_bat_cheo` phải ném ValueError.
  Đo lại: đột biến làm test đỏ.

## Khoảng hở 3 — RECORD 2015 bị áp cho thử nghiệm ngẫu nhiên

- **Triệu chứng (lượt trọn vòng 3):** `kiem_gia_lap_16` trượt vì K17/K18 đòi RECORD 1.1, 12.1, 12.2, 19.1 cho một thử
  nghiệm ngẫu nhiên.
- **Nguyên nhân gốc:** chuẩn có điều kiện «dữ liệu thu thập thường quy» bật theo chữ trong đề cương. Tiêu chí loại
  «… ghi trong hồ sơ bệnh án» khớp mẫu này. Mapping không xét họ thiết kế. RECORD (PMID 26440803) là phần mở rộng của
  STROBE, chỉ dành cho nghiên cứu QUAN SÁT.
- **Vá (a17f17dc):** `kiem_chuan_de_cuong_theo_muc._CHUAN_DIEU_KIEN_THEO_THIET_KE` đổi (rct, RECORD 2015) sang
  CONSORT-ROUTINE 2021 (Kwakkenbos, BMJ 2021;373:n857, PMID 33926904). Chuẩn này chưa có tiêu chí trong hệ ⇒ ⚪ «chưa
  đo được»: không chặn, và không bao giờ được tính là đạt. Nghiên cứu quan sát vẫn dùng RECORD. Ba test, hai đột biến
  (KC-BC-K17-ROUTINE, -HO).

## Khoảng hở 4 — bắt chéo không có phân tích tác hại; SAP §15 chép câu của RCT song song

- **Triệu chứng (cùng lượt):**
  - K18 báo CONSORT 2025 mục 29 (cân đối lợi ích và tác hại): Bàn luận không có câu nào về tác hại.
  - Bản thảo §4b là ô chờ.
  - SAP §15 ghi «theo nhóm được phân bổ; hiệu số nguy cơ». Câu này sai đơn vị, vì ở thiết kế bắt chéo mỗi người nhận
    CẢ HAI điều kiện, không có nhóm phân bổ.
- **Nguyên nhân gốc:** G6 của kịch bản không khai phân tích tổn hại nào (`sap_muc "§15"`), nên chuỗi tác hại
  G6 → G6.5 → G7 không có gì để chép. Câu trả lời G4 «cách phân tích tổn hại» rơi về câu mặc định của RCT song song
  (`TRA_LOI_G4_RCT`).
- **Vá (a17f17dc):**
  - Kịch bản khai §15 theo TỪNG điều kiện: số và tỷ lệ người có ít nhất một biến cố trong mỗi điều kiện, mẫu số là số
    người có dữ liệu của điều kiện đó, KTC 95% Wilson, chỉ mô tả, không kiểm định.
  - Thêm phân tích G6 `TH_dieu_kien`, tỷ lệ trên hai cột biến cố.
  - Bộ giả lập đọc tỷ lệ theo cột (`ty_le:<cột>`) cho bảng G6.5; số truy về `table1b_proportions`.
  - Câu Bàn luận viết theo điều kiện. Lượt 4 in: buổi tối 10,8% (KTC 95% 5,6–19,9%), buổi sáng 6,8% (2,9–14,9%).
  - Bảy test, sáu đột biến (KC-BC-TH-*).

## Kết quả đo

Lượt trọn vòng 4 (04/12/2026, 11 phút 54 giây):

- G10 khoá được gói.
- 0 ô lỗi máy.
- Đề cương nộp: 738 dòng, 18 trích dẫn, K1–K7 đạt.
- Biểu đồ G6: vẽ được 12, lỗi 0.
- `kiem_gia_lap_16 --kich-ban rct_bat_cheo` 1/1.

Sổ đột biến định kỳ có 257 mục; các mục KC-BC-* đều bắt được.

## Còn mở (ghi để không ai coi là đã xong)

Còn ba lỗi nhãn nhỏ của bản thảo, chưa làm trượt chốt nào:

- Sơ đồ CONSORT của bắt chéo còn dòng «Phân bổ vào nhóm…».
- Dòng tỷ lệ của bản thảo in tên cột thô («bien_co_dk_toi = 1»).
- Tiêu đề §4b ghi «theo nhóm».

Việc tiếp theo của đề xuất là (c) ITS: bộ tính hồi quy phân đoạn REML-AR(1)-Satterthwaite (Turner 2021, PMID 34454418,
đọc toàn văn PMC8403376) và kịch bản trọn vòng.
