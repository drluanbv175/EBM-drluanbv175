# 28/12/2026 — Đẩy xong bỏ nháp ngay: lượt của bản nháp huỷ lượt kiểm đầy đủ, PR vẫn hiện xanh

**Hiện tượng.** PR y khoa 807: `ci-ok` xanh, GitHub ghi `CLEAN` và cho gộp, bác sĩ thấy «PR đã xanh». Đọc từng ô thì 70 ô giả lập và đột
biến bị huỷ sau 14 giây, chưa đo gì; `gia-lap-ok`, `dot-bien` bản mới nhất là «bỏ qua». Bản này chưa từng qua lượt kiểm nặng nào.

**Nguyên nhân gốc.** Kịch bản chạy `git push` rồi `gh pr ready` liền nhau. GitHub nhận hai sự kiện cách nhau một giây, và sự kiện bỏ nháp
tạo lượt trước (12:39:59Z, chạy đủ), sự kiện của lần đẩy tạo lượt sau (12:40:00Z, còn mang cờ bản nháp nên bỏ qua). Hai lượt chung nhóm
`concurrency` theo số PR, lượt sau huỷ lượt trước. Bảo vệ nhánh chỉ đòi `ci-ok`, nên không gì chặn việc gộp.

**Đã làm.**

- Cho chạy lại đúng hai lượt bị huỷ (`gh run rerun`), không gộp trước khi hai lượt này đạt.
- `_trang_thai_ci_pr` (`tools/tu_de_xuat_viec.py`) có trạng thái `thieu`: PR đã sẵn sàng mà `gia-lap-ok` hoặc `dot-bien` chỉ có ô «bỏ qua».
  Trước đó hàm trả «xanh» khi lượt đầy đủ bị huỷ mà không để lại ô nào. Hòm việc nêu tên PR kèm lệnh chạy lại và không đếm là xanh; tác vụ
  tuần (`bao_tri_he_nghien_cuu.py xet-gop`) trả «chưa biết», không tự gộp.

**Bỏ nháp cho đúng.** Bỏ nháp trước rồi mới đẩy; hoặc đẩy, đợi lượt của lần đẩy hiện ra và kết thúc, rồi mới `gh pr ready`. Đã lỡ thì
`gh run rerun <lượt bị huỷ>`, hoặc `gh pr ready <số> --undo` rồi `gh pr ready <số>`.

**Đo.** 81 PR y khoa gộp từ 21/12/2026: không PR nào khác rơi vào bẫy này. PR 753 (22/12) gộp khi giả lập còn đang chạy; lượt giả lập định kỳ
của nền tối cùng ngày đạt.

**Kiểm hồi quy.** `test_luot_kiem_cua_luc_con_nhap_khong_duoc_tinh_la_xanh` (ô kiểm thật của PR 807), `test_hai_o_kiem_nang_van_chi_bo_qua_vi_ban_nhap`
(điều kiện `if:` của hai ô trong cấu hình CI y khoa), `test_pr_chua_chay_gia_lap_thi_khong_dem_la_xanh_va_neu_ten`. Mười đột biến của mã và
hai đột biến của cấu hình CI đều làm phép thử đỏ.
