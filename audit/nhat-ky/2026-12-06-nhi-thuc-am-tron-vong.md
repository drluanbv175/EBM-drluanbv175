# 06/12/2026 — Thử nghiệm ngẫu nhiên kết cục ĐẾM phân tích bằng hồi quy nhị thức âm chạy trọn vòng G0→G10 (phần B M4 đánh giá cổng G6): khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `rct_nhi_thuc_am` ở repo y khoa. Kịch bản kế thừa RCT tin nhắn nhắc uống thuốc (mã đề tài
`ZZCANARY-RCT-NHI-PHAN`, đọc thẳng nền G0 của gốc, tiêu đề riêng). Biến thể mới là `count_outcome` của
`tools/bien_the_thiet_ke.py`, mã chuỗi `rct`. Câu hỏi giả lập: tin nhắn nhắc uống thuốc có làm giảm số liều thuốc hạ áp bỏ
lỡ trong 6 tháng (đếm bằng hộp thuốc điện tử) so với chăm sóc thường quy không. Kết cục là số đếm quá phân tán, và thời gian
theo dõi khác nhau giữa người khi ngừng sớm. Phân tích chính là hồi quy nhị thức âm NB2 liên kết log, offset log số ngày theo
dõi, hiệu chỉnh tuổi và giới; ước lượng chính là tỷ số tỷ suất (IRR) của nhóm. Độ nhạy là mô hình không hiệu chỉnh, kèm hai
nhóm nhỏ theo giới. Bác sĩ duyệt phương án (b) của `audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (§4B: mỗi họ có
kịch bản giả lập trọn vòng). Mỗi khoảng hở một lượt bắt được thì sửa ở NGUỒN của khâu đó, có test và đột biến, rồi chạy lại.

**Kết quả lượt 5 (có mạng, đo 06/12/2026):** G2–G10 PASS, G10 `PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, chuẩn báo
cáo K18 bản thảo và báo cáo tổng hợp 0 mục thiếu, nhất quán xuyên cổng sau G10 25/25 trục khớp, đề cương nộp đạt K1–K7.
G6 chạy 5 lượt SAP (chính · hai nhóm nhỏ theo giới · độ nhạy không hiệu chỉnh · tổn hại), cả 5 lượt kiểm chéo R và SPSS
KHỚP, vẽ 6 hình 0 lỗi, đủ danh mục bắt buộc. N phân tích 708 người (354 mỗi nhóm). Tỷ suất thô 6078 liều bỏ lỡ trong
61.131 ngày (0,0994 liều mỗi ngày) ở nhóm chứng so với 5303 liều trong 61.964 ngày (0,0856) ở nhóm tin nhắn. IRR hiệu
chỉnh 0,85 (KTC 95% 0,73–0,99; p = 0,037); bộ sinh dùng IRR 0,80, nằm trong KTC. θ ước lượng 1,001, khớp k = 1,0 của bộ
sinh (θ = 1/k). Kiểm định tỷ số hợp lý so với Poisson: LR 7825, p < 0,001. Số người không bỏ liều nào: quan sát 41, kỳ
vọng theo mô hình 45,1. Lượt 5 còn một lỗi trình bày K11 (mục 14). Lượt 6 ở chế độ CI (`USE_MOCK_SOURCES=true
GIA_LAP_A12_CHI_KHO=1`, sau bản vá K11): G2–G10 PASS, G10 khoá gói, 0 ô lỗi máy, 0 lỗi trình bày, chuẩn báo cáo 0 mục
thiếu, nhất quán 25/25, `kiem_gia_lap_16 --kich-ban rct_nhi_thuc_am` 1/1 đạt. Đây là giả lập, không phải đề tài thật, và
không ký cổng nào.

## Khoảng hở và cách vá

