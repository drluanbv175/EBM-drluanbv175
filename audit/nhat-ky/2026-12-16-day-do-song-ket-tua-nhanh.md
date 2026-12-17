# 16/12/2026 — Lượt đẩy dữ liệu đo sống kẹt vĩnh viễn ở tua nhanh sau khi lỡ một lần đẩy

**Triệu chứng.** `state/day-do-song-cloud.json` báo mã 2 ở mọi lượt: «⚠ master không tua nhanh được theo origin … dừng,
không commit». Cây chính tụt 15 commit sau GitHub. Hệ quả dây chuyền: `tu_keo_repo.py` không tua được; trong
`medical-ebm-automation`, `khoa_he_thong.py kiem` báo ⏳ bản sao agent lệch GIẢ (đo trên bản cũ).

## Nguyên nhân gốc

- Reflog master của cây chính (đo 16/12): lượt nền commit `chore(do-song)` lúc 14:11 (eaf52c8e) rồi lỡ lần đẩy vì
  origin vừa gộp PR mới ⇒ master cục bộ rẽ nhánh khỏi origin.
- `day_do_song_cloud.py --ap-dung` chỉ biết `merge --ff-only`. Đã rẽ nhánh thì tua nhanh KHÔNG BAO GIỜ thành công lại,
  dù commit cục bộ chỉ chạm danh sách trắng đo sống ⇒ mọi lượt sau dừng mã 2, không có đường tự thoát.
- Phiên điều phối gỡ tay lúc 17:29 bằng `git rebase --autostash origin/master` (reflog 0d0059d1), rồi chạy lại `--ap-dung`.

## Cách vá

`tools/day_do_song_cloud.py` — hàm `dat_lai_len_origin`: tua nhanh hỏng VÀ mọi commit cục bộ chưa đẩy chỉ chạm danh sách
trắng ⇒ dựng lại từng commit trên `origin/master` bằng chỉ mục tạm (`GIT_INDEX_FILE` ngoài cây; giữ tác giả, ngày, lời
nhắn) ⇒ kiểm cây fail-closed (`kiem_cay_dat_lai`) ⇒ dời cây làm việc bằng `read-tree -m -u` hai cây (cùng cơ chế tua
nhanh: chỉ cập nhật tệp origin vừa đổi, từ chối khi tệp đó bẩn, tệp đã stage của phiên khác giữ nguyên) ⇒ `update-ref` có
so-và-đổi ⇒ đẩy như thường. Không dùng `rebase --autostash` (stash pop làm mất trạng thái stage). Vẫn dừng mã 2 khi:
có commit lạ hoặc commit gộp chưa đẩy · origin cũng đổi tệp đo sống mà commit cục bộ đã đổi, nội dung khác · thay đổi
chưa commit trùng tệp origin vừa đổi. Origin đã có đúng nội dung cuối ⇒ bỏ commit rỗng (như rebase).

## Kiểm hồi quy

- `tools/test_day_do_song_cloud_20261114.py`: 6 test mới, repo git tạm + remote là thư mục cục bộ (không mạng). Hai
  kịch bản tự đặt lại ĐỎ trên mã cũ, xanh sau vá; ba kịch bản rào (commit lạ · trùng tệp đo sống · tệp bẩn trùng tệp
  origin) xanh cả trước lẫn sau — chứng minh rào an toàn không bị nới.
- Đột biến tự chạy trong cùng tệp (7/7 bị bắt, bản gốc chạy xanh trước mỗi đột biến): bỏ lời gọi đặt lại · bỏ chặn
  commit lạ · bỏ chặn trùng tệp đo sống · coi nội dung khớp là xung đột · đổi `read-tree -m` hai cây thành `--reset`
  (ghi đè việc dở; mất stage) · bỏ kiểm cây fail-closed. Đoạn `cu` của mỗi đột biến phải khớp đúng một chỗ trong mã.
