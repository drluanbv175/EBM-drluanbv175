# 25/12/2026 — Thẻ chuyên khoa EndNote đoán từ câu hỏi, lệch bộ chuyên khoa đã duyệt

**Triệu chứng.** Kế hoạch của `tools/gan_tag_endnote.py` đòi gắn «Nội ngoại chung» cho 1.819 bài. So 280 nhóm với bộ chuyên khoa
đang chứa chúng trong EndNote: 53 nhóm «EBM · …» nhận thẻ khác bộ, thí dụ giãn phế quản, lao và phổi kẽ ra «Nội ngoại chung»
thay vì «Hô hấp», lupus ra «Thận tiết niệu» thay vì «Khớp». Phát hiện trước khi kéo thẻ nên chưa bài nào bị gắn sai ở đợt này.

**Nguyên nhân gốc.** Nhóm mới không có trong `sync/endnote-tag-theo-nhom.json` thì công cụ suy chuyên khoa bằng từ khoá của Antifacts;
không trúng từ nào thì rơi về «Nội ngoại chung». Bộ nhóm trong EndNote, nơi bác sĩ đã duyệt cách xếp (23 và 24/12/2026), không được đọc.

**Cách vá.** Thẻ của nhóm chủ đề lấy theo tên bộ nhóm (`doc_bo_nhom`, dùng lại bộ đọc của `cay_chuyen_khoa_endnote.py`). Ánh xạ khai tay vẫn
thắng. Nhóm còn ở gốc «My Groups» thì báo 🛎 «chưa vào bộ chuyên khoa» và chưa đòi thẻ, vì công cụ không gỡ thẻ chuyên khoa nên thẻ
đoán sai sẽ nằm lại. Chỉ thư viện không có bộ nào mới suy từ câu hỏi.

**Số đo sau vá (25/12/2026, 20:54).** «Nội ngoại chung» 1.819 → 821 bài; Hô hấp 67 → 170; Khớp 20 → 184; Tiêu hoá 58 → 215; Tâm thần 5 → 173;
15 nhóm chờ vào bộ.

**Kiểm hồi quy.** Ba phép kiểm mới trong `tools/test_gan_tag_endnote_20261107.py`; năm đột biến (bỏ nhánh theo bộ, bỏ chặn nhóm ở gốc, so
phân biệt hoa thường, đọc bộ rỗng, bỏ khỏi `con_viec`) đều làm đỏ đúng phép kiểm rồi phục hồi xanh.
