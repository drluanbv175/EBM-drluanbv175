# 16/12/2026 — Kho sao lưu EndNote phình 13,8 GB vì tầng «giữ mọi bản 48 giờ» không có trần

**Bối cảnh.** Bác sĩ báo: «Dọn dẹp hệ thống giúp tôi, dung lượng bị chiếm dụng hết không rõ». Máy còn 28,9 GiB trống.

**Số đo (16/12/2026, khoảng 13:00).** Mục lớn nhất mới mọc là `~/.ebm-endnote-sao-luu`, 13,8 GB, gồm 139 bản sao lưu thư viện,
mỗi bản khoảng 94 MB. Riêng 14–16/12 có 130 bản: 33 bản ngày 14/12, 74 bản ngày 15/12, 23 bản sáng 16/12. Hai bản cuối (11:44 và
11:49 ngày 16/12) có `sdb.eni` trùng md5.

**Nguyên nhân gốc.** `sao_luu_thu_vien` chụp một bản TRƯỚC mỗi lượt ghi EndNote, rồi gọi `don_sao_luu_cu`. Lúc EndNote kẹt ghi, các công
cụ thử ghi lặp lại và mỗi lần thử chụp thêm một bản. Tầng ① của luật giữ–xoá (08/11/2026) giữ MỌI bản trong 48 giờ, không có trần số
bản, nên một trận ghi dồn sinh bao nhiêu bản thì kho giữ bấy nhiêu. Ngoài ra, thư viện không đổi giữa hai lần chụp vẫn sinh một bản mới.

**Hiệu chỉnh tức thời (bác sĩ cho dọn).** `tools/tom_tat_endnote_vi.py --don-sao-luu --giu-gio 12 --ap-dung` dời 105 bản (9,38 GB)
vào Thùng rác, giữ 34 bản. `tools/don_worktree_tam.py --ap-dung` gỡ 85 worktree sạch. Máy từ 28,9 lên 35,0 GiB trống.

**Cách vá (phòng tái diễn).** Trong `tools/tom_tat_endnote_vi.py`:
- `GIU_TOI_DA_TRONG_GIO_SAO_LUU = 10`: tầng ① chỉ giữ 10 bản MỚI NHẤT trong khung 48 giờ. Bản tràn trần xét tiếp như tầng ② (bản mới
  nhất của mỗi ngày). Bản giữ ở tầng ① cũng đánh dấu mốc ngày của nó, để không giữ thêm một «mốc ngày» trùng lặp. Kho do đó có trần
  khoảng (10 + 14 + số tháng) × 94 MB, bất kể trận ghi dồn lớn cỡ nào. CLI thêm `--toi-da-trong-gio N`.
- `_ban_truoc_trung_noi_dung`: bản vừa chụp TRÙNG từng byte với bản mới nhất (cùng danh sách tệp, từng tệp bằng nhau) ⇒ bỏ bản mới,
  trả về bản cũ (cùng trạng thái thư viện). Khác một byte, khác danh sách tệp, hay chỉ trùng một bản CŨ HƠN ⇒ giữ bản mới. So sánh
  lỗi ⇒ giữ bản mới; bỏ trùng không bao giờ được làm lượt sao lưu thất bại.

**Kiểm hồi quy.** `tools/test_tran_sao_luu_endnote_20261216.py` (12 phép, gồm tái hiện trận ghi dồn 15–16/12: 97 bản ⇒ giữ 11).
Ba tệp test sao lưu EndNote: 51 phép xanh. Đột biến 10/10 đỏ đúng chỗ (bỏ trần · tầng ① không đánh dấu mốc ngày · không đếm · tắt bỏ
trùng · so với bản cũ nhất · bỏ kiểm danh sách tệp · bỏ so nội dung · so sánh hỏng làm vỡ sao lưu · CLI không truyền trần · không đòi
`sdb.eni` ở bản trước), phục hồi xanh.

**Chưa sửa ở đây.** Vì sao EndNote kẹt ghi (lệnh ghi chạy không lỗi mà không lưu) là sự cố riêng, đang theo dõi ở hòm việc. Bản vá này
chỉ chặn hệ quả về dung lượng.