1. **G3 không có bộ tính cỡ mẫu cho kết cục đếm.** Vá: `co_mau_bien_the.co_mau_nhi_thuc_am` cùng lệnh `nhi-thuc-am`, theo
   Zhu & Lakkis 2014 (PMID 24038204):
   - n₀ = ⌈(z₁₋α/₂·√V₀ + z₁₋β·√V₁)² / log²(IRR)⌉, n₁ = ⌈θ·n₀⌉, với V = (1/μt)·(1/r₀ + 1/(θ·r₁)) + (1 + θ)·k/θ;
   - V₀ theo ba cách của bài, mặc định cách 3 (tỷ suất gộp);
   - công thức tái dựng khớp 27 ô Bảng 1 của bài, kể cả IRR > 1 và k tới 1,5;
   - lực của N đã khai: Φ([√n₀·|log IRR| − z₁₋α/₂·√V₀]/√V₁).

   Kịch bản: r₀ 0,10 liều bỏ lỡ mỗi ngày (Vrijens 2008, PMID 18480115), IRR 0,80 (MCID chủ nhiệm ấn định), k 1,0 và μt
   170 ngày là giả định. Kết quả 336 người mỗi nhóm, 672 phân tích được, lực 80%; bù 5% người mất hẳn ⇒ tuyển 708.
2. **Chưa có biến thể thiết kế kết cục đếm.** Vá: biến thể `count_outcome`, bí danh `negative_binomial`, `nhi_thuc_am`,
   `ket_cuc_dem`, `dem_bien_co`, `count_data`. Biến thể khai:
   - bốn mục SAP: biến cố được đếm; thời gian theo dõi (offset log, cách tính khi bỏ cuộc); tham số phân tán dự kiến kèm
     nguồn; cách đánh giá số người 0 biến cố (định trước);
   - câu phương pháp SAP §4. Câu này chứa khoá nhận diện họ «nhi_thuc_am»; câu nhắc Poisson nằm ở mệnh đề riêng để không
     bị đọc thành quy tắc chọn mô hình theo quá phân tán;
   - quần thể ca đầy đủ và dữ liệu thiếu: người bỏ cuộc vào mô hình với thời gian đã theo dõi, không điền khuyết;
   - công cụ đánh giá sai lệch RoB 2;
   - nguồn phương pháp: Keene 2007 (PMID 17230434), Keene 2008 (PMID 18591336), Gardner 1995 (PMID 7501743).
3. **G6 sinh hồi quy tỷ lệ nhị phân trên biến đếm** theo mã chuỗi (RCT + RR) dù SAP §4 khoá nhị thức âm, nên G6-AUTO-09
   chặn vì lệch họ. Vá:
   - `run_g6_auto.ap_nhi_thuc_am` lấy nhóm 0/1, số biến cố, hiệp biến THEO MA TRẬN/SAP §5 và offset log từ vai `thoi_gian`
     của ma trận. Thiếu nhóm/kết cục, SAP §4 nói offset mà ma trận không có vai `thoi_gian`, biến vắng trong từ điển G5
     hoặc nhóm mã khác 0/1 thì dừng kèm việc tiếp;
   - `03_analysis.R` có dòng ◆ `MASS::glm.nb(… + offset(log(…)))` trên ca đầy đủ, không có glm Poisson cạnh đó;
   - A7 thêm hai bảng khung (số biến cố · thời gian · tỷ suất thô theo nhóm; IRR + θ + LR); SPSS GENLIN NEGBIN do
     `chay_sap_g6 --kiem-cheo` sinh theo đặc tả.
4. **Bảng 1 đưa cả biến đo SAU phân bổ** (số ngày theo dõi, cờ hoàn thành theo dõi, biến cố bất lợi) vào đặc điểm nền. Vá:
   loại `nhi_thuc_am` nhận khoá `vars` (biến nền của Bảng 1) như đo lặp, ở `phan_tich_thiet_ke_dac_thu.LOAI_TUY_CHON`.
5. **Lượt 3: hai lượt nhóm nhỏ theo giới DỪNG** vì giới là hiệp biến của mô hình, lọc `gioi == 1` làm nó hằng định ⇒ ma
   trận thiết kế suy biến ⇒ G6 DRAFT. Vá: `phan_tich_thiet_ke_dac_thu.hiep_bien_hang_sau_loc` loại hiệp biến hằng khỏi mô
   hình CỦA nhóm nhỏ đó (cùng thông lệ `run_stats_analysis` 16/11/2026), in ℹ️ và ghi khoá `hiep_bien_hang_sau_loc` vào
   tóm tắt; kiểm chéo R/SPSS nhận đúng tập còn lại. Không lọc mà hiệp biến hằng thì vẫn DỪNG, vì đó là lỗi đặc tả.
