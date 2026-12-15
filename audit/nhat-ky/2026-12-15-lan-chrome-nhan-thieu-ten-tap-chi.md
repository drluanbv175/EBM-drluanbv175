# 15/12/2026 — Làn Chrome: bước nhận bỏ rơi tên tạp chí, bài không DOI đã kiểm «được» vẫn bị từ chối

**Bối cảnh.** Phiên uỷ quyền 20261215-141729 («giải quyết hết hàng chờ Chrome»). Bài KHÔNG DOI được nhận diện NXB theo tên tạp chí
NLM (`NXB_THEO_TAP_CHI`, đưa vào ngày 14/12). Đo lúc 15:01: bài *BMJ Clin Evid* PMID 22030083 qua
`phien_uy_quyen_chrome.py --kiem 22030083 --url … --tap-chi "BMJ Clin Evid"` (kết quả «được»). Claude bấm nút tải, tệp
`PMID-22030083_phien.html` (490 KB) về `~/Downloads`. Sau đó `lan_chrome.py nhan` chuyển sang `--nhan` và nhận lại
«NXB của bài (chưa kiểm điều khoản) KHÔNG thuộc phạm vi phiên». Cùng lỗi chặn 26763675 (BMJ Clin Evid) và ba bài *Pain Physician*
(37847915, 39903010, 40168557).

**Nguyên nhân gốc.** Ngày 14/12 cờ `--tap-chi` chỉ được nối vào nhánh `--kiem`. Ba chỗ dùng cùng phép kiểm phạm vi thì chưa nối:
- `nhan()` gọi `kiem(pmid, url, doi, …)` mà không có tham số `tap_chi`;
- CLI `--nhan` không chuyển `a.tap_chi`;
- `lan_chrome.py toan-van/nhan` không có cờ `--tap-chi`.

Hậu quả: hai bước của cùng một bài dùng hai phép nhận diện NXB khác nhau. Bước kiểm cho qua, bước lưu lại chặn.

**Cách vá.**
- `nhan(..., tap_chi="")` chuyển tên tạp chí xuống `kiem`.
- CLI `--nhan … --tap-chi` chuyển tên tạp chí; không có cờ thì lời gọi giữ như cũ.
- `lan_chrome.py toan-van/nhan` có thêm `--tap-chi`. Cờ này đi xuống `phien.kiem` (chỉ khi có giá trị, nên chữ ký cũ không đổi) và
  xuống argv `--nhan`.
- Dòng «Bước kế» mà `toan-van` in ra nay có lại `--tap-chi`, để lệnh nhận dán theo không đánh rơi cờ.
- Bài thiếu tên tạp chí vẫn bị từ chối (fail-closed, không đoán NXB).

**Kiểm hồi quy.**
- `tools/test_lan_chrome_tap_chi_nhan_20261215.py`: 8 test.
- 7 phép đột biến đều bị bắt: bỏ chuyển ở `nhan`, ở CLI `--nhan`, ở `_kiem_co_cho`, ở argv `lenh_nhan`, ở dòng hướng dẫn, ở `main`;
  luôn truyền chuỗi rỗng.
- Bộ test làn Chrome + phiên + điều khoản: 327/327 xanh.
- Test cấu trúc `test_lan_chrome_ket_noi_may_truoc_20261213.py` khớp DÒNG THI HÀNH `_kiem_co_cho(…)`, đã cập nhật đúng dòng mới.
  Cổng kết nối máy vẫn đứng trước phép kiểm.

**Bài học.** Khi thêm một tham số nhận diện vào phép kiểm phạm vi, phải nối nó qua MỌI lời gọi phép kiểm đó: `--kiem`, `--nhan`,
`lan_chrome` toan-van/nhan, dòng hướng dẫn. Tìm bằng `grep -n "kiem(" tools/phien_uy_quyen_chrome.py tools/lan_chrome.py` trước
khi đóng việc.
