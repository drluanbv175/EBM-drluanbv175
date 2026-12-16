# Đánh giá cổng G6 — Phân tích số liệu & thống kê y khoa (05/12/2026)

Yêu cầu của bác sĩ (nguyên văn, 05/12/2026): «Kiểm tra và cho đề xuất giúp Cổng Phân tích số liệu & Thống kê y khoa được
xây dựng với nguyên tắc hoàn thiện và đã trở thành một cổng có thể xử lý gần như mọi loại nghiên cứu y khoa;Mọi kết quả
thống kê phải xuất phát từ dữ liệu đã được xác thực, sử dụng phương pháp phù hợp với câu hỏi nghiên cứu, kiểm soát sai
lệch, có khả năng tái lập và có thể giải thích được về mặt khoa học lẫn lâm sàng.»

Đo trên mã sống repo y khoa, `origin/feat/r1-1-2-design-gap-remediation` @ d1293638. Chỉ đọc; chưa sửa gì.

## 1. Hiện trạng đo được

| Hạng mục | Số đo | Nguồn |
|---|---|---|
| Nguyên tắc riêng G6 đã duyệt | 5 (NTC-G6-1…5) | `config/nguyen_tac_cong.json` |
| Tiêu chí cổng | 14 = 13 máy (G6-AUTO-00…12) + 1 người (G6-HUMAN-01, thống kê viên) | `tools/g6_quality_gate.py` |
| Họ mô hình cổng nhận diện | 13: pls_sem · its · ordinal · cox · poisson · logistic_dk · logistic · risk_diff · linear · meta · roc · qualitative · proportion | `tools/hop_dong_sap.py::HO_SAP` |
| Đường chạy phân tích | `run_stats_analysis.py` (4 376 dòng) · `phan_tich_thiet_ke_dac_thu.py` (chẩn đoán · dự báo · gộp · định tính · kinh tế · chuỗi thời gian) · `phan_tich_sap_bo_sung.py` (17 loại: Firth, hệ số chặn ngẫu nhiên, trọng số, trung gian, tin cậy thang đo…) · `chay_sap_g6.py` (chạy trọn SAP một lệnh) | `tools/` |
| Giả lập trọn vòng G0→G10 trên CI | 32 kịch bản: 8 thiết kế chính + 16 biến thể khó (RCT không kém hơn · theo cụm · bậc thang · bắt chéo · kinh tế · hỗn hợp; thuần tập Cox · MI · ITS; bệnh–chứng ghép cặp · ghép cặp thiếu · biến cố hiếm; cắt ngang PLS-SEM · có nhóm chứng…) + 8 «chân thực» | `.github/workflows/gia-lap-16.yml` |
| Test liên quan G6 | 75 tệp | `tests/` |
| Agent phụ trách (`phan-tich-thong-ke`, `dien-giai-ket-qua`, `dieu-phoi-g6`) | tiêu chuẩn hoàn thiện ĐẠT | `tools/tieu_chuan_hoan_thien.py` |

Phương pháp SAP khai mà cổng không nhận ra ⇒ G6-AUTO-09 trả «chưa đo được» (giữ DRAFT, không PASS) — an toàn khi thiếu.

## 2. Đối chiếu năm trụ của bác sĩ

