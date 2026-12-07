# 07/12/2026 — TLTK bản quét không lớp chữ làm ô DC-SO-LIEU-TOAN-VAN ⚪ «chưa đo được» mãi

**Phát hiện:** khi rà khoá G0 v2 của C1a, ô 8NT DC-SO-LIEU-TOAN-VAN (đối chiếu số liệu đề cương với toàn văn TLTK)
dừng ở 24/25. TLTK 2 (QĐ 56/QĐ-BYT, 22 trang) đã có trong `toan_van_tltk/`, nhưng là bản quét không có lớp chữ.
Bộ đo đọc được 0 ký tự nên ghi «chưa đo được». Chép lại, chạy lại bao nhiêu lần cũng vậy.

**Nguyên nhân gốc:** `kiem_so_lieu_toan_van.tep_va_van_toan_van` chỉ đọc lớp chữ có sẵn của PDF. Hệ không có làn nào
dựng lớp chữ cho bản quét, nên một TLTK hợp lệ (văn bản pháp quy Việt Nam, chỉ phát hành dạng quét) vĩnh viễn là ô ⚪.
Ô ⚪ không phải xanh. Nhưng nó cũng không có việc nào máy làm được để đóng.

**Cách vá:** PR y khoa (`chep_toan_van_tltk.py --ocr`):
- Vision (macOS) nhận dạng chữ từng trang.
- Kết quả ghi vào tệp kèm `<pdf>.ocr.json` (schema `toan_van/ocr/v1`, kèm `sha256_pdf`), ghi nguyên tử, không sửa PDF gốc.
- Bộ đo chỉ dùng lớp chữ OCR khi PDF không có lớp chữ **và** băm tệp kèm trùng băm PDF; PDF đổi ⇒ tệp kèm cũ hết hiệu lực.
- Máy không có Vision ⇒ mã 2 «không đo được», không bao giờ báo xanh.
- Ô ma trận nêu rõ đã đối chiếu qua lớp chữ OCR (máy nhận dạng, có thể sai dấu).
- Gốc: dạy agent `kiem-chung-trich-dan` (bản sao đồng bộ byte với repo y khoa).

**Kiểm hồi quy:** 11 test ở repo y khoa (`tests/test_ocr_ban_quet_20261207.py`). Kiểm đột biến 8/8 bị bắt; phục hồi thì xanh.

**Đo trên bản sao dữ liệu C1a (07/12):** TLTK 2 và TLTK 34 đi qua OCR ⇒ ô 25/25, có ghi nguồn OCR. Dữ liệu thật chạy sau khi gộp.

**Bài học:** một ô ⚪ lặp lại qua nhiều lượt đo mà không có lệnh nào máy làm được để đóng là dấu hiệu thiếu một làn
trong hệ. Cách xử lý là xây làn đó (kèm giới hạn ghi rõ), không phải để ô nằm im chờ người.
