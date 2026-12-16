# Kiểm chứng bản rà soát hệ 10 cổng [DỰ THẢO đám mây] trên Mac — 13/12/2026

**Nguồn bản rà:** phiên đám mây `session_014u2T41g4DEQ5NV2V2FmTcV`, gửi 13/12/2026 06:34Z. Bác sĩ dặn phiên đó (nguyên văn): «Gửi vào phiên Dữ liệu hệ thống quá lớn trên Claude Code để kiểm chứng và hoàn thiện cho hệ thống».
**Nơi đo:** Mac, cây chính repo y khoa `medical-ebm-automation` @ `5ef37b6f` (= origin), repo gốc @ `0c52f951`, có `EBM_WORKSPACE_ROOT`.
**Quy ước:** 🟢 đạt · 🔴 không đạt · ⚪ chưa đo được · [CẦN KIỂM CHỨNG] giữ nguyên nhãn · SOURCE_UNAVAILABLE = chưa đọc được nguồn chính thức.

## 1. Đối chiếu số đo (§2 của bản rà)

| Phép đo | Đám mây | Mac 13/12 | Kết luận |
|---|---|---|---|
| `nguyen_tac_cong kiem-phu` | ✅ 62 nguyên tắc / 11 cổng, 0 ⚪ | ✅ 62 / 11, 0 ⚪ | KHỚP |
| `lop_quy_chuan kiem` | 🟢 Q1–Q8, 92 chuẩn | 🟢 Q1–Q8, 92 chuẩn | KHỚP |
| `yeu_cau_hoan_thien kiem` (có kho gốc) | 26 🟢 · 1 🤖 (YC-21 thiếu `state/hom-viec.json`) | **27 🟢 · 0 🤖 · 0 👤 · 0 ⚪** | KHÁC — đám mây thiếu `state/`; trên Mac YC-21 đạt |
| `governor_nghien_cuu hien-chuong` | 0 🔴 · 0 ⚪ | 🟢 13 nguyên tắc · 30 yêu cầu · 23 chức năng | KHỚP |
| `khoa_he_thong kiem` | 🔴; (1) ⚪; (6) 🔴; (9) 🔴 | (1)–(5), (7), (8) 🟢; **(6) 🔴**; **(9) 🔴** (trục truy vết) | (1) KHÁC: trên Mac 🟢 · (6)/(9) KHỚP |

**Nguyên nhân gốc của (6):** lúc 13:09 repo gốc gộp #749/#750, làm đổi `.claude/agents/_CONNECTOR-CHUNG-CU.md`. Bản sao trong repo y khoa lệch byte với bản gốc. (9) đỏ theo (6) vì trục truy vết đòi bản sao trùng nguồn.
**Đường về 9/9:**
1. yk #635 đồng bộ bản sao (đã đối chiếu sha `3db9ac56` trùng nguồn gốc; tự gộp đã bật).
2. `ci-ok` của commit gộp.
3. Lượt đột biến toàn sổ 49077470642 trên đầu nhánh `84afacc8`, có merge-base `5ef37b6f`.
4. Đo lại `khoa_he_thong kiem`.

Gói TQ-11 trình lúc 12:56 trên `5ef37b6f` đã gắn «⛔ TẠM HẾT HIỆU LỰC». Gói sẽ trình lại với commit mới khi đủ 9/9.

## 2. Bốn điểm chặn K1–K4 (§1 của bản rà)

- **K1** (G5–G10 chưa có đề tài thật đi trọn): ĐÚNG. BTM đang ở G2 (thiếu G2-AUTO-05, G2-HUMAN-01/02). C1a ở G0, đang chặn bởi CAPA-20261203-01, hạn 20/12. G5–G10 mới được chứng minh trên 56 kịch bản giả lập (`gia-lap-ok` xanh).
- **K2** (khoá hệ thống chưa ghi lần nào): ĐÚNG. Hiện chờ 9/9 mới, rồi gói TQ-11.
- **K3** (chữ ký không chứng minh các vai do người khác nhau ký): ĐÚNG về bản chất HMAC. Đây là quyết định ed1 bắt buộc, đã có gói `audit/GOI-QUYET-DINH-ED1-BAT-BUOC_20261210.md` — không trình lại.
- **K4** (hệ còn biến động): ĐÚNG. Cổng chặn phù hợp là C3: khoá hệ thống, sau đó mọi thay đổi đi qua `them-thay-doi` / CAPA.

