# 20/12/2026 — Cổng gắn «Nghi PII» cho 100% dashboard vì ngày biên tập và số trong DOI

**Phát hiện.** Khi hoàn thiện 9 bản tin gộp `_20261220` (bác sĩ: «Cảnh báo thừa hưởng từ bản cũ hãy giải quyết»), cảnh báo
`Nghi PII (RÀ TAY)` xuất hiện ở cả 9 bản. Đo toàn kho `EBM-Dashboards/WebDashboard_*.html`: **596/596** dashboard bị gắn cờ vì
regex `\b\d{1,2}/\d{1,2}/\d{4}\b` khớp mọi ngày biên tập (chú thích template «06/12/2026», ngày duyệt, ngày thẩm định); 17 dashboard
còn bị gắn «SĐT» vì `\b0\d{9}\b` khớp số nằm TRONG DOI (`10.1681/ASN.0000001231`, `10.1212/01.wnl.0000285084…`).

**Nguyên nhân gốc.** Heuristic không xét ngữ cảnh: một chuỗi ngày bất kỳ được coi là ngày sinh. Cảnh báo kêu trên 100% tệp nên
không còn phân biệt được tệp có PII thật (BH08: «chưa biết/không liên quan» bị trình như «có vấn đề»; tường vàng dạy người đọc bỏ qua).

**Khắc phục.** Tách `nghi_pii(html)` trong `sync/skills/*/tools/verify_dashboard.py`: ngày dd/mm/yyyy chỉ tính khi ≤ 60 ký tự ngay
trước có ngữ cảnh ngày sinh/định danh (ngày sinh · sinh ngày · năm sinh · NS: · DOB · date of birth · born · họ (và) tên · mã BN);
SĐT không tính khi dính liền ký tự định danh/DOI/URL. Email, CCCD/CMND/BHYT/mã BN/MRN giữ nguyên. Đo lại toàn kho: ngày 596 → 0,
«SĐT» 17 → 0 (cả 17 đều là số trong DOI — đã xem ngữ cảnh).

**Phòng tái diễn.** `tools/test_cong_pii_ngu_canh_20261220.py` khoá hai chiều: PII thật (ngày sinh có ngữ cảnh, SĐT đứng riêng,
email, CCCD) VẪN bị bắt; ngày biên tập và số trong DOI/URL không. Kiểm đột biến: bỏ điều kiện ngữ cảnh ⇒ đỏ; bỏ lookbehind SĐT ⇒ đỏ;
bỏ «ngày sinh» khỏi ngữ cảnh ⇒ đỏ; phục hồi ⇒ xanh.

**Giới hạn còn lại.** Ngày sinh đứng trơ không kèm ngữ cảnh sẽ không bị heuristic này bắt — dashboard là bản tổng hợp chứng cứ, PII
bệnh nhân đi kèm ngữ cảnh định danh; luật cứng «KHÔNG PII» vẫn do người soạn và các chốt khác (CCCD/BHYT/mã BN) giữ.
