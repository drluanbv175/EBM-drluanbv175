# 07/12/2026 — Kiểm đột biến xanh giả: «0 đột biến … mọi đột biến bị bắt», mã 0

**Repo:** `medical-ebm-automation`, `tools/kiem_dot_bien_dinh_ky.py`. **PR vá:** drluanbv175/medical-ebm-automation#546.

## Sự cố (gặp 06/12/2026, khi làm PR #545)

`python -B tools/kiem_dot_bien_dinh_ky.py --chi LANE-SQLITE-MOC,…` lúc các mục mới của sổ `config/dot_bien_dinh_ky.json`
chưa commit. Lượt mặc định đo một worktree tạm của HEAD, nơi các mã đó chưa có ⇒ `--chi` lọc ra danh sách rỗng mà
không báo ⇒ in «KIỂM ĐỘT BIẾN ĐỊNH KỲ — 0 đột biến», «KẾT: mọi đột biến bị bắt», mã 0. Cùng ngày lặp lại thêm 2 lần
với hai nguyên nhân khác: chưa commit lần nữa, rồi `--chi LANE-` (gõ tiền tố — công cụ chỉ nhận mã đầy đủ). Cả ba lần
đều ra xanh.

## Nguyên nhân gốc

`ma_thoat()` chỉ tìm lỗi (sổ lệch, nền đỏ, đột biến sống sót); không có lỗi thì trả 0, kể cả khi KHÔNG đột biến nào
đã chạy. Mã `--chi` vắng khỏi sổ bị lọc bỏ mà không ghi lại. Dòng cảnh báo «có thay đổi chưa commit» có in ra nhưng
không làm đổi mã thoát. Cùng họ lỗi với §0.2 «không đo được ≠ ổn».

## Cách vá

- `chay()` ghi lại `ma_vang` (mã `--chi` không có trong sổ của bản được đo); 0 đột biến thì dừng ngay, không chạy lượt
  nền. `ma_thoat()` chỉ trả 0 khi CÓ đột biến đã chạy và cái nào cũng bị bắt; có mã vắng hoặc 0 đột biến ⇒ 2 (⚪ chưa
  đo được); nếu vừa đỏ vừa ⚪ thì trả 1 (đỏ ưu tiên).
- `main()` in từng mã vắng. Mã chỉ có trong sổ của thư mục làm việc ⇒ «CHƯA COMMIT — commit rồi chạy lại». Mã là tiền
  tố ⇒ gợi ý mã đầy đủ. Dòng KẾT của trường hợp ⚪ không chứa cụm «mọi đột biến bị bắt» (để grep không nhầm).
- CI `dot-bien-dinh-ky.yml` chạy cả sổ, không có `--chi`, nên không rơi vào trường hợp này (`doc_so()` đã chặn sổ
  rỗng). Nếu có thì `ma_thoat()` vẫn chặn.

## Kiểm hồi quy

`tests/test_kiem_dot_bien_rong_20261207.py` (8 ca) và 5 đột biến `KDB-RONG-*`: cả 5 bị bắt, chạy bằng mã đầy đủ.
Lỗi trong chính bản vá đầu: gợi ý tiền tố đọc sổ từ worktree tạm SAU khi khối `finally` đã xoá nó, nên ở chế độ mặc
định không bao giờ hiện. Test cũ chỉ đi `--tai-cho` nên không thấy. Đã sửa ở commit hai; test mới đi cả hai chế độ, đỏ
trên commit đầu.

## Bài học

Một công cụ kiểm phải phân biệt «0 phần tử đã đo» với «mọi phần tử đạt». Kết quả gộp trên tập rỗng («mọi … bị bắt»)
luôn đúng về mặt logic, nhưng không phải kết luận. Với chốt mới: test cả đường mặc định của công cụ, không chỉ cờ tiện
cho test.
