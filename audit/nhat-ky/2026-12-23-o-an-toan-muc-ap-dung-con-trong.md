# 23/12/2026 — Hơn nửa số mục «Áp dụng» không có ô an toàn (BH203)

**Hiện tượng.** 720 trong 1.373 mục «Áp dụng» của các bảng hiện hành bỏ trống ô an toàn. Người khám đọc «nên dùng thuốc này» mà không thấy chống chỉ định, hại
chính và điều phải theo dõi ở cùng chỗ. Cảnh báo C6 có từ trước nhưng chỉ đếm, không chỉ cách sửa, nên tồn lại từ tháng này sang tháng khác.

**Sửa.**
- `sync/an-toan-thuoc-nhan.json`: 234 thuốc, mỗi thuốc một câu theo nhãn FDA, kèm mã nhãn, ngày nhãn, cụm tiếng Anh làm căn cứ và danh sách chống chỉ định lớn
  mà nhãn nêu. Mọi bảng chép cùng một câu.
- `tools/o_an_toan_thuoc.py`: liệt kê chỗ thiếu, gợi ý câu, điền có kiểm (chỉ thêm khoá `safety`; từ chối đè ô, số lạ, câu khác sổ), sao lưu và hoàn tác được.
- Mỗi 7 ngày máy tự hỏi openFDA ngày hiệu lực của từng nhãn; nhãn đổi làm câu mất căn cứ hoặc thêm chống chỉ định lớn thì hòm việc nêu tên thuốc.

**Bẫy đã gặp khi soạn.**
- Nhãn mới nhất theo tên hoạt chất có thể là dạng tiêm, bôi hoặc xịt: tám hồ sơ (diclofenac, hydrocortison, furosemid, lorazepam, sumatriptan, olanzapin,
  tamoxifen, prazosin) lấy nhầm nhãn so với thuốc uống ở phòng khám, phải lọc theo đường dùng.
- Mục nhắc tên thuốc không có nghĩa là khuyên dùng thuốc đó. «Khuyên bỏ thuốc lá ở người dùng thuốc ức chế JAK» không cần câu nhãn của thuốc ức chế JAK. Vì vậy
  công cụ chỉ gợi ý, không tự gắn.
- Đối chiếu cụm và con số với nhãn đạt hết mà câu vẫn thiếu: phép kiểm đó chỉ chứng minh điều đã viết là đúng, không thấy điều chưa viết. Một lượt kiểm đối
  kháng đọc 300 nhóm ô tìm ra 35 lỗi, trong đó có thuốc giãn cơ không nêu chống chỉ định khi dùng thuốc ức chế MAO. Rà lại cả sổ thì 70 câu chỉ nêu một phần
  chống chỉ định. Nay máy tự dò 33 nhóm chống chỉ định lớn, câu thiếu là chốt đỏ.
- Câu đúng từng chữ vẫn có thể bị đọc sai: «chống chỉ định khi xơ gan; độc thận» khiến độc thận trông như một chống chỉ định nữa. Lượt kiểm đối kháng thứ hai chỉ ra
  vài câu như vậy; phép dò `de_doc_nham` viết từ đó bắt thêm 52 trong 234 câu. Vế nêu tác hại đứng sau chống chỉ định nay phải mở bằng «có thể gây», «thận trọng»…
- Câu ngừng thuốc trước mổ của clopidogrel đúng theo nhãn nhưng nguy hiểm ở người có stent nếu đọc như lệnh. Câu nay mở bằng «không tự ngừng» và kèm dòng dành cho
  người có stent.
- Câu nhãn đặt vào mục nói về ngừng thuốc có thể đọc ngược: «không khuyến cáo ở người…» trong mục khuyên không kê thường quy khiến nhóm cần điều trị bị bỏ sót.

**Giới hạn.** Câu do máy soạn, mang dấu «chưa qua người kiểm». Nhãn là của Mỹ, có thể khác tờ hướng dẫn lưu hành ở Việt Nam. Danh sách chống chỉ định lớn dò theo từ
khoá ở mục chống chỉ định của nhãn, không thay việc đọc nhãn.

**Kiểm.** 87 phép thử; 63 đột biến đều đỏ, đối chứng xanh; 234 câu đối chiếu với nhãn đã tải, 0 câu sai. Ghi thật 412 ô vào 94 bảng: so từng mục với bản sao lưu, chỉ
trường `safety` khác, và cả 94 bảng qua cổng nghiêm ngặt.
