# 05/12/2026 — Thẻ khuyến cáo trên vault chưa đạt chuẩn trình bày quốc tế; cụm «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» tràn khắp vault

**Bối cảnh.** Sau vòng 3 (PR #626), bác sĩ xem thẻ «Khuyến cáo ITEM-01» của hồ sơ COPD (đo phế dung) và yêu cầu nguyên văn:
«Với cách trình bày này cũng chưa đạt chuẩn,hãy chỉnh sửa thể hiện được văn phong,đạt chuẩn quốc tế;Bỏ dòng xác nhận tại đơn vị với
tất cả vấn đề tương tự ;Hãy hoàn thiện tất cả trong Obsidian». Giữa lượt, bác sĩ nói rõ phạm vi, nguyên văn:
«Chỉ là bỏ cụm từ [CẦN XÁC NHẬN TẠI ĐƠN VỊ]».

## Nguyên nhân gốc

1. **Thẻ dựng theo khung nội bộ, không theo chuẩn trình bày khuyến cáo.** Bảng «Thành phần | Nội dung» đánh ký hiệu khâu ①–⑤
   (khung tư duy của hệ, không phải của người đọc lâm sàng), lặp tên khuyến cáo ở hàng đầu, trộn nguồn với thiết kế trong một ô,
   viết «Người chấm», «Căn cứ chuẩn mực», «Dashboard chưa ghi …». Không có trích dẫn tài liệu tham khảo dù 7190/7190 mục dashboard
   có trường `references` (đo 05/12/2026).
2. **Nhãn «[CẦN XÁC NHẬN TẠI ĐƠN VỊ]» là lời nhắc nội bộ của dashboard, bị chép nguyên văn ra gương đọc.** Dashboard và kho tóm
   tắt ngày 05/12/2026 có 3934 ngoặc mang cụm này: 3868 ngoặc chỉ có cụm, 66 ngoặc kèm chữ khác («[CẦN XÁC NHẬN TẠI ĐƠN VỊ — CANMAT
   không nêu tần suất]», «[BHYT CẦN XÁC NHẬN TẠI ĐƠN VỊ]»). Bảng chỗ thiếu còn một luật «chờ bác sĩ xác nhận điều kiện tại đơn vị»
   và câu khoảng trống bối cảnh Việt Nam trích lại nhãn.
3. **Lượt sửa đầu đọc «tất cả vấn đề tương tự» quá rộng.** Bộ lọc đầu bỏ cả vế câu chứa nhãn và cả văn xuôi «… — cần xác nhận
   tại đơn vị» — tức là xoá cả nội dung lâm sàng quanh nhãn. Bác sĩ chỉnh lại: chỉ bỏ cụm từ. Bài học: lời dặn XOÁ có hai cách
   hiểu ⇒ chọn cách xoá ÍT nhất, đo trên dữ liệu thật, trình mẫu trước khi áp.
4. **Hàng «Hiệu quả trên kết cục» trình bày sai số liệu ở hai dạng dữ liệu.** `hieu_so` gắn nhãn «95% CI» lên mọi ô `ci` và bỏ
   tên kết cục khi không có ước lượng điểm — 162 mục ghi văn mô tả vào `ci` («8,83 so với 10,38 tử vong/1.000 người-năm; p=0,03…»)
   hiện thành «(95% CI 8,83 so với …)». 29 mục chỉ ghi chữ hiệu quả ở `effect.effectText` lồng — thẻ báo nhầm «chưa ghi nhận số
   liệu hiệu quả» (đo 05/12/2026, chỉ tính mục không có `effectText` cấp mục).

## Cách vá

- `tools/obsidian_van_de.py` (`PHIEN_BAN` 4):
  - `_the` dựng bảng hai cột, tên khuyến cáo ở hàng tiêu đề. Thứ tự hàng theo cách trình bày một khuyến cáo của GRADE/MAGICapp và
    RIGHT (mục 13a–c, 14): thực hành tại phòng khám → quyết định → mức chắc chắn (GRADE) → người đánh giá → cơ sở khuyến cáo →
    đối tượng → hiệu quả trên kết cục → tác hại và an toàn → theo dõi → bối cảnh Việt Nam → loại bằng chứng → tài liệu tham khảo
    (Vancouver, nguyên văn dashboard) → tài liệu gốc.
  - `loai_bang_chung` dịch đúng đầu chuỗi `design` tiếng Anh đã biết sang thuật ngữ tiếng Việt chuẩn, phần mô tả giữ nguyên văn;
    đầu chuỗi lạ giữ nguyên. Cột tóm tắt mục 5 đổi «Loại nguồn» thành «Loại bằng chứng» với chữ đầy đủ (không viết tắt «/»).
  - `bo_nhan_don_vi` / `bo_nhan_don_vi_data`: ngoặc chỉ có cụm ⇒ bỏ cả ngoặc và dọn dấu câu do chỗ bỏ để lại (khoảng trắng, «:»/«—»
    treo, ngoặc tròn rỗng, dấu phân cách lặp; nhãn đầu câu thì viết hoa chữ đầu phần còn lại). Ngoặc kèm chữ khác ⇒ chỉ bỏ cụm
    cùng dấu nối dính với nó, giữ ngoặc với phần chữ còn lại. Văn xuôi ngoài ngoặc, nhãn khác («[CẦN ĐỌC TOÀN VĂN]», «[CẦN XÁC
    NHẬN]», «[CẦN XÁC NHẬN TẠI CƠ SỞ]»), ngắt dòng: giữ nguyên. Chữ không có cụm trả nguyên đối tượng cũ.
  - `cho_dut` bỏ luật CHO «mục áp dụng mang nhãn [CẦN…]»; chú giải cột «Chờ bác sĩ duyệt» ở trang đầu bỏ vế «xác nhận điều kiện
    tại đơn vị» (hai chỗ này chỉ tồn tại vì nhãn).
- `tools/xuat_obsidian.py`: `bo_nhan_don_vi_vault` chạy ở đầu `dung_ban_sao` cho dữ liệu mọi chủ đề và kho tóm tắt tiếng Việt;
  `ChuDe.data_goc` giữ chữ gốc để khoảng trống «chưa có dữ liệu trong nước» (loại `boi_canh` của hợp đồng G0) vẫn đo đúng.
  `Muc.tai_lieu` nhận `references`. `hieu_so` chỉ gắn nhãn «95% CI» khi ô `ci` mở đầu bằng một khoảng số, luôn giữ tên kết cục;
  `chu_hieu_qua` đọc `effectText` cấp mục rồi tới dạng lồng.
- `tools/obsidian_khoang_trong.py`: câu khoảng trống bối cảnh Việt Nam nói thẳng khoảng trống, không trích nhãn.
- `tools/obsidian_dong_chay.py`: ô «Số nền tại đơn vị» hiện chữ đã bỏ cụm (luật nạp từ `obsidian_van_de`, một nguồn).
- Dashboard, bản đọc, PDF/Word tóm tắt KHÔNG đổi: vault là gương đọc một chiều.

## Kiểm hồi quy

- `tools/test_obsidian_van_de_20261205.py`: thẻ mới (thứ tự hàng, tiêu đề bảng, không còn chữ khuôn cũ, trích dẫn một/nhiều tài
  liệu), loại bằng chứng, bỏ cụm theo vị trí trong câu (câu mẫu từ dashboard thật), ngoặc kèm chữ khác giữ phần còn lại, chữ
  không phải cụm giữ nguyên đối tượng (văn xuôi, nhãn khác, NFD, ngắt dòng), dữ liệu lồng nhau, lọc kho tóm tắt mỗi bản một lần,
  khoảng trống đo trên chữ gốc, ô số nền, nạp luật khi chạy riêng, hiệu số và chữ hiệu quả lồng, quét toàn vault giả không còn cụm.
- Kiểm đột biến 60 đột biến trên luật mới, thẻ, hiệu số và chỗ nối: mỗi đột biến làm bộ test đỏ đúng chỗ, phục hồi xanh. Đột biến
  sống ở các lượt giữa đều do test thiếu ca (bổ sung ca, không nới assertion) hoặc nhánh mã thừa (bỏ nhánh).
- Sinh thử trên bản chép vault thật ngoài OneDrive trước khi áp: 0 ngoặc mang cụm ngoài «Ghi chú của tôi».
