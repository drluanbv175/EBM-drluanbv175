# 06/12/2026 — RCT đo lặp chạy trọn vòng G0→G10 (phần B M1 đánh giá cổng G6): khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `rct_do_lap` (`ZZCANARY-RCT-NHI-PHAN`, kế thừa nền G0 của `rct_nhi_phan`; biến thể
`repeated_measures` của `tools/bien_the_thiet_ke.py`, mã chuỗi `rct`) ở repo y khoa — huyết áp tâm thu đo ở tháng 0, 2,
4, 6; phân tích chính mô hình hỗn hợp nhóm × thời gian, GEE độ nhạy. Bác sĩ duyệt phương án (b) của
`audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (§4B: mỗi họ có kịch bản giả lập trọn vòng). Bảy lượt; mỗi
khoảng hở một lượt bắt được được sửa ở NGUỒN của khâu đó, có test và đột biến, rồi chạy lại.

**Kết quả lượt 7 (chế độ CI: `USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`, đo 06/12/2026):** G2–G10 PASS, G10
`PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, chuẩn báo cáo K18 bản thảo + báo cáo tổng hợp 0 mục thiếu, đề cương nộp
mã 0 (K1–K7), G6 vẽ 9 hình 0 lỗi, tái chạy tất định KHỚP; N phân tích 370 người / 1.373 lần đo; sơ đồ luồng ghi 26 + 30
= 56 người bỏ cuộc trước lần đo cuối (đúng 15% của bộ sinh). Đây là giả lập — không phải đề tài thật, không ký cổng nào.

## Khoảng hở và cách vá

1. **G3 không có bộ tính đo lặp** — mã chuỗi RCT tính MD hai mẫu ở một thời điểm (bỏ phí lần đo lặp và tương quan
   trong người). Vá: `co_mau_bien_the.co_mau_do_lap` (Heo & Leon 2010, PMID 20496206; bản ba tầng 2009, PMID 19153969):
   n/nhóm = ⌈2(z₁₋α/₂ + z₁₋β)²(1 − ρ)σ²/(S_tt·δ²)⌉; kiểm ĐỘC LẬP bằng phương sai GLS chính xác (khớp 1e-10). σ 20, ρ 0,5,
   δ 1 mmHg/tháng, lịch 0/2/4/6 ⇒ 157/nhóm (lực 80,006%). `run_g3_auto` bỏ p0/p_event mặc định cho kết cục liên tục.
2. **Ma trận mục tiêu–biến không có vai lần đo lặp** ⇒ G6 phải đoán cột theo tên biến. Vá: vai `lan_do` + luật MT-14
   (`cap_lan_do`/`cot_do_lap` — MỘT chỗ ghép cho MT-14, vai_tro_tu_dong và G6; số cột = số thời điểm lịch G1).
3. **SAP §5 in «EPV ≈ … / 3 tham số» và «Biến độc lập: nhom, tuoi, gioi»** trái §4 (mô hình chỉ có nhóm, thời gian,
   nhóm × thời gian). Vá: lời khai §5 theo MÃ CHUỖI (`theo_ma_chuoi`: RCT không hiệu chỉnh; thuần tập giữ khuôn EPV/VIF);
   G4-AUTO-04 ghi nhãn theo biến thể thật.
4. **G6 không chạy được dữ liệu dạng rộng** (CRF thật: một dòng mỗi người). Vá: `ap_do_lap` lấy cột theo ma trận + lịch
   G1; `kiem_do_lap_thuong_nguon` chặn đặc tả lệch; `dai_tu_df_rong` (một chỗ cho G6 và hình quỹ đạo) giữ mọi lần đo sẵn
   có; kiểm chéo R/SPSS tự chuyển dạng từ tệp rộng. Bảng 1 RCT chỉ gồm đặc điểm LÚC VÀO.
5. **GEE không hội tụ ở ctol 1e-12** trên dữ liệu 370 người (12/12 hạt giống; nhiễu dấu phẩy động ~1e-11) ⇒ hằng
   `mo_hinh_do_lap.GEE_CTOL = 1e-10` (hội tụ 12/12).
6. **G7 không đọc loại `do_lap`** ⇒ §3 kết cục chính là ô chờ dù G6 đã tính. Vá: `_khoi_do_lap_g6` (bảng mô tả theo thời
   điểm × nhóm + hệ số; logit ghi «không áp dụng» ở bậc tự do).
7. **N phân tích = số LẦN ĐO** («1373 người được đưa vào phân tích» với 370 người). Vá: `n_total` = số người,
   `n_quan_sat` = số lần đo.
8. **CONSORT 2025 mục 22b thiếu:** khuôn chỉ có «Không có lần đo kết cục nào», không báo người bỏ cuộc giữa chừng kèm lý
   do. Vá: loại hộp `ghi_nhan` (có số + lý do, KHÔNG trừ khỏi luồng; `kiem_so_hoc_luong` chỉ đòi n ≤ hộp chính trước) ở
   khuôn `do_lap`/`do_lap_thuan_tap`; bộ giả lập lấy số bỏ cuộc từ dữ liệu khoá.
9. **CONSORT 2025 mục 21d «định trước»** chỉ đạt nhờ câu mô hình đa biến. Vá: G7 §5 nói rõ «phân tích độ nhạy định trước
   trong SAP đã khoá» khi SAP đã khoá.
10. **G6.5 thiếu bàn khái quát hoá** (CONSORT 2025 mục 30) — sửa hồ sơ kịch bản.
11. **Đối chiếu biến báo lệch giả làm G5 chấm sống BLOCKED sau G6:** V8 đọc `outcome` «ha_tt» (tên cột dạng dài) như
    trường từ điển; V2 lọc mất mã 0 của `lan_do_cuoi` vì nhãn «(chỉ lần đo lúc vào)» bị hiểu là mệnh đề giới hạn biến. Vá:
    V8 đọc `cot_lan_do` + `ma_nguoi` + `nhom` cho đặc tả đo lặp; «(chỉ …)» chỉ là danh sách biến khi mọi phần tử là tên
    biến.
12. **SPIRIT 2025 mục 27c** chấm «dữ liệu thiếu» + cách xử lý CÙNG ĐOẠN; tiêu đề «Dữ liệu thiếu.» là đoạn riêng. Vá: câu
    chiến lược §6 của sổ biến thể tự nêu «dữ liệu thiếu».

## Kiểm hồi quy

`tests/test_tron_vong_do_lap_20261206.py` (31 ca) + `tests/test_doi_chieu_bien_de_cuong_20261115.py` (2 ca mới); 31 mục
đột biến `TV1-*` trong `config/dot_bien_dinh_ky.json`; kịch bản `rct_do_lap` vào ma trận CI `gia-lap-16.yml`
(`kiem_gia_lap_16.KICH_BAN`). Kiểm rút bài 06/12/2026 theo PubMed: PMID 19153969, 20496206, 35342691 OK. Cần bác sĩ kiểm
chứng.
