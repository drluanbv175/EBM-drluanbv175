# 07/12/2026 — Làn truy cập mở bỏ sót định danh luận cứ: «còn làn chưa thử» không bao giờ hết

**Phát hiện:** khi rà khoá G0 v2 của C1a (`chuan_khoa.py kiem --cong G0`), trục trích dẫn còn ⚪ vì 7 định danh
LUAN_CU_G0 (5 PMID, 2 DOI) trong `TOAN_VAN_TLTK_<mã>.json` có `toan_van: false` và `lan_da_thu: []`. Nghĩa là chưa làn nào
được thử, dù biên nhận viết lúc 18:21 ngày 07/12 do `--gom-toan-van --ghi-bien-nhan-toan-van` sinh ra.

**Nguyên nhân gốc:** `nap_endnote_de_tai.chay()` chỉ gửi `ds` (TLTK của đề cương nộp) cho `gom_toan_van`. Bước biên nhận
(`bien_nhan_toan_van`) lại đo thêm định danh luận cứ (`tvt.muc_luan_cu`, có từ 03/12, chuẩn khoá bước 1) và TLTK chỉ có
ở bản thảo G7. Bước đo rộng hơn bước gom, nên các định danh ngoài đề cương không bao giờ vào `do_duoc`, không bao giờ
nhận lượt «truy_cap_mo», và ở mãi trạng thái «còn làn chưa thử». Chạy lại bao nhiêu lần kết quả cũng vậy. Khi thêm luật
đo ở 03/12 đã không nối dây cho làn gom: thêm một luật ở cổng mà không dạy khâu cấp dữ liệu cho cổng.

**Cách vá:** hàm mới `muc_gom_ngoai_de_cuong(thu_muc, study, ds, tvt)` lấy đúng tập mà biên nhận đo (`tltk_de_tai` +
`muc_luan_cu`), bỏ định danh đã có trong `ds` (theo PMID/DOI) rồi trả mục khuôn `ds` với `so = -1` và `nhan` riêng.
`chay(gom=True)` gửi `ds + them` cho làn gom. Hai trường hợp được xử lý riêng:
- Mô-đun y khoa vắng: hành vi như trước.
- Đọc TLTK/luận cứ hỏng: ghi vào `khong_do_duoc`, không im lặng.

Unpaywall theo DOI dùng `nhan` (không còn «TLTK -1»). Báo cáo in số định danh ngoài đề cương đã gửi.

**Kiểm hồi quy:** thêm 5 test trong `tools/test_bien_nhan_toan_van_tltk_20261118.py`:
- gửi luận cứ và không gửi trùng;
- trọn vòng gom → biên nhận ghi «truy_cap_mo» cho luận cứ;
- đọc hỏng thì báo không đo được;
- không có mô-đun y khoa thì chạy như cũ;
- nhãn Unpaywall.

Kiểm đột biến 4/4 bị bắt: bỏ gửi thêm · bỏ lọc trùng PMID · bỏ nhãn riêng · nuốt lỗi đọc. Phục hồi thì xanh.

Đo trên dữ liệu thật C1a (chỉ đọc, 07/12): 59 TLTK đề cương, hàm mới gửi thêm 8 định danh LUAN_CU_G0 (7 định danh bị kẹt
và 1 DOI đã có toàn văn).
