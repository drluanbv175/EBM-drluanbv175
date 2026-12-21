# 21/12/2026 — Bộ test repo y khoa tạo rồi xoá lặp lại cùng tên đề tài tạm trong exports/ (cây OneDrive)

Bác sĩ: «đừng để lỗi đồng bộ Onedrive» · «Sửa luôn test Repo». Liên quan cùng ngày:
`2026-12-21-onedrive-tep-tai-che-so-do-lap-luan.md` (cơ chế ngắt) · `2026-12-21-onedrive-lui-manifest-vault-tep-la.md`
(vault Obsidian) · PR y khoa #728 (canary dây nối).

## Nguyên nhân
- Đo 21/12 bằng bản chép `SyncEngineDatabase.db` của OneDrive: lúc 13:27 có 56 thư mục `PYTEST-*`/`TEST-*` trong
  `medical-ebm-automation/exports/`, đều đã có eTag máy chủ (đã tải lên); đến khoảng 14:00 bị xoá hết.
- Test tạo đề tài tạm NGAY trong `exports/` của cây (công cụ cổng chỉ biết thư mục đó) rồi xoá khi xong, bằng TÊN CỐ
  ĐỊNH. Lượt test sau tạo LẠI đúng đường dẫn vừa xoá trong khi bản xoá còn ở thùng rác OneDrive (30 ngày) ⇒
  `HandleRecycledFile` ⇒ `FoundSameNamesUnderFolder` ⇒ OneDrive tự ngắt.
- Đo toàn bộ 1186 tệp test (móc audit `os.mkdir` ở cả tiến trình con): 63 tệp tạo 238 tên trong `exports/` thật; 8 tệp
  còn tạo LẠI cùng một tên nhiều lần ngay trong một lượt (hằng tên mức module dùng chung cho nhiều test).

## Cách vá — PR drluanbv175/medical-ebm-automation#731 (TD-20261221-v1-94)
- `tests/de_tai_tam.py`: `ten_tam("<gốc>")` ⇒ `<gốc>-<dấu lượt 7 ký tự>-<n>`; cùng test + cùng gốc ⇒ cùng tên, khác test
  hoặc khác lượt ⇒ khác tên. Chỉ bọc đúng 204 chuỗi tên đã đo; 8 tệp hằng tên chung có fixture tự động cấp tên riêng.
- Chốt `CanhTenTam` nối ở `tests/conftest.py`: tạo thư mục con của `exports/` thật bằng tên không mang dấu lượt, hoặc
  tên đã tạo trong lượt ⇒ đỏ đúng test đó; nhận tên canary riêng mỗi lượt của #728. Thư mục sót đúng khuôn, cũ hơn 1
  giờ, được dọn đầu lượt (chỉ xoá).

## Kiểm hồi quy
- Sau vá: 68 tệp mục tiêu 1126 test xanh; 318 lần tạo thư mục (kể cả tiến trình con) — 318 tên khác nhau, 0 lặp, 0
  ngoài khuôn; `exports/` không sót.
- 27 đột biến `DTT-*` (`config/dot_bien/de-tai-tam-ten-rieng-20261221.json`) — 27/27 bắt được qua
  `tools/kiem_dot_bien_dinh_ky.py`.

## Bài học
1. Test nào ghi vào cây OneDrive phải dùng tên CHƯA TỪNG dùng cho mỗi lần tạo — không chỉ «riêng mỗi lượt»: hằng tên
   mức module dùng chung cho nhiều test vẫn tạo lại cùng đường dẫn ngay trong một lượt.
2. Đo trước khi bọc hàng loạt: lần bọc mọi chuỗi `PYTEST-`/`TEST-` đầu tiên đụng cả test chỉ ghi vào `tmp_path` và làm
   hỏng phép so chuỗi, tham số mặc định. Bọc theo danh sách đo được thì diff nhỏ và an toàn hơn.
3. Chạy nhiều mảnh test song song trên CÙNG một cây làm `test_khong_cham_vao_exports_that` đỏ (mảnh khác tạo thư mục
   giữa chừng) — đó là nhiễu của cách đo, không phải lỗi.
