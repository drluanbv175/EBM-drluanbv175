# 25/12/2026 — Tỷ số đứng lẻ lọt phép đối chiếu, tám nghiên cứu ghi khác nhau giữa các bảng

**Lời bác sĩ (25/12/2026):** «Hãy đảm bảo tất cả chứng cứ phải trung thực,có độ tin cậy cao nhất,mới nhất và được trình bày đúng chuẩn từng câu từng chữ và từng con số.»
và «Hãy hoàn thiện để tốt nhất cho hệ thống và chứng cứ tốt nhất cho tôi».

**Chuyện gì xảy ra.** Bảng `RA_EULAR2024` ghi thuyên tắc phổi khi dùng tofacitinib «HR 1.96». Bài gốc (PMID 35081280) ghi HR 2,93 (0,79–10,83) ở liều 5 mg và 8,26
(2,49–27,43) ở liều 10 mg. Số 1.96 không có trong bài cho kết cục đó. Phép đối chiếu của BH207 cho qua, vì chỉ hỏi «con số này có xuất hiện trong bài không», mà «1.96» thì
bài nào cũng có (hằng số tính khoảng tin cậy). Hai thẻ sổ cái đang «Áp dụng» mang đúng số sai đó.

**Đo trên kho.** 223 bảng hiện hành, 15.287 cụm con số được soi.

- Trước khi sửa phép đo: 156 câu máy chưa thấy số ở nguồn (105 bảng). Sau khi sửa: 146 câu. Đọc tay 53 câu có số vắng hẳn trong bài: không thấy số sai nào ngoài
  HR 1.96. Phần còn lại là số máy tự tính có ghi rõ, số nằm ở hình, hoặc nguồn chỉ có tóm tắt.
- 716 chỗ nêu «số người cần điều trị» hoặc «số người bị hại», 136 chỗ không kèm khoảng tin cậy, đọc hết. Hai chỗ trình bày sai: nêu số người cho kết cục KHÔNG có ý nghĩa
  thống kê (ATACH-2, RR 1,04 [0,85–1,27]; REACT, phân tích chính p = 0,053). Con số tính đúng, cách nói sai.
- Tám nghiên cứu ghi khác nhau giữa các bảng. ORAL Surveillance: một bảng mang số sai (HR 1.96), hai bảng viêm cột sống xếp khác các bảng viêm khớp dạng thấp (trình bác sĩ
  quyết). Một bảng dẫn thử nghiệm Cruz 2026 cho câu hỏi mà thử nghiệm đó không hỏi. Sáu nghiên cứu còn lại khác nhau có lý do: quần thể hoặc kết cục khác. 20 bảng được sửa
  chữ theo bài gốc, không đổi `decision`, không đổi `gradeLevel`.

**Cách làm nay** (`tools/doi_chieu_con_so.py`, `tools/kiem_so_lieu.py`; luật ở `chung-cu-chi-tiet.md`, BH207).

- Tỷ số viết một mình (HR, RR, OR không kèm khoảng) phải là tỷ số ở trong bài, hoặc có ở ô kết quả của chính mục đó hay của mục mà câu trỏ tới. Trùng chữ số chưa đủ.
- Số đếm và mốc thời gian không còn bị hiểu là ước lượng.
- Bài không có tóm tắt ở PubMed thì đọc thêm tóm tắt của nhà xuất bản trên Crossref.
- Kết cục có khoảng tin cậy chứa «không khác» thì không nêu số người cần điều trị hay số người bị hại. Đây là luật cho người soạn, chưa có chốt máy: hai lỗi trong 716 chỗ, dò bằng mẫu
  câu sẽ báo giả ở hơn một trăm chỗ đúng.

**Kiểm đột biến.** 18 đột biến (9 ở luật tỷ số, 9 ở luật số đếm và lớp Crossref) đều bị bắt; phục hồi thì xanh. Trọn bộ chốt bài học: mã 0.

**Giới hạn.** Phép đối chiếu nói «số có ở nguồn», không nói «câu đúng y khoa». Số nằm trong hình hoặc bảng dạng ảnh thì máy không đọc được. Hiệu số tuyệt đối do máy tính vẫn phải đọc tay.

**Bài học.** Một con số có mặt trong bài chưa phải là con số của kết cục đang nói. Phép đo phải hỏi đúng vai trò của số, không chỉ hỏi số có xuất hiện hay không.
