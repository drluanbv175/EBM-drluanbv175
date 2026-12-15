# Đánh giá cổng G0 — Câu hỏi nghiên cứu & tính khả thi (08/12/2026)

Yêu cầu của bác sĩ (nguyên văn, 08/12/2026): «Đánh giá cho tôi một cách chi tiết về cổng G0».
Phạm vi theo chỉ thị trước đó của bác sĩ: đánh giá **năng lực hệ thống** để chạy G0 tự động cho MỌI đề tài, không đánh giá
tiến độ của C1a/BTM.

Đo trên mã sống repo y khoa, nhánh `feat/r1-1-2-design-gap-remediation` @ 82a15688 (cộng nhánh làm việc của việc 3, nhánh này
không đụng G0). Chỉ đọc; chưa sửa gì ở G0. Thí nghiệm chạy trên bản sao giả lập trong thư mục tạm, không chạm exports thật.

## 1. Hiện trạng đo được

| Hạng mục | Số đo | Nguồn |
|---|---|---|
| Nguyên tắc riêng G0 đã duyệt | 5 (NTC-G0-1…5), phủ đủ 17/17 tiêu chí | `config/nguyen_tac_cong.json` |
| Tiêu chí cổng | 17 = 9 máy (G0-AUTO-00…08) + 8 người (G0-HUMAN-01…08) | `tools/g0_quality_gate.py` (1 342 dòng) |
| Trạng thái đầu ra | 3 mức: BLOCKED · DRAFT_READY_NEEDS_HUMAN_REVIEW · PASS_G0_CONFIRMED (mã thoát 0/2/3) | như trên |
| Bộ máy | `run_g0_auto.py` (2 134 dòng: tìm PubMed thật 5 nhánh, tra ClinicalTrials.gov, phân tích khoảng trống, dựng A1, guardrail R1–R7) · `g0_tong_hop.py` (T3/T4) · `trial_registry.py` (dùng chung với G2) · `khung_de_tai.py` · `ten_de_tai.py` · `kiem_tong_quan_g0_api.py` (thí điểm kiểm bằng API) | `tools/` — 5 175 dòng |
| Nhiệm vụ agent | 4: T1 câu hỏi (`cau-hoi-nghien-cuu`) · T2 · T3 tổng hợp bằng chứng (`tong-quan-y-van`) · T4 khoảng trống (`khoang-trong-nghien-cuu`); điều phối `dieu-phoi-g0` | `tools/hoi_dong_cong.py` NHIEM_VU G0 |
| Agent phụ trách | `cau-hoi-nghien-cuu`, `khoang-trong-nghien-cuu`, `dieu-phoi-g0`: tiêu chuẩn hoàn thiện C1–C6 **ĐẠT** | `tools/tieu_chuan_hoan_thien.py --agent …` |
| Test liên quan G0 | 70 tệp: **1 526 đạt · 2 hỏng · 1 bỏ qua** (4 phút 36 giây). Cả 2 test hỏng nằm ở `test_phan_cong_cong_cu_20261122.py`, không do logic G0: công cụ mới `mo_hinh_mot_nhanh.py` của việc 3 chưa được bản sao agent `phan-tich-thong-ke` trong repo y khoa nhắc tới. PR gốc #676 đã gộp hôm nay nên lần đồng bộ agent tới sẽ xử lý | log chạy 08/12 |
| Đột biến định kỳ trên công cụ G0 | **1 mục** (ở `run_g0_auto.py`) cho 5 175 dòng mã. So sánh: G6 có 73, G7 có 103, G3 có 26, G4 có 14 | `config/dot_bien_dinh_ky.json` (1 231 mục) |
| Cổng sau dựa vào G0 | G1 chặn khi G0 chấm sống chưa đạt · nhất quán xuyên cổng (`nhat_quan_xuyen_cong`, ví dụ trục thời điểm kết cục) | `g1_quality_gate.py`, `nhat_quan_xuyen_cong.py` |

## 2. Đối chiếu năm nguyên tắc G0 và phân vai của bác sĩ

