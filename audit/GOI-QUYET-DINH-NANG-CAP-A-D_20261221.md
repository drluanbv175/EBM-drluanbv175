# Gói quyết định — đợt nâng cấp A–D (21/12/2026)

> Bác sĩ duyệt 21/12/2026: «Làm lần lượt tất cả theo thứ tự ưu tiên». Máy đã thi công mọi phần thuộc thẩm quyền máy
> (A1, A3, D1, phần hòm việc của C1, D3, D5, B3, báo cáo D2; A2 và B1 chạy trong cùng đợt). Gói này chỉ còn những câu hỏi
> thuộc danh mục thẩm quyền của bác sĩ. Mỗi câu hỏi có khuyến nghị của máy; câu nào khuyến nghị «không đổi» thì không
> trả lời cũng không sao — hệ giữ nguyên. Cần bác sĩ kiểm chứng.

## QĐ-1 — Đề xuất watchlist GOLD/ADA treo từ 15/08/2026 (B4)
1. **Câu hỏi.** Đóng đề xuất 15/08 (thêm `"GOLD COPD report"[ti]` cho COPD, `"Standards of Care in Diabetes"[ti]` cho ĐTĐ)?
   Có thêm truy vấn bắt bản tóm tắt điều hành GOLD đăng trên tạp chí không?
2. **Căn cứ (đo 21/12).**
   - ĐTĐ: tầng guideline sống đã có `(Standards[ti] AND Care[ti] AND Diabetes[ti])`; trạm web SRC-013 (ADA) đang active.
   - COPD: cụm `"GOLD COPD report"[ti]` ra **0** bản ghi PubMed — áp vào không bắt thêm được gì. GOLD công bố
     web-first, đã có trạm SRC-010 và SRC-043 đang active.
   - Phần còn sót: «GOLD 2023 Executive Summary» đăng trên 4 tạp chí (PMID 36856433, 36858443, 36856440, 36933949), loại
     bài Journal Article nên tầng guideline không bắt. Truy vấn tiêu đề GOLD + report/executive summary nằm ngoài tầng
     hiện hành có tất cả 9 bản ghi, mới nhất năm 2023.
3. **Lựa chọn.**
   - **A:** đóng đề xuất 15/08, watchlist không đổi.
   - **B:** như A, và thêm vào tầng guideline COPD
     `OR ("Global Initiative for Chronic Obstructive Lung Disease"[ti] AND ("Report"[ti] OR "Executive Summary"[ti]))`.
   - **Hoãn.**
   - **Không:** áp nguyên văn đề xuất 15/08 (vô hại nhưng vô ích).
4. **Khuyến nghị.** A. Từ 2023 GOLD không đăng bản tóm tắt nào lên tạp chí mà truy vấn này bắt được; trạm web đã phủ
   báo cáo hằng năm.
5. **Hệ quả.**
   - A: mục treo 15/08 ra khỏi danh sách chờ.
   - B: tầng guideline COPD thêm khoảng 0–1 bài mỗi năm.
6. **Đảo ngược / chi phí.** Sửa watchlist có sao lưu `watchlist.json.bak-<giờ>`; không tốn token.
7. **Hạn.** Không gấp — trước lượt tháng 01/01/2027 nếu chọn B.
8. **Lệnh ghi.** Đã ghi chú đo lại vào `reports/de-xuat-thay-doi.md` mục 1.
   - Chọn B: máy ghi truy vấn vào `EBM-Dashboards/watchlist.de-xuat.json`, rồi chạy
     `python3 tools/ap_dung_de_xuat_watchlist.py --ap-dung` theo lời bác sĩ.

