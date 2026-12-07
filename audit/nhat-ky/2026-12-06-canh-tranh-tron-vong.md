# 06/12/2026 — Thuần tập có nguy cơ cạnh tranh chạy trọn vòng G0→G10 (phần B M2 đánh giá cổng G6): khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `cohort_canh_tranh` (`thuan_tap_canh_tranh`, mã đề tài `ZZCANARY-SONG-CON`, kế thừa nền G0
của `thuan_tap_song_con`; biến thể `competing_risks` của `tools/bien_the_thiet_ke.py`, mã chuỗi `cohort`) ở repo y khoa —
PPI dài hạn và gãy xương ở người từ 60 tuổi, tử vong trước gãy xương là biến cố cạnh tranh; phân tích chính Fine–Gray
hiệu chỉnh tuổi, corticoid toàn thân, loãng xương; báo kèm HR theo nguyên nhân cho cả hai loại biến cố và tỷ lệ mắc tích
luỹ Aalen–Johansen ở tháng 12, 24, 36. Bác sĩ duyệt phương án (b) của
`audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (§4B: mỗi họ có kịch bản giả lập trọn vòng). Mỗi khoảng hở một
lượt bắt được được sửa ở NGUỒN của khâu đó, có test và đột biến, rồi chạy lại.

**Kết quả lượt 6 (chế độ CI: `USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`, đo 06/12/2026):** G2–G10 PASS, G10
`PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, chuẩn báo cáo K18 bản thảo + báo cáo tổng hợp 0 mục thiếu, nhất quán xuyên
cổng sau G10 26/26 trục khớp, đề cương nộp mã 0 (K1–K7, 18 trích dẫn), G6 vẽ 7 hình 0 lỗi, tái chạy tất định
(G6-AUTO-17) mã 0. N phân tích 6008 người (nhóm 0: 3945; nhóm 1: 2063); 499 biến cố quan tâm, 669 biến cố cạnh tranh,
4840 kiểm duyệt; SHR hiệu chỉnh 1,34 (95% CI 1,12–1,60) so với SHR 1,33 của bộ sinh. Đây là giả lập — không phải đề tài
thật, không ký cổng nào.

## Khoảng hở và cách vá

1. **G3 không có bộ tính nguy cơ cạnh tranh.** Vá: `co_mau_bien_the.co_mau_canh_tranh` + lệnh `canh-tranh` (Latouche
   2004, PMID 15490425; viết lại nguyên dạng Tanaka 2024, PMID 38910129): N = ⌈(z₁₋α/₂ + z₁₋β)²/(log²SHR·ψ·p(1 − p))⌉,
   số biến cố quan tâm = ⌈N·ψ⌉; kiểm độc lập «N là số nguyên NHỎ NHẤT đạt lực» bằng Φ trực tiếp.
2. **Kịch bản khai tỷ lệ nhóm phơi nhiễm 0,5 không lý do** trong khi bộ sinh dữ liệu gán phơi nhiễm Bernoulli 0,3.
   p(1 − p) cực đại ở 0,5 nên đó là giả định cho N NHỎ NHẤT (4542 người, thiếu lực). Vá: p = 0,3 ghi rõ «giả định»
   ⇒ 5407 người phân tích được (460 biến cố quan tâm), 6008 hồ sơ sau bù 10%.
3. **Hợp đồng SAP không nhận «Fine–Gray» viết gạch nối dài** (cách viết của chính khuôn SAP) và xếp câu «trọng số nghịch
   đảo xác suất kiểm duyệt» (IPCW của Fine–Gray) vào IPTW ⇒ G6 từ chối chạy. Vá: `_CANH_TRANH_RE` nhận «–»/«—»;
   `_DIEM_XU_HUONG_RE` loại trừ «… xác suất (bị/của/theo) kiểm duyệt».
4. **SAP §3/§6 in dòng khuôn «Complete case vs MI»** (K11) và quần thể không nêu ca đầy đủ. Vá: `sap_g4.quan_the`
   (theo mã chuỗi) + `sap_g4.du_lieu_thieu` của biến thể (ca đầy đủ trên thời gian · mã sự kiện · nhóm · hiệp biến; MAR
   theo hiệp biến, MNAR bàn ở hạn chế).
5. **G6 nhánh Cox sinh `Surv(time = <thời gian>, event = <thời gian>)`** và coi tử vong là kiểm duyệt. Vá:
   `run_g6_auto.ap_canh_tranh` lấy thời gian + mã sự kiện THEO MA TRẬN (dừng khi thiếu vai, biến vắng trong từ điển G5,
   mã ngoài 0/1/2 hoặc thiếu mã 1); khuôn R `finegray()` + `coxph(weights = fgwt, cluster = ma_id)`.
