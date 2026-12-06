# 05/12/2026 — Sơ đồ luồng của chuỗi thời gian ngắt quãng (ITS) đếm «người tham gia» theo khuôn thuần tập

**Phát hiện:** 04/12/2026 ở kịch bản trọn vòng `cohort_its`; tái hiện 05/12/2026 trên mã sống của repo y khoa.

**Nguyên nhân gốc:** `tools/ve_bieu_do.py` gán `MAU_SO_DO_LUONG["its"] = MAU_SO_DO_LUONG["cohort"]` (và khuôn hồi cứu
cũng vậy). Đơn vị phân tích của ITS là ĐIỂM THỜI GIAN của chuỗi, không phải người — nhưng sổ `SO_DO_LUONG_<mã>.csv`
do G6 dựng ra hỏi «người tham gia»/«hồ sơ», hai nhánh không tên, không có giai đoạn trước/sau. Lỗi lan xuống bốn
nơi dùng chung khuôn đó:
- khung đề cương (`tools/khung_bieu_bang.py::_so_do`) không có nhánh cho biến thể ITS;
- G7 §1 (`tools/run_g7_auto.py::khoi_tuyen_chon_g7`) cứng chữ «Nhóm …», «ở nhóm …» và hộp loại bằng 0 luôn viết
  «không có người nào»;
- bộ giả lập trọn vòng (`tools/gia_lap_tron_vong.py::_dien_so_do_luong`) chia đều n cuối cho hai nhánh thay vì đếm
  điểm thời gian mỗi giai đoạn từ dữ liệu khoá, nên hộp loại luôn bằng 0;
- đề cương nộp (`tools/sinh_de_cuong_nop_hoi_dong.py`) ghi «số người ở từng bước» và liệt kê bước của từng nhánh
  lặp lại theo thứ tự gặp.

**Cách vá (repo y khoa):**
- Khuôn riêng `_TRUC_ITS`: hộp trục chung «Điểm thời gian trong khung thời gian của chuỗi» → hai nhánh `NHANH_ITS`
  («Trước can thiệp», «Sau can thiệp» — đúng thứ tự mã 0/1 của `sau_can_thiep`), mỗi nhánh «Điểm thời gian trước/sau
  can thiệp» → hộp loại có lý do `LY_DO_LOAI_ITS` (thiếu dữ liệu nguồn · đổi định nghĩa đo lường · sự kiện đồng thời
  ảnh hưởng chuỗi · lý do khác) → «Điểm thời gian đưa vào phân tích». Căn cứ: Bernal 2017 (PMID 27283160), RECORD mục
  13.1. Dùng cho cả khuôn tiến cứu lẫn hồi cứu.
- Khung đề cương lấy đúng khuôn G6 cho biến thể ITS; G7 nhận đơn vị và nhãn nhánh từ G3 (`don_vi_tuyen_chon_g7`:
  «điểm thời gian»/«giai đoạn»); bộ giả lập đếm số điểm có/thiếu kết cục từng giai đoạn từ CSV khoá (lùi về chia đều
  khi tổng lệch n phân tích của G6); đề cương nộp ghi «số điểm thời gian» và gộp bước cùng vị trí giữa hai giai đoạn.

**Kiểm hồi quy:** `tests/test_its_so_do_luong_20261205.py` (10 ca, đỏ trên mã cũ) + sửa
`tests/test_its_gia_lap_20261204.py`. 18 đột biến định kỳ ITS-LUONG-* · ITS-KHUNG-* · ITS-G7-* · ITS-GL-* · ITS-SDC-*
trong `config/dot_bien_dinh_ky.json` (neo lại KC-ITS-HINH-MAU-LUONG) — 19/19 đột biến bị bắt. 895 test liên quan đạt
(đo 05/12/2026).

**Dạy agent:** `phan-tich-thong-ke` (khuôn sơ đồ luồng ITS đếm điểm thời gian), `viet-ban-thao` (G7 §1 «điểm thời
gian»/«giai đoạn»), `thiet-ke-nghien-cuu` (sơ đồ chọn ITS trong khung đề cương và đề cương nộp).
