# 05/12/2026 — Biến tổn hại mượn vai «mo_ta» nên lọt vào Bảng 1 đặc điểm nền của RCT

**Phát hiện:** 05/12/2026, khi rà kết quả trọn vòng của các kịch bản RCT (chip bác sĩ giao «Tách biến tác hại khỏi
Bảng 1 của SAP»).

**Nguyên nhân gốc:** `VAI_TRO` của `tools/ma_tran_muc_tieu_bien.py` (repo y khoa) không có vai cho biến tổn hại. Mọi
kịch bản RCT giả lập (17 dòng ở 9 kịch bản: rct_nhi_phan, rct_khong_kem, rct_cum, rct_rut_bai, rct_kinh_te,
rct_hon_hop, rct_buoc_thang, rct_bat_cheo, rct_chan_thuc) khai biến cố bất lợi bằng vai «mo_ta». Hệ quả theo chuỗi:
- `run_g4_auto` ghi các biến đó vào «Biến mô tả đặc điểm mẫu» của SAP §3;
- bộ giả lập điền ô «thêm biến» của Bảng 1 bằng các vai hiep_bien/mo_ta/yeu_to ⇒ biến cố xảy ra SAU ngẫu nhiên hoá
  nằm trong «Bảng 1, Đặc điểm nền theo nhóm ngẫu nhiên hoá» — sai CONSORT 2025 mục 25;
- G6 giả lập dựng phân tích tổn hại theo danh sách TÊN cứng (`_TON_HAI_RCT`), không theo ma trận ⇒ kịch bản đặt tên
  khác là mất phân tích tổn hại, kịch bản bắt chéo chỉ thoát nhờ tên lệch danh sách;
- đề cương nộp xếp biến tổn hại vào «PHẦN 2. Đặc điểm chung của đối tượng» và mục «các biến khác (đặc điểm chung)».

Đo phạm vi trên đề tài thật (chỉ đọc): ma trận của `btm-dtd2-ngoai-tru-BVQY175` và `hai-long-benh-nhan-C1a-BVQY175`
không có dòng nào trỏ SAP §15 hay mang khái niệm tổn hại ⇒ luật mới không đổi trạng thái hai đề tài này.

**Cách vá (repo y khoa):**
- Vai mới `ton_hai` trong `VAI_TRO` và `vai_tro_tu_dong`; luật MT-13 (lỗi): dòng vai «mo_ta» mà `phan_tich_sap` trỏ
  «§15» (khớp cấu trúc, không đoán từ khoá; không khớp §150/§1.5).
- G4: «Biến tổn hại theo dõi» ngay dưới tiêu đề §15 (bỏ đuôi «(tổn hại)» của khái niệm); SAP không có §15 thì ghi riêng
  cuối §3 «báo riêng, không thuộc đặc điểm mẫu».
- G6 giả lập: `_dac_ta_rct` dựng phân tích §15 `TH_<biến>` từ các dòng vai `ton_hai` có trong bộ biến; bỏ qua biến đã
  có phân tích §15 từ hồ sơ (kết cục hoặc cột `ty_le` — RCT bắt chéo); `_ton_hai_g6` đọc danh sách từ đặc tả G6; bỏ
  `_TON_HAI_RCT`.
- Khung đề cương: bảng biến cố bất lợi nhận dòng theo vai `ton_hai` (từ khoá chỉ còn cho ma trận cũ), không lặp hàng
  mặc định trùng tên. Đề cương nộp: PHẦN 4 KẾT CỤC, dòng «Tổn hại (biến cố bất lợi được theo dõi)», Phụ lục A. SPSS:
  role TARGET.
- 5 dòng nguồn của kịch bản (sinh ra 17 dòng ở 9 kịch bản) đổi sang vai `ton_hai`.

**Kiểm hồi quy:** `tests/test_tach_bien_ton_hai_20261205.py` (16 ca; 13 đỏ trên mã cũ, 3 ca âm «không bắt nhầm» xanh
cả hai phía) + sửa fixture 5 tệp test cũ dùng `_TON_HAI_RCT` hoặc vai «mo_ta» cho dòng §15. 21 đột biến định kỳ TH-*
trong `config/dot_bien_dinh_ky.json`.

**Dạy agent:** `bien-so-nghien-cuu` (vai `ton_hai`, MT-13, bắt chéo theo điều kiện; bổ sung 4 vai đã có mà danh sách cũ
thiếu), `thiet-ke-nghien-cuu` (SAP §15 gọi tên biến tổn hại, không ở §3/Bảng 1).
