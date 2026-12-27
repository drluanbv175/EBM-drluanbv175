# 27/12/2026 — Phép thử đỏ giả khi lượt CI chạy qua 00:00 UTC (07:00 giờ Việt Nam)

**Hiện tượng.** PR gốc 998 đỏ ở `kiem-tinh (ubuntu-latest, 3.14)`:
`test_qua_han_thi_bao_do_ma_1_va_khong_doi_nhan_active` chờ «im 43 ngày» nhưng công cụ in «im 44 ngày». PR này không đụng
sổ nguồn; job bắt đầu 23:57 UTC, tới phép thử đó là 00:05 UTC.

**Nguyên nhân.** `tools/test_nguon_qua_han_20261222.py` lấy `NAY = date.today()` một lần lúc pytest nạp tệp, còn
`tools/sources_health.py` lấy `date.today()` lúc chạy. Trọn bộ phép thử mất khoảng 7 phút nên hai mốc rơi vào hai ngày.

**Cách vá.** Cây giả của tệp thay `date` trong công cụ bằng lớp trả đúng `NAY`, để hai bên dùng chung một «hôm nay».
Không nới câu kiểm «im 43 ngày», không đổi mã công cụ.

**Kiểm hồi quy.** Lùi `NAY` một ngày (giả tệp được nạp trước nửa đêm): bản cũ đỏ đúng một phép thử trên, bản mới đạt 26/26.
Ba tệp khác cũng lấy mốc «hiện tại» ở mức mô-đun (`test_dau_kiem_rut_bai_khi_xuat_20261225`,
`test_dong_goi_skill_guong_ung_dung_20261226`, `test_tom_tat_de_tai_tuan_20261222`) đạt đủ khi thử cùng cách.

**Bài học.** Phép thử so số ngày thì phép thử và công cụ phải dùng chung một «hôm nay»; đỏ quanh 07:00 giờ Việt Nam thì xem
giờ bắt đầu của job trước khi tìm lỗi trong PR.
