# 05/12/2026 — G6 chưa có phân tích trước–sau ghép cặp; SAP §4 in phép so sánh hai nhóm độc lập (M7, bước 2)

**Nguồn phát hiện:** kiểm toán hệ nghiên cứu 05/12/2026, việc M7 («8/11 biến thể chưa có kịch bản trọn vòng»), bước
2 — sau khi khâu G3 (bộ tính cỡ mẫu trước–sau, bước 1) đã vá.

## Nguyên nhân

- **G4:** biến thể `before_after` ghim mã chuỗi `cohort` ⇒ SAP §4 in dòng theo `effect_type` của mã chuỗi: «t-test
  hoặc Mann-Whitney; ANCOVA» cho kết cục liên tục, RR/hiệu nguy cơ cho nhị phân. Đó là so sánh HAI NHÓM ĐỘC LẬP, trong
  khi trước–sau ghép cặp so sánh TRONG người.
- **G6:** `phan_tich_thiet_ke_dac_thu` không có loại trước–sau. Engine chuẩn (`run_stats_analysis`) chỉ có so sánh
  giữa nhóm ⇒ không chạy được t ghép cặp hay McNemar, và không có kiểm chéo R/SPSS cho chúng.
- **Hợp đồng SAP / cổng G6:** không có họ mô hình ghép cặp. Dòng «t ghép cặp … hiệu trung bình» kích hoạt họ
  tuyến tính (`t-test`), dòng McNemar + Newcombe kích hoạt họ hiệu nguy cơ. Hệ quả: script chạy `t.test` hai mẫu độc lập
  hoặc `prop.test` hai nhóm vẫn qua G6-AUTO-09.

## Cách vá

- **Khâu G4** (`bien_the_thiet_ke.phuong_phap_sap4`, repo y khoa): biến thể trước–sau in phương pháp ghép cặp, chọn
  theo `co_mau.tham_so.ket_cuc` — cùng khoá mà bộ tính G3 đọc.
  - Liên tục: phép thử t ghép cặp.
  - Nhị phân: hiệu tỷ lệ ghép cặp + KTC Newcombe + McNemar.
  - Khối khai `ghep_cap: false`: giữ dòng của mã chuỗi.
- **Khâu G6:** thêm loại `truoc_sau` (một dòng mỗi người; cột `truoc`, `sau`; `kieu_ket_cuc` = `lien_tuc` | `nhi_phan`).
  - Liên tục: t ghép cặp (hiệu trung bình, KTC theo t với df = n − 1, tương quan, d_z).
  - Nhị phân — ước lượng: hiệu tỷ lệ sau − trước, KTC square-and-add của Newcombe phương pháp 10 với φ có hiệu chỉnh
    (PMID 9839354).
  - Nhị phân — kiểm định: McNemar tiệm cận không hiệu chỉnh liên tục là chính, mid-p là độ nhạy (Fagerland 2013, PMID
    23848987). Hai PMID đã tra trên PubMed 05/12/2026.
  - Kiểm chéo R (`t.test(paired = TRUE)`, `prop.test` Wilson, `mcnemar.test(correct = FALSE)`) và SPSS (`T-TEST PAIRS`,
    `CROSSTABS /STATISTICS=MCNEMAR`).
  - Bảng 1: một nhóm, bỏ hai cột đo.
  - Nối `chay_sap_g6`: tham số, kiểm `kieu_ket_cuc`, chỉ mục ước lượng.
- **Họ mô hình «paired» ĐỘC QUYỀN** (hợp đồng SAP + cổng G6):
  - Ngoại lệ: SAP có họ chính khác (roc/logistic_dk/meta/cox) thì McNemar là phép phụ ⇒ giữ họ cũ. «Ghép cặp» trần của
    bệnh–chứng không kích hoạt họ này.
  - Cổng G6 phân xử hoà vị trí trong script theo thứ tự bảng: `t.test(…, paired = TRUE)` khớp cả mẫu ghép cặp lẫn mẫu
    tuyến tính tại CÙNG vị trí. Trước đây hoà được phân theo bảng chữ cái, nên «linear» thắng.
- **Agent** `phan-tich-thong-ke`, `thiet-ke-nghien-cuu` (gốc + bản cặp y khoa) + manifest.

## Kiểm hồi quy

- `tests/test_truoc_sau_g6_20261205.py` (y khoa), 28 ca, gồm:
  - KTC Newcombe khớp số IN của ratesci (MOVER-NW, MOVER-W — kiểm nhánh φ) và CAMIS tới 4 chữ số; ba nhánh φ.
  - t ghép cặp khớp `scipy.stats.ttest_rel`; McNemar và mid-p khớp công thức; 0 cặp bất tương hợp.
  - Từ chối dữ liệu sai.
  - Kiểm chéo R + SPSS SỐNG (liên tục, CAMIS, bảng có φ hiệu chỉnh, bảng 0 cặp bất tương hợp — đều khớp) và bản giả
    ngoại tuyến.
  - Phần nối: `chay_sap_g6`, SAP §4 G4, họ độc quyền (không nuốt họ cũ), cổng G6, Bảng 1.
- 18 đột biến `M7-G6-*` ghi vào sổ định kỳ `config/dot_bien_dinh_ky.json`, 18/18 bị bắt.

## Còn lại của M7 (khâu sau)

Kịch bản trọn vòng `before_after` (CI `gia-lap-16`). Kịch bản này sẽ cần:
- vai biến «đo trước» trong ma trận G3;
- khuôn `03_analysis.R` ghép cặp của `run_g6_auto`;
- khối kết quả G7 và các mục G7/G10 lộ ra khi chạy trọn vòng.