| Nguyên tắc | Đã có (mã sống) | Khoảng hở (đã đo) |
|---|---|---|
| **NTC-G0-1** Câu hỏi: PICO/PECO đủ 4 thành phần · MỘT kết cục chính đo được, có thời điểm · H0/H1 + chiều + loại kiểm định · loại câu hỏi | HUMAN-01…04 đọc `gate_params.G0`; ô còn nhãn nháp «[CẦN…]» thì không tính; câu hỏi điều trị/chẩn đoán/tiên lượng/tác hại mà khai «mô tả» phải có lý do bằng chữ; đếm kết cục chính duy nhất; HUMAN-07 xác nhận gắn **dấu vân tay nội dung** | (a) **Khung cứng 4 ô P/I/C/O cho mọi loại đề tài.** Tổng quan phạm vi (PCC) và định tính (SPIDER/PICo) phải "lách" bằng cách ghi «không có nhóm so sánh — mô tả». Lệch với khâu sau: biến thể `scoping_review` trong `bien_the_thiet_ke.py` đã đòi mục «Khung câu hỏi PCC» ở đề cương, nhưng G0 vẫn đòi PICO. (b) **Danh sách loại câu hỏi có 7 loại** (treatment · diagnosis · prognosis · harm · descriptive · qualitative · prediction_model), chưa có kinh tế y tế, thuộc tính đo lường/công cụ, sàng lọc, căn nguyên/nguy cơ. (c) **Kết cục chính không được đối chiếu bộ kết cục cốt lõi (core outcome set)** và không hỏi kết cục có quan trọng với người bệnh không |
| **NTC-G0-2** Khoảng trống dựa trên PMID thật, số hit thật, truy vấn phủ PICO, người thật đọc lại | AUTO-02 (≥1 PMID thật) · AUTO-03 (số hit THẬT: đối chiếu danh sách nhánh mong đợi, nhánh lỗi không được dán nhãn "thật") · AUTO-08 (truy vấn phủ khái niệm P · I/E · O đã chốt) · HUMAN-06; mọi câu phủ định ghi rõ PHẠM VI («trong PubMed, truy vấn G0…»); thiết kế không can thiệp thì không báo «chưa có RCT» là khoảng trống | (d) **Cổng chấm không đòi tệp T3/T4** — xem thí nghiệm ở mục 3. (e) **Phân tích khoảng trống của máy dựa trên ngưỡng số hit** (≥3 SR/MA ⇒ «MẠNH»…), chưa sàng lọc mức liên quan và **không nêu LÝ DO** của khoảng trống (thiếu/không chính xác · sai lệch · không nhất quán · sai thông tin). Phần đọc chất lượng giao cho T3/T4 — đúng hướng, nhưng hở như (d) |
| **NTC-G0-3** Tra đăng ký | AUTO-06 tra ClinicalTrials.gov API v2 (có `overallStatus` để trả lời "có ai ĐANG làm không") · HUMAN-08 PI tự tra WHO ICTRP + PROSPERO và đánh giá chồng lấn | Tra ICTRP/PROSPERO bằng máy: **chưa đo được** khả năng (chưa thử API/điều khoản) — không kết luận có hay không |
| **NTC-G0-4** FINER 5/5 có lý do | HUMAN-05; chưa ĐẠT thì G1 chặn | F (khả thi) và E (đạo đức) không đối chiếu với G3/G2 sau này — đúng với vai trò G0 là đánh giá sơ bộ, chỉ ghi nhận |
| **NTC-G0-5** Không PII; checkpoint/A1 đủ cho cổng sau | AUTO-07 quét PII ở mọi khoá `gate_params.G0` + chủ đề · AUTO-00 guardrail R1–R7 · AUTO-04/05 kiểm cấu trúc checkpoint/A1 | AUTO-04/05 là kiểm **cấu trúc** (đủ trường/đủ phần), không phải kiểm chất lượng nội dung. Chất lượng do HUMAN + T3/T4 + hội đồng đảm nhận — chấp nhận được nếu (d) được đóng |
| **Phân vai** (bác sĩ 30/11: «bác sĩ chốt đề tài, mục tiêu, đưa số liệu thật — hệ làm mọi khâu còn lại») | Máy dựng nền bằng chứng thật cho PI viết câu hỏi | (f) **Máy không soạn nháp câu hỏi.** Docstring `run_g0_auto.py` (đính chính 27/07) ghi đúng: «Hệ KHÔNG suy ra PICO … bác sĩ phải TỰ VIẾT toàn bộ». Mọi ô P/I/C/O, kết cục, H0/H1 trong A1 là nhãn «[CẦN BÁC SĨ…]». Agent `cau-hoi-nghien-cuu` theo mô tả có nhiệm vụ "chuyển vấn đề thành PICO, đề xuất giả thuyết", nhưng chưa có tệp nháp máy đọc được và chưa có chốt kiểm nháp |
| **Luật §0.8** (kiểm đột biến là chuẩn cho mọi chốt) | 70 tệp test | (g) **1 đột biến định kỳ cho 17 tiêu chí** — 16 tiêu chí chưa có phép chứng minh rằng test sẽ đỏ khi luật bị phá |

