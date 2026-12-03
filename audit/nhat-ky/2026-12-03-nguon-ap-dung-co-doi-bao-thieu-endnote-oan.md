# 03/12/2026 — Đối chiếu ba nơi báo 4 nguồn «Áp dụng» «chưa có trong EndNote» oan (bản ghi chỉ mang DOI)

**Phát hiện:** sau khi gộp PR #583 (vá định danh phụ cho TLTK đề tài), ảnh chụp đối chiếu vẫn báo 4 nguồn chính của mục «Áp dụng»
là «chưa có trong EndNote»: PMID 29368949 (ICHD-3), 35687369 (CRPS Budapest), 38033089 (ACC/AHA rung nhĩ 2023), 39255973
(BSR 2024 xơ cứng bì). Cả 4 đều có DOI trong ngữ cảnh dashboard.

**Đo:** tra thẳng cơ sở dữ liệu EndNote (chỉ đọc, MCP `endnote_tim`): 4 PMID không khớp bản ghi nào; 4 DOI khớp bản ghi 5809,
6336, 5217, 5204 — cả 4 còn sống, mỗi bản ghi 2 tệp đính kèm. Bản ghi mang DOI nhưng Accession Number để trống.

**Nguyên nhân gốc:** cùng lỗi với TLTK đề tài (`2026-12-03-tltk-co-ca-pmid-doi-bao-thieu-endnote-oan.md`), nhưng ở phần nguồn
Áp dụng — PR #583 chỉ vá nhánh đề tài. `phan_loai_nguon` tra MỘT định danh (`dinh_danh_tra(muc["khoa"])`, khoá PMID), trong khi
ngữ cảnh dashboard mang kèm DOI cho 2827/2936 khoá PMID. Công cụ nạp `nap_endnote_chu_de.py` đã khớp cả DOI nên không nạp trùng;
chỉ bộ SO báo sai. Đây là đỏ giả, dễ dẫn tới nạp lại thừa.

**Hiệu chỉnh:** `nguon_ap_dung_hien_hanh` giữ DOI của khoá PMID thành `doi_phu`; `ids_can_tra` tra cả `doi_phu`;
`phan_loai_nguon` gộp bản ghi qua PMID và DOI. Cùng một bản ghi thấy qua cả hai định danh chỉ đếm một lần; hai bản ghi khác nhau
vẫn đếm là 2 (bản trùng thật, không giấu). Khớp qua DOI thì gắn `khop_dinh_danh_phu` và in ra «bản ghi thiếu PMID ở Accession
Number». Bảng gộp liệt kê `khop_dinh_danh_phu`.

**Đánh giá lại sau sửa:** đo bằng mã mới trên dữ liệu thật: 311/311 nguồn Áp dụng có trong EndNote; còn 1 «chưa có toàn văn»
(PMID 28450343). 151 test đạt; đột biến 13/13 bắt; chốt mới gắn KN-02 ô EndNote.

**Phòng tái diễn:** khi vá một luật khớp định danh, rà MỌI nhánh dùng chung bộ tra (nguồn Áp dụng + TLTK đề tài + vault), không
chỉ nhánh vừa lộ lỗi.

**ĐÍNH CHÍNH:** số «311 nguồn Áp dụng · 307 có trong EndNote · 4 thiếu» (đo 02/12 và 03/12 trước bản vá) là sai ⇒ đúng là
311/311 có.
