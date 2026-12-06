# 06/12/2026 — Trọn vòng can thiệp có nhóm chứng không ngẫu nhiên: G3 nhân tỷ số về 1, đề cương và bản thảo gọi sai thiết kế

**Phát hiện:** 06/12/2026, M7 (biến thể `quasi_experimental`) — kịch bản trọn vòng đầu tiên có NHÓM CHỨNG đồng thời mà
phân nhóm không ngẫu nhiên (`thuan_tap_ban_thuc_nghiem`, id_test `cohort_quasi`: tuần lẻ vào chương trình chuẩn hoá
kiểm soát tăng huyết áp, tuần chẵn chăm sóc thường quy). Bốn lượt chạy lộ các khoảng hở dưới đây, đều sửa tại nguồn;
lượt 5 xanh.

**Lượt 1 — dây chuyền kẹt ở G3:**
- Bảng độ nhạy G3 nhân thẳng tỷ số với 0,8: RR 1,25 × 0,8 = 1,00 là «không hiệu ứng» ⇒ 3/9 ô N/A không lý do
  (G3-AUTO-09) ⇒ G3 không PASS ⇒ G4-AUTO-12 chặn cả dây chuyền. Với tỷ số bảo vệ phép nhân còn ĐẢO nghĩa (OR 0,5 × 0,8
  = 0,4 là hiệu ứng lớn hơn trong cột «80 %»). Lỗi có từ trước, ảnh hưởng mọi đề tài dùng OR/RR/HR; các kịch bản cũ
  không lộ vì hiệu ứng cơ sở xa 1.
- Kịch bản để trống kết cục phụ (G1-AUTO-07), và bộ sinh trừ nguy cơ theo trung bình CỦA TỪNG NHÓM nên độ lệch huyết áp
  nền giữa hai nhóm bị triệt tiêu khỏi kết cục — dữ liệu mô phỏng không có nhiễu thật để hiệu chỉnh.

**Lượt 2 — K11/K17/K18:**
- K11: SAP §9 chép dòng «Complete case vs MI» nhưng G6 không có mục khớp ⇒ đặc tả G6 dựng mục chờ làm tay mang chữ
  «vs» lên Bảng 5.5 của đề cương.
- STROBE 4 (đề cương và bản thảo): mẫu tên thiết kế chỉ nhận cắt ngang/thuần tập/bệnh–chứng/ITS ⇒ «can thiệp có nhóm
  chứng không ngẫu nhiên», «bán thực nghiệm» bị báo thiếu dù đúng tên.
- RECORD 6.2: biến đái tháo đường lấy từ mã ICD-10 E11 mà đề cương không có câu kiểm định mã.
- Bản thảo G7 gọi nghiên cứu là «đoàn hệ (Cohort)» — mã chuỗi thuần tập chỉ là KHUÔN phân tích của biến thể.
- STROBE 12d/14c: biến thể chưa có câu xử lý mất theo dõi và thời gian theo dõi; STROBE 19: «kéo ước lượng về phía
  không» (toward the null) là chiều tác động nhưng mẫu không nhận.
- TREND 2004: bật đo thật cho biến thể (trước đây ⚪ chưa đo) lộ TREND 4/8/9 thiếu — đề cương nộp in khuôn «Nhóm phơi
  nhiễm / không phơi nhiễm» của thuần tập.

**Lượt 3 — G0 và K17/K18 còn sót:**
- G10-AUTO-03: khối thiết kế của truy vấn G0 («Non-Randomized Controlled Trials as Topic» OR «quasi-experimental» OR
  «non-randomized»…) chỉ có 1/5 thuật ngữ trong sổ thiết kế của tác tử giả lập ⇒ bị tính là khái niệm ⇒ 0 bài trực
  tiếp ⇒ G0 soạn lại sau G2 ⇒ gói phát hành không khoá được (cùng họ lỗi với trước–sau ngày 05/12).
- STROBE 7 (đề cương nộp): mục «Can thiệp và nhóm chứng» thay mục «Phơi nhiễm…» nên không còn nơi nào định nghĩa biến
  so sánh chính; STROBE 8: câu đo lường như nhau vẫn gọi «nhóm phơi nhiễm / không phơi nhiễm».
- TREND 2004 mục 20, 22 (bản thảo): ba ô diễn giải cuối Bàn luận là lời tác giả nhưng kịch bản chưa cung cấp.