## 3. Thí nghiệm kiểm khoảng hở (d) — cổng có đòi T3/T4 không

Bản sao exports của kịch bản giả lập `thuan_tap_mot_nhanh` (đã PASS_G0_CONFIRMED). Gọi `g0_quality_gate.evaluate_study(write=False)`:

| Bước | Kết quả chấm |
|---|---|
| Đủ tệp | PASS_G0_CONFIRMED |
| Xoá `G0_KHOANG_TRONG_<mã>.json` (T4) | **vẫn PASS_G0_CONFIRMED** |
| Xoá thêm `G0_TONG_HOP_BANG_CHUNG_<mã>.json` (T3) | DRAFT — chỉ vì G0-AUTO-05 thấy «danh mục đọc bổ sung: 3 mục lúc dựng, 0 mục hiện hành» |

Đối chiếu mã: `g0_quality_gate.py` chỉ gọi `g0_tong_hop.doc_danh_muc_bo_sung` (danh mục đọc), **không** gọi `kiem_tong_hop` / `kiem_khoang_trong`. `approve_gate.py`, `gate_contract.py`, `g1_quality_gate.py` cũng không gọi. Nơi duy nhất kiểm hai tệp này là `hoi_dong_cong.py trach-nhiem`, mà công cụ này là **tư vấn**.
⇒ Một đề tài **chưa từng làm T3/T4** (danh mục đọc bổ sung rỗng từ đầu) vẫn đạt G0 nếu PI xác nhận. Kết luận này suy từ mã cộng hai phép thử trên; kịch bản "chưa từng có T3/T4 rồi PI xác nhận" chưa chạy trọn vì phải ghi xác nhận giả lập.

Hệ quả nếu đóng hở này: cả hai đề tài thật hiện **đã có T3/T4 đạt kiểm máy** (`trach-nhiem --gate G0`: thiếu 0, lỗi máy 0 ở T3 và T4 của C1a lẫn BTM), nên không đề tài thật nào bị tụt.

## 4. Điểm mạnh (giữ nguyên)

1. **Không bịa:** mọi PMID lấy từ PubMed thật. Số hit chỉ được nhãn "THẬT" khi MỌI nhánh mong đợi tra được; nhánh lỗi được nêu tên. Ba lần vá (27–28/07) đã đóng đúng kiểu sai nguy hiểm nhất: số 0 bịa mang nhãn "thật".
2. **Khẳng định phủ định có phạm vi:** «không thấy SR/MA trong PubMed, truy vấn G0 …» — vá 10/10 sau khi câu «chưa có tổng quan» lan sang G1/G10 trái văn bản Bộ Y tế.
3. **Xác nhận gắn nội dung:** đổi chủ đề, đổi tập PMID, sửa PICO hay danh mục đọc bổ sung ⇒ dấu vân tay đổi ⇒ xác nhận cũ hết hiệu lực. Ví dụ: C1a có bản lưu ghi PASS, nhưng chấm sống ra DRAFT sau khi nội dung v2 đổi. Cơ chế này đang chạy đúng.
4. **Máy không ghi vào ô quyết định của người** (luật 15/11 sau sự cố G2): `gate_params.G0` chỉ do PI ghi.
5. **Phủ khái niệm** (AUTO-08), quét PII (AUTO-07), tra đăng ký đúng trường trạng thái, G1 chặn khi G0 chưa đạt, nhất quán xuyên cổng.
6. Agent, sổ phân công công cụ và hội đồng tư vấn (4 nhiệm vụ, đánh giá chéo, 2 điểm quyết định) đều đủ chuẩn C1–C6.

## 5. Đề xuất (xếp theo ưu tiên)

### A. Đóng khoảng hở ở cổng — cần duyệt ánh xạ hoặc nguyên tắc

