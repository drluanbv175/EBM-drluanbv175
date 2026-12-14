# 14/12/2026 — Đính chính: menu thùng rác EndNote 2025 đổi theo ngữ cảnh («Move References to Trash» VẪN có)

Đính chính `2026-12-14-endnote-2025-ten-lenh-thung-rac.md` (PR #766). Kết luận ở tệp đó — «EndNote 2025 không có Move
References to Trash, lệnh đúng là Delete References…» — **SAI**: rút từ MỘT lần đọc menu ở một ngữ cảnh.

**Số đo 14/12/2026 ~13:30.** Cùng nhóm «_Cho thung rac 20261214 ban trung sau Sync», sau khi chọn một dòng trong danh sách
giữa, `app_menu {list: "References"}` trả «Move References to Trash» và KHÔNG có «Delete References…» / «Restore to
Library». Lần đọc trước (khi các dòng chỉ được tô bằng AppleScript `highlight records`, tiêu điểm ở thanh bên) trả
ngược lại. Máy bấm «Move References to Trash» 5 lần (mỗi lần một dòng, bác sĩ uỷ quyền «Cho máy làm»): không có hộp xác
nhận; Trash 2 → 7, All References 4.240 → 4.235, `trash_state=1` cho 9845–9849; tổng bản ghi vẫn 4.242 (không xoá vĩnh viễn).

**Rủi ro của bản #766.** «Delete References…» xuất hiện cùng «Restore to Library» — ngữ cảnh thùng rác, nơi xoá là vĩnh
viễn. Dặn bác sĩ bấm nó là hướng sai và nguy hiểm hơn lời dặn cũ. Đo 13:23: tổng bản ghi vẫn 4.242 ⇒ chưa có gì bị xoá.

**Cách vá.** `LENH_THUNG_RAC` trở lại «References → Move References to Trash», kèm chặn: menu chỉ hiện «Delete
References…» / «Restore to Library» thì KHÔNG bấm, bấm lại vào một dòng trong danh sách giữa rồi mở lại menu.

**Phòng tái diễn.** Tên mục menu của app phụ thuộc ngữ cảnh: đọc menu SAU khi dựng đúng ngữ cảnh thao tác (đã chọn bản
ghi), và không kết luận «app không có lệnh X» từ một lần đọc. Khi EndNote chạy nền, «Edit › Select All» bị tắt và
`shift+down` đi vào thanh bên — chọn từng dòng bằng bấm rồi chạy lệnh từng lần.
