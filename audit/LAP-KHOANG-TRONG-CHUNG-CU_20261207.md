# Lấp khoảng trống chứng cứ — hoàn thiện vấn đề lâm sàng · đề xuất vấn đề tiếp theo (07/12/2026)

> **Trạng thái: CANDIDATE.** Gói này chỉ ĐỀ XUẤT. Không đổi `decision`/`gradeLevel` nào, không ghi sổ cái (Cổng B), không áp dụng
> cho bệnh nhân (Cổng A). Mọi nguồn mới phải qua dây chuyền `cap-nhat-chung-cu-y-khoa` (cổng liêm chính → an toàn thuốc → bộ năm)
> rồi mới vào dashboard. **Cần bác sĩ kiểm chứng.**

**Lời bác sĩ (nguyên văn, 07/12/2026):** «Những vấn đề trong thực hành lâm sàng của tôi hãy kiểm tra sự hoàn thiện của các vấn
đề,đề xuất cho tôi vấn đề tiếp theo giúp tôi nâng cao trình độ chuyên môn trong thực hành lâm sàng dựa trên chứng cứ của tôi;Với
các khoảng trống và chứng cứ chưa rõ ràng hãy tìm lấp khoảng trống đó cho tôi» — tiếp theo: «Tôi đã xây dựng làn chrome để lấy
toàn văn».

**Nguồn tra:** theo PubMed (E-utilities qua công cụ PubMed), Europe PMC (trạng thái OA, toàn văn PMC). Không gọi Claude API, 0 USD.
Kiểm rút bài: `medical-ebm-automation/tools/check_citation_retraction.py` (chuỗi ba tầng, 07/12/2026 20:19) — 9/9 PMID mới
**không thấy thông báo rút** tại thời điểm tra (đây là kết quả tra, không phải bảo đảm «chưa bị rút»).

---

## 1. Độ hoàn thiện các vấn đề (ảnh chụp vault 07/12/2026)

117 chủ đề hiện hành · 3.616 mục · 875 mục «Áp dụng». Cờ đỏ: 0/117 chủ đề thiếu. Mục «Áp dụng» chưa có thẻ điểm khám: 0/104.

| Mã | Khâu | Còn thiếu | Ai xử lý |
|---|---|---|---|
| K01 | ① thiết kế | 44/3.616 mục có thiết kế ngoài họ chuẩn | 🤖 trong phiên |
| K02 | ② thẩm định | 1.809/1.905 mục chưa có RoB/thẩm định | 🤖 (P1 từng phần · P2 cần hỏi) |
| K03 | ② thẩm định | 170/875 mục áp dụng chưa khai `appraisalCompleteness` | 🤖 trong phiên |
| K04 | ② rút bài | 199/3.616 mục chưa kiểm rút bài ≤ 30 ngày | 🤖 |
| K05 | ③ EtD | 26/117 chủ đề thiếu khối Evidence-to-Decision | 🤖 trong phiên |
| K06 | ③ nhất quán | 68/275 cặp lệch giữa chủ đề | 👤 bác sĩ phân xử |
| K07 | ④ thẻ điểm khám | 32/117 thẻ trỏ bản cũ | 👤 Cổng B |
| K10 | ⑤ hiệu số | 32/122 mục thiếu hiệu số tuyệt đối | 🤖 trong phiên |
| K11 | ⑤ hiệu số | 73/875 mục chỉ có hiệu số tương đối | 🤖 trong phiên |
| K12 | ⑤ số nền | 3/3 mục thiếu nguy cơ nền | 🤖 |
| K13 | ⑥ nghiên cứu | 25/25 khoảng trống chưa thành đề tài | 👤 chọn đề tài |
| K14 | ⑥ CAPA | 2/2 CAPA mở | 👤 |
| K15 | ⑤ hiệu số | 693/753 khuyến cáo chưa kèm hiệu số nền | 🤖 trong phiên |

Tổng theo khâu: ① 44 · ② 2.178 · ③ 94 · ④ 32 · ⑤ 801 · ⑥ 27.

