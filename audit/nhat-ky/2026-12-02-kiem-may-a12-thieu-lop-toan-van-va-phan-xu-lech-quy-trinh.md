# 02/12/2026 — Kiểm máy A12 cho cờ đúng rất thấp, lớp toàn văn và G0 không nằm trong gói duyệt, quy trình phân xử bị bỏ quên lúc đầu

**Sự cố.** Lượt kiểm máy API ngày 02/12/2026 trên đề cương nộp BTM và C1a (A12 kiểm nội dung trích dẫn, PB phản biện
máy). Agent phân xử từng cờ bằng toàn văn (PMC, PDF EndNote) hoặc tóm tắt, ghi `duyet_kiem_may_api.py phan-xu`
(đo 02/12/2026 bằng `python3 tools/duyet_kiem_may_api.py tinh-trang --tat-ca`, repo y khoa):

| Báo cáo | Cờ máy | Máy đúng | Ghi chú |
|---|---|---|---|
| A12 BTM | 33 | 2 (6%) | [37] phạm vi «tám phòng khám ở bang Victoria», [61] «ít nhất bằng» chứ không «xấp xỉ» |
| A12 C1a | 25 | 0/24 (0%) | 1 mục chưa đủ căn cứ (cần PDF Browne & Cudeck 1992) |
| PB BTM | 4 | 1 (25%) | câu cụt «nêu ở mục 3.7.» |
| PB C1a | 2 | 0 | |

Agent còn tự phát hiện một lỗi máy không nêu: câu C089/C143 của C1a trích [29] bỏ sót kết quả ngược chiều ở Bảng 5
(chỉ số EQ-5D cao hơn đi với điểm hài lòng chung thấp hơn).

Ba lệch quy trình trong cùng phiên:
1. Lúc đầu agent đề xuất chuyển việc phân xử sang bác sĩ, trái quy định đã có (`binh-duyet.md` 21/11/2026: phát hiện
   của máy do HỆ phân xử, bác sĩ không duyệt; `kiem-chung-trich-dan.md`: A12 → lớp toàn văn → agent đọc toàn văn →
   `phan-xu`). Bác sĩ hỏi: «Kết quả kiểm (máy chỉ gợi ý) đã bám vào nguyên tắc giải quyết vấn đề chưa…».
2. `duyet_kiem_may_api.py` làm mất hiệu lực phân xử của cả lượt khi có lượt mới, thay vì từng mục (vá ở y khoa #480).
3. Lớp toàn văn (`kiem_trich_dan_toan_van.py`) và kiểm tổng quan G0-T3/T4 (`kiem_tong_quan_g0_api.py`) không có trong
   gói `api_khi_can.py` (chỉ biết A12 + phản biện máy) ⇒ «Toàn văn đã giải quyết 0», hai việc G0 bác sĩ đã duyệt
   trong «6 việc» không chạy.

**Nguyên nhân gốc.** A12 so câu với TIÊU ĐỀ + ABSTRACT (báo cáo ghi rõ), nên chi tiết chỉ có ở phương pháp/bảng của
toàn văn đều thành cờ. Lớp toàn văn có sẵn (lượt 21/11 gỡ 8/12 cặp BTM) nhưng gói duyệt chi không ghép nó với A12,
nên không chạy. Quy trình sau kiểm máy dựa vào việc agent nhớ quy định phân xử, không có chốt máy.

**Cách vá.**
- Repo y khoa: phân xử đủ 58/58 A12 + 6/6 PB (`PHAN_XU_KIEM_MAY_<mã>.json`); #480 giữ hiệu lực phân xử theo mục
  (14 test, đột biến 8/8); #481 sửa 5 đơn vị đề cương tại nguồn, sinh lại Word, sổ đọc K21 100%.
- Repo gốc (PR này): `api_khi_can.py` — mỗi việc A12 kéo theo việc LỚP TOÀN VĂN cùng đề tài, chạy SAU khi A12 ghi báo
  cáo mới (A12 chờ Batch/lỗi ⇒ hoãn, không chi); A12 còn hiệu lực, còn mục chưa phân xử mà lớp toàn văn khẳng định
  chưa chạy cho đúng lượt ⇒ cũng cần; thêm loại «G0» (kiểm tổng quan G0-T3/T4). Ước theo chi phí thật (lớp toàn văn
  đọc khoá `usd` của báo cáo JSON; sàn 0,30 · G0 sàn 0,50).
- CAPA hệ thống `CAPA-20261202-02` (repo y khoa `qms/`).

**Kiểm hồi quy.** `tools/test_api_khi_can_lop_toan_van_20261202.py` (26 test); đột biến 21/21 bị bắt, phục hồi xanh;
111 test `api_khi_can` xanh. Một test cũ (`test_api_khi_can_20261118.py`) đổi kỳ vọng có chủ ý: việc A12 nay kéo theo
lớp toàn văn — vẫn so khớp chính xác danh sách việc.

**Bài học.** Khi xử lý kết quả kiểm máy: đọc quy trình phân xử của agent chủ (`kiem-chung-trich-dan`, `binh-duyet`)
TRƯỚC khi đề xuất; phân xử là của hệ; cờ A12 chưa qua lớp toàn văn chỉ là gợi ý thô. Gói duyệt chi phải liệt kê đủ
các lớp kiểm của một việc, nếu không thì việc bác sĩ duyệt sẽ không chạy hết.
