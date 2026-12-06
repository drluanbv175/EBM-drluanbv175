# 07/12/2026 — Job kiểm đột biến định kỳ chạm trần 60 phút và bị huỷ: chia sổ thành mảnh chạy song song

**Hiện tượng (đo 07/12/2026):** lượt `dot-bien-dinh-ky` của PR y khoa #542 (head 38f4eff7, run 47702429617) bắt đầu
21:12:34 UTC và kết thúc «cancelled» lúc 22:12:50 UTC, đúng trần `timeout-minutes: 60`. Không có đột biến nào sống sót;
job bị dừng giữa chừng. Cùng PR, các lượt trước trên sổ nhỏ hơn mất 35–54 phút; một lượt khác trong ngày mất 61 phút kể cả
thời gian chờ máy.

**Nguyên nhân gốc:** job chạy CẢ sổ `config/dot_bien_dinh_ky.json` trên MỘT máy, tuần tự. Mỗi đột biến chạy lại một tệp
test, cộng một lượt nền cho mỗi tệp test. Ở nền ngày 07/12/2026 sổ có 729 mã trên 113 tệp test. Mỗi họ phân tích mới thêm
vài chục mã: chuỗi M2–M5 của đánh giá cổng G6 nâng sổ lên 859 mã. Thời gian tăng tuyến tính theo sổ còn trần thì cố định, nên
lượt bị huỷ là tất yếu chứ không phải máy chậm ngẫu nhiên. Nâng trần chỉ hoãn sự cố.

**Cách vá (PR y khoa nhánh `ci/dot-bien-chia-manh-20261207`):**
- `tools/chia_manh_dot_bien.py` chia sổ thành N mảnh theo TỆP TEST: mọi đột biến của cùng một tệp test nằm chung một mảnh,
  nên lượt nền của tệp đó chỉ chạy một lần. Nhóm nặng trước được gán vào mảnh nhẹ nhất (LPT), tất định theo thứ tự sổ. Hợp
  các mảnh = cả sổ, các mảnh rời nhau. Ở sổ hiện tại, 4 mảnh có 181–184 mã mỗi mảnh.
- Fail-closed: mảnh rỗng, chỉ số mảnh ngoài khoảng hoặc mã trùng ⇒ mã 2 và không in gì. `--chi ""` của
  `kiem_dot_bien_dinh_ky.py` rơi về chạy cả sổ, còn mã trùng sẽ bị hai mảnh cùng chạy.
- `.github/workflows/dot-bien-dinh-ky.yml`: job `manh` là ma trận 4 mảnh (`fail-fast: false`). Số mảnh và chỉ số mảnh lấy
  từ `strategy.job-total`/`strategy.job-index`, không phải hằng, nên thêm hoặc bớt phần tử ma trận không thể bỏ sót phần
  nào của sổ. Job gom `dot-bien` (`if: always()`, giữ tên check cũ) ĐỎ khi một mảnh đỏ, bị huỷ hay bỏ qua.
- Hai agent `dieu-phoi-nghien-cuu` (chủ) và `tham-dinh-dau-ra` (kiểm) học công cụ mới; công cụ được khai trong
  `config/phan_cong_cong_cu.json` của repo y khoa.

**Kiểm hồi quy:** `tests/test_chia_manh_dot_bien_20261207.py` (6 test: bất biến phủ kín/rời nhau/cùng tệp cùng mảnh, cân
tải LPT, sổ thật 4 mảnh, CLI fail-closed, workflow lấy số mảnh từ ma trận và job gom). Đột biến `DB-MANH-NHOM`,
`DB-MANH-LPT`, `DB-MANH-RONG`, `DB-MANH-TRUNG`, `DB-MANH-KHOANG` được chèn sau mục đầu sổ (không nối cuối sổ, vì PR song
song nối cuối sẽ xung đột chữ); chạy trên bản sao tar thì 5/5 bị bắt.

**Bài học:** một chốt CI có thời gian chạy tăng theo kích thước sổ phải được chia mảnh ngay khi thiết kế. Lượt «cancelled»
vì chạm trần KHÔNG phải xanh: không gộp PR dựa trên một lượt bị huỷ, chạy lại hoặc sửa nguyên nhân.

Cần bác sĩ kiểm chứng.
