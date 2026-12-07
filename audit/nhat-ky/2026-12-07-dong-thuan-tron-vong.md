# 07/12/2026 — Đồng thuận hai phương pháp đo (Bland–Altman có ngưỡng chấp nhận định trước) chạy trọn vòng G0→G10 (phần B M5 đánh giá cổng G6): khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `cat_ngang_dong_thuan` ở repo y khoa (mã đề tài `ZZCANARY-CAT-NGANG-DONG-THUAN`; nền G0
riêng ở `tests/fixtures/gia_lap_nen_g0/cat_ngang_dong_thuan/`). Biến thể là `method_agreement` của
`tools/bien_the_thiet_ke.py`, mã chuỗi `cross_sectional`. Câu hỏi giả lập: huyết áp tâm thu đo bằng máy cổ tay tự động có
đồng thuận với máy bắp tay tự động đã kiểm định ở người tăng huyết áp khám ngoại trú không. Ngưỡng chấp nhận lâm sàng định
trước Δ = 10 mmHg. Phân tích chính là Bland–Altman của hiệu (cổ tay − bắp tay): độ chệch, giới hạn đồng thuận 95% kèm KTC 95%
(Bland & Altman 1999, PMID 10501650), kết luận theo cận ngoài KTC so với ±Δ; phụ là ICC(A,1) (Koo & Li 2016, PMID 27330520)
và chệch tỷ lệ. Độ nhạy định trước: chỉ người đo máy bắp tay trước; nhóm nhỏ theo giới. Bộ sinh: độ chệch 1,0 mmHg, độ lệch
chuẩn của hiệu 3,8 mmHg. Bác sĩ duyệt phương án (b) của `audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (§4B: mỗi họ
có kịch bản giả lập trọn vòng). Mỗi khoảng hở một lượt bắt được thì sửa ở NGUỒN của khâu đó, có test và đột biến, rồi chạy
lại.

**Kết quả lượt 8 (đo 07/12/2026):** G2–G10 PASS, G10 `PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, 0 ô điền sai, chuẩn báo cáo K18
bản thảo và báo cáo tổng hợp 0 mục thiếu, nhất quán xuyên cổng sau G10 27/27 trục khớp, đề cương nộp đạt;
`tools/kiem_gia_lap_16.py` 1/1. Bản thảo G7 dùng số G6 (`ket_qua_g6.da_dung_nhap = true`). G6 chạy 4 lượt SAP (chính · hai
nhóm nhỏ theo giới · độ nhạy thứ tự đo), cả 4 lượt kiểm chéo R và SPSS KHỚP; vẽ 2 hình (sơ đồ luồng STROBE + Bland–Altman
có đường ±Δ) 0 lỗi, đủ danh mục bắt buộc. N phân tích 156 người (G3 chốt 156; độ nhạy 115 người). Độ chệch 1,12 mmHg (KTC
95% 0,51–1,72; bộ sinh 1,0), độ lệch chuẩn của hiệu 3,85 (bộ sinh 3,8); giới hạn đồng thuận 95% −6,43 (KTC −7,49 đến −5,38)
đến 8,67 (KTC 7,61–9,72) ⇒ cả hai cận ngoài KTC nằm trong ±10 ⇒ «đạt đồng thuận». 8 người (5,1%) có hiệu ngoài giới hạn.
ICC(A,1) 0,978 (KTC 0,967–0,984). Không chệch tỷ lệ (độ dốc 0,005; p = 0,77); Shapiro–Wilk của hiệu W = 0,983, p = 0,057.

