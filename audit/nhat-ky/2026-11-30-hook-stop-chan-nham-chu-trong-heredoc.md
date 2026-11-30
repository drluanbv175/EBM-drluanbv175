# 30/11/2026 — Hook Stop chặn nhầm ngay lần chạy thật đầu tiên: chữ «gh pr merge» trong thân heredoc bị coi là giao việc

Bổ sung cho `2026-11-30-tu-ghi-nho-loi-dan-bac-si.md` (PR #533).

## Triệu chứng (đo 30/11/2026, khoảng 17:05)
- Ngay sau khi #533 gộp và cây chính được kéo về, hook Stop `tools/nhac_ban_giao_cuoi_luot.py` chặn lượt kết thúc với lời
  nhắc «Lượt này đã GIAO việc … mà sau đó CHƯA ghi bàn giao bộ nhớ».
- Thực tế bàn giao ĐÃ ghi trong chính lượt đó: nối mục vào tệp chủ đề và đổi dòng MEMORY.md thành «ĐÃ GỘP».
- Đo lượt đó: 12 lần gọi công cụ. Lần thứ 10 vừa bị xếp là «GIAO» vừa là «GHI-BN», và đó chính là lệnh
  `M=…/memory && cat >> $M/project-….md <<'EOF' … đặt \`gh pr merge --auto …\` … EOF`.

## Nguyên nhân
1. `GIAO_VIEC` tìm `gh pr create|merge` / `git … push` ở BẤT KỲ đâu trong chuỗi lệnh, kể cả trong thân heredoc và trong
   chuỗi trích dẫn.
2. Lần ghi bộ nhớ chỉ được tìm ở các lệnh SAU lần giao cuối (`cc[giao[-1] + 1:]`). Vì thế lệnh vừa «giao» vừa ghi bộ nhớ
   không bao giờ được tính là đã ghi.

## Cách vá
- `la_giao_viec()`:
  - bỏ thân heredoc (`_bo_heredoc`);
  - chỉ nhận lệnh ở VỊ TRÍ LỆNH: đầu chuỗi, sau `&&` `||` `;` `|` `(`, sau xuống dòng hoặc `$(`; cho phép tiền tố gán biến.
- Cửa sổ tìm lần ghi bộ nhớ tính TỪ lần giao cuối, kể cả chính lệnh đó. Như vậy `git push && cat >> memory/…` là giao rồi
  ghi trong cùng một lệnh.

## Kiểm
- Thêm test, gồm cả ca thật nguyên dạng:
  - lệnh ghi bàn giao có «gh pr merge» trong heredoc;
  - `echo "nhớ git push sau…"`;
  - `grep 'gh pr merge'`;
  - giao + ghi cùng một lệnh;
  - heredoc chứa «git push» rồi `git push` thật phía sau ⇒ vẫn là giao việc.
- Tổng 99 test liên quan xanh.
- Đột biến 3/3 bị bắt: bỏ neo vị trí lệnh · không bỏ thân heredoc · tìm lần ghi chỉ SAU lần giao.
  - Lượt đầu chỉ bắt 2/3: «không bỏ thân heredoc» lọt, vì ở mọi ca test lệnh ghi bộ nhớ đã tự che lỗi đó.
  - Đã thêm ca heredoc ghi tệp THƯỜNG có chữ `gh pr merge`/`git push` ⇒ bắt 3/3.
- Chạy lại trên transcript thật của phiên: không chặn.

## Bài học
Hook đọc LỆNH thì phải tách phần là lệnh khỏi phần là DỮ LIỆU (heredoc, chuỗi trích dẫn). Lệnh ghi bộ nhớ hay ghi nhật ký
thường nhắc lại đúng những chữ mà hook đang dò.