**Khoảng trống chứng cứ (bản đồ vault):** 771 khoảng trống — 🔴 2 · ⛔ chưa đủ 334 · 🟡 57 · ⚖ cân nhắc/bất định 379. Không phải
khoảng trống: ✅ đủ rõ 345 · ✋ 55 · ◻ 2.419.

---

## 2. Kết quả lấp các khoảng trống ưu tiên

Phân loại:
- **(A) lấp được** ⇒ dựng bản nối tiếp qua dây chuyền;
- **(B) còn bất định** — chứng cứ mới làm rõ thêm nhưng không đổi kết luận ⇒ đặt cạnh, giữ `decision`;
- **(C) khoảng trống nghiên cứu thật** ⇒ ứng viên K13.

| # | Khoảng trống (vault) | Chứng cứ mới tìm được | Toàn văn | Phân loại |
|---|---|---|---|---|
| 1 | Giảm gánh nặng thuốc **kháng cholinergic** chưa có RCT chứng minh cải thiện nhận thức (PMID 38063254, Rất thấp) — NguoiCaoTuoi_DaBenhLy, SaSutTriTue_Parkinson | **AgeWell.de** — cluster-RCT, 123 phòng khám tổng quát Đức, 808 người: tư vấn rủi ro thuốc trong can thiệp đa mô thức KHÔNG giảm dùng thuốc kháng cholinergic (67,6% so với 72,1% vẫn dùng; P = 0,57). Toàn văn nêu hạn chế chính: can thiệp không nhắm riêng việc ngừng thuốc kháng cholinergic. PMID 40817636 · [DOI](https://doi.org/10.1002/bcp.70194). **SR/MA 2026** — người sa sút trí tuệ dùng thuốc kháng cholinergic: tử vong HR 1,16 (1,07–1,26), GRADE rất thấp. PMID 43122170 · [DOI](https://doi.org/10.3389/fpsyt.2026.1935225) | AgeWell.de: PMC OA đã đọc. SR 2026: chỉ tóm tắt (tải PMC quá thời gian chờ) | **(B)+(C)** — vẫn chưa có RCT kết cục nhận thức; AgeWell.de cho thấy ngừng thuốc khó thực hiện trong thực hành. Ứng viên đề tài: RCT ngừng thuốc kháng cholinergic có đích ở người cao tuổi đa thuốc |
| 2 | CCS/CHFS 2025 — bản đính chính bị rút (PMID 41110921) | — | — | Đã ký trước đó; không làm thêm |
| 3 | TDF so với ETV và nguy cơ HCC — bản thay thế, tín hiệu quan sát (DOI 10.1001/jamaoncol.2018.4070) — ViemGanB_DieuTri | **Umbrella review 2025** — 12 phân tích gộp: TDF so với ETV HR 0,80 (0,75–0,86); KHÔNG khác ở nhóm ngoài châu Á và nhóm không xơ gan; ít phân tích gộp đạt chất lượng cao, mức chồng lấp nghiên cứu gốc cao. PMID 39934513 · [DOI](https://doi.org/10.1007/s00432-025-06082-4). **Cohort dân số Úc 2026** (n = 10.698): phần kết quả ghi TDF aHR 0,61 (0,46–0,82) so với ETV, nhưng câu kết luận của tóm tắt ghi ngược chiều («thấp hơn ở ETV»). PMID 43067503 · [DOI](https://doi.org/10.1016/j.jhepr.2026.102105) | Umbrella: PMC OA đã đọc. Cohort Úc: **chưa có toàn văn** (ScienceDirect ⇒ làn Chrome, xem §5 Q1) | **(B)** — vẫn chỉ có chứng cứ quan sát, khác biệt theo vùng; không trích chiều hiệu ứng của cohort Úc cho tới khi đọc toàn văn |
| 4 | Không sàng lọc tuyến giáp thường quy ở người lớn không triệu chứng (USPSTF 2015, PMID 25798805) | PubMed 2024–2026: không thấy bản cập nhật USPSTF hay SR mới cho người lớn chung (chỉ có bài về ĐTĐ típ 1) | — | **Chưa kết luận được** — trang USPSTF chưa tra (cần trình duyệt). «Không thấy trên PubMed» ≠ «không có cập nhật» |
| 7 | Sau PCI ở người **nguy cơ chảy máu cao** không dùng kháng đông: phân tích gộp mạng 6 nghiên cứu chưa đủ (PMID 43016639) — BenhMachVanh_TongHop | Guideline **ACC/AHA/ACEP/NAEMSP/SCAI 2025** (PMID 40013746, ĐÃ có trong cùng dashboard) khuyến cáo chuyển sang đơn trị P2Y12 ở tháng thứ 1 cho người nguy cơ chảy máu cao (theo bài tổng quan PMID 42832065 · [DOI](https://doi.org/10.1007/s11886-026-02427-8)). **OPT-BIRISK** — phân tích dưới nhóm suy tim, ACS nguy cơ kép (thiếu máu + chảy máu): clopidogrel đơn trị kéo dài so với DAPT, chảy máu HR 0,70 (0,53–0,92) ở nhóm không suy tim. PMID 42998742 · [DOI](https://doi.org/10.1016/j.ejphar.2026.179499) | OPT-BIRISK: chưa có toàn văn (ScienceDirect ⇒ làn Chrome) | **(B)** — đặt cạnh mục guideline 2025 đã có (quần thể không trùng hẳn); bác sĩ phân xử mức áp dụng |
| 20 | Budesonide-formoterol so với terbutaline làm thuốc cắt cơn ở người lớn đang dùng ICS duy trì — INFORM ASTHMA (PMID 41520676) | Không có RCT mới ở người lớn 2025–2026. **CARE** (Lancet 2025, trẻ 5–15 tuổi, hen nhẹ chỉ dùng SABA): budesonide-formoterol cắt cơn giảm cơn hen, RR 0,55 (0,35–0,86) — **khác quần thể**. PMID 41033330 · [DOI](https://doi.org/10.1016/S0140-6736(25)00861-X) | INFORM ASTHMA đã có `_CHR` trong kho | **(B)** — giữ «chưa đủ» cho quần thể người lớn đang dùng ICS duy trì |
| 29 | P-CAB (vonoprazan, tegoprazan) cho khó tiêu chức năng — chưa đủ (PMID 41211068) | **KSNM 2026** — tổng quan chuyên gia Hàn Quốc kèm phân tích gộp gốc. Toàn văn xác nhận chứng cứ P-CAB trong khó tiêu chức năng «remains limited»: chỉ có một nghiên cứu một nhánh tegoprazan (đáp ứng 74,6% ở tuần 4, 86,7% ở tuần 8); các phân tích gộp gốc chỉ làm cho GERD. Tác giả đề nghị RCT so với PPI và giả dược. PMID 42504651 · [DOI](https://doi.org/10.5056/jnm26007) | PMC OA đã đọc | **(C)** — khoảng trống nghiên cứu thật: RCT P-CAB so với PPI/giả dược ở khó tiêu chức năng theo Rome IV |
| 30 | Tầm soát rung nhĩ ở người ≥ 50 tuổi không triệu chứng — USPSTF 2022: chưa đủ (PMID 35076659) — RungNhi_NgoaiTru | **IPD-MA AFFECT-EU/AF-SCREEN 2026** (34.165 người): tỷ lệ phát hiện 0,83% khi đo một lần, 30,39% khi theo dõi liên tục > 30 ngày; KHÔNG đo kết cục đột quỵ. PMID 42758309 · [DOI](https://doi.org/10.1093/europace/euag256). **VITAL-AF** (phân tích AI-ECG): chỉ ở thập phân vị nguy cơ cao nhất mới thấy tăng phát hiện (NNS 43/năm cho chẩn đoán, không phải cho đột quỵ). PMID 41983618 · [DOI](https://doi.org/10.1016/j.jacc.2026.01.087). **STROKESTOP III** (tham gia tầm soát). PMID 42669050 · [DOI](https://doi.org/10.1093/europace/euag214) | Chỉ tóm tắt | **(B)** — chưa có RCT/MA mới về kết cục đột quỵ; giữ «chưa đủ» |

**Không có khoảng trống nào thuộc loại (A) trong lượt này.** Chứng cứ mới làm rõ bối cảnh nhưng không đủ để đổi một kết luận
«chưa đủ» thành «đủ rõ». Đây là kết quả trung thực của lượt tra, không phải lượt tra bỏ sót: mỗi dòng ghi nguồn và giới hạn.

**Ứng viên đề tài (bổ sung K13):**
- (i) RCT ngừng thuốc kháng cholinergic có đích ở người cao tuổi, kết cục nhận thức;
- (ii) RCT P-CAB so với PPI/giả dược trong khó tiêu chức năng.

---

## 3. Vấn đề tiếp theo để nâng cao chuyên môn — xếp hạng

Căn cứ: độ phủ của 118 dashboard hiện hành, đo bằng tìm chuỗi trong `EBM-Dashboards/WebDashboard_*.html` ngày 07/12/2026.

| Hạng | Vấn đề | Vì sao | Độ phủ hiện tại |
|---|---|---|---|
| **1 (khuyến nghị)** | **Nhiễm khuẩn thường gặp ngoại trú và kê kháng sinh hợp lý**: nhiễm khuẩn tiết niệu dưới không biến chứng · đau họng cấp · viêm xoang cấp · ho cấp/viêm phế quản cấp | Gặp nhiều nhất ở phòng khám; là chỗ dễ kê kháng sinh không cần thiết nhất; quyết định có thể lượng hoá bằng hiệu số tuyệt đối (lợi ích nhỏ, tác hại đo được) | Chưa có dashboard chuyên đề nào; chủ đề chỉ được nhắc rải rác (nhiễm khuẩn tiết niệu ở 8 dashboard, đau họng ở 6, ho cấp ở 1, viêm xoang ở 2) |
| 2 | **Rối loạn lipid máu ngoại trú** (đích LDL, không dung nạp statin, thuốc ngoài statin) | Là trục chung của tim mạch, ĐTĐ, thận | LDL/statin được nhắc 736 lần ở 42 dashboard nhưng không có dashboard chuyên đề ⇒ kết luận nằm rải rác, dễ lệch giữa chủ đề (K06) |
| 3 | **Chóng mặt / BPPV** (cờ đỏ đột quỵ tuần hoàn sau, nghiệm pháp tại chỗ) | Có cờ đỏ thần kinh cần nhận ra tại phòng khám | 32 lần nhắc phụ, chưa có dashboard |
| 4 | **Sốt xuất huyết Dengue ngoại trú** | Bối cảnh dịch tễ Việt Nam | Nhắc ở 1 dashboard |

Nguồn neo cho chủ đề được chọn sẽ do dây chuyền `cap-nhat-chung-cu-y-khoa` tìm và kiểm; gói này cố ý không trích guideline
từ trí nhớ.

---

## 4. Lấp khoảng trống CẤU TRÚC (K-gaps)

- **P1 — trong phiên, 0 USD:** `tools/tham_dinh_trong_phien.py` (trich → kiem → ap-dung) lấp K01/K03/K05/K10/K11/K15 theo từng
  dashboard, sinh bản nối tiếp; sau đó `verify_dashboard.py --online` rồi `xuat_goi_cap_nhat.py --online --khong-api`. Một chủ đề
  mỗi lượt.
- **P2 — nhiều agent song song (Workflow):** cho K02 (1.809 mục chưa thẩm định). Theo §0.6 phải hỏi bác sĩ trước; chưa chạy.
- K06/K07/K13/K14 thuộc thẩm quyền bác sĩ (phân xử lệch · Cổng B · chọn đề tài · CAPA).

---

## 5. Việc chờ bác sĩ quyết

**Q1 — Uỷ quyền phiên Chrome lấy toàn văn hai bài trên ScienceDirect** (PMID 43067503, PMID 42998742)
- Căn cứ: tóm tắt của 43067503 tự mâu thuẫn về chiều hiệu ứng; chỉ toàn văn phân xử được. Đường tự động (PMC/Europe PMC) đã thử:
  hai bài không OA.
- Lý do chưa chạy: lệnh mở phiên `phien_uy_quyen_chrome.py --mo` đòi đúng LỜI UỶ QUYỀN của bác sĩ cho phiên; câu «Tôi đã xây dựng
  làn chrome để lấy toàn văn» là thông báo, chưa phải lời uỷ quyền. Bộ kiểm quyền của phiên đã chặn khi tôi định dùng câu đó, và
  chặn như vậy là đúng.
- Lựa chọn: (a) uỷ quyền phiên — khuyến nghị; (b) hoãn — vẫn giữ (B) và không trích chiều hiệu ứng của cohort Úc; (c) không lấy.
- Hệ quả của (a): Claude mở trang trên Chrome; nếu gặp Cloudflare hay trang đăng nhập thì bác sĩ tự bấm; lưu `_CHR` vào kho, đọc
  sâu, cập nhật dòng #3 và #7 của gói này.
- Đảo ngược / chi phí: 0 USD; đóng phiên bằng `--dung`.
- Hạn: không gấp.
- Lệnh ghi: bác sĩ nói một câu, ví dụ «uỷ quyền phiên: đọc và lưu toàn văn hai bài 43067503 và 42998742»
  ⇒ `python3 tools/phien_uy_quyen_chrome.py --mo "<nguyên văn>"`.

**Q2 — Chọn vấn đề tiếp theo** (§3)
- Khuyến nghị hạng 1: nhiễm khuẩn ngoại trú và kháng sinh hợp lý.
- Lựa chọn: 1 · 2 · 3 · 4 · hoãn.
- Hệ quả: dây chuyền dựng dashboard EW → cổng liêm chính → an toàn thuốc → bộ năm. Dừng ở CANDIDATE; Cổng A/B nguyên vẹn.
- Lệnh ghi: «làm chủ đề 1».

**Q3 — Đặt cạnh nguồn mới cho #1, #3, #7 qua dây chuyền** (bản nối tiếp, giữ nguyên `decision`/`gradeLevel`)
- Lựa chọn: làm cả ba · chọn từng cái · hoãn.
- Ghi sổ cái sau đó là Cổng B (bác sĩ duyệt riêng).

**Q4 — Lấp K-gaps:** P1 trong phiên (chủ đề nào trước) / P2 Workflow nhiều agent (cần ước tính token trước) / hoãn.

**Nhắc hạn:** 4 bản hiện hành nợ provenance gói mới, hạn **21/12/2026** (quá hạn ⇒ cổng CHẶN): COPD_TimMachNoiTiet · CAP_ATS2025 ·
DaLieu_HS · SuyTim_NoiTiet.

---

## 6. Tiến độ thực hiện (cập nhật 08/12/2026)

**Lời bác sĩ (nguyên văn, 07/12/2026):** «Thực hiện lần lượt các vấn đề và các đề xuất».

| Việc | Trạng thái | Kết quả / căn cứ đo |
|---|---|---|
| Q1 — toàn văn 43067503 · 42998742 qua làn Chrome | ✅ 07/12 | Toàn văn đã lấy và lưu kho `toan_van_oa` (đọc phân xử chiều hiệu ứng ở bản nối tiếp) |
| Q3 — đặt cạnh nguồn mới cho #1, #3, #7 | ✅ 07/12 | Bản nối tiếp qua dây chuyền; `decision`/`gradeLevel` mục cũ giữ nguyên |
| Q4-P1 — K-gaps trong phiên | ✅ 07/12 | `tham_dinh_trong_phien.py` theo từng chủ đề; Q4-P2 (Workflow nhiều agent) **không chạy** khi chưa có lời bác sĩ |
| Nợ provenance 4 bản (hạn 21/12) | ✅ 07/12 | Nợ = 0; 5 chủ đề `--strict-sources` PASS (DaLieu_HS · SuyTim_NoiTiet · LaoKhoa · COPD · CAP, đều 20261207) |
| Q2 — chủ đề hạng 1: nhiễm khuẩn ngoại trú và kháng sinh hợp lý | ✅ lõi 08/12 | Xem dưới |

**Q2 — đã giao (08/12/2026, CANDIDATE):**
- Dashboard `EBM-Dashboards/WebDashboard_EBM_VanDeCuThe_NhiemKhuanNgoaiTru_KhangSinh_20261208.html` — 25 mục: 1 `apply`
  (ITEM-01, ACE 2026 khuyến nghị 2, GRADE cao, đã đọc toàn văn) · 20 `consider` · 4 `notyet`.
- Cổng `verify_dashboard.py --online --strict-sources`: PASS, 0 lỗi cứng, 16 cảnh báo (14 mục chỉ có tóm tắt ⇒ tối đa `consider`).
- Kiểm rút bài 23/23 PMID: không thấy thông báo rút tại thời điểm tra (kết quả tra, không phải bảo đảm «chưa bị rút»).
- Bộ năm 5/5 ở `EBM-Dashboards/derivatives/NhiemKhuanNgoaiTru_KhangSinh_20261208_*` (bản đọc · docx · html · pdf · toàn văn).
- EndNote: nhóm 178 «EBM · Nhiễm khuẩn thường gặp ngoại trú và kê kháng sinh hợp lý» (24 bản ghi); tag «Nội ngoại chung»
  21 bản ghi (đọc `sdb.eni` xác nhận).
- Tóm tắt tiếng Việt: thêm khoá «PMID 42149561» vào `EBM-Dashboards/tom-tat-abstract-vi.json`.
- Đề xuất watchlist 4 tầng (sản lượng 90 ngày 152 bài: guideline 11 · SR/MA 36 · RCT 11 · mới vào PubMed 94; phủ 23/23 PMID của
  dashboard) — **ĐÃ ÁP 08/12 13:44** do bác sĩ tự chạy `ap_dung_de_xuat_watchlist.py --thu-muc-endnote --chu-de NhiemKhuan --ap-dung`
  (sao lưu `watchlist.json.bak-20261208-134428-thu-muc-endnote`). Phủ giám sát còn báo «chưa khai» vì đề xuất ghi `chu_de_goc` là
  khoá LÁT CẮT ⇒ đã thêm khoá GỐC `NhiemKhuanNgoaiTru` vào `giam-sat-chu-de.json` (sao lưu `.bak-20261208-goc-nhiemkhuan`); đo lại: hết báo.

**Q2 — giao thêm 08/12/2026 chiều (lời bác sĩ nguyên văn: «Tóm tắt Word bước ⑨ cho ACE;Toàn văn 14 mục dùng làn chrome giúp tôi»;
bước ⑨ bác sĩ chọn «Trong phiên»):**
- **Toàn văn qua làn Chrome** (phiên uỷ quyền 20261208-135058, đã đóng: 13 bài, 19 tệp): 13/14 PMID vào kho `toan_van_oa/PMID-*_CHR.*`
  — 41277585 · 30198548 · 41419448 (+PDF) · 26785402 · 32092323 · 21292654 (+PDF) · 42026010 (+PDF) · 29710295 (+PDF) · 39698942 ·
  41999289 (+PDF) · 37965935 (bản PMC10646936; trang Cochrane Library khoá «Unlock») · 40742114 (+PDF) · 37791590. 6 PDF đã gắn vào
  bản ghi EndNote. JAMA hiện reCAPTCHA — bác sĩ tự tick. `doc_sau_toan_van.py`: 6 bản đọc PDF sinh mới + 7 HTML đọc trực tiếp, 0 lỗi.
  `kiem_moi_nhat_toan_van.py`: M1 0 · M2 0/13.
- **Không lấy:** 40905426 (AUA 2025, ITEM-24) — trang auajournals.org của chính AUA (chủ sở hữu J Urol) ghi cấm đưa nội dung vào công cụ
  AI; không lấy qua miền khác để lách. Bác sĩ tự đọc rồi ghi kết luận bằng `doc_toan_van_co_nguoi.py` với cờ `--bac-si-da-doc 40905426`,
  `--ghi-chu` chứa kết luận THẬT của bác sĩ và `--ghi` (công cụ từ chối chữ giữ chỗ từ PR #677/#678 — xem dưới).
- **⑨ ACE (PMID 42434878):** agent soạn (`kiem` mã 0) → agent kiểm chéo ĐỘC LẬP 141 mục: lượt 1 có 1 lỗi «nói mạnh hơn bài»
  (`diem_nhan.goi_y` «không xét nghiệm…» → «không cần xét nghiệm…», tr.2) + 1 gợi ý («ghi» → «đặt chẩn đoán làm việc») ⇒ sửa, chấm lại
  141/141 đạt. Word + PDF 15 trang ở `OneDrive/EndNote/TomTatChungCu/PMID-42434878_TomTatChungCu.{docx,pdf}`; PDF đã gắn recNum 6548.
  Bài gốc tự mâu thuẫn số ở 3 chỗ (RR 0.15 với KTC 0.24–0.69; OR 2.18 với KTC 1.08–2.06; hiệu số hiệu chỉnh 8.16 với KTC âm) — tóm tắt
  không dùng các số này, ghi ở «Hạn chế»/«Cần xác nhận».

**Sự cố 08/12 15:00 — chữ giữ chỗ lọt sổ lời bác sĩ:** lệnh mẫu in trong khối bash một dòng bị bấm Run ⇒ `bac-si-da-doc.jsonl` ghi
«<kết luận của bác sĩ>» cho 40905426. Vá ở nguồn: PR #677 (lối ghi từ chối + `doc_toan_van_co_nguoi` đọc bỏ qua) và PR #678 (cổng
`verify_dashboard.py` 4 bản, `doc_sau_toan_van.py`, `doc_nguon_chinh_thuc.py` cùng bỏ dòng giữ chỗ; khuôn nhận diện chốt bằng test) —
cả hai ĐÃ GỘP. Đo sau gộp: `co_toan_van_trong_kho("40905426")` = False; dòng sự cố giữ nguyên làm vết. Nhật ký:
`audit/nhat-ky/2026-12-08-chu-giu-cho-lenh-mau-lot-so-loi-bac-si.md`, `audit/nhat-ky/2026-12-08-ban-va-giu-cho-sot-loi-doc-cong.md`.

**Q2 — bản sửa dashboard 08/12/2026 chiều (sửa tại chỗ, cùng ngày nên không đổi tên tệp; sao lưu
`EBM-Dashboards/_reskin_backup/20261208-truoc-noi-tiep-NhiemKhuan/`):**
- Đối chiếu từng con số của 13 mục `partial` + ITEM-03/04 với toàn văn: mọi số trong dashboard khớp toàn văn; bổ sung sắc thái đọc
  được từ toàn văn (57 trường ở 15 mục). 13 mục `partial` → `appraisalCompleteness: full`, `gradeSource` ghi «đọc toàn văn qua làn
  Chrome 08/12/2026». Còn ITEM-24 (AUA) `partial`.
- Ba chỗ lệch với ACE: ITEM-03 sửa thành «Centor cải biên là công cụ hỗ trợ (không bắt buộc)»; ITEM-04 thêm ngoại lệ cúm đã xác nhận
  (test kháng nguyên nhanh/PCR) ở người ngoài ra khoẻ mạnh, sau tư vấn; ITEM-01 `gradeLevel` GIỮ «high» — `effectText` đã ghi mức theo
  từng kết cục (đề xuất giữ, xem gói quyết định trong báo cáo).
- Đặt cạnh, không phán: AAO-HNS 2025 (ITEM-10, KAS 1a không dùng tiêu chí «khởi phát nặng») ↔ ACP/CDC 2016 (ITEM-09); CHEST (ITEM-12,
  không CRP thường quy ở lần khám đầu) ↔ CRP tại chỗ (ITEM-15/16). `summary.doNow` câu viêm mũi xoang nêu rõ chỗ khác nhau này.
- ITEM-22: thêm p Bonferroni — chỉ nitrofurantoin 5 ngày còn hơn có ý nghĩa sau hiệu chỉnh so sánh bội.
- `decision`/`gradeLevel` KHÔNG đổi. Đề xuất chờ bác sĩ: ITEM-10 `notyet`→`consider`; ITEM-25 `notyet`→`consider` (phần viêm bàng quang);
  ITEM-20 `gradeLevel` `na`→`mod` (nhánh fluoroquinolone, IDSA chấm chắc chắn trung bình).
- Cổng `--online --strict-sources`: PASS, 0 lỗi cứng, 2 cảnh báo (ITEM-24 một phần; ngày tháng bị nghi PII — không phải PII); chạy lại
  bằng cổng sau gộp #678: vẫn PASS. `kiem_moi_nhat_toan_van.py`: M1 0 · M2 0/13. Bộ năm 5/5; phiếu toàn văn 22/23 đã đọc (1 cần bác sĩ:
  40905426). EndNote: gắn thêm 7 PDF bản in + 1 PDF (42149561, in từ PMC XML); còn thiếu toàn văn duy nhất 40905426.
  `dang_ky_chu_de.py`: không có mục hai bản nói ngược nhau.

**Quyết định bác sĩ 08/12/2026 (nguyên văn): «Thực hiện theo khuyến nghị vì các khuyến nghị đều đã được đưa ra dựa trên nguyên tắc»**
— áp đúng các khuyến nghị đã trình (sao lưu `EBM-Dashboards/_reskin_backup/20261208-truoc-quyet-dinh-bs-NhiemKhuan/`):
- ITEM-10 AAO-HNS 2025: `notyet` → `consider` (gradeLevel giữ `na`).
- ITEM-25 IDSA/ESCMID 2010: `notyet` → `consider` cho phần viêm bàng quang; phác đồ fluoroquinolone không thuộc lần duyệt, giữ nhãn [CẦN XÁC NHẬN].
- ITEM-20 IDSA 2025 cUTI: mục gộp (`na`) tách theo nhánh, mỗi mục mang mức chắc chắn IDSA tự chấm (`gradeBy` «IDSA 2025 (GRADE)»):
  ITEM-20 fluoroquinolone 5–7 ngày `mod` · ITEM-26 thuốc khác 7 ngày `vlow` · ITEM-27 kèm nhiễm khuẩn huyết Gram âm 7 ngày `low`; cả ba `consider`.
- ITEM-01 giữ `apply`/`high`.
- Dashboard nay 27 mục (1 apply · 24 consider · 2 notyet). Cổng `--online --strict-sources` PASS 0 lỗi cứng (lần áp đầu cổng bắt một
  dấu phẩy thừa làm DATA không parse được — đã sửa); bộ năm 5/5; M2 0/16.
- PR G3 (#557 yk, #675 gốc): khuyến nghị «gộp khi CI vòng mới xanh» nằm trong cùng lời duyệt ⇒ gộp theo thứ tự #557 rồi #675.
- Chưa ghi vào sổ `EBM-Dashboards/quyet-dinh-da-duyet.json`: sổ chỉ nhận khi bác sĩ nói rõ «Ghi vào sổ» (tiền lệ 29/11).

**Còn lại của Q2:**
- 40905426 (AUA): bác sĩ tự đọc, ghi kết luận thật.
- Nạp hub/sổ cái là Cổng B — chưa làm, chờ bác sĩ duyệt.

---

*Gói đề xuất, không phải khuyến cáo lâm sàng. Mọi số liệu trích từ tóm tắt/toàn văn có PMID/DOI ở trên; chưa qua cổng liêm chính
của dashboard. Cần bác sĩ kiểm chứng.*