6. **Lượt 3: G6.5 báo «không có dòng thước đo cùng thang»** dù bảng có IRR, vì G3 khoá ngưỡng bằng effect_type «RR» và
   bộ kiểm chỉ đọc chữ «RR». Vá: `dien_giai_ket_qua.HO_THUOC_DO_BIEN_THE["count_outcome"]` nhận dòng tỷ số tỷ suất (IRR)
   cùng họ thang log; MCID so trên thang log. Lời văn kịch bản lấy nhãn MCID từ KẾT QUẢ bằng cùng bộ phân loại G6.5
   (`gia_lap_tron_vong._nhan_mcid`), không viết cứng.
7. **G0-AUTO-08 không đối chiếu được khái niệm kết cục** khi tên kết cục chỉ ghi cách đo («Số liều thuốc hạ áp bỏ lỡ»):
   thuật ngữ rút ra («antihypertensive agents») vắng trong truy vấn kế thừa. Vá kịch bản: tên kết cục nêu cả khái niệm
   lẫn cách đo, «Số liều thuốc hạ áp bỏ lỡ (chỉ số tuân thủ dùng thuốc)».
8. **G7 không đọc loại `nhi_thuc_am`**, nên §3 kết cục chính là ô chờ. Vá: `run_g7_auto._khoi_nhi_thuc_am_g6` in:
   - n theo nhóm và câu hiệu chỉnh theo các hiệp biến định trước;
   - bảng số biến cố · tổng thời gian phơi nhiễm · tỷ suất thô theo nhóm; bảng hệ số thang log;
   - IRR + KTC 95% + p; θ và hệ số phân tán; kiểm định tỷ số hợp lý so với Poisson; số người 0 biến cố quan sát và kỳ vọng.

   Nhãn «ước lượng chính» chỉ gắn khi tóm tắt cùng kết cục, nhóm, biến thời gian phơi nhiễm và tập hiệp biến với đặc tả
   vai «chinh» (`_phan_tich_chinh_g6`).
9. **Số kỳ vọng không được làm tròn ở G7**, vì cụm «mô hình <số>» bị bộ đổi số coi là số hiệu tham chiếu. Vá: viết «kỳ vọng
   theo mô hình là <số>».
10. **Lượt 3: hình G6 không có danh mục cho `nhi_thuc_am`**, nên G6 bỏ qua kiểm hình và không có mẫu sơ đồ luồng; forest
    chỉ có OR. Vá:
    - `ve_bieu_do.DANH_MUC["nhi_thuc_am"]` (CONSORT 2025 + Gardner 1995): sơ đồ luồng và phân bố số biến cố theo nhóm bắt
      buộc; `MAU_SO_DO_LUONG["nhi_thuc_am"]` dùng mẫu RCT;
    - phân bố số biến cố mỗi người theo nhóm (histogram) trên CÙNG quần thể với lượt G6 (`mo_hinh_nhi_thuc_am.chuan_bi`);
    - forest IRR trục log, tách thô/hiệu chỉnh nhờ khoá `hiep_bien` trong chỉ mục G6;
    - test: mọi biến thể khai `thiet_ke_hinh` phải có khoá danh mục và mẫu sơ đồ luồng.
11. **Tóm tắt kịch bản dùng «thường gặp» không nguồn**, nên K15 (khẳng định định lượng mơ hồ không trích dẫn) chặn đề cương
    nộp. Kịch bản đổi sang câu đang dùng ở kịch bản bậc thang và đo lặp («tuân thủ thuốc hạ áp còn thấp»). Câu này vẫn là
    khẳng định mơ hồ mà K15 không bắt; đã tách thành việc riêng: mở rộng K15 sau khi đo trên hai đề cương thật, và viết lại
    tóm tắt ba kịch bản bằng số có nguồn.