| Trụ | Đã có (mã sống) | Khoảng hở (đã đo) |
|---|---|---|
| ① Dữ liệu đã xác thực | Chặn trước khi chạy: chữ ký G2/G4/G5 + sha256 bộ dữ liệu khớp `DATA_LOCK_manifest` (`kiem_khoa_phan_tich.py`, `gate_contract.locked_analysis_dataset_blockers`); G6-AUTO-08 (script đọc dữ liệu qua chốt khoá); G6-AUTO-06 (kết quả sau mốc khoá) | Cổng không đối chiếu sha256 ghi trong TỪNG tệp kết quả (`data_lock.sha256` của tóm tắt chính, các `G6_<id>`, đặc thù, bổ sung) với manifest hiện hành — nguồn gốc dữ liệu mới được chứng minh ở lúc chạy, chưa được chấm lại ở cổng |
| ② Phương pháp hợp câu hỏi | G6-AUTO-09: họ mô hình đã chạy ⊆ họ SAP §4 (hợp đồng SAP máy đọc); G4/G1 chấm thiết kế ↔ SAP; Firth theo quy tắc EPV/tách biệt; Brant cho thứ bậc | **Giả định mô hình không phải tiêu chí cổng.** Cox ở đường chính (`run_stats_analysis.survival_model`) KHÔNG kiểm tỷ lệ nguy cơ (Schoenfeld chỉ có trong khuôn CLI cũ, in ra rồi bỏ; `cox.zph` chỉ nằm trong script R sinh ra); Poisson không kiểm quá phân tán; kết quả kiểm giả định (khi có) không được cổng đọc |
| ③ Kiểm soát sai lệch | G1↔SAP đối chiếu biện pháp sai lệch (`doi_chieu_sai_lech_sap.py`); §6 chiến lược dữ liệu thiếu ↔ đặc tả (`chay_sap_g6.kiem`); MI thật (PMM, Rubin); nhóm con ⊆ SAP §7 (G6-AUTO-05); cụm; trọng số hậu phân tầng (G6-AUTO-11) | (a) **Cổng không đọc chỉ mục chạy trọn SAP** `G6_SAP_ket_qua.json` — không chấm phân tích phụ, độ nhạy §9, dữ liệu thiếu §6 đã thực sự chạy xong, không lỗi, không còn `chua_tu_dong`, đặc tả đã được thống kê viên duyệt (hiện chỉ G7 đọc tệp này). (b) **Đa so sánh SAP §8**: khuôn SAP đòi «Bonferroni / FDR nếu > 3 kết cục chính» nhưng không có mã hiệu chỉnh nào trong bộ máy G6 và cổng không kiểm |
| ④ Tái lập | seed (02) · phiên bản môi trường (10) · đủ bộ ba đầu vào (00) · thống kê viên xác nhận gắn dấu vân tay script (HUMAN-01) · script R tái lặp · kiểm chéo SPSS/R (`kiem_cheo_g6.py`) | Kiểm chéo SPSS/R là **tư vấn** (không đổi trạng thái cổng); chưa có phép **tái chạy tất định** (chạy lại trên bản sao tạm ⇒ cùng con số) |
| ⑤ Giải thích khoa học & lâm sàng | G6-AUTO-12 (`dien_giai_ket_qua.kiem`): số trong bản diễn giải truy về tệp kết quả, KTC đúng thứ tự, định dạng p, cấm nói quá, cấm ngôn ngữ nhân quả cho thiết kế không can thiệp, mục ý nghĩa lâm sàng + hạn chế | Ngưỡng MCID trong bản diễn giải không được đối chiếu với ngưỡng CÓ NGUỒN đã khoá ở G3; chưa phân loại KTC so với MCID; kết cục nhị phân chính chưa bị buộc báo hiệu số tuyệt đối (hiệu nguy cơ + KTC, NNT) cạnh OR/RR |

## 3. Phạm vi phương pháp — «gần như mọi loại nghiên cứu»

Đã phủ phần lớn thiết kế ngoại trú (bảng mục 1). Chưa có đường chạy thật cho các phương pháp thường gặp sau (dò mã):

| Phương pháp | Tình trạng | Ví dụ đề tài ngoại trú |
|---|---|---|
| Đo lặp / theo dọc: mô hình hỗn hợp tuyến tính, GEE | Không có (chỉ SE vững theo cụm; `clmm` cho thứ bậc; GEE chỉ qua cầu nối SPSS) | HbA1c/eGFR qua nhiều lượt khám |
| Nguy cơ cạnh tranh: Fine–Gray / Cox theo nguyên nhân | Chỉ có biểu đồ CIF Aalen–Johansen (`bieu_do_song_con.py`) | Tiến triển bệnh thận mạn khi tử vong cạnh tranh |
| Điểm xu hướng: ghép cặp / IPTW + bảng cân bằng SMD | Không có (G1 khuyên «propensity score… nếu cần») | So sánh hai phác đồ trên dữ liệu hồi cứu |
| Đếm quá phân tán: nhị thức âm | Không có | Số lần nhập viện/năm |
| Đồng thuận phương pháp đo: Bland–Altman (giới hạn đồng thuận), ICC đồng thuận | Chỉ có biểu đồ | So hai máy đo HbA1c/huyết áp |
| Hiệu chỉnh đa so sánh (Holm/Bonferroni/BH) | Không có | Nhiều kết cục phụ |

