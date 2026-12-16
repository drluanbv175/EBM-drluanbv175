# Đối chiếu yêu cầu «hoàn thiện hệ nghiên cứu» với mã sống — 07/12/2026

**Câu hỏi của bác sĩ (07/12/2026):** «Đó là tất cả vấn đề được báo là giao hoàn thiện và báo là hoàn thiện không biết đã
đúng và trung thực chưa». Bác sĩ nói rõ: «hoàn thiện» là năng lực của HỆ THỐNG để làm mọi đề tài, không phải tiến độ
của C1a hay BTM.

**Cách đo:** chạy lại bộ kiểm của từng hạng mục trên cây chính, tối 07/12/2026. Mã ở repo y khoa là 8bb93216, repo
gốc là 4a0cd78d. Không dùng lại kết luận của các báo cáo trước.

**Ký hiệu:**
- ✅ đạt khi đo;
- 🟡 đạt một phần, hoặc đạt về cấu trúc nhưng có giới hạn đã đo;
- ❌ chưa xây;
- ⚪ chưa đo được.

## 1. Bảng đối chiếu

| # | Yêu cầu của bác sĩ | Kết quả | Bằng chứng đo |
|---|---|---|---|
| 1 | Nguyên tắc chuẩn mực cho từng cổng, từng agent, từng vấn đề | ✅ | `nguyen_tac_cong.py kiem-phu`: 59 nguyên tắc riêng cho 11 cổng, cộng NTC-XN, không ô ⚪. KNT-05 (guardrail agent) 🔒. 12 loại vấn đề, 0 đỏ. |
| 2 | Đề cương đạt 8 nguyên tắc; đọc từng câu từng chữ | 🟡 | Ma trận 8 nguyên tắc: ô nào cũng có phép đo (BTM 124 🟢 · 0 🔴 · 20 ⚪, 274 phép đo). Cả 20 ô ⚪ là do Hội đồng Khoa học chưa họp hoặc khâu chưa tới, không do thiếu phép đo. Sổ đọc K21 (`so_doc_de_cuong.py`) có băm từng câu, hàng bảng, hình, TLTK và chặn khi trình. **Giới hạn:** nhiều chốt K15/K17/K18 kiểm theo từ khoá và cấu trúc, không kiểm ngữ nghĩa. |
| 3 | 10 nguyên tắc giải quyết vấn đề | ✅ | `nguyen_tac_van_de.py tat-ca`: 12 loại vấn đề và 12 nguyên tắc phần mềm, 0 đỏ, khoá băm 02/12. |
| 4 | Nguyên tắc tổng; quay lại sửa → kiểm → khoá rồi mới đi tiếp | 🟡 | Có `chuan_khoa.py` (4 trục), `so_khoa.py` (P-13), `capa.py`. Ngày 07/12 lộ lỗi thực thi: mỗi công cụ tự đếm tập định danh riêng nên một vấn đề trích dẫn bị sửa lặp. Đã vá tại nguồn ở yk #551 và gốc #666, **hai PR này còn chờ CI**. |
| 5 | Phân vai: bác sĩ chốt đề tài, mục tiêu, số liệu; hệ làm phần còn lại | 🟡 | Hệ có đủ agent và công cụ cho phần còn lại. Nhưng chỉ chạy khi có một phiên Claude mở, vì không có vòng tự thi công (xem 12). |
| 6 | Mọi cổng xử lý được mọi vấn đề của mọi đề tài | 🟡 | 8 thiết kế gốc và 10/17 biến thể có kịch bản chạy trọn vòng. **7/17 biến thể chưa có kịch bản trọn vòng:** single_arm, n_of_1, case_series, mendelian_randomization, scoping_review, umbrella_review, network_meta_analysis. 17 phương pháp máy không tự chạy (`hop_dong_sap.NGOAI_PHAM_VI`), hệ chỉ khai minh bạch và chỉ đường R. G5–G10 mới chứng minh trên giả lập, chưa trên đề tài thật nào. |
| 7 | CAPA · Khoá · Vết kiểm toán · Quản lý rủi ro · Kho tri thức | ✅ | `capa.py`, `so_khoa.py`. `vet_kiem_toan.py kiem --he-thong`: 23 sự kiện, chuỗi nguyên vẹn (21 CFR Part 11 §11.10(e), EU GMP Annex 11 §9). `so_rui_ro.py --he-thong`: 10 rủi ro, 0 chưa đánh giá. `kho_tri_thuc.py thong-ke`: 564 mục. |
| 8 | Nguyên tắc khoá, chỉ bác sĩ được sửa | ✅ | `khoa_nguyen_tac.py`: 7 bộ 🔒 (KNT-01…07), 0 đỏ, 0 chưa duyệt. Sửa thì pre-commit/CI đỏ. |
| 9 | Nguyên tắc duyệt; NTD-00 (đủ thông tin · tiêu chí · khách quan · tác động) | ✅ | `nguyen_tac_duyet.py tat-ca`: 16/16 NTD có chốt máy. Có 1 mục đỏ, nhưng là của đề tài: PhieuHopLe C1a, lời duyệt công thức đã hết hiệu lực. |
| 10 | Hệ nguyên tắc đã đầy đủ chưa | 🟡 | Đủ theo những gì đã khai. Còn thiếu cấu trúc ở mục 15 và quy tắc ưu tiên chuẩn ở mục 19c. |
| 11 | Kết nối RStudio · SPSS · SmartPLS | ✅ / 🟡 | R và SPSS: 12 nguyên tắc đã duyệt, 0 đỏ; kiểm chéo SPSS/R chỉ để tư vấn (ranh giới 14/11). SmartPLS cố ý KHÔNG nối, theo quyết định bác sĩ 23/11 (không có bản quyền, không có CLI/API); PLS-SEM chạy bằng R. |
| 12 | Research Governor điều phối thay bác sĩ, có P → R → F | 🟡 | `hien-chuong` 13·28·21 truy nguyên đủ. `lop-he`: 28 🟢 · 6 🟢 · 7 🟢. **Nhưng** nhịp duy nhất là lượt đo tuần (Chủ nhật 18:30, `luot --ghi`). Governor phát hiện, xếp thứ tự, dựng gói; không tự nhận việc 🤖 rồi làm. |
| 13 | ROS: Impact Analysis · Scoring Engine · Data Governance | ✅ | `phan_tich_tac_dong.py` (kế hoạch mở lại khâu theo thông số). `cham_diem_nghien_cuu.py` dùng thang NỘI BỘ, công cụ tự ghi rõ không phải chuẩn quốc tế. `quan_tri_du_lieu.py` D1–D6. |
| 14 | Cổng phân tích (G6 của hệ, «Gate 9» theo khung của bác sĩ) xử lý gần như mọi loại nghiên cứu | 🟡 | M1–M5 đã gộp (#549). Phương án (b) còn: hồi quy thứ bậc odds tỷ lệ một phần, Cox phân tầng/theo thời gian, đưa nhãn «thăm dò» sang G7, G6-AUTO-06. Cộng 17 phương pháp ngoài phạm vi (mục 6). |
| 15 | Mỗi cổng có 1 nguyên tắc tối cao, 3–7 nguyên tắc vận hành, hướng hoàn thiện (khung G1–G10 của bác sĩ) | ❌ | Mỗi cổng có 5–6 nguyên tắc, nằm trong khoảng 3–7. Nhưng **không có nguyên tắc tối cao được chỉ định, không có mục «hướng hoàn thiện»**, và chưa có bảng ánh xạ chính thức từ khung G1–G10 của bác sĩ sang G0–G10 của hệ (hệ có thêm Đạo đức G2, Bình duyệt G8, Liêm chính G9). Đổi thì phải sửa KNT-03 đang khoá, nên cần bác sĩ duyệt. |
| 16 | 5 nguyên tắc xuyên suốt: Validity · Ethics · Reproducibility · Traceability · Transparency | 🟡 | 8 nguyên tắc chung phủ trực tiếp KH, DD, TL, TT. Truy vết (traceability) nằm trong TT («truy được») và trong vết kiểm toán, nhưng không có trục chấm mang tên riêng. |
| 17 | Hướng hoàn thiện từng cổng (các «engine») | 🟡 | Có: PICO/FINER G0, kiểm 47 chuẩn báo cáo (STROBE/CONSORT/PRISMA…), cỡ mẫu G3, REDCap, khoá phiên bản, máy thống kê, phân tích tái lập, ma trận mục tiêu → biến. **Chưa có:** điểm chất lượng chọn mẫu, dự báo sai lệch, bản đồ chứng cứ, máy đề xuất thiết kế (G0 chỉ kiểm thiết kế suy ra). |
| 18 | Các lớp ROS: Constitution → Governor → 10 cổng → KB → Risk → CAPA → Locking → Audit → Validation → Meta-Governance | ✅ | Mỗi lớp có công cụ và đo được: KNT-01/04, hiến chương, cổng, các mục 7, `kiem_chung_he_thong.json` (28 yêu cầu), lớp giám sát agent (Meta-Governance) 6 🟢. |
| 19a | Validation Framework | 🟡 | 28/28 yêu cầu có test, kèm sổ đột biến định kỳ. **Giới hạn:** từ 05 tới 07/12 vẫn lộ 8 lỗi thật, tức khoảng 3 lỗi/ngày; chưa chứng minh trên đề tài thật. |
| 19b | Meta-Governance | ✅ | Lớp giám sát agent 6 🟢. |
| 19c | Regulatory Layer (quy tắc ưu tiên chuẩn) | 🟡 | Sổ có 36 chuẩn, Q1–Q7 🟢. **THIẾU quy tắc ưu tiên** khi hai chuẩn mâu thuẫn (ví dụ luật Việt Nam, ICH, yêu cầu tạp chí): `lop_quy_chuan.json` không có trường ưu tiên hay thứ bậc. |
| 19d | FAIR + ALCOA+ + GRADE | 🟡 | FAIR-2016 có trong sổ. ALCOA+ được dùng trong vết kiểm toán/QMS và GRADE trong G0/G4/G7, nhưng cả hai **không phải mục của sổ quy chuẩn**, nên không qua các kiểm Q1–Q7. |
| 19e | Cross-Gate Impact Analysis | ✅ | `phan_tich_tac_dong.py`. |
| 20 | Chuẩn hoá đầu vào · bộ sinh riêng · cửa ra đúng chuẩn quốc tế từng cổng | ✅ | `chuoi_chuan_cong.py`: 46/46 ô 🟢. `cua_vao_cong.py`: G0–G10 đúng hợp đồng. PR yk #544 và gốc #658 đã gộp 06/12. |

## 2. Kết luận trung thực

- **Đúng khi báo đã xong:**
  - các bộ nguyên tắc và việc khoá chúng;
  - nguyên tắc duyệt;
  - các lớp QMS (CAPA, khoá, vết kiểm toán, rủi ro, kho tri thức);
  - hiến chương Governor;
  - ba công cụ ROS;
  - chuỗi đầu vào → bộ sinh → cửa ra;
  - kết nối R/SPSS.
- **Nói quá:**
  - «mọi cổng xử lý mọi đề tài»;
  - «Governor thay bác sĩ điều phối»;
  - «cổng phân tích xử lý gần như mọi loại nghiên cứu».
- **Đã yêu cầu nhưng chưa xây:**
  - khung «1 tối cao + 3–7 vận hành + hướng hoàn thiện» cho từng cổng;
  - quy tắc ưu tiên chuẩn;
  - ALCOA+ và GRADE trong sổ quy chuẩn;
  - bốn engine hoàn thiện (chọn mẫu, dự báo sai lệch, bản đồ chứng cứ, đề xuất thiết kế).
- **Giới hạn chung:** chốt chủ yếu kiểm cấu trúc; G5–G10 chưa qua đề tài thật; chữ ký `ed1` chưa bắt buộc; `tu_de_xuat_viec.py` chạy quá 300 giây.

## 3. Lối ra

| # | Việc | Loại |
|---|---|---|
| 1 | Gộp yk #550/#551 rồi gốc #665/#666 khi CI xanh | 🤖 |
| 2 | G6 phương án (b): odds tỷ lệ một phần, Cox phân tầng/theo thời gian, nhãn thăm dò sang G7, AUTO-06 | 🤖 (đã duyệt) |
| 3 | Kịch bản trọn vòng cho 7 biến thể còn thiếu | 🤖 |
| 4 | Thêm ALCOA+ và GRADE vào sổ quy chuẩn, qua Q1–Q7 | 🤖 |
| 5 | Bốn engine hoàn thiện, mỗi engine kèm chốt và kiểm đột biến | 🤖 |
| 6 | Tăng tốc `tu_de_xuat_viec.py` | 🤖 |
| 7 | Dự thảo khung «tối cao + vận hành + hướng hoàn thiện» cho 11 cổng, kèm bảng ánh xạ G1–G10 ↔ G0–G10; KNT-03 khoá phiên bản mới | 👤 duyệt nguyên văn (gói 8 thành phần) |
| 8 | Dự thảo quy tắc ưu tiên chuẩn rồi gắn chốt | 👤 duyệt nguyên văn |
| 9 | Thiết kế vòng tự thi công cho Governor (việc 🤖 an toàn, ngoài danh mục thẩm quyền) | 👤 duyệt thiết kế |
| 10 | Bắt buộc `ed1`; Hội đồng Khoa học máy (có phí) | 👤 quyết định |

Cần bác sĩ kiểm chứng.
