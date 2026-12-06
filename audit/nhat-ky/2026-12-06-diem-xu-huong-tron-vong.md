# 06/12/2026 — Thuần tập phân tích bằng trọng số điểm xu hướng (IPTW) chạy trọn vòng G0→G10 (phần B M3 đánh giá cổng G6): khoảng hở sửa tại nguồn

**Phạm vi:** kịch bản giả lập `cohort_iptw` (`thuan_tap_diem_xu_huong`, mã đề tài `ZZCANARY-THUAN-TAP`, kế thừa nền G0
của thuần tập; biến thể mới `propensity_weighting` của `tools/bien_the_thiet_ke.py`, mã chuỗi `cohort`) ở repo y khoa.
Câu hỏi giả lập: dùng PPI kéo dài và gãy xương trong 3 năm ở người từ 60 tuổi, có nhiễu do chỉ định (tuổi, corticoid toàn
thân, loãng xương làm tăng cả khả năng được kê PPI lẫn nguy cơ gãy xương). Phân tích chính là trọng số nghịch đảo xác suất
điều trị theo điểm xu hướng, ước lượng đích ATE: hiệu nguy cơ có trọng số, kèm tỷ số nguy cơ và tỷ số chênh có trọng số;
độ nhạy ATT. Bác sĩ duyệt phương án (b) của `audit/DANH-GIA-CONG-G6-PHAN-TICH-THONG-KE_20261205.md` (§4B: mỗi họ có kịch
bản giả lập trọn vòng). Mỗi khoảng hở một lượt bắt được thì sửa ở NGUỒN của khâu đó, có test và đột biến, rồi chạy lại.

**Kết quả lượt 2 (chế độ CI: `USE_MOCK_SOURCES=true GIA_LAP_A12_CHI_KHO=1`, đo 06/12/2026):** G2–G10 PASS, G10
`PASS_G10_RELEASE_PACKAGE_LOCKED`, 0 ô lỗi máy, chuẩn báo cáo K18 bản thảo + báo cáo tổng hợp 0 mục thiếu, nhất quán xuyên
cổng sau G10 26/26 trục khớp, đề cương nộp đạt, G6 chạy 4 lượt SAP (chính ATE · hai nhóm nhỏ theo giới · độ nhạy ATT)
đều kiểm chéo R KHỚP, vẽ 12 hình 0 lỗi (đủ danh mục bắt buộc), `kiem_gia_lap_16 --kich-ban cohort_iptw` 1/1 đạt.
N phân tích 6282 người (nhóm 0: 4435; nhóm 1: 1847). Kết cục thô 307/4435 (6,9%) so với 245/1847 (13,3%), tức RR thô
khoảng 1,9, lệch lên vì nhiễu do chỉ định mà bộ sinh cố ý cài. Sau trọng số ATE: 7,7% so với 10,3%; RR có trọng số
1,34 (KTC 95% 1,12–1,60), sát RR 1,33 của bộ sinh; |SMD| lớn nhất sau trọng số 0,018; 0 người ngoài khoảng
chồng lấn. Hiệu nguy cơ có trọng số 2,60 điểm phần trăm (KTC 95% 0,92 đến 4,27). Đây là giả lập, không phải đề tài
thật, và không ký cổng nào.

## Khoảng hở và cách vá

1. **G3 không có bộ tính cỡ mẫu cho phân tích có trọng số điểm xu hướng.** Vá: `co_mau_bien_the.co_mau_iptw` cùng lệnh
   `iptw`, theo bốn bước của Austin 2021 (PMID 34510501, đã đọc toàn văn PMC9293235):
   - từ c-statistic và tỷ lệ điều trị dự kiến tính hệ số phóng đại phương sai VIF. Công thức giải tích lấy tích phân trên
     lưới; phương trình hồi quy Bảng 1 của bài dùng để đối chiếu và chỉ áp trong miền của bài;
   - tính N_RCT hai nhóm với cùng tỷ lệ điều trị (xấp xỉ Fleiss 1980, PMID 26625475);
   - N = ⌈N_RCT × VIF⌉;
   - lực báo theo cỡ mẫu hiệu dụng N/VIF.

   Kịch bản: p0 0,08, RR 1,33, tỷ lệ điều trị 0,3, c 0,70, ATE. Kết quả 5653 người phân tích được (VIF 1,275), bù 10% hồ
   sơ thiếu ⇒ tuyển 6282.