**Lượt 4 — kho A12 ngoại tuyến thiếu một PMID:**
- Bản thảo dẫn PMID 36607636 (chương trình cải tiến chất lượng kiểm soát huyết áp, 2023) do nền G0 mới đưa vào, nhưng
  kho A12 ngoại tuyến của giả lập (`tests/fixtures/gia_lap_a12/a12_theo_pmid.json`) chưa có PMID này ⇒ bước A12 trả mã 9
  ⇒ đề cương nộp mất MỌI trích dẫn ⇒ G10 BLOCKED, kéo theo một loạt mục K17 báo thiếu (STROBE 2/10, TREND 2, SANRA
  1/4, K10). Các mục đó là HỆ QUẢ, không vá riêng từng mục. Bổ sung kho bằng đúng một lượt tra thật
  (`check_citations.py --pmids 36607636`, bác sĩ duyệt): rút bài «ok» (PubMed), metadata khớp.

**Nguyên nhân gốc:** biến thể chạy trên mã chuỗi của thiết kế khác (thuần tập) mà nhiều khâu đọc thẳng mã chuỗi để chọn
tên, câu chữ và khuôn — giống họ lỗi đã gặp ở trước–sau (05/12) và ITS (04–05/12). Bảng độ nhạy G3 dùng phép biến thiên
cộng tính cho mọi thước đo, đúng với hiệu số nhưng sai với tỷ số.

**Cách vá (repo y khoa):**
- `run_g3_auto.bien_thien_hieu_ung`: tỷ số (OR/RR/HR) biến thiên trên thang log (ES^m); AUC biến thiên phần vượt 0,5;
  hiệu số × m. Nhãn bảng ghi «log RR».
- Bộ sinh `gia_lap_tron_vong._sinh_ban_thuc_nghiem` trừ theo mức nền CHUNG ⇒ huyết áp lúc vào là nhiễu thật; kết cục phụ
  liên tục (huyết áp tâm thu tháng 6) lấy hiệu trung bình hiệu chỉnh từ phân tích vai «phu».
- `run_g7_auto.ten_thiet_ke_g7`: tên thiết kế lấy từ sổ biến thể (áp cho mọi biến thể có tên trong sổ).
- `bien_the_thiet_ke`: `ban_thao_g7` của biến thể có `mat_theo_doi` và `thoi_gian_theo_doi`; G7 in dòng thời gian theo
  dõi kèm lịch đánh giá G1.
- K17/K18: mẫu tên thiết kế STROBE 4 (đề cương) và `THIET_KE_QS` (bản thảo) nhận tên biến thể; STROBE 19 nhận «về phía
  không». `DA_KIEM_CHUNG_THEO_BIEN_THE["TREND 2004"]` thêm `quasi_experimental`; thử nghiệm một nhánh vẫn ⚪.
- Đề cương nộp: mục «Can thiệp và nhóm chứng» (`khoi_can_thiep_co_nhom_chung`) — nhóm can thiệp, nhóm chứng, đơn vị và
  cách phân bổ, biện pháp giảm sai lệch do không phân bổ ngẫu nhiên (lời PI ở `bien_the_thiet_ke`), các yếu tố chuyển
  tải TREND 4/9; chưa khai ⇒ ô «………».
- Kịch bản: phân tích độ nhạy ca đầy đủ khớp SAP §9; biện pháp đối chiếu mã E11 với đơn thuốc và HbA1c (lời PI).
- Đề cương nộp: dòng «Biến độc lập (nhóm can thiệp so với nhóm chứng)» ở mục Biến số lấy từ biến vai trò phơi
  nhiễm của ma trận mục tiêu–biến; câu đo lường như nhau gọi «nhóm can thiệp và nhóm chứng».
- Tác tử giả lập: sổ thuật ngữ thiết kế có thuật ngữ bán thực nghiệm; kịch bản cung cấp ba ô diễn giải TREND 20/22
  bằng lời tác giả (dẫn chứng cứ bằng tài liệu đã có của bản thảo, không số liệu ngoài G6).
- Kho A12 ngoại tuyến của giả lập thêm PMID 36607636 (một lượt tra thật, bác sĩ duyệt); nền G0 trực tuyến và tệp
  «không lọc đầy đủ» của kịch bản được lưu để CI chạy ngoại tuyến.
- Agent `viet-ban-thao`, `dieu-phoi-g7`, `dieu-phoi-g1`, `thiet-ke-nghien-cuu`, `co-mau-nghien-cuu` (hai repo, trùng
  byte) được dạy luật mới.

**Kiểm hồi quy:** `tests/test_ban_thuc_nghiem_gia_lap_20261206.py` (repo y khoa) + các mục `QE-*` trong
`config/dot_bien_dinh_ky.json`. Trọn vòng lượt 5 (`kiem_gia_lap_16 --kich-ban cohort_quasi`): khoá gói G10, 0 ô lỗi
máy, đề cương nộp đạt (9 trích dẫn), 0 mục thiếu · 0 mục chưa đo ở cả đề cương lẫn bản thảo.