12. **Lượt 4: G7-AUTO-06 chặn «α = 1»** ở dòng «hệ số phân tán (α = 1/θ) = …», vì trong bản thảo α là mức ý nghĩa và chốt
    đối chiếu mọi «α = số» với SAP §12. Vá: khối G7 viết «hệ số phân tán (bằng 1/θ)».
13. **Lượt 4: K17 SPIRIT 2025 mục 16 thiếu thời điểm đánh giá** ở đề cương nộp. Mốc của kịch bản mở đầu «Cộng dồn từ ngẫu
    nhiên hoá…», bộ sinh ghép thành «đánh giá tại cộng dồn…», không có thời điểm nào chốt nhận ra. Vá kịch bản: mốc mở đầu
    bằng thời điểm, «Tháng 6 (182 ngày) — số liều bỏ lỡ cộng dồn từ ngẫu nhiên hoá…». Test đối chiếu đúng phép ghép của
    `sinh_de_cuong_nop_hoi_dong` với mẫu SPIRIT 16.
14. **Lượt 5: K11 bắt «61964»** (tổng ngày theo dõi) trong phần bàn luận của bản thảo và báo cáo tổng hợp. Lời văn kịch bản
    in số bằng `_so_vn(x, 0)`, không nhóm nghìn. Vá: số biến cố và tổng ngày theo dõi đi qua `quet_dien_sai_kieu.viet_so`
    (từ 10.000 nhóm nghìn).
15. **`kiem_gia_lap_16` báo «kịch bản lạ»** với `rct_nhi_thuc_am`. Vá: đăng ký kịch bản và thêm vào ma trận CI `gia-lap-16.yml`.
16. **Kho A12 ngoại tuyến thiếu 5 PMID** của kịch bản (7501743, 17230434, 18480115, 18591336, 24038204). Đã thêm vào
    `tests/fixtures/gia_lap_a12/a12_theo_pmid.json` từ lượt có mạng.

## Ghi chú đo

- Hai trục chưa đo được ở kịch bản này: `chinh_xac` và `doi_chung` của `kiem_gia_lap_16` là KHONG_AP_DUNG, vì chỉ kịch
  bản chân thực mới đo; M2 và M3 cũng vậy.
- Độ đúng của ước lượng được kiểm riêng bằng test: bộ sinh kết cục theo đúng mô hình NB2 mà bộ máy G6 ước lượng và bộ tính
  G3 giả định (γ ~ Gamma(1/k, k), Y | γ ~ Poisson(r₀·IRR^nhóm·t·γ)).
- Nền G0 kế thừa từ RCT gốc (cùng mã đề tài và chủ đề), nên câu Bối cảnh của tóm tắt bản thảo vẫn nêu chủ đề của gốc
  (tỷ lệ kiểm soát huyết áp). Kịch bản đo lặp `rct_do_lap` cũng kế thừa nền G0 theo cách này.

## Kiểm hồi quy

- Test: `tests/test_tron_vong_nhi_thuc_am_20261206.py` (45 hàm test, 169 ca kể cả tham số hoá); sửa `tests/test_bien_the_thiet_ke_20261201.py`
  (16 biến thể, tham số hợp lệ của count_outcome) và `tests/test_chuan_khau_9_10_20261122.py` (37 kịch bản).
- Đột biến: 37 mục `TV4-*` trong `config/dot_bien_dinh_ky.json`, đo 06/12/2026 trên bản sao (tar + `--goc <bản sao>
  --tai-cho`): 37/37 bị bắt — 33 mục của lượt 1–3 cùng 4 mục cho bản vá lượt 4–5 (α, mốc SPIRIT 16, K11 số ngày và
  số biến cố).
- CI: kịch bản `rct_nhi_thuc_am` đã vào ma trận CI `gia-lap-16.yml`.
- Kiểm rút bài 06/12/2026 bằng `check_citation_retraction.py` (PubMed + nền Retraction Watch): PMID 24038204, 18480115,
  17230434, 18591336, 7501743, 35342691 không phát hiện rút bài. Ca chứng 30267080 vẫn bị bắt (rút và thay, JAMA
  Oncology 2019).

Cần bác sĩ kiểm chứng.