2. **Chưa có biến thể thiết kế IPTW.** Vá: biến thể `propensity_weighting`, bí danh `iptw` và `diem_xu_huong`. Biến thể
   khai:
   - bốn mục SAP: ước lượng đích ATE/ATT; biến của mô hình điểm xu hướng theo DAG; tiêu chí cân bằng định trước |SMD| < 0,1;
     chồng lấn, cỡ mẫu hiệu dụng và trọng số cực đoan;
   - câu phương pháp SAP §4. Câu này chứa khoá nhận diện họ «diem_xu_huong» và không chứa từ khoá sống còn;
   - quần thể ca đầy đủ và dữ liệu thiếu (MAR theo hiệp biến; MNAR bàn ở phần hạn chế);
   - công cụ đánh giá sai lệch ROBINS-I;
   - nguồn phương pháp: Austin 2009 (PMID 19757444), Austin & Stuart 2015 (PMID 26238958), Lunceford & Davidian 2004
     (PMID 15351954).
3. **G6 sinh Poisson hiệu chỉnh theo mã chuỗi** (thuần tập + RR) dù SAP §4 khoá IPTW, nên G6-AUTO-09 chặn vì lệch họ. Vá:
   - `run_g6_auto.ap_diem_xu_huong` lấy biến nhóm từ vai `phoi_nhiem` (0/1) và hiệp biến từ vai `hiep_bien` THEO MA TRẬN.
     Thiếu vai, biến vắng trong từ điển G5 hoặc nhóm không phải 0/1 thì dừng;
   - `03_analysis.R` gọi `diem_xu_huong(`;
   - hàm R đặt ở `00_setup.R` qua `ham_r_setup`. Nhờ vậy glm logistic của điểm xu hướng nằm trong thân hàm và không bị nhận
     nhầm là phân tích chính. Hàm R khớp bộ máy Python tới 1e-12;
   - thêm bảng khung A7 cho IPTW.
4. **Hình G6 thiếu chẩn đoán trọng số.** Vá:
   - biểu đồ cân bằng hiệp biến (love plot), lệnh `bieu_do_hoi_quy can-bang`, loại hình mới `can_bang`;
   - phân bố điểm xu hướng theo nhóm;
   - forest hiệu ứng có trọng số (RD/MD trục cộng, RR trục log), cột ATE và ATT tách riêng vì đó là hai đại lượng khác nhau.

   Mọi hình dùng CÙNG quần thể ca đầy đủ và cùng hàm với lượt G6. Thêm danh mục hình `diem_xu_huong` (bắt buộc sơ đồ luồng,
   cân bằng, forest).
5. **Định nghĩa thay thế LIÊN TỤC của phơi nhiễm** (`so_thang_ppi`, SAP §9 của gốc) chỉ chạy được bằng hồi quy, còn IPTW cần
   nhóm nhị phân. Vá: kịch bản khai lại biến này là biến mô tả Bảng 1. Bộ sinh vẫn sinh số tháng SAU khi tạo lại nhóm, nên
   hai biến nhất quán. Giả thuyết H0/H1 viết «hiệu nguy cơ bằng 0 / khác 0».
6. **`G6_ket_qua.md` không in hiệu nguy cơ theo điểm phần trăm** (JSON giữ thang 0–1), nên G6.5 và G7 không có số để chép.
   Vá: thêm dòng «Hiệu nguy cơ theo điểm phần trăm: … (KTC 95% … đến …)». Bộ kiểm G6.5 `_co_trong_nguon` đối chiếu được.
7. **K17 kích hoạt chuẩn 6b (ghép cặp điểm xu hướng) chỉ vì TÊN BÀI trong danh mục tài liệu tham khảo.** Tên bài của
   Austin 2009 có cụm «propensity-score matched samples». Vá: `kiem_chuan_de_cuong_theo_muc.van_bo_tai_lieu_tham_khao` bỏ
   khối TÀI LIỆU THAM KHẢO khi xét điều kiện, ở cả `CHUAN_DIEU_KIEN`, `DIEU_KIEN_HAM` và nhánh theo §. Đo trước/sau trên
   kho: chỉ đổi đúng mục này, hai đề tài thật không đổi.