**Bộ tính cỡ mẫu Lu 2016 — sự cố xấp xỉ (G3):** bản đầu dùng xấp xỉ t không trung tâm (cách của `.lu_power` trong gói R
SimplyAgree). Đối chiếu ngoài bằng ví dụ của Lu và cs. 2016 (PMID 27838682) mà sổ tay MedCalc in lại (μ 0,001167 · σ 0,001129
· Δ 0,004) cho 79 người trong khi đáp án là 83; lực thật của 79 người chỉ 78,6% — xấp xỉ làm THIẾU cỡ mẫu. Viết lại bằng lực
CHÍNH XÁC: tích phân một chiều trên phân phối χ² của s² (d̄ độc lập với s²), n là số nhỏ nhất đạt lực. Có hai lựa chọn SE của
giới hạn (`bland_altman_1999` mặc định, cùng công thức G6 dùng tính KTC; `lu_2016` của bài). Kịch bản: 148 người (lực 80,2%),
bù 5% thiếu phép đo ⇒ 156. Ba tham số (Δ, σ, μ) bắt buộc có nguồn; μ phải khai (0 nếu không kỳ vọng chệch), không mặc định
ngầm; |μ| + z·σ ≥ Δ ⇒ bộ tính báo không cỡ mẫu nào kết luận được đồng thuận.

**Khoảng hở theo lượt và cách vá:**

1. **G3 bảng độ nhạy (G3-AUTO-09):** mã chuỗi cắt ngang có effect_type PREVALENCE nên G3 in bảng p × d của công thức ước
   lượng tỷ lệ, ô cơ sở 385 ≠ N chính 148. Vá `run_g3_auto.py`: bảng độ nhạy đi theo bộ tính BIẾN THỂ khi G1 khai biến thể có
   bộ tính riêng, và nhân KHOẢNG ĐỆM Δ − |μ| − z·σ với 0,8/1,0/1,2 (nhân thẳng Δ × 0,8 làm giới hạn kỳ vọng vượt ngưỡng ⇒
   vô nghiệm). Hàng lực 80%: 228 · 148 · 104.
2. **Vai phép đo so sánh:** ma trận mục tiêu–biến G3 chưa có vai cho phương pháp so sánh nên G6 phải đoán cặp phép đo. Thêm
   vai `phep_do_so_sanh` (ma trận, SAP G4 §4 gọi tên biến — MT-09, SPSS VARIABLE ROLE TARGET); `run_g6_auto.ap_dong_thuan`
   lấy cặp đúng từ vai, Δ từ `gate_params.G1.bien_the_thiet_ke.co_mau.tham_so.nguong_lam_sang`, bỏ phơi nhiễm/hiệp biến, DỪNG
   khi thiếu vai, hai vai trùng biến hoặc biến vắng trong từ điển G5.
3. **Lượt 4 (đề cương nộp):** K10 coi «giới hạn đồng thuận 95%» là số liệu cần nguồn — sửa thành quy ước như «KTC 95%», chỉ
   đòi nguồn khi có cận số đi kèm. STROBE 10 không nhận câu cỡ mẫu chỉ ghi «lực 80,2%» — câu mô tả của bộ tính ghi «tính theo
   công thức … ; lực mẫu …» cùng lối với bộ tính khác. STROBE 9 đòi nêu LOẠI sai lệch («Sai lệch đo lường do thứ tự đo»,
   «Sai lệch thông tin do người đo biết kết quả máy kia»); SANRA 1 đòi nêu tầm quan trọng (máy lệch ⇒ nguy cơ chỉnh thuốc sai).
4. **Lượt 5 (G10-AUTO-06/09 REVIEW):** đề cương thống nhất G10 in «Yếu tố nhiễu: [CẦN BỔ SUNG]» và «phơi nhiễm/yếu tố chính:
   [CẦN BỔ SUNG]» vì mã chuỗi cắt ngang không có hiệp biến/phơi nhiễm trong ma trận. Vá tại nguồn: khoá `nhieu_g10` của sổ
   biến thể (không áp dụng — mỗi người là đối chứng của chính mình; sai lệch đo lường kiểm soát bằng quy trình đo) và nhánh
   `method_agreement` của `quyet_dinh_da_chot._theo_thiet_ke` (yếu tố chính = phương pháp so sánh lấy từ vai
   `phep_do_so_sanh`).
