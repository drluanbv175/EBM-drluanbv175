# 08/12/2026 — Báo cáo lặp lại việc «cho bác sĩ» ngoài danh mục thẩm quyền (PMID 40905426)

**Bác sĩ hỏi (nguyên văn, 08/12/2026):** «PMID 40905426 (AUA): bác sĩ tự đọc rồi ghi kết luận thật đã xây dựng Research
Governor Agent và các nguyên tắc giải quyết vấn đề nhưng tại sao vấn những câu hỏi và lặp lại,hệ thống được xây dựng có
được ghi nhớ không».

## Hiện tượng (đo trên nhật ký phiên 6922b3da)
- Ba báo cáo liền (08/12 08:49 · 09:26 · ~18:30) đều có dòng «PMID 40905426 (AUA): bác sĩ tự đọc rồi ghi kết luận thật».
  Báo cáo 08:49 còn có dòng «Vẫn chờ lời bác sĩ: nạp hub (Cổng B), #557/#675…, và Q4-P2».
- Thực tế của mục đó: ITEM-24 `decision: notyet`, `appraisalCompleteness: partial`. Cổng `verify_dashboard.py --online
  --strict-sources` PASS (chỉ một cảnh báo nhãn «một phần»). Không cổng hay quyết định nào phụ thuộc việc đọc toàn văn.
  AUA, chủ tạp chí J Urol, cấm dùng nội dung với AI nên máy không đọc được. Muốn đổi khỏi `notyet` thì đó là TQ-04
  (đổi `decision`); khi chưa có ý định đó, việc đọc không phải việc phải trình.

## Nguyên nhân gốc
1. **Luật có, nhưng chỉ là chữ.** NTD-00 (máy quyết trước, chỉ trình việc thuộc 15 loại TQ), CLAUDE.md §0.10 và bộ nhớ
   `feedback-giao-viec-cho-governor-2026-12-03` đều được nạp mỗi phiên. Áp hay không vẫn do agent tự giác lúc viết báo cáo.
2. **Chốt máy không phủ báo cáo trong chat.** `nguyen_tac_duyet.py kiem-hom` chỉ kiểm dòng 👤 của
   `state/hom-viec.json`; báo cáo cuối lượt đi thẳng tới bác sĩ, không qua chốt nào.
3. **Nén ngữ cảnh chuyển «việc» chứ không chuyển «luật».** Bản tóm tắt khi nén ghi «Nhắc: 40905426 bác sĩ tự đọc» vào
   danh sách việc cần báo. Sau khi nén, agent chép lại y nguyên.
4. **Governor chỉ có hiến chương cho G0–G10.** Việc thuộc làn chứng cứ (dashboard) không có bộ quét «quyết trước» tương ứng.

## Cách vá
- **Hook Stop, mắt xích 3** (`tools/nhac_ban_giao_cuoi_luot.py`). Báo cáo cuối lượt có tiêu đề «Còn cần/chờ bác sĩ»
  (kể cả dòng «- Vẫn chờ lời bác sĩ: …») thì chốt kiểm từng mục. Mục thiếu mã `TQ-01…TQ-15`, mục đã trình ở lượt trước
  mà không ghi «(mới: …)», hoặc báo cáo dùng cụm §0.10 cấm ⇒ chặn dừng MỘT lần, bắt sửa báo cáo. Chốt chạy cả ở Cloud và
  khi không thấy thư mục bộ nhớ.
- **Xử lý tại nguồn ca 40905426:** máy đã quyết. ITEM-24 giữ `notyet`; nhãn «một phần — chưa đọc toàn văn» hiện trên
  bản đọc. Mục này không còn trong danh sách trình bác sĩ.
- **Bộ nhớ:** `feedback-khong-lap-viec-cho-bac-si-ngoai-tq.md` mở rộng luật Governor 03/12 sang làn chứng cứ.

## Kiểm hồi quy
- `tools/test_chot_bao_cao_tham_quyen_20261208.py`: 15 test, dùng nguyên văn khối «Còn cần bác sĩ» của báo cáo 09:26.
  57 test cũ của `tools/test_tu_ghi_nho_loi_dan_20261130.py` vẫn đạt.
- Đột biến: bắt 7/7 nhánh hành vi (bỏ kiểm mã TQ · bỏ kiểm lặp · bỏ tiền tố dòng mục · không dừng ở lần gọi công cụ cuối
  · bỏ cụm cấm · bỏ lối thoát «(mới:)» · trả về sớm khi thiếu bộ nhớ). Riêng đột biến «khoá không bỏ (mới:)» không tạo
  khác biệt hành vi quan sát được (mục kèm «(mới:)» không bao giờ bị chặn ở cả hai biến thể) ⇒ đột biến tương đương.

## Sự cố liên quan cùng ngày
Đối chiếu trước khi ghi sổ thì phát hiện ITEM-20 (IDSA 2025 cUTI) bị áp lệch khuyến nghị đã duyệt. Khuyến nghị là «giữ
na, tách mục ở bản sau», nhưng bản áp lúc 09:26 ghi mức IDSA vào `gradeLevel` (mod/vlow/low) cho ba mục tách. Đã đưa cả
ba về `na`; mức chắc chắn của IDSA chỉ còn ghi trong `gradeSource`. Bản trước khi sửa lưu ở
`EBM-Dashboards/_reskin_backup/20261208-truoc-sua-na-ITEM20/`. Sổ `quyet-dinh-da-duyet.json` ghi `gradeLevel: na` cho
ITEM-20/26/27; `kiem_quyet_dinh_da_duyet.py` cho kết quả ✓ 290 · 🔴 0 · ⚪ 0.
