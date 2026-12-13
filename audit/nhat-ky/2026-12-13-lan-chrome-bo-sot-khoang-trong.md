# 13/12/2026 — Làn Chrome bị bỏ sót khỏi vòng khoảng trống chứng cứ

**Lời bác sĩ (nguyên văn, chat 13/12/2026):** «Đã xây dựng làn Chrome giúp hoàn thiện các chứng cứ,khoảng trống;Hãy luôn ghi nhớ không để tôi phải nhắc lại và bỏ sót»

**Sự việc.** Khi báo cáo phần «lấp khoảng trống», phiên chỉ nêu hai điều kiện: bác sĩ duyệt ứng viên và trần token (TQ-08). Phiên bỏ quên rằng làn Chrome (`tools/lan_chrome.py`, phiên uỷ quyền `tools/phien_uy_quyen_chrome.py`) đã được xây chính để lấy toàn văn cho chứng cứ lẫn khoảng trống. Bác sĩ phải nhắc lại.

**Nguyên nhân gốc (đo 13/12, cây chính 1465a867):**
- `lan_chrome.py hang-cho` chỉ đọc phiếu toàn văn của dashboard (`derivatives/*_toan-van.md`). Ứng viên khoảng trống (`state/khoang-trong-ung-vien.json`) không bao giờ vào hàng chờ của làn.
- Cả bốn công cụ của vòng khoảng trống không nhắc tới làn Chrome lấy một lần: `tim_chung_cu_khoang_trong` · `hang_cho_ban_noi_tiep` · `vong_khoang_trong` · `chon_ung_vien_khoang_trong`. Phiếu bản nối tiếp không cho biết ứng viên nào đã có toàn văn. Hòm việc cũng không có dòng nào về việc này.
- Lượt tìm ứng viên không giữ DOI, nên làn không có URL bài.
- Với dây chuyền thì một làn mà không công cụ nào gọi tới coi như không tồn tại (luật «một công cụ KHÔNG ai gọi…»).

**Số đo khi phát hiện (lượt tìm lại 734 nguồn, 13/12):**
- 446 khoảng trống có ứng viên đủ điều kiện, tạo thành 93 phiếu.
- Toàn văn của các ứng viên đủ điều kiện: 149 bài có trong kho · 16 bài ghi «không quyền» · 951 bài chưa có toàn văn.
- Hàng chờ làn Chrome dashboard có 102 bài. Trừ những bài trùng với hàng chờ đó, còn 943 bài ứng viên khoảng trống chưa từng tới làn.

**Hiệu chỉnh và phòng tái diễn:**
- `tim_chung_cu_khoang_trong.doi_esummary`: giữ DOI ứng viên ngay từ esummary, không đoán.
- `hang_cho_ban_noi_tiep`:
  - `kho_toan_van` dùng cùng phép đo với `lan_chrome hang-cho`;
  - `danh_dau_toan_van` gắn ô `toan_van` cho từng ứng viên, từng phiếu và cả hàng chờ; kho không đo được thì ghi ⚪, không bao giờ thành «0 bài thiếu»;
  - báo cáo in lối ① gom OA ② làn Chrome.
- `lan_chrome.py hang-cho`:
  - luôn in thêm dòng ứng viên khoảng trống;
  - `--khoang-trong` in đủ theo chủ đề: URL DOI (không có DOI thì trang PubMed) và trình tự ①②③;
  - ưu tiên xếp sau mọi mục dashboard, không trùng; `--json` gồm cả hai nguồn.
- `vong_khoang_trong._viec_toan_van`: hòm việc có dòng 🛎 khi còn ứng viên thiếu toàn văn. Dòng này cũng không im khi hàng chờ chưa lập, lập bằng bản cũ, hay kho ⚪.
- Luật tầng 2 `.claude/rules/chung-cu-chi-tiet.md` §6.4: làn Chrome là chân thường trực. Mọi báo cáo chứng cứ hay khoảng trống phải nêu số bài chờ làn Chrome kèm lệnh.
- Bộ nhớ: tệp feedback làn Chrome được cập nhật.
- Chốt:
  - `tools/test_lan_chrome_khoang_trong_20261213.py`, 13 test, đột biến 17/17;
  - 12 chốt thêm vào §6.6, ở các ô KN-02, KN-05 và KN-06 obsidian.

**Ranh giới giữ nguyên:**
- Làn chỉ chạy trong phiên uỷ quyền do bác sĩ mở. Bác sĩ tự bấm xác minh và tự đăng nhập. Trần 20 bài mỗi miền, nhịp 60 giây.
- DynaMed, Scopus và WoS không bao giờ thuộc làn.
- Ứng viên vẫn là CANDIDATE: bản nối tiếp chờ bác sĩ duyệt phiếu và đặt trần token (TQ-08). Cổng A/B nguyên vẹn.

Cần bác sĩ kiểm chứng.