## QĐ-2 — Kênh ngược Obsidian → hòm việc (C2)
1. **Câu hỏi.** Có sửa nguyên tắc KN-01 để vault Obsidian được ĐỌC NGƯỢC thành việc đề xuất trong hòm việc không?
2. **Căn cứ.** KN-01 (bác sĩ duyệt nguyên văn 02/12/2026, khoá theo KNT-07) ghi: «Obsidian là gương MỘT CHIỀU hệ →
   vault, không đọc ngược». Trang «Việc đang chờ» cũng ghi rõ: không ô đánh dấu, không đọc ngược, quyết định vẫn ở chat.
   Thi công C2 sẽ làm chốt `khoa_nguyen_tac` đỏ ⇒ máy DỪNG, chưa thi công.
3. **Lựa chọn.**
   - **A:** giữ KN-01, bỏ C2.
   - **B:** mở CAPA sửa KN-01 (TQ-11), cho đọc ngược một loại callout duy nhất thành dòng 🛎 «đề xuất», không ghi sổ cái.
   - **Hoãn.**
4. **Khuyến nghị.** A. Chat là kênh quyết định duy nhất đã được kiểm (lời bác sĩ gắn băm). Kênh thứ hai làm mất tính
   «một nơi nhớ»; ghi chú trong vault cũng không phải nguồn chứng cứ của hệ (KN-01, vế cuối).
5. **Hệ quả.**
   - A: không có gì đổi.
   - B: thêm một giác quan, một bộ test và một đường lỗi mới (vault của bác sĩ trở thành đầu vào).
6. **Đảo ngược / chi phí.** B cần duyệt lại nguyên văn KN-01 và một PR khoảng 300 dòng.
7. **Hạn.** Không hạn.
8. **Lệnh ghi.** Chọn B: `python3 tools/khoa_nguyen_tac.py` ghi-duyet theo nguyên văn bác sĩ, rồi mới thi công.

## QĐ-3 — Nhánh mặc định repo y khoa (D4)
1. **Câu hỏi.** Có đổi nhánh mặc định `drluanbv175/medical-ebm-automation` từ `feat/r1-1-2-design-gap-remediation` sang
   tên ổn định (ví dụ `main`) không?
2. **Căn cứ (đo 21/12).**
   - Nhánh mặc định trên GitHub là `feat/r1-1-2-design-gap-remediation`: 2732 commit, mọi PR gộp vào đây (5 PR gần nhất
     gộp trong ngày 21/12; 3 PR đang mở cũng nhắm vào đây).
   - `main` đứng yên từ 28/06/2026 (66 commit).
   - Tên nhánh ghi cứng ở 38 tệp repo gốc và 31 tệp repo y khoa, trong đó có 4 workflow CI.
3. **Lựa chọn.**
   - **A:** giữ nguyên.
   - **B:** đổi tên trên GitHub (GitHub tự chuyển hướng), rồi một PR sửa 69 tệp ghi cứng + cấu hình Cloud + tác vụ lịch.
   - **Hoãn.**
4. **Khuyến nghị.** A. Tên dài nhưng chạy đúng; đổi tên chạm cài đặt GitHub, môi trường Cloud và CI cùng lúc mà không
   thêm năng lực nào.
5. **Hệ quả.** B: một khoảng thời gian CI hoặc phiên Cloud có thể trỏ nhầm nhánh cho tới khi sửa đủ 69 tệp.
6. **Đảo ngược / chi phí.** GitHub cho đổi tên ngược lại; chi phí chính là một phiên rà 69 tệp.
7. **Hạn.** Không hạn.
8. **Lệnh ghi.** Đổi tên nhánh là cài đặt tài khoản GitHub — bác sĩ tự bấm (Settings → General → Default branch); máy làm PR sửa tệp sau đó.

## QĐ-4 — Nối dây ba giác quan đang không ai gọi (từ báo cáo D2)
1. **Câu hỏi.** Có cho máy nối `endnote_trung_lap.py`, `doi_chieu_tom_tat_vault.py` (vào giác quan EndNote/Obsidian của
   hòm việc) và `verify_dashboard_xss_hardening.py` (vào tác vụ kiểm tháng) không? Có cho dời 6 công cụ cũ/một lần
   sang `tools/_luu_tru/` không?