Ngoài phạm vi (nên KHAI RÕ để không ai tưởng đã phủ): phân tích gộp mạng lưới, gộp độ chính xác chẩn đoán hai biến, Bayes, học máy phức tạp.

## 4. Đề xuất (xếp theo ưu tiên)

### A. Đóng khoảng hở ở cổng — máy đo được mà cổng chưa đo (cần duyệt ánh xạ/nguyên tắc)
| Mã | Đề xuất | Trụ | Gắn nguyên tắc |
|---|---|---|---|
| Đ1 | G6-AUTO-13: chấm `G6_SAP_ket_qua.json` — đặc tả đã duyệt, sha256 SAP khớp, mọi phân tích SAP (chính · phụ · nhóm con · độ nhạy §9 · dữ liệu thiếu §6) đã chạy, không lỗi, không còn `chua_tu_dong` | ③ | NTC-G6-1 (ánh xạ) |
| Đ2 | G6-AUTO-14: mọi tệp kết quả ghi sha256 bộ dữ liệu ĐO LẠI lúc chạy; cổng so với `DATA_LOCK_manifest` hiện hành — lệch/thiếu ⇒ CHẶN | ① | NTC-G6-1 (ánh xạ) |
| Đ3 | G6-AUTO-15: mỗi mô hình chính ghi chẩn đoán giả định vào tóm tắt (Cox: Schoenfeld; thứ bậc: Brant; Poisson: quá phân tán; logistic: EPV/tách biệt; tuyến tính: phần dư/HC3; cụm: số cụm) + cách xử lý theo SAP khi vi phạm | ② | **NTC-G6-6 MỚI** «Giả định của phương pháp được kiểm và xử lý theo SAP» — căn cứ SAMPL (PMID 25441757) |
| Đ4 | G6-AUTO-16: SAP §8 khai phương pháp đa so sánh ⇒ tóm tắt phải có p đã hiệu chỉnh đúng phương pháp; SAP khai «chỉ 1 kết cục chính» ⇒ kết cục phụ phải dán nhãn thăm dò | ③ | NTC-G6-3 (ánh xạ) |
| Đ5a | G6-AUTO-17: tái chạy tất định trên bản sao tạm — các ước lượng trùng với tóm tắt đã lưu (trong dung sai làm tròn) | ④ | NTC-G6-4 (ánh xạ) |
| Đ5b | Kiểm chéo SPSS/R từ tư vấn thành tiêu chí: khớp/lệch nhỏ = đạt · LỆCH = chặn · không đo được = ⚪ (REVIEW, không PASS) | ④ | NTC-G6-4 — **đổi ranh giới bác sĩ đặt 14/11** ⇒ cần quyết định riêng |
| Đ6 | Mở rộng G6-AUTO-12: MCID dùng trong bản diễn giải phải trùng ngưỡng có nguồn đã khoá ở G3 (giá trị + PMID/DOI); phân loại KTC so với MCID (vượt hẳn · chồng lấn · dưới ngưỡng); kết cục nhị phân chính phải có hiệu nguy cơ + KTC (NNT khi có ý nghĩa) | ⑤ | NTC-G6-5 (đã ánh xạ G6-AUTO-12 — chỉ mở rộng phép kiểm) |