| Mã | Đề xuất | Hở | Gắn nguyên tắc |
|---|---|---|---|
| Đ1 | **G0-AUTO-09:** T3 `G0_TONG_HOP_BANG_CHUNG` và T4 `G0_KHOANG_TRONG` phải tồn tại và đạt `kiem_tong_hop` / `kiem_khoang_trong` (hai hàm đã có, hội đồng đang dùng). Thiếu hoặc lỗi ⇒ REVIEW (G0 giữ DRAFT, không PASS) | (d) | NTC-G0-2 (chỉ thêm ánh xạ) |
| Đ2 | **Khung câu hỏi theo loại đề tài:** HUMAN-01 đọc khung hợp với loại câu hỏi/thiết kế: PICO/PECO; PCC cho tổng quan phạm vi (JBI — PMID 33038124); SPIDER cho định tính/hỗn hợp (PMID 22829486); khung chẩn đoán và dự báo [CẦN KIỂM CHỨNG nguồn trước khi đưa vào nguyên tắc]. Mỗi khung đủ thành phần của chính nó | (a) | **Sửa NTC-G0-1** — chữ hiện hành «PICO/PECO đủ 4 thành phần» đã khoá |
| Đ3 | **Kết cục chính đối chiếu bộ kết cục cốt lõi:** PI khai đã tra cơ sở dữ liệu COMET (Handbook v1.0 — PMID 28681707): có COS và dùng / có COS nhưng không dùng + lý do / chưa có COS; kèm câu «kết cục này quan trọng với người bệnh vì…» | (c) | **NTC-G0-6 MỚI** «Kết cục chính được đối chiếu bộ kết cục cốt lõi và quan trọng với người bệnh» |
| Đ4 | **Lý do của khoảng trống:** T4 phải nêu đặc trưng khoảng trống theo PICOS và **lý do** theo 4 nhóm của khung Robinson 2011 (PMID 21937195); câu hỏi mới phải dựa trên tổng quan hệ thống hiện có — nguyên tắc nghiên cứu dựa trên bằng chứng (Lund 2016 — PMID 27797786). Mở rộng `kiem_khoang_trong` | (e) | NTC-G0-2 (thêm ánh xạ, mở rộng phép kiểm) |
| Đ5 | Sự tham gia của người bệnh/công chúng khi chọn câu hỏi và kết cục (GRIPP2 — PMID 28768629): ghi có/không + lý do ở G0 để nối sang mục 19 G7 (đã có ở G7) | — | Tuỳ chọn — nguyên tắc mới |

### B. Bộ máy — không đổi nguyên tắc (hệ tự làm theo lệnh thường trực)

- **M1 Sổ đột biến G0** (hở g): mỗi tiêu chí trong 17 có ít nhất một đột biến làm chốt đỏ đúng chỗ rồi phục hồi xanh. Ước tính khoảng 30–40 mục; đưa vào `config/dot_bien_dinh_ky.json`. Làm đầu tiên vì nó bảo vệ mọi sửa đổi sau đó.
- **M2 Nháp câu hỏi của máy** (hở f): agent `cau-hoi-nghien-cuu` ghi tệp RIÊNG `G0_NHAP_CAU_HOI_<mã>.json`, gồm khung câu hỏi, các phương án kết cục chính, H0/H1 và FINER sơ bộ. Mỗi ô dẫn PMID từ T3 và dán nhãn «máy đề xuất». Thêm chốt kiểm máy cho tệp nháp. Máy **không** ghi vào `gate_params.G0`, nên HUMAN-01…07 vẫn do PI viết và chốt. Rủi ro cần canh: PI dễ chấp nhận nháp mà ít sửa (thiên lệch neo). Giảm bằng cách đưa 2–3 phương án và nêu rõ phương án nào yếu ở chỗ nào.
- **M3 Mở rộng loại câu hỏi** (hở b): thêm kinh tế y tế · thuộc tính đo lường · sàng lọc · căn nguyên/nguy cơ vào bảng chuẩn hoá dùng chung và ánh xạ thiết kế, đi cùng 6 biến thể thiết kế đang xây ở việc 3.
- **M4** Đo khả năng tra ICTRP/PROSPERO bằng máy (API, điều khoản) trước khi đề xuất gì thêm cho HUMAN-08.

### Thứ tự khuyến nghị
1. M1, để có lưới an toàn trước khi sửa cổng.
2. Đ1: hở đã chứng minh bằng thí nghiệm; không đề tài thật nào bị tụt.
3. Đ2 + M3, cùng lúc với các biến thể `scoping_review` / định tính của việc 3, để G0 và G1 dùng cùng một khung.
4. M2.
5. Đ4, rồi Đ3.
6. Đ5 nếu bác sĩ chọn.

