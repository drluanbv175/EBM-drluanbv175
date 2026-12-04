# 04/12/2026 — Thử nghiệm bậc thang: G3 và đề cương nộp bỏ qua khối biến thể thiết kế

**Bối cảnh.** Bác sĩ (04/12/2026, nguyên văn): «Thực hiện nâng cấp hệ thống tốt nhất theo đề xuất». Việc (a) của đề xuất:
dựng kịch bản trọn vòng `rct_buoc_thang` (thử nghiệm ngẫu nhiên theo cụm bậc thang: 24 phòng khám, 4 bước, 5 giai đoạn
6 tháng, cắt ngang lặp lại) trên CI gia-lap-16, rồi sửa tại nguồn mọi khoảng hở nó lộ ra. Trước đó chưa biến thể nào
trong `tools/bien_the_thiet_ke.py` có kịch bản chạy trọn vòng.

## Khoảng hở 1 — G3 không đọc bộ tính của biến thể

- **Triệu chứng (đo trên kịch bản):** `run_g3_auto.py` tính stepped-wedge như một RCT cụm song song: hiệu ứng thiết
  kế 3,45 ⇒ N tối thiểu 1.484 người. Hussey & Hughes 2007 (PMID 16829207) cho 960 người phân tích được với lực 82,5 %.
  G3-AUTO-13 báo «thiếu lực» sai. Đề cương in «so sánh hai tỷ lệ … 594 mỗi nhóm».
- **Nguyên nhân gốc:** `run_g3_auto` và `g3_quality_gate` không đọc `gate_params.G1.bien_the_thiet_ke`. Bộ tính
  `co_mau_bien_the.py` có sẵn từ 02/12 nhưng chỉ cổng G1 (G1-AUTO-02f) gọi tới.
- **Vá (repo y khoa):**
  - `bien_the_thiet_ke.co_mau_cho_g3` là một nguồn sự thật duy nhất, dùng chung cho hai chỗ:
    `run_g3_auto.ap_co_mau_bien_the` / `bang_do_nhay_bien_the` và `g3_quality_gate.kiem_bien_the_co_mau`.
  - G3-AUTO-04 hạ xuống REVIEW khi N lệch bộ tính.
  - G3-AUTO-12 bỏ đòi hiệu ứng thiết kế, nhưng vẫn đòi hiệu chỉnh mẫu nhỏ khi dưới 40 cụm.

## Khoảng hở 2 — đề cương nộp Hội đồng không biết biến thể

- **Triệu chứng:** sau khi vá G3, lượt trọn vòng khoá được G10, nhưng đề cương nộp còn sai nội dung:
  - mục 4.1 và bảng thông tin chung ghi «song song hai nhánh»;
  - mục 4.4.2 ghi «người tham gia được phân bổ ngẫu nhiên vào hai nhóm»;
  - tiêu đề thiếu chữ «bậc thang».
  K17 báo SPIRIT 2025 mục 12 và 10 mục CONSORT-SW 2018: 2a, 3a, 4a, 5, 7a, 9, 10a, 10b, 10c, 14a.
- **Nguyên nhân gốc:** `sinh_de_cuong_nop_hoi_dong.chuong_phuong_phap` chỉ rẽ nhánh theo mã chuỗi (`rct`). Khối biến
  thể G1 (lý do, lịch chuyển, ICC, chuẩn CONSORT-SW, sơ đồ) không đi vào đề cương. Câu phân bổ là câu cố định của
  RCT cá nhân, sai luôn cả với RCT cụm.
- **Vá (repo y khoa):**
  - `ten_thiet_ke` dùng tên biến thể; thử nghiệm cụm không khai biến thể thì ghi «theo cụm».
  - `khoi_bien_the_thiet_ke` in lý do, từng mục của sổ, chuẩn báo cáo riêng kèm số trích dẫn (PMID đã qua A12), và
    `so_do_bac_thang` (sơ đồ trình tự × giai đoạn).
  - `cau_phan_bo` viết đúng đơn vị ngẫu nhiên hoá: người / cụm / thứ tự chuyển của cụm.
  - `doan_co_mau` in giả định tương quan nội cụm (CONSORT-SW 7a).
  - Tiêu đề 4.3.1 «… người tham gia» cho thử nghiệm cụm.
  - Mục 4.5 «Can thiệp và điều kiện chứng» cho bậc thang.
  - Kịch bản được khai tiêu đề riêng (`tieu_de`), chủ đề G0 giữ chung để đọc nền.