### B. Mở rộng phạm vi phương pháp — bộ máy, không đổi nguyên tắc (hệ tự làm)
Mỗi họ là một PR: hàm phân tích + họ trong `HO_SAP`/`_HO_SCRIPT` + kịch bản giả lập trọn vòng + kiểm chéo R.
M1 đo lặp (mô hình hỗn hợp/GEE) → M2 nguy cơ cạnh tranh → M3 điểm xu hướng → M4 nhị thức âm → M5 Bland–Altman/ICC đồng thuận → M6 hiệu chỉnh đa so sánh (nền cho Đ4). Kèm danh sách «ngoài phạm vi» máy đọc để SAP khai phương pháp đó nhận thông báo rõ thay vì «không rút được họ mô hình».

### Thứ tự khuyến nghị
1. Đ2 + Đ1 (dữ liệu xác thực + chạy trọn SAP — rủi ro cao nhất: kết quả độ nhạy/phụ có thể thiếu mà cổng vẫn PASS).
2. M6 + Đ4 (đa so sánh — SAP đã cam kết nhưng bộ máy không làm được).
3. Đ3 + chẩn đoán giả định trong bộ máy.
4. Đ6 (diễn giải lâm sàng).
5. Đ5a, rồi Đ5b nếu bác sĩ chọn.
6. M1 → M5.

Phiên khác đang làm biến thể thiết kế ở G3 (bắt chéo, ITS) — cùng đụng `hop_dong_sap.py`/`g6_quality_gate.py`; gộp nối tiếp, không làm song song cùng tệp.

## 5. Gói quyết định cho bác sĩ (NTD-00, 8 thành phần)
1. **Câu hỏi:** duyệt (i) ánh xạ G6-AUTO-13/14 → NTC-G6-1, G6-AUTO-16 → NTC-G6-3, G6-AUTO-17 → NTC-G6-4; (ii) thêm NTC-G6-6 «Giả định của phương pháp được kiểm và xử lý theo SAP» kèm G6-AUTO-15; (iii) Đ5b — kiểm chéo SPSS/R thành tiêu chí cổng.
2. **Căn cứ:** bảng mục 2 (đo trên mã sống); Gamble 2017, JAMA — nội dung tối thiểu của SAP, 55 mục (PMID 29260229, doi:10.1001/jama.2017.18556); SAMPL (PMID 25441757, doi:10.1016/j.ijnurstu.2014.09.006); ICH E9/E9(R1). Cả hai PMID đã kiểm rút bài 05/12: OK.
3. **Lựa chọn:** (a) duyệt cả (i)+(ii)+(iii); (b) duyệt (i)+(ii), giữ kiểm chéo là tư vấn; (c) chỉ (i); (d) hoãn; (e) không làm.
4. **Khuyến nghị:** (b). Đ5b bắt mọi đề tài thật phải có SPSS và R trên máy chạy (máy bác sĩ có đủ) nhưng giả lập trên CI chỉ có R ở một job — nên quyết sau khi Đ5a chạy ổn.
5. **Hệ quả:** cổng G6 chặt hơn; đề tài đang đi qua G6 có thể từ PASS xuống REVIEW cho tới khi bổ sung (hiện chưa đề tài thật nào tới G6 — chỉ giả lập).
6. **Đảo ngược/chi phí:** đảo ngược bằng một PR gỡ ánh xạ (khoá nguyên tắc tự báo đỏ nếu sửa không qua duyệt). Chi phí: mỗi đề xuất A là một PR y khoa + PR cặp dạy agent; mỗi họ B là một PR lớn hơn — ước tính, chưa đo.
7. **Hạn:** không gấp — chưa đề tài thật nào ở G6; nên xong trước khi BTM/C1a tới G5.
8. **Lệnh ghi (sau lời duyệt nguyên văn):** ghi bản ghi `duyet_anh_xa` vào `config/nguyen_tac_cong.json` + `BAM_DA_DUYET` mới (cùng cách đã làm với G1-AUTO-08 ngày 04/12); kiểm `python3 tools/khoa_nguyen_tac.py` (KNT-03 🔒) và `python3 tools/nguyen_tac_cong.py kiem-phu`.

Phần B (M1–M6) không đổi nguyên tắc — hệ làm theo lệnh thường trực, mỗi PR qua CI rồi gộp.

Cần bác sĩ kiểm chứng.