## 6. Gói quyết định cho bác sĩ (NTD-00, 8 thành phần)

1. **Câu hỏi:** duyệt
   - (i) ánh xạ G0-AUTO-09 và phép kiểm lý do khoảng trống (Đ1, Đ4) → NTC-G0-2;
   - (ii) sửa chữ NTC-G0-1 từ «PICO/PECO đủ 4 thành phần» thành «khung câu hỏi phù hợp loại đề tài (PICO/PECO, PCC, SPIDER…) đủ thành phần của khung đó» (Đ2);
   - (iii) thêm NTC-G0-6 «Kết cục chính được đối chiếu bộ kết cục cốt lõi và quan trọng với người bệnh» (Đ3);
   - (iv) thêm nguyên tắc về sự tham gia của người bệnh (Đ5).
2. **Căn cứ:** mục 2–3 (đo trên mã sống + thí nghiệm). Nguồn phương pháp — cả sáu PMID đã kiểm có thật và kiểm rút bài 08/12 đều OK:
   - COMET Handbook (PMID 28681707, doi:10.1186/s13063-017-1978-4)
   - JBI scoping review (PMID 33038124, doi:10.11124/JBIES-20-00167)
   - SPIDER (PMID 22829486, doi:10.1177/1049732312452938)
   - Robinson 2011 (PMID 21937195, doi:10.1016/j.jclinepi.2011.06.009)
   - Lund 2016 (PMID 27797786, doi:10.1136/bmj.i5440)
   - GRIPP2 (PMID 28768629, doi:10.1136/bmj.j3453)
3. **Lựa chọn:** (a) duyệt cả (i)–(iv); (b) duyệt (i)+(ii)+(iii); (c) chỉ (i); (d) hoãn; (e) không làm.
4. **Khuyến nghị:** (b).
   - (i) đóng một hở đã chứng minh mà không tụt đề tài thật nào.
   - (ii) cần cho các biến thể tổng quan phạm vi/định tính đang xây, và xoá chỗ lệch G0↔G1.
   - (iii) là chuẩn quốc tế rộng rãi cho chọn kết cục.
   - (iv) để sau: G7 đã báo cáo theo GRIPP2, còn đưa lên G0 thì thêm việc cho PI mà lợi ích tại bối cảnh ngoại trú chưa đo.
5. **Hệ quả:**
   - G0 chặt hơn với đề tài MỚI.
   - Đề tài đã PASS mà nội dung không đổi thì vẫn giữ PASS với (i). Riêng (ii)/(iii) làm dấu vân tay đổi khi PI bổ sung trường mới, nên PI phải xác nhận lại G0 một lần.
   - C1a/BTM: T3/T4 đã đạt kiểm máy, nên không bị (i) ảnh hưởng.
6. **Đảo ngược/chi phí:**
   - Đảo ngược bằng một PR gỡ ánh xạ hoặc trả chữ nguyên tắc; khoá nguyên tắc tự báo đỏ nếu sửa không qua duyệt.
   - Chi phí: mỗi đề xuất A là một PR y khoa kèm PR cặp dạy agent. M1 là một PR lớn (khoảng 30–40 đột biến). Đây là ước tính, chưa đo.
7. **Hạn:** không gấp với C1a/BTM. Nên quyết (ii) trước khi làm biến thể `scoping_review` của việc 3, để không phải xây hai lần.
8. **Lệnh ghi (sau lời duyệt nguyên văn):**
   - ghi bản ghi `duyet_anh_xa` / nguyên tắc mới vào `config/nguyen_tac_cong.json` kèm `BAM_DA_DUYET` mới, cùng cách đã làm với G1-AUTO-08 ngày 04/12;
   - kiểm bằng `python3 tools/khoa_nguyen_tac.py` và `python3 tools/nguyen_tac_cong.py kiem-phu`.

Phần B (M1–M4) không đổi nguyên tắc nên hệ làm theo lệnh thường trực: mỗi PR qua CI rồi gộp.

## Kết quả phần B (cập nhật 08/12/2026 ~19h)

