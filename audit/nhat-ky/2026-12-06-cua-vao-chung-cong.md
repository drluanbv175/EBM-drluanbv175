# 06/12/2026 — Cửa vào chung G0–G10, chốt Q7 căn cứ nguyên tắc ↔ sổ quy chuẩn, ma trận chuỗi chuẩn theo cổng

**Câu hỏi của bác sĩ (06/12/2026):** «…với vấn đề về chuẩn hoá từ dữ liệu đầu vào, có bộ sinh riêng và cửa ra hay đầu
ra đã được đúng tiêu chuẩn, chuẩn mực quốc tế của từng cổng chưa. Nếu chưa hãy hoàn thiện cho tôi.»

## Đo trước khi vá (06/12/2026, repo y khoa nền 2cd9d365)

1. **Đầu vào bị nuốt im lặng.** Cổng chất lượng đọc `study_meta.json` thô: `G3.alpha = "0,05"` ⇒ «chưa khai»;
   `G2.registration_date = "15/01/2027"` ⇒ «chưa có ngày»; `G9.n_authors = "3"` ⇒ `run_g9_auto` TypeError; cờ xác nhận
   ghi `"true"` ⇒ cổng đọc `is True` nên coi là chưa xác nhận mà không báo lý do; tệp có BOM (Notepad trên Windows) ⇒
   `gate_contract.load_study_meta` trả `{}` và MỌI cổng coi như PI chưa quyết định gì. Cổng có thể PASS/BLOCK trên một
   quyết định mà nó không đọc được; `approve_gate` ký được trên nền đó.
2. **Căn cứ nguyên tắc không khép kín với sổ quy chuẩn.** 57 nguyên tắc cổng (bộ bác sĩ duyệt 30/11) viện dẫn 22 chuẩn
   KHÔNG có trong `config/lop_quy_chuan.json` (SPIRIT 2025, CONSORT 2025, STROBE, STARD 2015, TRIPOD+AI, PRISMA 2020,
   EQUATOR, REWARD, TOP 2025, WHO ICTRP, FINER, Singapore Statement, ICH E8(R1), GRAMMS, ICH E9, COSMIN, Gamble SAP,
   ASA p-value, SAMPL, Boutron spin, CRediT, FAIR) và 53 cặp (chuẩn, cổng) mà cổng không khai trong `STANDARDS_BASIS` —
   trong khi Q1–Q6 của lớp quy chuẩn vẫn xanh vì chỉ nhìn những gì sổ đã biết.
3. **Lệch định danh có sẵn.** `g10_quality_gate.STANDARDS_BASIS` ghi PMID bản Lancet (42290521) và JAMA (40228499) kèm
   DOI bản BMJ cho SPIRIT 2025/CONSORT 2025 — một mục trỏ hai bản đăng khác nhau. Mục FINER của G0 trỏ trang thư viện
   EQUATOR (không phải nguồn của FINER).

## Vá (PR y khoa nhánh `feat/chuan-dau-vao-cua-ra-cong-20261206`)

- `tools/cua_vao_cong.py`: hợp đồng đầu vào theo cổng (`HOP_DONG_VAO`) + bộ đọc chuẩn (số, nguyên, ngày, thời điểm, cờ);
  dấu phẩy thập phân, phần trăm, ngày kiểu Việt, thời điểm tương lai, cờ dạng chuỗi/số, BOM, JSON hỏng ⇒ LỖI kèm cách
  ghi chuẩn (không tự đổi giá trị). 11 bộ sinh gọi `CV.chan_neu_loi` TRƯỚC dòng ghi đầu tiên của `main()` (mã 2, không
  ghi checkpoint); `run_pipeline` báo `blocked_missing_input` với thông điệp cửa vào thay vì `needs_input` cũ của
  checkpoint; `approve_gate._ky` gọi `_chot_cua_vao` trước `_chot_ba_truc`.
- 11 cổng: thêm 52 mục cơ sở chuẩn đã xác minh qua PubMed/trang chính thức; sửa cặp PMID–DOI ở G10 (40294953 ↔
  10.1136/bmj-2024-081477; 40228833 ↔ 10.1136/bmj-2024-081123); FINER của G0 ⇒ Fandino 2019 (PMID 31462805).
- Sổ quy chuẩn 14 ⇒ 36 chuẩn, mỗi chuẩn có `khop_can_cu`, ngày + căn cứ rà soát; khoá `can_cu_noi_bo` cho Nguyên tắc
  tổng/lời duyệt của bác sĩ.
- `tools/lop_quy_chuan.py` Q7: mỗi mảnh căn cứ (tách «;»/« + » ngoài ngoặc, «TRIPOD+AI» giữ nguyên) khớp một chuẩn trong
  sổ hoặc là căn cứ nội bộ đúng mẫu; mọi chuẩn khớp phải gắn cổng của nguyên tắc ⇒ cùng Q6 thành chuỗi khép kín
  «nguyên tắc ở G viện dẫn X ⇒ `STANDARDS_BASIS` của G khai X». Lệnh `can-cu` in từng mảnh → mã chuẩn.
- `tools/chuoi_chuan_cong.py`: ma trận 11 cổng × (V cửa vào · S bộ sinh riêng · R-ND cửa ra nội dung · R-TB cửa ra
  trình bày) + dòng Toàn hệ; ⚪ không bao giờ tính đạt (mã 2). Đo thật sau vá: V/S/R-ND 🟢 cả 11 cổng; R-TB ⚪ vì bộ kiểm
  trình bày (`kiem_trinh_bay_nghien_cuu.py`) thuộc làn PR y khoa #540 chưa gộp — thử trước với bộ kiểm đó: cột gắn đúng
  cổng (G6 qua khuôn chuỗi `_RUN_CLI_TEMPLATE`) và dồn phần còn lại vào Toàn hệ.
- Agent `dieu-phoi-nghien-cuu` (bản cặp trùng byte ở hai repo): học cửa vào, Q7, ma trận; với đề tài thật chỉ trình
  trường sai + cách ghi chuẩn, KHÔNG tự ghi `gate_params`.

## Kiểm hồi quy

- Test: `tests/test_cua_vao_cong_20261206.py` (89), `tests/test_lop_quy_chuan_q7_20261206.py`, cập nhật
  `tests/test_lop_quy_chuan_20261203.py` (bảy phép đo), `tests/test_chuoi_chuan_cong_20261206.py` (38).
- Đột biến (sổ `config/dot_bien_dinh_ky.json`): 10 ca CV-*, 7 ca LQ-Q7-*/LQ-PMID-DOI-G10, 12 ca CCC-* — 29/29 bị bắt.
  CV-BOM sống sót lần đầu: khi bỏ nhánh BOM, `json.loads` vẫn báo lỗi có chữ «BOM» nên test chỉ khớp chuỗi «BOM» xanh
  giả ⇒ siết test khớp đúng phát hiện BOM riêng kèm cách ghi chuẩn (sửa test, không nới chốt).
- Bẫy gặp khi đo: pytest toàn phần chạy NỀN trong lúc sửa `g9_quality_gate.py` báo một ca đỏ giả
  (`inspect.getsource` đọc tệp đã đổi số dòng so với mô-đun đã nạp) — chạy lại trên cây đứng yên thì xanh. Đừng sửa
  tệp mã trong lúc pytest nền còn chạy trên cùng cây.

Cần bác sĩ kiểm chứng.
