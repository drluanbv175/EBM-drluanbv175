# 16/12/2026 — Quyết định «bảng mã bác sĩ» không đi vào bảng quy trình, gói G2 và hồ sơ HĐĐĐ của BTM; G2 chờ dữ kiện mà báo «chưa có gói ký»

**Đề tài:** `btm-dtd2-ngoai-tru-BVQY175` (khâu đang mở G2; G0 v4 · G1 v4 · G3 v2 đã khoá).

## Hiện tượng (đo 16/12/2026, cây y khoa af4f4a1b)
- Chủ nhiệm chốt ghi bác sĩ phụ trách chính bằng mã giả danh BS-01, BS-02… và «bảng mã bác sĩ» lưu, giữ, huỷ như bảng
  nối mã người bệnh (QĐ-2/QĐ-4 ngày 12/12; SOP trích hồ sơ v1.1 mục 6.3 và 8; đề cương nộp Phụ lục C câu 22 và Phụ lục
  F, chủ nhiệm duyệt 14/12).
- `exports/<mã>/_quy-trinh-du-lieu.csv` không có dòng nào về bác sĩ ⇒ gói G2 (DMP, miễn ICF, mã hoá) không nói tới bảng
  mã bác sĩ; hồ sơ HĐĐĐ Phụ lục 10 câu B10 còn ghi «phiếu không ghi mã bác sĩ điều trị» — trái đề cương.
- `nhat_quan_xuyen_cong` trục quy trình 🟢 «8 quyết định · 0 mâu thuẫn» (xanh giả); `ho_so_hdd_bvqy175 kiem` khớp 36 ·
  lệch 0 (36 trường đối chiếu không gồm cách ghi chủ thể khác người bệnh).
- `buoc_dang_mo.py` in «GÓI KÝ: chưa có» cho G2 dù bảng trách nhiệm kết luận AGENT_XONG_CHO_NGUOI: chỉ còn G2-AUTO-05
  (PI tự tra «đăng ký trong nước», `gate_params.G2.tra_dang_ky_khac`) rồi tới chữ ký IRB — người đọc không biết điền ô
  nào, ở đâu, rồi ký gì.

## Nguyên nhân gốc
1. Quyết định dữ liệu chốt ở SOP/đề cương sau lượt G2 (12–14/12) không có đường bắt buộc đi vào bảng quy trình — bảng
   là nguồn của gói G2, nên gói G2 và hồ sơ đơn vị sinh từ đó cũng thiếu. Chốt QT-01…QT-07 chỉ so người bệnh (ẩn danh,
   lưu trữ, bảng nối) và số năm/số ngày; không chốt nào so chủ thể khác (bác sĩ…).
2. `buoc_dang_mo` chỉ dựng gói ký khi cổng cứng READY; mức DRAFT «chỉ chờ dữ kiện thật» rơi vào nhánh «chưa có».

## Cách vá
- Dữ liệu (yk, PR dữ liệu trình bác sĩ): thêm 2 dòng `an_danh`/`huy_bang_noi` chép đúng quyết định đã chốt; sinh lại
  gói G2 bằng `run_g2_auto.py`; sửa đúng cụm sai ở `study_meta.ho_so_don_vi.hdd` (Phụ lục 10 B1, B10; Phụ lục 11 2c,
  6c); sinh lại hồ sơ HĐĐĐ và DTCS (kiem: khớp 36 · lệch 0 · 0 «[CẦN»).
- Hệ thống (yk): QT-08 (đề cương ghi mã giả danh <chủ thể> mà bảng thiếu quyết định cho chủ thể đó ở `an_danh` hoặc
  `huy_bang_noi` ⇒ LỆCH MỀM) và QT-09 (gói G2 / DMP G5 / `study_meta.ho_so_don_vi` ghi «không ghi mã <chủ thể>» trái đề
  cương ⇒ LỆCH CỨNG) trong `tools/quy_trinh_du_lieu.py`; `buoc_dang_mo.py` thêm khoá `goi_ky_cho_du_kien` và bản in
  «GÓI KÝ ĐÃ CHUẨN BỊ — CHỜ DỮ KIỆN THẬT» (ô cần điền lấy từ `gate_params.<cổng>`, bỏ ô sau phê duyệt theo phân loại của
  chính bộ chấm; `danh_sach_khoa` và mã thoát giữ nguyên nghĩa).
- Dạy `dieu-phoi-g2`, `dao-duc-dang-ky` (hai repo, cùng một đoạn).

## Kiểm hồi quy
- Trên dữ liệu thật: bảng/hồ sơ CŨ của BTM ⇒ QT-08 ×2 + QT-09 ×1 (CHƯA ĐẠT); bản ĐÃ SỬA ⇒ ĐẠT 10 quyết định; C1a
  («mã giả danh và điều tra viên», không chủ thể) ⇒ ĐẠT, không đổi.
- `tests/test_quy_trinh_gia_danh_chu_the_20261216.py` (12) · `tests/test_buoc_dang_mo_goi_ky_cho_du_kien_20261216.py`
  (11); mảnh đột biến `config/dot_bien/g2-goi-ky-cho-du-kien-qt08-20261216.json` 12/12 bị bắt.

## Bài học
Một quyết định dữ liệu chốt SAU lượt sinh G2 phải đi qua bảng quy trình (nguồn) rồi sinh lại — không vá tay văn bản G2
hay hồ sơ đơn vị. «Khớp N · lệch 0» chỉ nói về N trường được đối chiếu; trường không nằm trong danh sách thì không đo.
