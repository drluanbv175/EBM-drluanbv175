# 30/11/2026 — Sổ xác minh nguồn: lượt «ok» ghi đè phán quyết RÚT ⇒ cổng gọi bài đã rút là «EoC»

## Triệu chứng (đo 30/11/2026)
- Kiểm toán hệ báo 4 dashboard `TienLuongSuyTim_*` FAIL ở cổng `verify_dashboard`.
- Lỗi in ra là «NGUỒN CÓ QUAN NGẠI (EoC): pmid:41110921».
- Nhãn này sai. PMID 41110921 là bài ĐÃ RÚT, thuộc ca «thông báo rút là BẢN ĐÍNH CHÍNH bị rút». Ca này đã có miễn trừ do
  bác sĩ ký ngày 24/09 trong `EBM-Dashboards/rut-bai-da-xem-xet.json`.
- Cổng không đọc tới miễn trừ đó.

## Nguyên nhân
- Sổ `EBM-Dashboards/.so-xac-minh-nguon.json` có đúng 1 bản ghi TRỘN: `da_rut=True` nhưng `ghi_chu_rut="ok"`. Bản ghi bị
  ghi lúc 29/11 21:31, nguồn `pubmed`.
- Lượt ghi đè là `--quet-ledger` (`quet_ledger_hub`, phần PMID).
- `quet_ledger_hub` hỏi lại mọi PMID của hub có `kiem_rut_luc` quá hạn, kể cả bản ghi đã rút. Gặp «ok» thì nó ghi thẳng
  `ghi_chu_rut` và `kiem_rut_luc`.
- Phần DOI ngay dưới có chốt `if tt == "ok" and bg.get("da_rut"): continue`; phần PMID thiếu chốt này.
- `_ban_ghi_cong` trả `tinh_trang = ghi_chu_rut`, tức là «ok». verify_dashboard xếp bản ghi theo thứ tự `rut_va_thay` →
  `retracted + sua_loi_bi_rut` (đọc miễn trừ) → `retracted` → còn lại thì «EoC». Bản ghi «ok» rơi xuống nhánh cuối.
- Cùng mẫu ghi thiếu chốt còn có ở:
  - `lenh_quet` và `kiem_rut_bai_theo_doi`: hỏi lại bản ghi `da_rut` thiếu `rut_va_thay`;
  - nhánh EoC của `kiem_rut_lai_dich_danh`: EoC hạ phán quyết rút xuống «quan ngại».
- `provenance_ledger.py` đã ghi nhận «cờ dính vẫn còn khi một lượt sau ghi đè ghi_chu_rut='ok'». Như vậy lỗi đã được biết
  ở phía đọc, nhưng chưa được chặn ở chỗ ghi.

## Cách vá (`tools/so_xac_minh_nguon.py`)
- Thêm hàm dùng chung `giu_phan_quyet_da_rut(bg, trang_thai, luc, nguon)`. Mọi nhánh ghi gọi hàm này trước khi ghi kết quả
  kiểm rút bài.
  - Bản ghi `da_rut` gặp kết quả khác `retracted` thì không chạm nhóm phán quyết.
  - Lượt kiểm vẫn để dấu vết ở `kiem_khong_xac_nhan`, một trường ngoài nhóm phán quyết.
  - Kết quả EoC bổ sung cờ dính `quan_ngai`.
- `quet_ledger_hub` không đưa bản ghi đã rút đi hỏi lại. Trước đây bản ghi này bị kéo qua mọi vòng vì `kiem_rut_luc` không
  bao giờ được làm mới. Muốn tái kiểm có chủ đích thì dùng `--kiem-rut-lai`.
- Phòng thủ phía đọc: `_ban_ghi_cong` cho bản ghi `da_rut` chỉ trả `retracted` hoặc `expression_of_concern`. EoC có mặt ở
  đây vì `quet_ledger_hub` đặt `da_rut` cho EoC.
- Thêm lệnh sửa dữ liệu `--sua-phan-quyet-tron`.
  - Mặc định chạy khô; thêm `--ap-dung` mới ghi.
  - Lệnh đưa `ghi_chu_rut` về `retracted`. Giá trị cũ chuyển sang `kiem_khong_xac_nhan`.
  - `kiem_rut_luc` giữ nguyên, vì mốc của phán quyết gốc đã mất và không được đoán lại.

## Kiểm hồi quy
- `tools/test_so_xac_minh_ok_khong_ha_rut_20261130.py` có 25 ca, chạy ngoại tuyến. Ca end-to-end qua verify_dashboard
  kiểm: có miễn trừ thì chỉ còn cảnh báo; không có miễn trừ thì báo «ĐÃ BỊ RÚT», không bao giờ báo «EoC».
- Kiểm đột biến: 15/15 đỏ đúng chỗ, phục hồi thì xanh.
- Trọn bộ `pytest tools/`: 5716 đạt · 43 bỏ qua có khai báo · 0 lỗi.
