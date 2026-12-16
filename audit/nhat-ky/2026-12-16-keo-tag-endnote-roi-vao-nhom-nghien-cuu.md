# 16/12/2026 — Kéo-thả gắn tag EndNote rơi vào nhóm nghiên cứu của đề tài C1a

**Bối cảnh.** Lượt gắn tag sau bản nối tiếp 34 chủ đề `_20261216` (32 tag, ~66 bản ghi), chế độ nền
`app_*`, theo `python3 tools/gan_tag_endnote.py --huong-dan`.

**Sự cố (đo 15:20).** Lần thả cho tag «Khớp» (11 bản ghi: 9934, 10054, 10055, 10056, 10061, 10063,
10093–10096, 10098) rơi vào nhóm group_id 135 («hai-long-benh-nhan-C1a-BVQY175»; 59 → 70), không
gắn tag nào. Nhóm này là nhóm TLTK của đề tài thật — `doi_chieu_ba_noi.py` đếm nó.

**Nguyên nhân gốc.** Phiên gộp `zoom` và `drag` trong MỘT lệnh `app_batch`, nên ảnh zoom không chặn
được lần thả. Lần thả trước đó (tag ILD) vào đúng chỗ nhưng EndNote không ghi, rồi dựng lại thanh bên
và cuộn về ĐẦU. Toạ độ y = 663 lúc đó trỏ vào dòng nhóm của đề tài thay vì dòng tag. Hướng dẫn đã ghi
«zoom NGAY trước khi thả, hai ảnh phải trùng»; gộp vào một lệnh đã vô hiệu bước đó.

**Khắc phục.**
1. Mở nhóm 135, chỉ `highlight` (không `show`) đúng 11 recNum, rồi đếm vùng chọn = 11.
2. Bấm `Groups › Remove References From Group`: chỉ gỡ khỏi nhóm, không xoá bản ghi.
3. Đo lại theo group_id: nhóm 135 về 59, không còn bản ghi nào trong 11 bản. `doi_chieu_ba_noi.py`
   báo đề tài C1a 56/56 TLTK có trong EndNote, nhóm của đề tài 59 bản ghi.
4. Gắn lại ILD và «Khớp» đúng tag. 32/32 tag xong, kế hoạch `gan_tag_endnote.py` sạch.

**Phòng tái diễn (đã áp ngay trong lượt).**
- Mỗi lần thả tách thành hai lệnh: `app_zoom` đọc thanh bên trước, rồi `app_drag` riêng. Không gộp
  zoom và thả vào một `app_batch`.
- Sau mỗi lần thả, đo sai khác CẢ tag lẫn nhóm của mọi bản ghi so với ảnh chụp trước. Lần thả lạc
  vào nhóm khi đó hiện ngay dưới dạng «+NHÓM:<id>», thay vì chỉ thấy «không có tag mới».

Không có mã BH mới (sửa thao tác, không sửa mã).