## 3. Chuẩn còn thiếu (§4.1) — kết quả đối chiếu sổ `config/lop_quy_chuan.json`

### 3.1 Bản rà ghi «thiếu» nhưng sổ ĐÃ CÓ
`EU-GMP-ANNEX-11` · `STROBE-2007` · `STROBE-EQUITY-2025` · `STROBE-MR-2021` · `LUAT-91-2025` (Luật Bảo vệ dữ liệu cá nhân) · `ND-356-2025`. Bản sửa Annex 11 (dự thảo 2025/26) chỉ cần theo dõi, chưa nạp.

### 3.2 Chuẩn báo cáo THIẾU THẬT — đã xác minh nguồn (theo PubMed, kiểm rút bài 13/12: ✅ cả 10 PMID, nguồn kết luận PubMed)

| Mã đề xuất | Nguồn chính (theo PubMed) | Ghi chú |
|---|---|---|
| SPIRIT-PRO 2018 | Calvert M et al. JAMA 2018 — PMID 29411037, [DOI 10.1001/jama.2017.21903](https://doi.org/10.1001/jama.2017.21903) | Đề cương thử nghiệm có kết cục do người bệnh báo cáo (PRO) |
| CONSORT-PRO 2013 | Calvert M et al. JAMA 2013 — PMID 23443445, [DOI 10.1001/jama.2013.879](https://doi.org/10.1001/jama.2013.879) | Bài báo thử nghiệm có PRO |
| CONSORT pilot/feasibility 2016 | Eldridge SM et al. BMJ 2016 — PMID 27777223, [DOI 10.1136/bmj.i5239](https://doi.org/10.1136/bmj.i5239) | Thử nghiệm thí điểm/khả thi ngẫu nhiên |
| SAGER 2016 | Heidari S et al. Res Integr Peer Rev 2016 — PMID 29451543, [DOI 10.1186/s41073-016-0007-6](https://doi.org/10.1186/s41073-016-0007-6) | Có **Publisher Correction** 2024: PMID 39707570, [DOI 10.1186/s41073-024-00155-7](https://doi.org/10.1186/s41073-024-00155-7) (đính chính, KHÔNG phải rút bài) |
| GRIPP2 2017 | Staniszewska S et al. BMJ 2017 — PMID 28768629, [DOI 10.1136/bmj.j3453](https://doi.org/10.1136/bmj.j3453) | Sự tham gia của người bệnh/công chúng (PPI) |
| CHART 2025 | CHART Collaborative, đồng xuất bản 01/08/2025: BMC Med PMID 40745595 ([DOI 10.1186/s12916-025-04274-w](https://doi.org/10.1186/s12916-025-04274-w)) · JAMA Netw Open PMID 40747871 ([DOI 10.1001/jamanetworkopen.2025.30220](https://doi.org/10.1001/jamanetworkopen.2025.30220)) · Artif Intell Med PMID 40753040 ([DOI 10.1016/j.artmed.2025.103222](https://doi.org/10.1016/j.artmed.2025.103222)) · Br J Surg PMID 40747825 ([DOI 10.1093/bjs/znaf142](https://doi.org/10.1093/bjs/znaf142)) | Nghiên cứu chatbot tư vấn sức khoẻ; 12 mục, 39 mục con |

**CONSORT-/SPIRIT-Outcomes 2022** (theo PubMed: PMID 36511921, [DOI 10.1001/jama.2022.21022](https://doi.org/10.1001/jama.2022.21022); PMID 36512367, [DOI 10.1001/jama.2022.21243](https://doi.org/10.1001/jama.2022.21243)):
- Tóm tắt CONSORT 2025 (PMID 40228833, [DOI 10.1136/bmj-2024-081123](https://doi.org/10.1136/bmj-2024-081123)) và SPIRIT 2025 (PMID 40294953, [DOI 10.1136/bmj-2024-081477](https://doi.org/10.1136/bmj-2024-081477)) ghi rõ: danh sách thay đổi được bổ sung khuyến nghị từ tác giả chính của các phần mở rộng Harms, **Outcomes**, Non-pharmacological Treatment; các mục then chốt của những phần mở rộng này được tích hợp.
- Hai chuẩn 2025 đã có trong sổ, nên Outcomes 2022 **không nạp như chuẩn riêng**; tránh chấm trùng mục.
- [CẦN KIỂM CHỨNG]: mức tích hợp từng mục. Muốn biết thì phải đối chiếu toàn văn bảng mục; tóm tắt chỉ nói «integrated several items».

**GRIPP2:** theo PubMed, SPIRIT 2025 đã thêm một mục mới về sự tham gia của người bệnh và công chúng trong thiết kế, triển khai và báo cáo thử nghiệm. Vì vậy GRIPP2 chủ yếu bổ sung cho các thiết kế KHÔNG phải thử nghiệm.

### 3.3 Chuẩn quản trị hệ, AI và pháp lý Việt Nam — SOURCE_UNAVAILABLE (chưa nạp)

| Mục bản rà | Trạng thái | Lý do |
|---|---|---|
| Luật Trí tuệ nhân tạo 134/2025/QH15 | ✅ ĐÃ ĐỌC NGUYÊN VĂN 13/12 (xem 3.4) · chưa nạp | Đọc trên vbpl.vn sau khi bác sĩ đồng ý hộp chính sách dữ liệu (lời bác sĩ 13/12: «đồng ý cho hộp chính sách dữ liệu của vbpl.vn để đọc nguyên văn») |
| NĐ 102/2025/NĐ-CP (dữ liệu y tế) | ✅ ĐÃ ĐỌC NGUYÊN VĂN 13/12 (xem 3.4) · chưa nạp · [CẦN XÁC NHẬN TẠI ĐƠN VỊ] | Như trên |
| Luật Dữ liệu 60/2024/QH15 | ✅ ĐÃ ĐỌC NGUYÊN VĂN 13/12 (xem 3.4) · chưa nạp · [CẦN KIỂM CHỨNG] tiêu chí dữ liệu cốt lõi/quan trọng | Như trên |
| GAMP 5 ấn bản 2 (ISPE 2022) | SOURCE_UNAVAILABLE · [CẦN KIỂM CHỨNG] | Tài liệu ISPE trả phí |
| ISO/IEC 42001:2023 | SOURCE_UNAVAILABLE | Chuẩn ISO trả phí |
| NIST AI RMF 1.0 + NIST AI 600-1 | ✅ ĐÃ ĐỌC NGUYÊN VĂN 13/12 (xem 3.5) · chưa nạp | PDF chính thức nvlpubs.nist.gov, tách chữ bằng pypdf |
| WHO — đạo đức và quản trị AI cho y tế, phần mô hình đa phương thức lớn | ✅ ĐÃ ĐỌC NGUYÊN VĂN 13/12 (bác sĩ đồng ý tải PDF; xem 3.5) · phiên bản 2024 đã phân định | Ánh xạ 6 dòng vào yk #638 (3 DAT · 3 CHUA_DO) |

**Vướng cấu trúc cần giải trước khi nạp nhóm 3.3:** sổ quy chuẩn đòi mỗi chuẩn có chuỗi phiên bản trong MÃ THI HÀNH (Q4, Q8 khép kín). Các chuẩn này quản trị HỆ (xác nhận hệ thống máy tính, quản lý AI), không phải tiêu chí của một cổng G. Có hai hướng:
- (a) gắn vào khoá hệ thống hoặc lớp Meta-Governance, có phép đo riêng;
- (b) gắn vào G2/G5/G9 khi có tiêu chí kiểm được.

Chưa có tiêu chí thì không nạp. Nạp mục sổ không có phép đo sẽ thành «chuẩn trên giấy».

### 3.4 Ba văn bản pháp quy Việt Nam — bản đọc nguyên văn 13/12/2026

Cả ba đọc trên **vbpl.vn** (CSDL quốc gia về pháp luật, Bộ Tư pháp). Mã băm SHA-256 tính trên `document.body.innerText` của trang, cắt tới trước chân trang «CƠ SỞ DỮ LIỆU QUỐC GIA VỀ PHÁP LUẬT», bỏ đầu trang và bộ đếm lượt xem. Mốc đầu: Luật 134 từ «Quốc hội ban hành Luật Trí tuệ nhân tạo» (giữ nguyên dòng trống); NĐ 102 từ «Số: 102/2025/NĐ-CP» và Luật 60 từ «Số: 60/2024/QH15» (gộp dòng trống liên tiếp thành một). Dùng để phát hiện văn bản đổi ở lần đọc sau.

| Văn bản | Trạng thái trên vbpl.vn | Nguồn | SHA-256 (13/12) |
|---|---|---|---|
| Luật Trí tuệ nhân tạo số 134/2025/QH15 — Quốc hội khoá XV thông qua 10/12/2025; 8 chương 35 điều | Hiệu lực 01/03/2026 (Điều 34), trừ nội dung chuyển tiếp ở Điều 35 | https://vbpl.vn/van-ban/chi-tiet/luat-tri-tue-nhan-tao-so-134-2025-qh15--69ba65c0-8a56-11f1-878c-399a87bcb3eb | `8e66dafb6f18d82296d436b396e3726c339d85b6646b165a10aab680bd97afba` |
| Nghị định 102/2025/NĐ-CP quy định quản lý dữ liệu y tế — ký 13/5/2025; 5 chương 26 điều | Còn hiệu lực; hiệu lực 01/07/2025 (Điều 25) | https://vbpl.vn/van-ban/chi-tiet/nghi-dinh-so-102-2025-nd-cp-quy-dinh-quan-ly-du-lieu-y-te--177782 | `3fca082ae698768410daee8067b23e1b4065b087e6db6f50ea297e61ebf9707c` |
| Luật Dữ liệu số 60/2024/QH15 — 46 điều | Còn hiệu lực; hiệu lực 01/07/2025 (Điều 45); thẻ «Các văn bản hợp nhất» chỉ liệt kê luật khác mà Luật Dữ liệu sửa đổi, không có bản hợp nhất sửa đổi Luật Dữ liệu | https://vbpl.vn/van-ban/chi-tiet/luat-du-lieu-so-60-2024-qh15--174877 | `475e43693b1ab2f3af9ccf91544a4321737ff91465deec33f143117c094e8bc7` |

**Điều khoản chạm hệ nghiên cứu** (diễn giải ngắn; nguyên văn ở nguồn):

| Điều khoản | Nội dung | Cổng liên quan |
|---|---|---|
| Luật 134/2025/QH15 Điều 6 khoản 3 | Ứng dụng AI trong nghiên cứu khoa học phải bảo đảm đạo đức nghiên cứu, liêm chính khoa học, phòng ngừa gian lận, đạo văn khi nghiên cứu và công bố | G9 (khai báo AI, liêm chính) · G7 |
| Luật 134/2025/QH15 Điều 6 khoản 2 điểm a | AI trong y tế được quản lý rủi ro chặt hơn: an toàn người bệnh, độ tin cậy trong điều kiện thực tế, bảo vệ dữ liệu sức khoẻ | G1 (đề tài đánh giá công cụ AI: CONSORT-AI/TRIPOD+AI/CHART) |
| Luật 134/2025/QH15 Điều 9, 11 | Ba mức rủi ro (cao · trung bình · thấp); trách nhiệm minh bạch khi AI tương tác với người, gắn nhãn nội dung do AI tạo | Hệ EBM Copilot (không phải cổng G) |
| Luật 134/2025/QH15 Điều 35 khoản 1 điểm a | Hệ AI **lĩnh vực y tế** đã vận hành trước 01/03/2026 có **18 tháng** để tuân thủ (tới khoảng 01/09/2027) | Hệ EBM Copilot — [CẦN KIỂM CHỨNG] hệ có thuộc «hệ thống AI» theo nghĩa của Luật không |
| NĐ 102/2025/NĐ-CP Điều 10 khoản 2 điểm c | Tổ chức, cá nhân ngoài điểm a, b khai thác **dữ liệu cá nhân** về y tế khi được **đơn vị quản lý, duy trì dữ liệu** VÀ **chủ thể dữ liệu** đồng ý | G2 (hồ sơ đạo đức, nghiên cứu hồi cứu bệnh án) · G5 |
| NĐ 102/2025/NĐ-CP Điều 9 khoản 2 điểm b | Thông tin tình trạng sức khoẻ, di truyền… được tiếp cận khi người đó đồng ý, tuân thủ pháp luật bảo vệ dữ liệu cá nhân | G2 · G5 |
| Luật 60/2024/QH15 Điều 23 khoản 2 điểm c | Dùng **nền tảng ở ngoài lãnh thổ Việt Nam** để xử lý **dữ liệu cốt lõi, dữ liệu quan trọng** là chuyển, xử lý xuyên biên giới | Mọi lượt gọi API/đám mây trên dữ liệu đề tài — [CẦN KIỂM CHỨNG] |
| Luật 60/2024/QH15 Điều 13 khoản 3 | Chính phủ quy định tiêu chí dữ liệu cốt lõi, dữ liệu quan trọng | Văn bản tiêu chí CHƯA đọc |

**Quyết định của hệ: chưa nạp ba văn bản thành chốt cổng — có lý do, không phải hoãn:**
1. Mỗi điều khoản trên chỉ biến thành tiêu chí đạt/không đạt sau một bước **diễn giải áp dụng pháp lý**, và chưa có căn cứ để máy tự kết luận bước đó:
   - NĐ 102 Điều 10 khoản 2: người nghiên cứu là nhân viên một bệnh viện công lập quân đội thuộc điểm a (cơ quan nhà nước, khai thác theo chức năng, nhiệm vụ) hay điểm c (cần hai lớp đồng ý)?
   - Nếu thuộc điểm c: quan hệ giữa yêu cầu đồng ý của chủ thể dữ liệu và quyết định miễn phiếu đồng ý của Hội đồng Đạo đức theo TT 43/2024 Điều 7 khoản 1 điểm b là gì?
   - Luật Dữ liệu Điều 23: dữ liệu đề tài có thuộc «cốt lõi/quan trọng» không phụ thuộc văn bản tiêu chí theo Điều 13 khoản 3, mà hệ chưa đọc.
2. Mã hoá một diễn giải chưa ai xác nhận thành chốt chặn sẽ làm cổng sai theo hướng khó thấy; mã hoá thành mục «đạt» thì là xanh giả. Đường đúng là ghi thành **câu hỏi cho đơn vị** trong gói hồ sơ đạo đức G2 của từng đề tài. Thẩm quyền trả lời thuộc Hội đồng Đạo đức / bộ phận pháp chế, quản lý dữ liệu của bệnh viện. Khi có câu trả lời thành văn, hệ mới dựng chốt có điều khoản, mục sổ quy chuẩn (`TIEN_TO_VN` + `dieu_khoan`), `STANDARDS_BASIS` và kiểm đột biến — đúng khuôn TT 43/2024 · Luật 91/2025 · NĐ 356/2025 đang có.
3. Luật 134/2025 Điều 6 khoản 3 trùng mục tiêu với chốt G9 đang thi hành: khai báo AI theo ICMJE, khối «Khai báo AI đúng công cụ/mục đích, con người chịu trách nhiệm và không tải dữ liệu nhạy cảm». Gắn điều khoản này làm căn cứ thứ hai của chốt G9 là việc kỹ thuật nhỏ. Nó vẫn thuộc sổ quy chuẩn (TQ-12) và sửa G9 đã khoá hệ, nên làm SAU khi ghi khoá hệ thống, kèm `them-thay-doi`.

### 3.5 NIST AI RMF 1.0 · NIST AI 600-1 · WHO LMM — bản đọc 13/12/2026

**Nguồn và băm (SHA-256 của tệp PDF gốc, chưa sửa):**

| Văn bản | Bản | Băm SHA-256 |
|---|---|---|
| NIST AI 100-1 «Artificial Intelligence Risk Management Framework (AI RMF 1.0)», doi:10.6028/NIST.AI.100-1 | Tháng 1/2023, 48 trang; NIST hẹn rà chính thức muộn nhất 2028 | `7576edb531d9848825814ee88e28b1795d3a84b435b4b797d3670eafdc4a89f1` |
| NIST AI 600-1 «AI RMF: Generative Artificial Intelligence Profile», doi:10.6028/NIST.AI.600-1 | Tháng 7/2024, 64 trang, bản chính thức (không phải dự thảo) | `6e73620ab6b64e90ef2c04bf0e0d6246185a2f4b1b13cab0df494496cff89b6a` |
| WHO «Ethics and governance of artificial intelligence for health: Guidance on large multi-modal models», ISBN 978-92-4-008475-9 | © WHO 2024, một ISBN điện tử (978-92-4-008475-9) và một ISBN bản in (978-92-4-008476-6); PDF dựng 21–22/12/2023; trích dẫn đề nghị «Geneva: World Health Organization; 2024». Ngày 25/03/2025 trên trang WHO là ngày cập nhật TRANG, không phải ấn bản mới. Giấy phép CC BY-NC-SA 3.0 IGO | `b85c025219cc483f1e05427290660f7c6cffc7830bf2e9f5af46e4045e011d41` (1 219 926 byte, đo trong trình duyệt) |

**Đối chiếu với cơ chế hệ đang có.** Mã hành động chép đúng từ văn bản; mô tả là diễn giải.

| Mã NIST | Nội dung (diễn giải) | Cơ chế hệ đang có | Đo được chưa |
|---|---|---|---|
| 600-1 MS-2.5-003 | Rà và xác minh nguồn, trích dẫn trong đầu ra AI, trước triển khai và khi giám sát | A12 + `check_citation_retraction.py` + `kiem-chung-trich-dan` | ✅ có test |
| 600-1 MP-2.3-003 | Triển khai và ghi lại kỹ thuật kiểm chứng sự kiện | A12 kiểm nội dung trích dẫn (API, có duyệt) | ✅ |
| 600-1 MP-2.3-001 | Đánh giá độ chính xác so với dữ liệu chuẩn | Bộ vàng K1–K4 | 🟠 phần B còn 40 mục chưa gắn nhãn |
| 600-1 GV-1.3-002 · RMF GOVERN 1.4 | Ngưỡng tối thiểu và quyết định triển khai «đạt/không đạt» | `khoa_he_thong.py kiem` 9 điều kiện + quality gate từng cổng | ✅ |
| 600-1 MS-2.8-003 | Lịch sử nội dung chống sửa, truy vết được | Chuỗi băm `VET_KIEM_TOAN.jsonl`, niêm phong sổ cái | ✅ |
| 600-1 MS-1.3-003 · RMF MEASURE 1.3 | Người đánh giá không trực tiếp phát triển hệ | G8 đòi báo cáo người phản biện THẬT; HĐKH máy chỉ là tư vấn | ✅ G8 · ⚪ chưa có người rà hệ độc lập |
| 600-1 MG-4.3-002 · RMF MANAGE 4.3 | Ghi và theo dõi lỗi, suýt lỗi, tác hại | `audit/nhat-ky/` + CAPA + bộ chốt bài học | ✅ |
| RMF MANAGE 4.1 · 600-1 MG-4.1-002 | Giám sát sau triển khai, nhất là bịa nội dung | Lịch nền, chốt hồi quy, kiểm rút bài định kỳ | ✅ |
| RMF MAP 3.5 | Quy trình giám sát của con người được định nghĩa và ghi lại | Cổng A/B/G, danh mục thẩm quyền đóng | ✅ |
| RMF GOVERN 1.6 · 600-1 GV-1.6-003 | Kiểm kê hệ AI kèm nguồn gốc dữ liệu, phiên bản | Sổ plugin một chủ, sổ agent | 🟠 chưa có sổ kiểm kê MÔ HÌNH (tên + phiên bản mô hình dùng ở từng bước) |

**Quyết định hệ.** Hai văn bản NIST là khung quản trị HỆ, không phải tiêu chí của một cổng G. Vì vậy chọn **hướng (a)**: gắn vào khoá hệ thống / Meta-Governance bằng một bảng ánh xạ «mã NIST ↔ chốt». Phép đo sẽ kiểm mỗi dòng ✅ có tệp test sống và test đạt; dòng 🟠/⚪ in «chưa đo được», không bao giờ xanh. Việc này đổi `tools/` + `config/` (VÙNG KHOÁ), nên làm SAU khi ghi khoá v1 và đi qua `khoa_he_thong.py them-thay-doi`. Hai khoảng trống mới lộ ra: sổ kiểm kê mô hình và người rà hệ độc lập. Cả hai vào danh sách việc sau khoá. WHO LMM chưa nạp vì chưa đọc được toàn văn: trang đọc được, nhưng lấy tệp PDF về máy để tách chữ là một lần tải tệp, cần lời đồng ý của bác sĩ.

**3.6 — WHO LMM 2024: đã đọc nguyên văn 13/12 (bác sĩ: «Đồng ý tải tệp PDF hướng dẫn mô hình ngôn ngữ lớn của WHO»).**
Tải bằng công cụ tải PDF trên máy về `~/Downloads/who_lmm_20261213/` (ngoài OneDrive); băm SHA-256 khớp lần đo trong
trình duyệt. Số trang dưới đây là TRANG IN (trang PDF = trang in + 18).

| Mã trong bảng ánh xạ (yk #638) | Nội dung WHO | Cơ chế của hệ | Trạng thái |
|---|---|---|---|
| WHO-LMM-2024 tr.18 trach-nhiem-tac-gia | LMM không gánh trách nhiệm tác giả; người dùng khai ở phương pháp và lời cảm ơn | G9 khai AI theo ICMJE Mục V (1/2026) | DAT |
| WHO-LMM-2024 tr.18 bia-trich-dan | LMM có thể trích bài báo không tồn tại | A12 chống trích dẫn ma | DAT |
| WHO-LMM-2024 tr.19 tin-cay-binh-duyet | LMM sinh nhận xét bình duyệt làm xói mòn niềm tin | G8 đòi bản nhận xét của người phản biện có định danh | DAT |
| WHO-LMM-2024 tr.18 thien-lech-nuoc-thu-nhap-cao | Đầu ra thiên về nước thu nhập cao; nghiên cứu nước thu nhập thấp-trung bình dễ bị bỏ sót | chưa có phép đo độ phủ nguồn trong nước ở tổng quan G0 | CHUA_DO |
| WHO-LMM-2024 tr.42 danh-gia-tac-dong-du-lieu | Đánh giá tác động bảo vệ dữ liệu trước khi xử lý | G2 chưa có hồ sơ đánh giá tác động xử lý dữ liệu cá nhân riêng | CHUA_DO |
| WHO-LMM-2024 tr.51 kiem-toan-doc-lap | Đánh giá tác động do bên thứ ba độc lập kiểm toán | chưa có bên kiểm toán độc lập | CHUA_DO |

Phần lớn khuyến nghị của WHO hướng tới chính phủ và nhà phát triển mô hình; bảng chỉ nhận các mục áp được cho hệ
nghiên cứu dùng LMM (bên triển khai). Không phải ý kiến tuân thủ chính thức.

## 4. Khoảng trống cơ chế C1–C5 (§4.2) — đề xuất

| Mã | Khoảng trống | Đề xuất của hệ | Thẩm quyền |
|---|---|---|---|
| C1 | Chưa có đề tài thật đi trọn G0→G10 | Chạy BTM tiếp: G2 (dữ kiện PI/IRB) → G4 QĐ-3 → HĐKH lại. C1a sau khi đóng CAPA-20261203-01 | Chọn đề tài là quyết định của bác sĩ (đã có trong hòm việc; không trình thêm) |
| C2 | Chữ ký không tách vai | Phương án C trong `audit/GOI-QUYET-DINH-ED1-BAT-BUOC_20261210.md` (TQ-07) | Đã trình — không trình lại |
| C3 | Chưa đóng băng phiên bản đã thẩm định | Khoá hệ thống v1 (TQ-11) khi đủ 9/9; sau đó mọi thay đổi qua `khoa_he_thong.py them-thay-doi` | TQ-11 sẽ trình lại với commit mới |
| C4 | Kiểm chuẩn báo cáo theo từ khoá | Hệ đã có lượt đọc ngữ nghĩa: bộ vàng K1–K4 + API, A12 kiểm nội dung trích dẫn. Phần mở rộng có điều kiện mới sẽ dùng khuôn «⚪ chưa đo được», không bao giờ xanh, tới khi có bảng mục nguyên văn | Máy làm (PR nháp nhóm 3.2) |
| C5 | Thang chấm là thang nội bộ | Giữ nhãn «không phải thang quốc tế». Đối chiếu AMSTAR 2 / RoB 2 đã có trong sổ (`AMSTAR2-2017`, `ROB2-2019`) | Máy giữ nhãn |

## 5. Việc hệ làm tiếp (theo thứ tự)

1. Chờ #635 → `ci-ok` → đột biến 49077470642 → `khoa_he_thong kiem` 9/9 → trình lại TQ-11.
2. ✅ ĐÃ MỞ yk #636 (https://github.com/drluanbv175/medical-ebm-automation/pull/636, nháp, đầu f33a0210 — 53 test mới, 4107 test liên quan xanh, 15/15 đột biến CBCM-* bắt). PR NHÁP nạp nhóm 3.2 (SPIRIT-PRO, CONSORT-PRO, CONSORT pilot, SAGER, GRIPP2, CHART) dưới dạng chuẩn CÓ ĐIỀU KIỆN. Gồm: mục sổ + `STANDARDS_BASIS` + chuỗi phiên bản trong `kiem_chuan_de_cuong_theo_muc.py` + kiểm đột biến. K17 của hai đề tài thật phải giữ nguyên byte. Sổ quy chuẩn thuộc TQ-12: bác sĩ gộp, không bật tự gộp; gộp sau khoá thì kèm `them-thay-doi`.
3. Nhóm 3.3: ba văn bản luật Việt Nam ĐÃ ĐỌC nguyên văn 13/12 (mục 3.4). Câu hỏi áp dụng NĐ 102 Điều 10 khoản 2 và Luật Dữ liệu Điều 23 đưa vào gói hồ sơ đạo đức G2 của từng đề tài khi tới lượt G2. Căn cứ thứ hai cho chốt G9 (Luật 134/2025 Điều 6 khoản 3) làm sau khoá. NIST AI RMF 1.0 và AI 600-1 ĐÃ ĐỌC 13/12 (mục 3.5): hướng (a), bảng ánh xạ vào khoá hệ thống SAU khoá v1, qua `them-thay-doi`. WHO LMM: đã có siêu dữ liệu và băm; toàn văn chờ lời đồng ý tải tệp PDF.

Tài liệu do AI soạn. Cần bác sĩ kiểm chứng.
