# 07/12/2026 — Lượt giả lập chạy qua nửa đêm UTC: ngày khoá dữ liệu là ngày bắt đầu lượt, làm chữ ký G4 thành «ký sau khi khoá»

**Hiện tượng (đo 07/12/2026):** CI của PR y khoa #548 (head 6727a398, run 47715306828) đỏ ở `gia-lap (cohort_its)`, kéo
theo `gia-lap-ok`. Kịch bản `thuan_tap_its` chạy 23:47 → 00:07 UTC. G4 ký đủ hai vai và chấm `PASS_G4_SAP_LOCKED`. Sau khi
khoá dữ liệu, lần ký G5 bị từ chối: «khâu trước CHƯA khoá — G4 [READY]». G6 dừng vì «SAP (G4) chưa khoá», G6.5 sập. PR
chỉ đổi cách chia sổ đột biến, không chạm bộ giả lập. Lượt gia-lap của nhánh nền lúc 22:41 UTC vẫn xanh, vì không vắt qua
nửa đêm.

**Nguyên nhân gốc:** bộ giả lập trọn vòng (`tools/gia_lap_tron_vong.py`, `TronVong.g5`) truyền `--lock-date` bằng
`hom_nay`, tức ngày lúc BẮT ĐẦU lượt (06/12). Chữ ký G4 trên sổ cái lại mang giờ THẬT (`timestamp_utc` 07/12). Sau khi khoá,
chốt HARKing G4-HUMAN-06 (`g4_quality_gate.ky_sau_khoa_du_lieu`) so ngày ký với ngày khoá và thấy «ký G4 ngày 07/12 SAU
ngày khoá dữ liệu 06/12». G4 rơi khỏi PASS, nên cổng G5 (khoá đúng thứ tự) từ chối. Cổng làm đúng. Lỗi nằm ở bộ giả lập:
nó ghi một sự kiện xảy ra sau bằng một ngày cố định có từ trước. Lỗi có sẵn ở nền và chỉ lộ khi một lượt vắt qua 00:00 UTC.
Cùng họ với sự cố 17/11/2026 (G2 bị từ chối ký khi lượt chạy qua nửa đêm).

**Cách vá (PR y khoa #548, commit 3fb3fa53):** `TronVong._ngay_khoa()` trả ngày muộn hơn giữa `hom_nay` (test vẫn tiêm
được) và ngày máy lúc khoá. Dùng ngày máy vì `lock_analysis_dataset.py` chặn ngày khoá ở tương lai theo giờ máy. Ở múi giờ
UTC+, ngày máy không bao giờ sớm hơn ngày UTC của dấu thời gian sổ cái. Cổng G4 không đổi.

**Kiểm hồi quy:** `tests/test_gia_lap_ngay_khoa_qua_nua_dem_20261207.py` (3 ca: đồng hồ máy sang ngày mới thì ngày khoá đi
theo, và chốt HARKing không bắt chữ ký 00:01 UTC; ngày tiêm muộn hơn thì giữ; lệnh khoá của `g5` nhận biến gán từ
`self._ngay_khoa()`, kiểm trên dòng thi hành bằng AST). Đột biến `GL-NGAY-KHOA-MAX` và `GL-NGAY-KHOA-GOI` chèn sau khối
DB-MANH của sổ: chạy trên bản sao tar thì 2/2 bị bắt.

**Bài học:** trong bộ giả lập, ngày của một sự kiện phải lấy lúc sự kiện xảy ra. Ngày cố định lúc bắt đầu lượt chỉ dùng
được cho những gì xảy ra trước mọi dấu thời gian thật. Chốt CI đỏ trên một PR không chạm khâu đó thì phải tìm nguyên nhân,
không chạy lại cho tới khi xanh.

Cần bác sĩ kiểm chứng.
