# 02/12/2026 — Trang chỉ mục Obsidian là bảng TĨNH (tuổi chủ đề đứng yên, không sắp xếp được): thêm khung nhìn Bases

**Lời bác sĩ (nguyên văn).** «Gộp;tiếp tục nâng cấp và hoàn thiện» (sau khi hệ đã đề xuất chuỗi nâng cấp: Bases → «đo lúc/độ cũ» → hồ sơ nguồn đề tài → trang theo cổng → «Hôm nay»).

**Đo.** Các trang `Độ tươi`, `Lệch giữa các chủ đề`… là bảng Markdown sinh một lần: bấm cột không sắp xếp, và «tuổi chủ đề» là số tính lúc sinh — mở vault sau 3 tuần vẫn thấy số cũ. Đo thêm: `meta.updated` của dashboard có 4 dạng (ISO · dd/mm/yyyy · «08 tháng 6 năm 2026» · rỗng) và `doc_ngay` chỉ đọc hai dạng đầu ⇒ 7 chủ đề bị trang Độ tươi ghi «không rõ» oan.

**Nguyên nhân gốc.** Bộ sinh chỉ nghĩ tới ĐỌC MỘT LẦN (ảnh chụp) chứ không nghĩ tới khung nhìn SỐNG; thuộc tính ghi chú lại đủ để một khung nhìn tính tuổi theo hôm nay.

**Đã làm.** `tools/obsidian_bases.py` sinh 3 tệp `.base` (Bases = plugin LÕI của Obsidian, không cài thêm; đã đo trên bản 1.15.1): Bảng canh chủ đề · nguồn · đề tài. Thêm thuộc tính `cap_nhat_ngay` (ISO) vào ghi chú chủ đề và `do_ngay` vào ghi chú đề tài; `doc_ngay` đọc thêm dạng chữ Việt. `da_cu` so băm `.base` với manifest (không nâng `PHIEN_BAN_KHUON`). Khung nhìn chỉ ĐỌC — không ghi ghi chú, không phán `decision`/`gradeLevel`.

**Chốt.** `tools/test_obsidian_bases_20261202.py` 51 test (cú pháp YAML · cấu trúc · ĐỒNG BỘ với khoá frontmatter do bộ sinh viết · ngày chuẩn hoá · manifest/`.bak`/`da_cu` · quét đường dẫn vault viết cứng); đột biến **32/32** bắt, phục hồi xanh. Đo bằng Obsidian thật (không chỉ test chuỗi).

**Bẫy.**
(a) Ảnh chụp VÀ cây AX của cửa sổ Obsidian chạy NỀN (bị che) KHÔNG vẽ lại — giữ nguyên hình cũ, làm nhiều thao tác liên tiếp thấy «không đổi gì» mà thực ra giao diện đã đổi. Chỉ tin lần chụp đầu sau khi mở lại ứng dụng, `.obsidian/workspace.json` (`lastOpenFiles`, lá đang mở) và `open -g "obsidian://open?vault=…&file=…"`. Lời ghi trước đó «Obsidian không tự đọc lại tên thư mục đổi trên đĩa» CHƯA được chứng minh — có thể chỉ là ảnh chụp cũ.
(b) Giá trị thuộc tính kiểu «08 tháng 6 năm 2026» làm công thức `date()` của Bases lỗi/rỗng — luôn dùng cột ISO chuẩn hoá, và thiếu ngày thì để TRỐNG (không đoán «mới» hay «cũ»).
(c) Tệp `.base` thử đặt tay vào vault thật (không thuộc manifest) sẽ bị bộ sinh coi là «tệp lạ» và KHÔNG ghi đè — gỡ chúng trước khi áp bản chuẩn.
(d) KHÔNG áp lên vault thật trước khi gộp vào master và kéo cây chính: mã master cũ chạy nền sẽ coi `.base` là mồ côi.
