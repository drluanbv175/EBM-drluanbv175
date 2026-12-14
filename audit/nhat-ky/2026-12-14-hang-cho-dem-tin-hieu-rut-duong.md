# 14/12/2026 — Hàng chờ bản nối tiếp đếm tín hiệu rút bài DƯƠNG vào «chưa rõ rút bài» và gợi ý tra lại thừa

- **Phát hiện:** `python3 tools/tim_chung_cu_khoang_trong.py --kiem-rut --ghi` báo «Không còn ứng viên chưa kiểm rút bài», nhưng
  `tools/hang_cho_ban_noi_tiep.py` vẫn in «chưa rõ rút bài 1» kèm lệnh `--kiem-rut`. Đo tệp `state/khoang-trong-ung-vien.json`:
  ứng viên duy nhất không mang nhãn «✓» là PMID 39233046 với nhãn «🔴 expression_of_concern» — một KẾT LUẬN dương, không phải «không biết».
- **Nguyên nhân gốc:** `ung_vien_du_dieu_kien()` dồn mọi nhãn không bắt đầu bằng «✓» vào `chua_ro_rut_bai`, nên tín hiệu dương
  (đã rút / EoC) và «chưa kiểm» chung một số đếm ⇒ lệnh gợi ý tra lại không bao giờ hết.
- **Vá:** đếm riêng `co_tin_hieu_rut` (nhãn «🔴»), vẫn loại khỏi phiếu; báo cáo in «🔴 có tín hiệu rút bài/EoC N»; lệnh `--kiem-rut`
  chỉ hiện khi còn «chưa kiểm» thật. Không đổi luật gộp bất đối xứng (dương là nhận, «ok» chỉ từ nguồn lấy được bản ghi).
- **Kiểm hồi quy:** `tools/test_rut_bai_chia_lo_khoang_trong_20261213.py` thêm 2 test; đột biến bỏ nhánh «🔴» ⇒ đỏ; đột biến nhãn
  báo cáo ⇒ đỏ; phục hồi ⇒ 20/20 xanh.
