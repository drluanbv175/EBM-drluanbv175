# 06/12/2026 — Mục bài báo «chưa đo» lọt chốt giả lập như đạt; chín chuẩn thiếu tiêu chí bản thảo

**Phát hiện:** 06/12/2026, khi vá TREND 2004 cho kịch bản trước–sau (nhật ký cùng ngày
`2026-12-06-k18-trend-truoc-sau-ban-thao.md`), trọn vòng đã XANH nhưng ba mục TREND vẫn «chưa đo». Đo tĩnh cùng ngày:
chín chuẩn còn mục «chỉ áp khi viết bài báo» không có tiêu chí K18 — STARD 2015 mục 1–2, TRIPOD+AI 2024 mục 1–2,
COREQ 2007 mục 30–32, SRQR 2014 S1–S2, SQUIRE 2.0 (14 mục), CHEERS 2022 mục 1, 2, 25, CARE 2013 mục 1–3c, PRIOR 2022
mục 2, STROBE-MR 2021 mục 16b.

**Nguyên nhân gốc (hai tầng):**
- `gia_lap_tron_vong._chuan_bao_cao` chỉ đếm mục «thiếu». Mục «chưa đo» cấp từng mục (không có tiêu chí bài báo, hoặc
  phần được chấm còn ô [CẦN…]) không vào danh sách nào, nên `kiem_gia_lap_16` cho qua như đạt. Trái nguyên tắc «chưa
  đo được ⇒ không bao giờ xanh».
- Bảng tiêu chí bản thảo `_GHI_DE` chưa phủ các mục chỉ áp cho bài báo của chín chuẩn trên. Bật chốt trước khi lấp
  tiêu chí sẽ làm kịch bản đỏ vì chưa có thước đo, nên hai việc phải làm cùng nhau: lấp tiêu chí trước, bật chốt sau.

**Lỗ hổng lộ ra khi đo trọn vòng sau khi có tiêu chí:**
- Bản thảo kinh tế y tế thiếu CHEERS 1 (tiêu đề không nêu đánh giá kinh tế), 2 (tóm tắt không có kết quả kinh tế có
  số, không có phân tích bất định) và 25 (khác biệt do sự tham gia của người bệnh). Tiêu chí CHEERS 2 ban đầu còn đạt
  giả nhờ «chi phí … 6 tháng» của dòng mục tiêu.
- Bản thảo mô hình dự báo thiếu TRIPOD+AI 2 mục T7† (loại mô hình, yếu tố dự báo, cách kiểm định nội).
- Bản thảo định tính và hỗn hợp thiếu COREQ 32 (chủ đề phụ, trường hợp khác biệt). Bản định tính còn bị báo thiếu
  COREQ 30 vì mã trích lời là mã bản gỡ băng («GB04»), mẫu mã cũ chỉ nhận P/NTG/ID/PV/TL/N.

**Cách vá (repo y khoa):**
- K18: tiêu chí cho 35 mục theo nguyên văn bảng gốc. `TRICH_LOI_MA` nhận mã 1–4 chữ cái dính số, loại «năm 2024»,
  «tuổi 54». CHEERS 2 đòi đại lượng gia tăng KÈM số (`KET_QUA_KINH_TE_SO`).
- Giả lập: `_chuan_bao_cao` ghi `chua_do_muc`; `kiem_gia_lap_16` trượt khi còn mục chưa đo.
- G7: dòng «Economic evaluation» (ΔC, ΔE, ICER, bootstrap, CEAC tại đúng ngưỡng WTP) và «Model development» (hồi
  quy logistic, yếu tố dự báo định trước, bootstrap) chép số G6 qua đúng đường tự kiểm của kết cục phụ — số không có
  nguyên văn trong tóm tắt G6 ⇒ ô [CẦN KẾT QUẢ THẬT]. Gợi ý tiêu đề CHEERS 1 khi SAP có §16.
- Hai lời khai tác giả mới trong `KHOA_TAC_GIA_BAN_THAO`: `patient_involvement_effect` (CHEERS 25) và
  `minor_themes_diverse_cases` (COREQ 32). Vắng ⇒ ô [CẦN] cùng dòng nhãn; máy không xếp chủ đề nào là «phụ».
- Kịch bản rct_kinh_te: tiêu đề nêu phân tích chi phí–hiệu quả, tác giả khai CHEERS 25. Kịch bản rct_hon_hop:
  tiêu đề nêu cấu phần định tính (SRQR S1 khuyến nghị); G7 gợi ý điều này cho đề tài hỗn hợp, dòng gợi ý không
  được tính là tiêu đề. Vai nhóm phân tích định tính
  giả lập xếp chủ đề phụ theo quy tắc định trước (chủ đề có ở dưới 1/5 số bản gỡ băng).
- Agent `viet-ban-thao`, `dieu-phoi-g7` (hai repo, trùng byte) được dạy luật mới.

**Kiểm hồi quy:** `tests/test_k18_chua_do_muc_20261206.py`, `tests/test_g7_muc_bai_bao_k18_20261206.py` (repo y
khoa) + 28 mục `K18CD-*` trong `config/dot_bien_dinh_ky.json`, cả 28 đột biến đỏ đúng chỗ. Trọn vòng có chốt «chưa đo»
(`kiem_gia_lap_16 --kich-ban <kb>` mã 0) cho chín kịch bản dùng các chuẩn này: rct_kinh_te, diagnostic,
diagnostic_chan_thuc, prediction, prediction_chan_thuc, rct_hon_hop, qualitative, qualitative_chan_thuc,
cross_sectional_doi_chung. Đo K18 trên bản thảo và báo cáo tổng hợp: 0 thiếu, 0 chưa đo, 0 cảnh báo. Lượt đo
đầu bắt thêm SRQR S1 cảnh báo ở rct_hon_hop, đã vá tại nguồn như trên. Chưa có kịch bản dùng SQUIRE, CARE, PRIOR
hay STROBE-MR; các mục đó được kiểm bằng test đơn vị trên bản thảo mẫu.