5. **Lượt 6 — bản nháp Kết quả bị loại âm thầm:** G10 khoá, 0 lỗi máy, nhưng `kiem_gia_lap_16` 0/1 vì K18 báo bản thảo thiếu
   STROBE 14b/15/17. Nguyên nhân gốc: tiêu đề bảng giới hạn của khối đồng thuận G7 in hằng «± 1,96 × độ lệch chuẩn của hiệu».
   Bộ tự kiểm `kiem_so_trich_g6` coi mọi số không có nguyên văn trong tóm tắt G6 là số bịa và LOẠI CẢ bản nháp Kết quả
   (`G7_checkpoint.json → ket_qua_g6.da_dung_nhap = false`), trong khi cổng G7 vẫn PASS với §3 chỉ còn khung «chưa có thông
   tin». Bỏ hằng khỏi tiêu đề (định nghĩa giới hạn đã nằm trong câu phương pháp chép từ G6); đột biến `TV5-G7-1-96` ghim.
   Bài học: cổng PASS không chứng minh bản thảo dùng số G6 — phải đọc `da_dung_nhap`; chốt K18 ở `kiem_gia_lap_16` là lưới bắt.
6. **Lượt 7 — STROBE 14b:** còn đúng một mục: «số người thiếu dữ liệu cho MỖI biến quan tâm». Tóm tắt G6 của họ đặc thù chỉ
   có tổng `n_loai_thieu`. Vá hai khâu: G6 (`phan_tich_thiet_ke_dac_thu.doc_du_lieu_dem_thieu`) ghi `thieu_theo_bien` — số ca
   thiếu của từng cột cần, đếm trên quần thể sau lọc, TRƯỚC khi loại listwise — cho mọi họ đặc thù trừ đo lặp dạng rộng; G7
   chép thành câu «Dữ liệu thiếu theo từng phép đo …; N người không đủ cả hai phép đo bị loại khỏi phân tích (phân tích ca đầy
   đủ, không điền khuyết)». Tóm tắt cũ không có số theo cột thì không in (không suy từ n tổng).
7. **Bộ sinh dữ liệu:** làm tròn phép đo tới 1 mmHg làm phương sai của hiệu tăng 2 × 1/12; bộ sinh hiệu chỉnh trước khi làm
   tròn (test n = 100.000 ghim độ lệch chuẩn ≈ 1,5 khi sd_hieu 1,5).

**Kiểm hồi quy:** `tests/test_tron_vong_dong_thuan_20261206.py` (74 test) + test đã có của bộ máy đồng thuận
(`tests/test_dong_thuan_g6_20261206.py`). Đột biến định kỳ `TV5-*` 68 mã trong `config/dot_bien_dinh_ky.json`, chạy trên bản
sao tar: 68/68 bị bắt. Lượt đầu sống sót `TV5-CM-SE-TEN` (bỏ chốt sớm tên SE lạ): tầng dưới vẫn từ chối nên test cũ chỉ khớp
chữ «se_gioi_han»; thật ra mất đường khoá `co_mau.tham_so.se_gioi_han` trong thông báo, và máy thiếu scipy trả ⚪ thay vì lỗi
đỏ — siết assertion vào đúng đầu thông báo (không nới). `TV5-G7-14B-TOM` sống sót tới khi test đi qua `_khoi_uoc_luong_g6`
(đường thật của §3/§5). Chốt CI `tools/kiem_gia_lap_16.py --kich-ban cross_sectional_dong_thuan` thêm vào
`.github/workflows/gia-lap-16.yml`.

**Còn mở:** nhánh đồng thuận của `hinh_g6`, phần trích Δ của `khung_bieu_bang` (NguCanh) và câu người đo của
`sinh_de_cuong_nop_hoi_dong` hiện chỉ được kiểm qua lượt trọn vòng, chưa có đột biến riêng.

Cần bác sĩ kiểm chứng.
