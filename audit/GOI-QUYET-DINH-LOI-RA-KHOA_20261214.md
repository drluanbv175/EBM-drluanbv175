# GÓI QUYẾT ĐỊNH — LỐI RA khoá cổng · khoá đề tài · khoá hệ thống · 14/12/2026 19:15

Trả lời MỘT dòng, ví dụ: **«duyệt khuyến nghị Q1–Q5»** (hoặc nêu mục khác khuyến nghị: «Q1 B, Q3 chỉ a…»).
Mọi việc còn lại là của máy, tự chạy theo thứ tự ở mục cuối. Các ô hồ sơ Hội đồng Đạo đức không nằm trong gói này.

## Vì sao trước đây cứ quay vòng (nguyên nhân gốc, đã đo)

1. **Chỉ tiêu hiệu lực khoá không có lối ra.** Chỉ tiêu 03/12 «không còn lần mở khoá nào do lỗi hệ thống» được cài thành:
   mọi lần mở do lỗi hệ thống sau 03/12 ⇒ 🔴 vĩnh viễn. Bốn lần mở G0/G1 ngày 14/12 (cùng một nguyên nhân gốc: G0 soạn/kiểm
   từ tóm tắt) đã làm Research Governor báo «vỡ khoá» ở cả hai đề tài, và khoá ĐỀ TÀI không bao giờ đạt được nữa — sửa thêm
   bao nhiêu cũng không xanh. Hai lần mã hứng LH-04 còn bị gọi «TÁI DIỄN cùng loại» dù chỉ là một sự cố phát hiện ở hai nơi.
2. **Mỗi lần sửa nguồn mở lại khoá (đúng P-13) nhưng lượt chốt lại của người không được trình gọn** — chờ nhau theo chuỗi.
3. **Điều kiện (9) của khoá hệ thống mất hiệu lực sau mỗi lần gộp** vào vùng khoá ⇒ phải đo đột biến lại trên HEAD cuối.
   Việc này máy tự lo: gom mọi PR vào trước, đo MỘT lần, khoá MỘT lần.

