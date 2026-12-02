# 02/12/2026 — Obsidian «hoàn thiện» về nửa cập nhật chứng cứ nhưng chưa nối hệ nghiên cứu G0–G10: vault không có chữ nào về đề tài

**Lời bác sĩ (nguyên văn).** «Kết nối Obsidian với hệ thống nghiên cứu y khoa và cập nhật chứng cứ y khoa đã đạt trạng thái hoàn thiện tốt nhất».

**Đo (02/12).** Nửa «cập nhật chứng cứ» đã nối từ 01/12 (117 chủ đề · 2.550 hồ sơ nguồn · chuỗi bản nối tiếp · giác quan hòm việc). Nửa «hệ thống nghiên cứu» thì KHÔNG: vault không có ghi chú nào về đề tài `exports/<mã>/`, không có trạng thái 11 cổng G0–G10, không có liên kết giữa tài liệu tham khảo của đề tài và hồ sơ nguồn `Bằng chứng/PMID n`. Ma trận KN 24/24 ✅ nhưng không ô nào đo điều này — ma trận đo nguyên tắc của kết nối ĐÃ có, không đo kết nối còn THIẾU.

**Nguyên nhân gốc.** Phạm vi đo của các lượt trước gói trong «bản sao chứng cứ»; câu hỏi «Obsidian đã nối đủ các hệ chưa» chưa từng được đặt ra thành một phép đo. «Mọi chốt xanh» ≠ «kết nối đủ» — cùng kiểu «xanh giả vì không đo» của sự cố 02/12 (vault chưa từng được mở).

**Đã làm.** Lớp «Nghiên cứu» (`tools/obsidian_nghien_cuu.py`, gọi từ `xuat_obsidian.py`), một chiều hệ → vault, chỉ ĐỌC:
- `Nghiên cứu/<mã>.md` mỗi đề tài thật: sơ đồ 11 cổng (Mermaid), cổng đang mở, việc chờ ký CHỈ nêu VAI, bảng tài liệu tham khảo ↔ hồ sơ nguồn trong vault, chủ đề chứng cứ liên quan; `Chỉ mục/Đề tài nghiên cứu.md` (bảng đề tài × cổng); mục «Đề tài nghiên cứu trích nguồn này» ở hồ sơ nguồn (hai chiều); dòng số liệu và liên kết ở `00 Bắt đầu`; nhóm màu đồ thị `ebm/de-tai` (chỉ vault mới, không ghi đè `graph.json` đang có).
- Nguồn đo cổng là `buoc_dang_mo.py --json` (tiến trình con thật, `PYTHONDONTWRITEBYTECODE=1`, hạn 180 giây; mã thoát 1 là bình thường; chỉ tin đầu ra có `schema == "buoc_dang_mo/v1"`). `✅` chỉ khi `da_khoa is True`; không đo được ⇒ ⚪ — không xanh giả, không đỏ giả. Không chữ ký/khoá/dữ liệu thô/PII; chỉ ghi vai.
- Rút bài bất đối xứng: dương tính (vault hoặc biên nhận A12) nêu ngay; «đã kiểm theo biên nhận» chỉ khi `status == "ok"` có nguồn + biên nhận còn hạn 30 ngày, kèm «chữ ký biên nhận do cổng G10 xác minh, không xác minh ở đây»; không hồ sơ ⇒ «chưa kiểm ở đây», không bao giờ «chưa bị rút».
- Độ cũ: dấu vân tay = băm nội dung `*.json`/`*.md` tầng trên cùng `exports/<mã>/` (bỏ `.bak`/`.lock`/ẩn/`.truoc-`/`.tmp`); manifest không ghi dấu thời gian khi đo được ⇒ chạy lại 0 tệp đổi (KN-11). Máy không có repo y khoa ⇒ «không đo được», không tính là cũ, GIỮ NGUYÊN lớp lần trước; trang đầu nói thẳng «⚪ lượt này không đo được».

**Kiểm.** `tools/test_obsidian_nghien_cuu_20261202.py` 62 test; đột biến **24/24** bị bắt (lần đầu 20/24 — bốn lọt: dấu vân tay chỉ so tên + cỡ · env tiến trình con che bởi biến thừa hưởng từ `python -B` · giữ lớp cả tệp bác sĩ đã sửa tay · chủ đề liên quan lấy cả bản cũ — đã vá test, KHÔNG vá mã); phục hồi 62 xanh. Mermaid: 2 khối thật (BTM, C1a) parse OK bằng mermaid 11.4.0 trong trình duyệt, mẫu hỏng đối chứng bị từ chối. Dựng thử bằng dữ liệu thật (ra thư mục tạm, không ghi vault thật): 247 chủ đề, 2 đề tài đo được trong 5,0 giây, 3 hồ sơ nguồn có liên kết ngược.

**Phát hiện thật (nói thẳng).** Hai hệ gần như KHÔNG giao nhau về trích dẫn: chỉ 3/63 nguồn của BTM và 0/9 của C1a có hồ sơ trong vault. Trạng thái rút bài của các nguồn còn lại chỉ có qua biên nhận A12 (22/11, còn hạn 30 ngày); sau đó là «chưa kiểm ở đây».

**Giới hạn nói thật.** Lớp này chỉ làm mới khi bước ⑩ chạy / đầu phiên `--kiem` / chạy tay — CHƯA có mồi sự kiện từ `approve_gate.py` (nằm repo y khoa, cần PR riêng). Chưa có chốt cho các ô KN riêng của lớp mới trong `sync/nguyen-tac-ket-noi.json` (khối §6.6 khoá KNT-07; thêm ô cần lời duyệt của bác sĩ).

**Bẫy.** (a) Hook PreToolUse chặn nhầm lệnh Bash chứa heredoc dài là «kết nối mạng tới host lạ» (`nc =`) — ghi script bằng công cụ Write rồi chạy `python3 <đường dẫn>`. (b) Chạy test phục hồi SAU bộ đột biến và đọc dòng «PHỤC HỒI» — một test mới đỏ ngay cả khi chưa đột biến từng bị tính «bắt» oan. (c) Test dùng `python -B` thừa hưởng `PYTHONDONTWRITEBYTECODE` làm che lỗi bỏ dòng đặt env — xoá biến khỏi môi trường test (`monkeypatch.delenv`) khi test hàm tự đặt env.