8. **G7 không đọc loại `diem_xu_huong`**, nên §3 kết cục chính là ô chờ. Vá: `run_g7_auto._khoi_diem_xu_huong_g6` in:
   - n theo nhóm và mô hình điểm xu hướng;
   - tỷ lệ kết cục có trọng số, |SMD| lớn nhất sau trọng số, ESS theo nhóm, số người ngoài chồng lấn;
   - RD/RR/OR.

   Nhãn «ước lượng chính» chỉ gắn khi cùng kết cục, nhóm, tập hiệp biến và ước lượng đích với đặc tả. STROBE 16a: câu mô
   hình nói rõ mọi ước lượng có trọng số là ước lượng hiệu chỉnh theo các biến này, biến và lý do chọn theo phần đa biến
   của SAP đã khoá.
9. **Lượt 1 trượt K11 vì số «10087» không nhóm nghìn** ở §1 Tuyển chọn của G7. Vá: mọi số người và số bản ghi trong
   `_cau_buoc_luong` và `khoi_tuyen_chon_g7` đi qua `n_viet`, cho mọi thiết kế.
10. **Lượt 1 thiếu STROBE 15** (số biến cố thô theo nhóm). Vá: bộ máy `mo_hinh_diem_xu_huong` ghi `ket_cuc_tho`:
    - kết cục nhị phân: k/n và tỷ lệ;
    - kết cục liên tục: trung bình, độ lệch chuẩn, n.

    `G6_ket_qua.md` in dòng «Kết cục thô (chưa trọng số)», G7 chép «Số biến cố quan sát (thô, chưa trọng số)». Tóm tắt G6
    cũ thiếu khoá thì nói rõ là thiếu và đòi chạy lại bộ máy, không bịa số.
11. **`kiem_gia_lap_16` báo «kịch bản lạ»** với `cohort_iptw`. Vá: đăng ký kịch bản và thêm vào ma trận CI `gia-lap-16.yml`.
12. **Kho A12 ngoại tuyến thiếu 5 PMID** của kịch bản (15351954, 19757444, 26238958, 26625475, 34510501). Đã thêm vào
    `tests/fixtures/gia_lap_a12/a12_theo_pmid.json` từ lượt có mạng.

## Ghi chú đo

- Hai trục chưa đo được ở kịch bản này: `chinh_xac` của `kiem_gia_lap_16` là KHONG_AP_DUNG, vì chỉ kịch bản chân thực mới
  đo; M2 cũng vậy.
- Độ đúng của ước lượng được kiểm riêng bằng test: bộ sinh và bộ máy kéo RR có trọng số về giá trị sinh, trong khi RR thô
  lệch lên.

## Kiểm hồi quy

- Test: `tests/test_tron_vong_diem_xu_huong_20261206.py` (64 ca); sửa `tests/test_bien_the_thiet_ke_20261201.py`
  (15 biến thể, tham số hợp lệ của propensity_weighting).
- Đột biến: 33 mục `TV3-*` trong `config/dot_bien_dinh_ky.json`, đo 06/12/2026 trên bản sao: 33/33 bị bắt. Lần đo
  đầu có hai mục G3 sống sót: test chưa đối chiếu lực theo cỡ mẫu hiệu dụng và chưa thử khoá `ket_cuc` lạ. Đã vá
  test tại nguồn rồi đo lại.
- CI: kịch bản `cohort_iptw` đã vào ma trận CI `gia-lap-16.yml`.
- Kiểm rút bài 06/12/2026 bằng `check_citation_retraction.py` (PubMed + nền Retraction Watch, CSV 05/12/2026): PMID
  34510501, 26625475, 26238958, 19757444, 15351954, 26462494 không phát hiện rút bài. Ca chứng 30267080 vẫn bị bắt.

Cần bác sĩ kiểm chứng.