- **Bẫy gặp khi vá:** đổi tiêu đề 4.5 thành «Điều kiện can thiệp …» làm `kiem_chuan_de_cuong_theo_muc.PHAN["can_thiep"]`
  (`(^|\.\s+)Can thiệp|nhóm chứng|…`) không nhận ra mục nữa. SPIRIT 9b/15a/15c/15d rơi vào «không thấy phần văn bản».
  Tiêu đề phải bắt đầu bằng «Can thiệp».

## Khoảng hở 3 — xanh giả và lặp nội dung lộ ra sau khi vá

- **Xanh giả SPIRIT 2025 mục 9b:** đề cương mẫu của bộ test khai biến thể N-of-1 nhưng không có lý do chọn nhóm chứng.
  Trước đây K17 vẫn báo đạt, chỉ nhờ chuỗi «có **đối chứng**, song song hai nhánh. Thiết kế **do** bác sĩ…» trong tên
  thiết kế cố định. Khi đề cương ghi đúng tên biến thể, chuỗi đó biến mất và lỗi hiện ra. Vá đúng chỗ: fixture khai lý
  do thật, không nới assertion.
- **Lặp nội dung:** khối biến thể mới ở 4.1 lặp lại nguyên văn SAP §18 vốn đã được chép vào phần «Xử lý và phân tích
  số liệu».
  - Vá: `loc_muc_18_da_in` bỏ khỏi bản chép những dòng đã in ở 4.1.
  - Mục thuộc phân tích (mô hình, hiệu chỉnh, tổng hợp…) chỉ in ở phần phân tích, đúng nơi CONSORT-SW 12a đòi.
- **Thuật ngữ nhóm so sánh:** bậc thang so sánh hai ĐIỀU KIỆN trên cùng cụm, không có nhóm (CONSORT-SW 5).
  - Mục 4.5 ghi «điều kiện can thiệp», «điều kiện chứng», «lý do chọn điều kiện chứng».
  - SPIRIT 9b/15a nhận các tên này là tên đúng của nhóm so sánh. Vẫn đòi đủ cả hai điều kiện kèm liều/tần suất; một
    mình chữ «điều kiện chứng» không đủ cho yếu tố «nhóm can thiệp».
  - Kịch bản bỏ định nghĩa tuân thủ «theo nhánh phân bổ».

## Khoảng hở 4 — G10 không khoá gói của thử nghiệm bậc thang

Lượt trọn vòng sau các bản vá trên qua hết G2–G9 và đề cương nộp đạt K1–K7, nhưng G10 dừng ở
`DRAFT_ASSEMBLED_NEEDS_COMPLETION`. Có hai nguyên nhân gốc:

- **G10-AUTO-09:** đề cương thống nhất còn ô «Công cụ đo lường: [CẦN BỔ SUNG]».
  - `quyet_dinh_da_chot` nhận diện thang đo/PROM bằng regex có chữ `thang`. Regex này khớp luôn «lịch chuyển **bậc
    thang**» (nguồn đo của biến phơi nhiễm), nên máy coi đề tài có thang đo và không tự điền phiếu trích hồ sơ.
  - Vá: `nguon_la_thang_do` với `(?<!bậc )thang`. «Thang điểm», «thang đo», bộ câu hỏi, phỏng vấn vẫn bị nhận là thang
    đo.
- **G10-AUTO-11 `tai_lieu_nop_co_mau`:** tài liệu nộp bàn về ICC, mà chốt nhất quán vẫn đòi in hiệu ứng thiết kế của
  RCT cụm song song (1 + (m − 1)·ICC). Với bậc thang, G3 dùng bộ tính Hussey & Hughes nên DE đó không áp dụng.
  - Vá: G3 checkpoint có `bien_the_co_mau` hợp lệ ⇒ không đòi DE. Không có ⇒ vẫn đòi như cũ.

