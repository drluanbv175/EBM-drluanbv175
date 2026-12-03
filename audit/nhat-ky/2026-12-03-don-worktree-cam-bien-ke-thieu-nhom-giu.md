# 03/12/2026 — Bổ sung: dòng hòm việc về worktree kể thiếu nhóm đang được giữ

Bổ sung cho `2026-12-03-don-worktree-go-cho-lam-cua-phien-dang-chay.md`.

**Phát hiện khi chạy thật:** PR #586 đã gộp. Sau đó lượt `--ap-dung` gỡ 26/26 worktree sạch, không PR, không hoạt động gần
đây (0 lỗi). Hòm việc còn dòng ⓘ sau:

> «≈ 4.6 GB … chỉ 0 worktree sạch gỡ được; phần còn lại là 31 worktree còn việc dở, bản sao lưu và thư mục thường».

Dòng này bỏ sót 40 worktree đang được giữ vì mới hoạt động và 2 worktree có PR mở. Dòng 🛎 cũng chỉ kể «còn việc dở/bản sao
lưu/thư mục thường». Nguyên nhân: ảnh chụp `state/worktree-tich-tu.json` không ghi số của nhóm `pr_mo` và nhóm `moi`.

**Cách vá:**
- Ảnh chụp ghi thêm `so_pr_mo` và `so_moi`; `_doc_so_do` đọc hai khoá này.
- Dòng ⓘ kể đủ: việc dở · PR đang mở · hoạt động < 24 giờ · bản sao lưu/thư mục thường.
- Dòng 🛎 nói phần giữ gồm cả PR đang mở và hoạt động gần đây.

**Kiểm:** thêm 3 ca vào `tools/test_don_worktree_tam_giu_moi_hoat_dong_20261203.py`, dùng ca thật 31/2/40, 4,6 GB.
- Đột biến 6/6 đỏ đúng chỗ.
- Lần đầu chỉ bắt được 5/6, vì chốt dò AST khớp nhầm chuỗi «PR đang mở» ở nhánh ⓘ. Đã thay bằng kiểm hành vi đọc chính
  dòng 🛎 sinh ra.
- Mười đột biến của chốt gốc chạy lại trên mã mới vẫn đỏ 10/10.