Phần máy đã làm trong lượt này: sửa nguồn G0 hai đề tài (#652 ĐÃ GỘP, #654 chờ CI), phòng tái diễn (#653, gốc #771 chờ CI),
dựng sẵn bản sửa chỉ tiêu hiệu lực khoá (Q1 — PR nháp yk #655 + gốc #775, 44 test + 6/6 đột biến), chạy khô đường xác
nhận lại G0 (BTM: dự kiến PASS), ước chi API (Q3).

---

## Q1 · Chỉ tiêu hiệu lực khoá — đánh giá theo cơ chế + thời điểm biện pháp (TQ-11 · sửa luật đã duyệt)

- **Câu hỏi:** đổi cách đo chỉ tiêu 03/12 sang «đóng vòng theo cơ chế» như PR nháp yk #655 + gốc #775?
- **Căn cứ:** lời bác sĩ 03/12 «Nếu một lỗi hệ thống cùng loại tái diễn thì Research Governor báo đỏ. Chỉ tiêu: không còn
  lần mở khoá nào do lỗi hệ thống.» · ISO 9001:2015 §10.2.1 (d) — xem lại hiệu lực của hành động khắc phục · đo
  `so_khoa.py hieu-luc`: C1a 🔴 (2), BTM 🔴 (2) — bốn lần mở 14/12 ghi LH-04.
- **Lựa chọn:**
  - **D — duyệt bản sửa (khuyến nghị).** Lần mở do lỗi hệ thống 🔴 cho tới khi cơ chế của nó có biện pháp hiệu lực SAU lần
    mở; biện pháp đã hiệu lực mà lỗi vẫn xảy ra ⇒ 🔴 tới khi tăng cường; LH-04 phải gắn sang cơ chế có biện pháp (vết nối
    đuôi, có chốt máy + bằng chứng). Chỉ tiêu nguyên văn của bác sĩ LUÔN in kèm số thật («2 lần — KHÔNG đạt»).
  - A — giữ nguyên: 🔴 vĩnh viễn; khoá đề tài của C1a và BTM chỉ qua được bằng quyết định cho qua (TQ-03) mỗi lần khoá.
  - C — hoãn: như A cho tới khi quyết.
- **Khuyến nghị: D.** Đổi so với khuyến nghị A trong tệp kiểm kê lúc 19:50: A không che kết quả nhưng KHÔNG có lối ra — mỗi
  lần khoá đề tài lại phải xin cho qua, đúng vòng lặp bác sĩ phản ánh. D không dời mốc, không xoá lần lỗi nào; 🔴 nghĩa là
  «hành động khắc phục chưa xong hoặc chưa hiệu lực», đúng ý «tái diễn thì báo đỏ».
- **Hệ quả:** đo trên bản sao sổ QMS: sau khi gắn 4 lần mở 14/12 → LH-05 (biện pháp #653) ⇒ hiệu lực khoá 🟢 cả hai đề tài,
  dòng chỉ tiêu gốc vẫn in «2 lần, KHÔNG đạt». Lỗi LH-05 xảy ra lần nữa sau 14/12 ⇒ 🔴 «TÁI DIỄN».
- **Đảo ngược / chi phí:** đóng hai PR (chưa gộp thì không đổi gì); đã gộp thì hoàn nguyên PR — sự kiện gắn cơ chế còn trong
  vết nhưng mã cũ bỏ qua nó. 0 USD.
- **Hạn:** trước khi xét khoá đề tài; không chặn khoá cổng hay khoá hệ thống.
- **Lệnh ghi (máy làm sau lời duyệt):** `khoa_he_thong.py them-thay-doi` (căn cứ pr:#655) → gộp #655 + #775 →
  `so_khoa.py gan-co-che --study <mã> --stt <75|76 C1a · 93|94 BTM> --ma-loi LH-05 --chot tests/test_kiem_tong_quan_g0_toan_van_20261214.py --bang-chung pr:#653 --vai agent --ma dieu-phoi-g0 --ghi`.

## Q2 · Chốt lại G0 sau khi sửa nguồn (TQ-01 nội dung đề tài · TQ-02 xác nhận của PI)

**Q2a — C1a: câu biện minh tính mới** (`study_meta.json → gate_params.G0.novelty_justification`, ô của chủ nhiệm)
- **Câu hỏi:** thay câu hiện hành bằng câu đề xuất ở `audit/GOI-KY-CONG-VA-KHOA-HE-THONG_20261214.md` §2.0a?
- **Căn cứ:** câu hiện hành viết «chưa thấy nghiên cứu gắn hài lòng với thời gian chờ lấy từ mốc HIS», nhưng toàn văn tài
  liệu [7] (doi:10.52163/yhc.v67i7.5934, tr.223 mục 2.5) lấy thời gian chờ từ bệnh án điện tử, kết cục là hài lòng VỀ THỜI
  GIAN KHÁM, chỉ χ². Bảng G0, khoảng trống, đề cương đã sửa theo toàn văn (#652 đã gộp); câu này là chỗ cuối còn khẳng định cũ.
- **Lựa chọn:** **A dán câu đề xuất (khuyến nghị)** · B tự viết câu khác · C giữ câu cũ (G0 khoá lại với một khẳng định trái
  toàn văn [7]) · D hoãn (G0/G1 C1a mở, G2 chưa sinh lại được).
- **Hệ quả A:** dấu vân tay G0 đổi sang `e5da2ebb3bc8910f`; máy khoá G0 v4 · G1 v3, sinh lại G2.
- **Đảo ngược / chi phí:** sửa lại câu rồi xác nhận lại (mở phiên bản mới theo P-13). 0 USD.
- **Hạn:** CAPA-20261214-01 hạn 13/01/2027.
- **Bác sĩ tự làm ở terminal (hai bước, ĐÚNG THỨ TỰ — chưa dán câu thì lệnh chỉ báo «đã PASS», không ghi gì; chạy ở cửa sổ Terminal, không qua dấu ! trong khung chat):** dán câu vào ô trên; rồi
  `cd "/Users/nguyenluan/Library/CloudStorage/OneDrive-Personal/Claude AI/medical-ebm-automation" && python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G0 --xac-nhan` và gõ DONG-Y.

**Q2b — BTM: xác nhận lại PICO trên nội dung G0 mới** (G0-HUMAN-07)
- **Căn cứ:** #654 sửa G0 tại nguồn ⇒ dấu `f776e17fdd834bf2` → `1dac6dadc7bebc1c`; chạy khô 19:13 trên nhánh #654: «Dự kiến
  sau khi xác nhận: PASS». G1 tự đạt.
- **Lựa chọn:** **A xác nhận (khuyến nghị)** · B không xác nhận (G0/G1 BTM mở) · C hoãn.
- **Bác sĩ tự làm ở terminal (một bước, SAU khi máy báo #654 đã gộp và cây chính đã kéo):**
  `cd "/Users/nguyenluan/Library/CloudStorage/OneDrive-Personal/Claude AI/medical-ebm-automation" && python3 tools/xac_nhan_lai_cong.py --study btm-dtd2-ngoai-tru-BVQY175 --gate G0 --xac-nhan` và gõ DONG-Y.
- **Đảo ngược / chi phí:** xác nhận lại lần nữa khi nội dung đổi. 0 USD. **Hạn:** 13/01/2027.

## Q3 · Chi Claude API cho hai lượt đánh giá độc lập (TQ-08)

- **Câu hỏi:** duyệt chi cho (a) kiểm lại tổng quan G0 bằng API trên bản ĐÃ SỬA (đánh giá lại sau sửa — nguyên tắc giải
  quyết vấn đề 6) và (b) Hội đồng Khoa học máy hai đề tài khi G0/G1 khoá lại?
- **Căn cứ:** báo cáo API hiện có là ảnh chụp TRƯỚC khi sửa (C1a G0 15 mục 27%, BTM G0 33 mục 39%); chạy khô 19:14:
  (a) C1a ~0,40 USD + BTM ~0,48 USD (15 lượt mỗi đề tài; bản #653 đọc thêm đoạn phương pháp toàn văn nên có thể cao hơn);
  (b) `hoi_dong_khoa_hoc.py uoc-tinh`: C1a ≈1,06 USD (trần 3,87) · BTM ≈0,95 USD (trần 3,41). Governor: HĐKH 1–4 ⚪ ở cả hai.
- **Lựa chọn:** **A duyệt cả (a) và (b), trần chung 9 USD (khuyến nghị)** · B chỉ (a), trần 2 USD · C không chi (chỉ còn
  chạy khô cục bộ, không có lượt chấm độc lập — HĐKH ⚪ ở mãi) · D hoãn.
- **Hệ quả A:** (a) chạy ngay sau khi #653 + #654 gộp; (b) chạy khi G0/G1 hai đề tài khoá lại. Báo số chi thật sau mỗi lượt.
- **Đảo ngược / chi phí:** chi rồi không hoàn; trần là trần, không phải lệnh chi hết.
- **Hạn:** không gấp; (a) nên trước khi khoá G0 v mới để chốt dựa trên kết quả kiểm sau sửa.
- **Lệnh ghi:** `api_khi_can.py --chay --duyet "<nguyên văn lời bác sĩ>"` rồi `kiem_tong_quan_g0_api.py --study <mã> --goi-api`.

## Q4 · Hạn CAPA-20261203-01 của C1a (20/12/2026) — công cụ CAPA giao việc chỉnh hạn cho bác sĩ

- **Câu hỏi:** dời hạn sang 31/01/2027?
- **Căn cứ:** hai việc còn lại là ký lại G4 (thống kê viên) và sinh lại + ký G10 (PI); theo NGUYÊN TẮC TỔNG cả hai đứng SAU G2,
  mà G2 C1a chờ quyết định Hội đồng Đạo đức — không thể xong trước 20/12 dù làm gì.
- **Lựa chọn:** **A dời 31/01/2027, ghi lý do phụ thuộc G2 (khuyến nghị)** · B giữ 20/12 (từ 21/12 CAPA quá hạn 🔴, không có
  hành động nào gỡ được) · C hoãn (như B).
- **Hệ quả A:** CAPA không báo quá hạn giả; tới 31/01 chưa có quyết định HĐĐĐ thì trình lại.
- **Đảo ngược / chi phí:** chỉnh hạn lần nữa. 0 USD. **Hạn quyết:** trước 20/12.
- **Lệnh ghi (máy chạy sau lời duyệt):** `capa.py cap-nhat CAPA-20261203-01 --study hai-long-benh-nhan-C1a-BVQY175 --tu-tep <tệp {"han_xu_ly": "2027-01-31"}>` (chỉ đổi đúng trường hạn).

## Q5 · C1a SAP §5 — cách tính KTC phân tích trung gian (TQ-04 · duyệt đặc tả thống kê)

- **Câu hỏi:** chọn phương pháp KTC cho §5 (áp dụng khi tới lượt G4, sau G2)?
- **Căn cứ:** biến trung gian và kết cục đều là `polr`; gói `mediation` với mô hình này chỉ ước lượng bằng bootstrap phi tham
  số (Tingley 2014, doi:10.18637/jss.v059.i05, Bảng 1); dữ liệu gom cụm theo bàn khám.
- **Lựa chọn:** **A bootstrap phi tham số lấy mẫu lại theo cụm bàn khám (khuyến nghị)** · B giữ quasi-Bayes, nêu KTC không tính
  gom cụm là hạn chế · C hoãn (G4 C1a không đạt AUTO-10).
- **Hệ quả A:** máy điền §5 khi tới lượt G4; KTC phản ánh gom cụm. Hai ô §19 (họ tên/đơn vị nhà thống kê; SOP đơn vị) là dữ
  kiện bác sĩ điền lúc ký G4 — không cần quyết bây giờ.
- **Đảo ngược / chi phí:** đổi trước khi G4 khoá thì không tốn gì; sau khoá phải mở phiên bản mới. 0 USD.
- **Hạn:** trước khi ký lại G4 STATISTICIAN.
- **Lệnh ghi:** máy sửa `G4_A5_SAP_FINAL_hai-long-benh-nhan-C1a-BVQY175.md` §5 khi tới lượt; `g4_quality_gate.py --no-write` kiểm.

---

## Sau khi bác sĩ trả lời — máy tự chạy theo thứ tự (không hỏi lại)

1. Chờ #653 · #654 · gốc #771 gộp (tự gộp khi CI xanh) → kéo cây chính. Q1 = D ⇒ ghi TD, gộp #655 + #775, gắn 4 lần mở → LH-05.
2. Q3 (a) ⇒ kiểm lại G0 bằng API hai đề tài; báo số chi và kết quả.
3. Đột biến trên HEAD cuối (`dot-bien-dinh-ky.yml`) → `khoa_he_thong.py kiem` → 9/9 ⇒ ghi khoá hệ thống v2 với lời bác sĩ đã có
   («Duyệt Claude API cho hai việc này và đảm bảo hoàn thiện mọi vấn đề sau đó kí cổng và hệ thống giúp tôi») + PR tệp sổ khoá.
4. Bác sĩ chạy Q2a/Q2b ở terminal ⇒ máy khoá G0/G1 phiên bản mới (`so_khoa.py chup --ghi`), đánh dấu khắc phục, đánh giá hiệu
   lực, đóng CAPA-20261214-01 hai đề tài; Q3 (b) ⇒ Hội đồng Khoa học máy.
5. Sinh lại G2 hai đề tài (`run_g2_auto.py`) + chấm; BTM soạn §19 SAP + ghi lại hợp đồng SAP khi tới lượt G4.

Cần bác sĩ kiểm chứng.

---

## Kết quả duyệt (14/12/2026 ~20:05)

Lời bác sĩ, nguyên văn: «duyệt Q1, Q3, Q4, Q5 và lịch hãy bỏ vấn đề thời gian ra cho tôi».

- **Q1 = D (duyệt):** máy ghi TD-20261214-v1-19 ở cây chính (vết hệ thống), chép `config/khoa_he_thong.json` vào nhánh #655, gộp #655 + gốc #775, rồi gắn 4 lần mở 14/12 → LH-05.
- **Q3 = A (duyệt, trần chung 9 USD):** (a) kiểm lại tổng quan G0 bằng API hai đề tài — ước chạy khô 20:00: C1a ≈0,55 USD · BTM ≈0,59 USD (bản #653 gửi kèm đoạn phương pháp toàn văn); (b) Hội đồng Khoa học máy khi tới lượt.
- **Q4 = A (duyệt):** CAPA-20261203-01 C1a `han_xu_ly` 2026-12-20 → 2027-01-31 (vết C1a stt 89; tác nhân ghi vai bac_si vì là quyết định của bác sĩ, máy thao tác).
- **Q5 = A (duyệt):** SAP C1a §5 — KTC phân tích trung gian bằng bootstrap phi tham số lấy mẫu lại theo cụm bàn khám (Tingley 2014, doi:10.18637/jss.v059.i05); máy sửa §5 khi tới lượt G4 (sau G2), kiểm bằng `g4_quality_gate.py --no-write`.
- **«lịch hãy bỏ vấn đề thời gian ra cho tôi»:** đã hỏi lại bác sĩ phạm vi (xem trả lời trong chat).