- **M1:** sổ đột biến G0 có 55 mục, bắt 55/55. PR y khoa #560 **ĐÃ GỘP** (162ac664).
- **Chuẩn G0-2026.2 (i)+(ii)+(iii) và M3:** PR y khoa #562 cùng PR gốc #679, đang ở dạng nháp chờ pytest trọn bộ và CI.
  - M3 thêm `economic` (CHEERS 2022, PMID 35017145), `measurement` (COSMIN, PMID 20494804 / 33818733) và `screening` (Wilson–Jungner, Andermann 2008, PMID 18438522).
  - Sổ đột biến tăng lên 1311 mục: 111 mục G0M\*/G0M3\* đo trên HEAD, 110 bị bắt ngay, 1 mục đã vá fixture.
- **M4 — đo khả năng máy tra ICTRP/PROSPERO.** Đây là ảnh chụp ngày 08/12/2026 từ trang chính thức; cần đo lại trước khi dùng.
  - **WHO ICTRP:**
    - Có «ICTRP Search Portal Web Service», nhưng phải xin quyền với WHO. Dịch vụ dành cho mục đích nghiên cứu, có thu phí bù chi phí.
    - «Crawling Service» chỉ dành cho tổ chức phù hợp Kế hoạch chiến lược ICTRP, cần tài khoản qua ictrpinfo@who.int; trang ghi hiện chưa mở.
    - Tải kết quả tìm kiếm thủ công từ cổng thì miễn phí, nhưng phải ghi ngày WHO xử lý dữ liệu.
  - **PROSPERO (CRD, York):** không thấy API công khai có tài liệu. Dữ liệu hàng loạt từng được cấp qua đơn vị vận hành (Metaxis), không qua kênh công khai.
  - **Kết luận đo:** máy KHÔNG có kênh hợp lệ, không cần tài khoản, để tra tự động hai sổ này. G0-HUMAN-08 giữ nguyên: PI tra tay và ghi `registry_manual_checked`. ClinicalTrials.gov vẫn do máy tra (API công khai).
  - Muốn máy tra ICTRP thì phải xin tài khoản web service của WHO. Việc tạo tài khoản và chấp nhận điều khoản thuộc thẩm quyền bác sĩ, nên hệ KHÔNG tự làm; đây là phương án để bác sĩ quyết khi cần.
  - Nguồn: [ICTRP Web Service](https://www.who.int/clinical-trials-registry-platform/the-ictrp-search-portal/ictrp-search-portal-web-service) · [Crawling Service — điều kiện](https://www.who.int/publications/m/item/who-ictrp-crawling-service---conditions-of-use) · [Tải bản ghi ICTRP](https://www.who.int/tools/clinical-trials-registry-platform/network/who-data-set/downloading-records-from-the-ictrp-database) · PROSPERO: Booth 2012 (doi:10.1186/2046-4053-1-2).
- **M2 — nháp câu hỏi của máy (cập nhật ~19h):** mã xong, chờ #562 gộp rồi mới mở PR (nhánh dựng trên #562).
  - Tệp TUỲ CHỌN `G0_NHAP_CAU_HOI_<mã>.json` (khuôn `g0/nhap_cau_hoi/v1`): 2–3 phương án — một phương án là chọn thay PI. Mỗi phương án đủ thành phần của khung (cùng bảng G0-HUMAN-01), một kết cục chính, H0/H1 khi có so sánh, **điểm yếu bắt buộc** (giảm thiên lệch neo), căn cứ PMID phải là bài đã sàng ở T3.
  - Máy KHÔNG ghi `gate_params.G0` và không được ghi khoá lựa chọn của PI (kiểm máy chặn). A1 trình nháp ở PHẦN 1 khi chưa chốt; PI đã chốt ⇒ chỉ một dòng «lịch sử»; tệp vắng ⇒ A1 y nguyên (đề tài đã khoá như BTM không đổi).
  - Không thêm tiêu chí cổng, không đổi nguyên tắc. Kiểm: 39 test mới; 24 đột biến, bắt 24/24.
  - Agent chỉ soạn khi G0 chưa khoá hoặc đang mở CAPA: sổ khoá băm mọi tệp `G0_*`, thêm tệp vào G0 đã khoá sẽ làm vỡ dấu khoá.
- **Phát hiện khi chạy pytest trọn bộ #562:** test đếm tổng tiêu chí còn ghi 226, thực tế 228 (thêm G0-AUTO-09 và G0-HUMAN-09). Đã sửa tại nguồn test kèm lý do; đây là cập nhật số đếm theo lời duyệt, không nới chốt.

Cần bác sĩ kiểm chứng.
