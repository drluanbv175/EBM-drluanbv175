# 22/12/2026 — Sổ tra điểm khám chậm hơn dashboard mà không nói (BH194)

**Triệu chứng.** `tra_diem_kham.py "sốt xuất huyết dengue khi nào nhập viện"` trả thẻ WHO chung, không cho biết đã có bản Dengue riêng cùng ngày.

**Đo trên dữ liệu thật (22/12/2026).** 178/178 dashboard hiện hành mới hơn sổ `EBM_MASTER.json`: 61 lát cắt chưa từng nạp, 117 lát cắt còn bản cũ. 1.234 mục chưa vào sổ, 76 mục «Áp dụng». 67 thẻ khác quyết định, trong đó 45 thẻ sổ còn ghi «Áp dụng» mà bản hiện hành đã hạ xuống «Cân nhắc».

**Nguyên nhân gốc.** Công cụ chỉ đọc sổ; sổ chỉ đổi khi có lượt nạp được bác sĩ đồng ý. Không phép đo nào so sổ với dashboard, nên độ trễ của sổ vô hình: thẻ cũ in y hệt thẻ mới.

**Sửa.** `tools/ban_moi_chua_vao_so.py`: khối 🆕 dẫn tới dashboard có mục khớp mà chưa vào sổ; cờ 🟠/🟡 ngay ở thẻ mà bản hiện hành đã đổi. Không in nội dung chưa duyệt (N4). Không đo được ⇒ ⚪. Hòm việc có dòng 👤 «Sổ tra điểm khám chậm hơn dashboard».

**Bẫy.**
- So «đã có trong sổ» theo PMID là sai: một guideline sinh hàng chục mục cùng PMID.
- Khớp mục trên kho nhỏ làm từ thường thành từ hiếm: «gãy xương đùi trẻ em» từng dẫn sang tiên lượng động kinh. Vì vậy phải kiểm tên chủ đề có nói về điều đang hỏi không.
- Máy chủ MCP chỉ đọc: chỉ mục đọc ở `state/` thật nhưng không ghi, không phóng dựng nền.
- Lượt tra lạnh đã lên 0,9–1,0 giây khi sổ đạt 3.705 thẻ; `_gop_cum` có đường nhanh, còn khoảng 0,5 giây.