## Khoảng hở 5 — bản thảo G7 đếm cụm «theo nhóm» cho thử nghiệm bậc thang

Sau khi G10 khoá được, chốt CI `kiem_gia_lap_16.py` vẫn trượt: bản thảo và báo cáo tổng hợp thiếu CONSORT 2025 mục 19,
CONSORT cụm 2b và 13a. Kịch bản RCT cụm song song đạt cả ba.

- **13a — lỗi của bộ sinh G7:** `_khoi_mo_rong_consort_g7` đếm số cụm theo nhóm trên dữ liệu đã khoá. Ở bậc thang, mỗi
  phòng khám có số liệu ở CẢ HAI điều kiện, nên tóm tắt in «24 cụm vào nhóm chưa triển khai và 24 cụm vào nhóm đã triển
  khai». Câu này sai nghĩa phân bổ; câu kết quả bị bỏ vì tổng 48 ≠ 24.
  - Vá: `trinh_tu_bac_thang` đọc trình tự chuyển từ dữ liệu đã khoá. Cột giai đoạn là hiệp biến mang chữ ký bậc thang:
    mọi cụm bắt đầu ở điều kiện chứng, chuyển đúng một lần, không quay lại. Hai cột cùng chữ ký thì không đoán.
  - Bản thảo in «24 cụm được phân bổ ngẫu nhiên vào 4 trình tự chuyển (6 cụm chuyển ở giai đoạn 1, …); mỗi cụm đóng góp
    số liệu cho cả hai điều kiện».
  - Không nhận ra trình tự ⇒ ô [CẦN], không in câu theo nhóm.
  - Không in hiệu ứng thiết kế 1 + (m − 1)·ICC, vì nó giả định cụm lồng trong nhánh.
  - Áp cả khi không khai biến thể mà cụm có số liệu ở nhiều nhóm.
- **19 và 2b — lời khai của kịch bản thiếu thật:** lời khai giấu phân bổ không nói người tuyển phòng khám có tiếp cận trình
  tự hay không; định nghĩa cụm không nói mục tiêu ở mức nào. Vá: bổ sung đúng hai ý vào kịch bản (sửa đồ gá, không nới
  tiêu chí); phép thử đối chiếu lời khai với mẫu K18.
- **Bàn luận còn in hiệu ứng thiết kế:** lời diễn giải của kịch bản (dùng chung khuôn RCT cụm) ghi «hiệu ứng thiết kế
  {de}» ở mục 2 và bảng diễn giải. Ở bậc thang, G3 không dùng DE song song, nên câu đó sai ngữ cảnh. Vá: kịch bản bậc
  thang bỏ cụm này; kịch bản RCT cụm giữ nguyên (phép thử khoá cả hai chiều).

## Kiểm hồi quy

- `tests/test_co_mau_bien_the_g3_20261204.py`: 28 test.
- `tests/test_g7_bien_the_k18_20261122.py`: thêm 5 test (trình tự bậc thang, ô [CẦN], cụm nhiều nhóm, lời khai kịch bản).
- Sổ đột biến `config/dot_bien_dinh_ky.json`: KC-BT-* thêm 50 mục, tổng 225.
- CI gia-lap-16: 29 → 30 kịch bản (`rct_buoc_thang`).
- Agent `co-mau-nghien-cuu` được dạy luật «G3 đọc bộ tính» (bản gốc và bản cặp trong repo y khoa; manifest đã sinh lại).

## Còn lại (⚪ — việc hệ phải xây tiếp)

- ITS, N-of-1, trước–sau, chuỗi ca: chưa có bộ tính.
- MR kết cục nhị phân: chưa đo được.
- RCT bắt chéo không phải biến thể của sổ. Đây là việc (b) của đề xuất.
- ITS: việc (c) của đề xuất.
