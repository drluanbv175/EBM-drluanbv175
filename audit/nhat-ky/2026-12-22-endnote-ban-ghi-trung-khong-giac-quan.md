# 22/12/2026 — Bản ghi EndNote trùng mã định danh mà không giác quan nào báo

**Chuyện gì xảy ra.** Dọn xong 22 và 5 bản sao do Sync kéo về trong ngày, so tiếp theo «Accession Number» thì thư viện còn 21 cặp
bản ghi cùng mã, thêm vào ngày 04/11 (1 cặp), 15/12 (13 cặp) và 16/12 (7 cặp). `endnote_trung_lap.py` vẫn báo 0 cụm nhóm trùng và
chỉ thấy PDF trùng.

**Vì sao không thấy.** Công cụ so tập thành viên của nhóm và nội dung PDF. Bản sao do Sync kéo về không có PDF riêng và nằm lẻ trong
nhóm, nên cả hai phép so đều bỏ qua. Ngược lại, bản ghi đã nằm trong thùng rác vẫn bị đếm ở mục PDF trùng.

**Nguyên nhân sinh ra cặp trùng.** Với các bản của ngày 22/12 đã có bằng chứng: Sync chạy khi EndNote kẹt giao dịch, bài đã lên máy
chủ nhưng dòng đồng bộ trong thư viện bị cuộn lại khi khởi động lại, lượt Sync sau coi đó là bài mới. Với 21 cặp cũ thì đây là
suy đoán từ hình thái giống nhau (cặp thêm cách nhau từ 1 phút tới nhiều giờ), chưa chứng minh được.

**Đã sửa.** Thêm mục ⑤ «bản ghi trùng mã định danh» vào `endnote_trung_lap.py`, nối vào hòm việc; mục ② và ⑤ bỏ qua bản ghi ở
thùng rác, còn mục tệp mồ côi vẫn tính tệp của chúng là đang dùng vì bản ghi khôi phục được. Công cụ vẫn chỉ đọc.

**Bài học.** «0 cụm trùng» chỉ nói về đúng thứ được so. Công cụ đo trùng phải nêu rõ so theo trường nào, và phải so theo mã định danh
của bài trước khi so nhóm hay tệp.
