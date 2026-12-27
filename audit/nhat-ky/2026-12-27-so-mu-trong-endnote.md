# 27/12/2026 — Số mũ trong thư viện EndNote viết dính, tách rời hoặc nằm trong ngoặc (BH215)

**Lời bác sĩ, nguyên văn:** «số chú thích hoặc số mũ đôi phải đúng chuẩn định dạng»; «Tất cả vấn đề chỉnh bày phải đúng chuẩn định dạng».

**Hiện tượng.** Đo trên bản chép 8.719 bản ghi: 891 abstract gốc và 235 khối tiếng Việt có số mũ sai dạng, 15 tên bài hiện thẻ thô («<scp>TMD</scp>»). Có ba kiểu, mỗi kiểu một nguồn:
- Viết dính («kg/m2», «109/L», «dementia1-5»): công cụ nạp cũ đọc XML của PubMed bằng phép làm phẳng chữ.
- Tách rời («10 9 /L», «HbA 1c», «H + /K +»): bản nạp dự phòng qua Europe PMC thay thẻ bằng dấu cách.
- Nằm trong ngoặc («1.73 m(2)», «I(2) = 0%», «FEV(1)», «HbA(1c)»): chính PubMed ghi như vậy ở bài cũ.

**Cách vá.** `tools/so_mu_endnote.py` có hai phần. Hàm `chuan` là cửa chung cho mọi chữ ghi vào EndNote, nên lượt ghi sau không đưa «m2» trở lại; kiểu ngoặc chỉ đổi theo danh sách trắng vì «16(10):775» là số tạp chí, «HBsAg(+)» là kết quả xét nghiệm, «t(26)» là bậc tự do. Công cụ sửa thư viện tải bản PubMed của từng bài rồi ghép chữ thứ k với chữ thứ k: số nào PubMed in nhỏ thì thành số mũ, mọi thứ khác giữ của bản đang có.

**Vì sao không thay cả abstract bằng bản PubMed.** Thử trước rồi mới bỏ: bản PubMed dính «information.Objectives» và «pinteraction» (chỉ số dưới bằng chữ), nên thay cả đoạn thì sửa được số mũ mà hỏng chỗ khác.

**Bẫy gặp khi làm.** Abstract đổi «54 Fe» thành «⁵⁴Fe» thì bốn bản tóm tắt tiếng Việt viết «54Fe» bị chốt số từ chối, tức là lượt ghi sau sẽ gỡ chúng khỏi EndNote. Đo cả kho tóm tắt (3.485 mục) mới thấy; nay số in nhỏ của abstract cũng được tính là số có trong bài, 0 mục bị từ chối thêm, và «0.8520» ghép nhầm từ «0.85²⁰» vẫn bị bắt.

**Không ghi được.** Ô có chữ đậm hay nghiêng riêng (chủ yếu là ghi chú nghiên cứu của bác sĩ) chỉ được báo: lệnh của EndNote chỉ nhận chữ thường nên ghi vào là mất định dạng.

**Lượt ghi thật đầu tiên bị EndNote từ chối.** 13:19 ngày 27/12/2026: 20 tên bài đầu đọc lại không khớp, EndNote mở hộp thoại «Database Is Read-Only» và công cụ dừng, 0/926 ô được ghi. Thư viện trùng từng byte với bản sao lưu lấy ngay trước đó. Đây là lỗi đã biết khi thư viện nằm trong OneDrive (BH190): bác sĩ bấm OK, thoát rồi mở lại EndNote, sau đó chạy lại cùng lệnh.

**Ba trang trung tâm cũng hiện thẻ thô.** Bốn tên bài trong sổ cái mang sẵn thẻ của PubMed («≥35<sup>0</sup> weeks», «<i>Clostridioides difficile</i>»), trang thoát ký tự nên bác sĩ đọc thấy nguyên thẻ. `chuan_trang_trung_tam` nay đổi số trong <sup> thành ký tự mũ và bỏ thẻ còn lại; thẻ thật của trang và mã JavaScript giữ nguyên, sổ cái không đổi.

**Kiểm hồi quy.** `tools/test_so_mu_endnote_20261227.py`, chốt BH215. Đột biến 98/98 bị bắt (lượt đầu lọt 9 vì thiếu phép thử, 8 bản tương đương đã loại).