6. **Mốc CIF viết cứng `c(12, 24, 36)` trong script R.** Vá: đọc `moc_cif` của vai «chinh» từ `G6_DAC_TA_SAP.json`.
7. **`chay_sap_g6 kiem` từ chối mục độ nhạy «SHR thô» (`covariates: []`).** Vá: `_hiep_bien_rong_hop_le` — danh sách
   rỗng chỉ hợp lệ ở loại đặc thù có hiệp biến TUỲ CHỌN (canh_tranh, nhị thức âm).
8. **G7 không đọc loại `canh_tranh`** ⇒ §3 kết cục chính là ô chờ. Vá: `_khoi_canh_tranh_g6` (n theo nhóm, thời gian
   theo dõi tổng và trung vị — khối `theo_doi` mới của `mo_hinh_canh_tranh` cho STROBE 14c; số người theo loại kết thúc
   theo dõi; Fine–Gray; HR theo nguyên nhân hai loại biến cố; CIF theo mốc). Nhãn «ước lượng chính» chỉ khi cùng bộ ba
   biến VÀ cùng tập hiệp biến với đặc tả. Bộ tự kiểm số G6 loại bản nháp có «(mã 0/1/2)» ⇒ bỏ mã số khỏi nhãn.
9. **STROBE 2007 16a thiếu «biến được hiệu chỉnh»** (lượt 4 trượt G10): nhãn cũ «Fine–Gray theo các hiệp biến …». Vá:
   «hiệu chỉnh theo các hiệp biến định trước … (biến và lý do chọn theo phần phân tích đa biến của SAP đã khoá)»; test đo
   bằng chính mẫu của tiêu chí K18.
10. **Hình G6 thiếu CIF và forest SHR.** Vá: nhánh `canh_tranh` của `hinh_g6` vẽ CIF Aalen–Johansen trên CÙNG quần thể
    ca đầy đủ với G6 (`dropna` trên thời gian · mã sự kiện · nhóm · hiệp biến), forest SHR tách «Thô»/«Hiệu chỉnh
    (Fine–Gray)» (`bieu_do_hoi_quy.TY_SO` thêm SHR, trục log); danh mục hình `canh_tranh_thuan_tap`/`canh_tranh` + bí
    danh khuôn sơ đồ luồng.
11. **K8 (đề cương nộp) bắt «(SHR = 1)» của giả thuyết H0 như mã biến.** Vá: miễn đúng danh sách tỷ số hiệu ứng ≥ 3
    chữ, neo đầu từ; «ACEi/ARB = 1» vẫn bị bắt.
12. **Đề cương nộp lệch thứ tự Vancouver «[15, 14]»** (lượt 5, trục `trich_dan_tong_quan` LỆCH MỀM, G10-AUTO-11
    REVIEW): `sinh_de_cuong_nop_hoi_dong.doan_co_mau` đánh số nguồn hiệu ứng ngay đầu hàm dù nhánh biến thể không in
    câu đó (và nhánh RR/OR in p0 TRƯỚC hiệu ứng). Vá: đánh số đúng lúc câu chứa nguồn được dựng (mọi thiết kế).
13. **Kho A12 ngoại tuyến thiếu 4 PMID** của kịch bản (15490425, 23415868, 26858290, 38910129) — thêm vào
    `tests/fixtures/gia_lap_a12/a12_theo_pmid.json` từ lượt có mạng.

## Việc tách riêng — đã đóng

Nhánh Cox CHUNG (không phải nguy cơ cạnh tranh) của `run_g6_auto` từng dùng kết cục chính làm cột biến cố: ma trận khai
kết cục chính là biến thời gian kèm vai `su_kien` thì Cox chạy với biến cố = biến thời gian. Lỗi có từ trước M2 (vai
`su_kien` có từ #268) nên được tách thành việc riêng. Đã vá ở PR y khoa #542 (`run_g6_auto.ap_su_kien_cox`) và PR gốc
#655 (nhật ký `2026-12-06-cox-su-kien-theo-ma-tran.md`), cả hai đã gộp 07/12/2026. Khi gộp chuỗi M2–M5 vào nhánh chính,
hai đường cùng ghi `su_kien_col` nhưng không chồng nhau: `ap_su_kien_cox` bỏ qua khi `canh_tranh` (mã 0/1), còn
`ap_canh_tranh` ghi mã 0/1/2; bảng biến của A7 xét nhánh cạnh tranh trước nhánh Cox.

## Kiểm hồi quy

`tests/test_tron_vong_canh_tranh_20261206.py` (44 ca) + sửa `tests/test_bien_the_thiet_ke_20261201.py` (14 biến thể,
tham số hợp lệ competing_risks); 15 mục đột biến `TV2-*` trong `config/dot_bien_dinh_ky.json` (đo 06/12/2026: 15/15 bị
bắt; một đột biến tương đương — neo đầu từ của K8 — đã loại khỏi sổ vì không đổi hành vi); kịch bản `cohort_canh_tranh`
vào ma trận CI `gia-lap-16.yml`. Kiểm rút bài 06/12/2026 theo PubMed (`check_citation_retraction.py`): PMID 15490425,
23415868, 26858290, 38910129, 26462494 OK. Cần bác sĩ kiểm chứng.