2. **Căn cứ.** `audit/BAO-CAO-CONG-CU-KHONG-DUONG-KICH-HOAT_20261221.md`: 10/239 công cụ không có đường kích hoạt.
   KN-05/KN-06: «không ai gọi thì không tồn tại» — hai giác quan chỉ-đọc của kết nối EndNote/Obsidian đang rơi vào đúng
   trường hợp này.
3. **Lựa chọn.**
   - **A:** nối dây ba giác quan và lưu trữ 6 công cụ (mỗi việc một PR, có kiểm đột biến).
   - **B:** chỉ nối dây ba giác quan.
   - **Hoãn.**
   - **Không.**
4. **Khuyến nghị.** B trước. Phần lưu trữ để sau, khi `do_su_dung_cong_cu.py --tong-hop` đủ hai tháng số đo.
5. **Hệ quả.** Hòm việc có thể hiện thêm dòng 👤 «gộp nhóm/PDF trùng trong EndNote» hoặc «lệch tóm tắt ↔ vault».
6. **Đảo ngược / chi phí.** Mỗi giác quan là một PR nhỏ, revert được; mỗi lượt hòm việc tốn thêm vài giây (đọc bản sao
   `sdb.eni`).
7. **Hạn.** Không gấp.
8. **Lệnh ghi.** Máy thi công theo lời bác sĩ.

## Việc chỉ bác sĩ tự làm được (máy đã chuẩn bị xong)
- **Tác vụ `ebm-thu-moi-hoi-thao-tuan`: đổi chế độ quyền sang Auto.** App Claude → Scheduled → tác vụ → Edit → Permission
  mode. Lượt 21/12 dừng vì hỏi quyền mà không ai bấm; công cụ MCP không đổi được trường này.
- **Tải 28 ZIP skill lên tài khoản claude.ai** theo `CLAUDE_AI_SKILLS/DANH-SACH-TAI-LEN.md`, nhóm ① trước.
- **Gắn nhãn 40 mục bộ vàng (phần B)** trên phiếu `EBM-Dashboards/derivatives/PHIEU-GAN-NHAN-BO-VANG_20261221.docx`,
  gắn độc lập, không nhìn nhãn máy.
- **Bỏ 2 tệp `.obsidian/workspace-C010000PK16BSL*.json` vào Thùng rác qua Finder.** Đây chỉ là bố cục tab Obsidian;
  tệp gốc `workspace.json` vẫn giữ nguyên.

## Quyết định của bác sĩ (21/12/2026)
Nguyên văn: «Duyệt theo khuyến nghị». Áp theo khuyến nghị của máy trong từng mục:
- **QĐ-1 → A:** đóng đề xuất watchlist 15/08, `EBM-Dashboards/watchlist.json` không đổi.
- **QĐ-2 → A:** giữ KN-01; C2 (kênh ngược Obsidian) không thi công.
- **QĐ-3 → A:** giữ nhánh mặc định `feat/r1-1-2-design-gap-remediation` của repo y khoa.
- **QĐ-4 → B:** nối dây ba giác quan; phần lưu trữ 6 công cụ để sau, khi sổ `do_su_dung_cong_cu.py --tong-hop` đủ hai tháng.
  Đã thi công ở nhánh `feat/noi-day-giac-quan-20261221`:
  - `giac_quan_endnote_trung_lap` trong hòm việc: gọi trực tiếp, khoảng 1 giây.
  - `giac_quan_tom_tat_vault`: chỉ đọc `state/doi-chieu-tom-tat-vault.json`, vì một lượt đo mất khoảng 2 phút.
  - Mảng ⑪ của tác vụ `kiem-tra-hoan-thien-he-thong-thang`: chạy `verify_dashboard_xss_hardening.py` và
    `doi_chieu_tom_tat_vault.py --ghi`; cả hai lệnh đã khai ở `sync/quyen-lich-nen.json`.
