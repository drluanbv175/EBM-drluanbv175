# 13/12/2026 — EndNote ảnh chụp sau nhả khoá (I5) · dò trùng chỉ đọc (I6) · đối chiếu 432 bản tóm tắt với 416 hồ sơ vault (I8)

Nguồn việc: «Kiểm Obsidian và EndNote» (12/12/2026), mục 4–6. Giới hạn bác sĩ giao: nhánh riêng, PR NHÁP, cờ mới TẮT mặc định,
chỉ thêm chốt/test; không ghi vault hay EndNote (.enl/.Data); chạy khô trước; không PII trong log.

## I5 — `tools/endnote_anh_chup.py` + điểm phóng trong `khoa_ghi_endnote._tha_khoa`
- Ảnh chụp số đếm thư viện: bản ghi trong thư viện / thùng rác / có tệp, số tệp đính kèm, số nhóm, số tên nhóm trùng, nhóm không
  đo được, vân tay nội dung (gồm thành viên từng nhóm). Không chép tiêu đề hay tên nhóm. Đọc bản sao tạm của `sdb.eni`, không
  AppleScript.
- Ghi NGUYÊN TỬ, chỉ khi vân tay đổi (chạy lại không đổi gì — KN-11). Không đo được ⇒ mã 2, không ghi đè ảnh tốt.
- Cờ `EBM_ENDNOTE_ANH_CHUP` TẮT mặc định (biến môi trường thắng; vắng ⇒ khoá `endnote_anh_chup: true` trong `~/.ebm-endnote.json`;
  cờ sai chữ ⇒ báo, coi như tắt). `_tha_khoa` (nhả khoá THẬT) gọi `_phong_doi_chieu()` rồi `_phong_anh_chup()`; cờ tắt, dưới pytest
  hoặc ngoài macOS ⇒ không phóng; lượt nền nuốt lỗi, luôn mã 0 (KN-09: kết nối phụ không làm hỏng lượt ghi).
- **Đích đặt ở `state/endnote-anh-chup.json`, KHÔNG ở `EBM_MASTER/endnote-anh-chup.json` như yêu cầu ghi.** KN-01 (đã khoá theo
  KNT-07): «Kết nối không bao giờ ghi vào sổ cái/dashboard/`EBM_MASTER`». Công cụ chặn mọi đích có phần đường dẫn `EBM_MASTER`
  (không phân biệt hoa thường) bằng mã 4. Đổi đích cần bác sĩ sửa KN-01 (TQ-11).
- **Quyết định bác sĩ 13/12/2026 (nguyên văn): «giữ ở state/»** — đích `state/endnote-anh-chup.json` là đích chính thức; KN-01
  giữ nguyên, không trình lại.
- Chạy khô trên thư viện thật: 4170 bản ghi · 2 trong thùng rác · 3450 có tệp · 3927 tệp đính kèm · 178 nhóm (0 tên trùng,
  0 không đo được), 0,27 giây; không ghi tệp.

## I6 — `tools/endnote_trung_lap.py` (chỉ đọc, không gỡ)
- ① Nhóm trùng theo mã bản ghi: các nhóm có cùng tập mã bản ghi khác rỗng. ② PDF đính kèm trùng nội dung: chỉ băm (SHA-256)
  nhóm tệp cùng kích thước; bỏ qua bản giữ chỗ OneDrive (`SF_DATALESS`) để không kéo về; đường dẫn tương đối không an toàn
  không ghép; cùng MỘT tệp được trỏ nhiều lần (đường dẫn lặp, liên kết cứng) không tính là trùng. Báo cáo chỉ in mã nhóm, mã bản
  ghi, băm rút gọn — không tên nhóm, không tên tệp.
- Đo thật: 178 nhóm, 0 cụm nhóm trùng theo thành viên (0 tên trùng); 3927 tệp đính kèm, 0 không đo được, băm 36 tệp cùng kích
  thước ⇒ **14 cụm PDF trùng nội dung**, mỗi cụm là 2 tệp KHÁC inode trong CÙNG một bản ghi (bản ghi #257, #4281, #4687, #5018,
  #5300, #6227, #6476, #6483, #7022, #7028, #7683, #8750, #8844, #9541) — 14 bản PDF đính kèm thừa. Không gỡ gì; gỡ là việc bác
  sĩ làm trong EndNote.
- Lỗi bắt được khi đo thật rồi vá: bản đầu sẽ đếm cùng một tệp trỏ hai lần thành «trùng». Đo lại xác nhận 14 cụm đều là tệp khác
  inode; thêm rào inode + chốt `test_mot_tep_tro_nhieu_lan_khong_phai_trung`.

## I8 — `tools/doi_chieu_tom_tat_vault.py` (chỉ đọc)
- Đối chiếu HAI chiều kho `TomTatChungCu` với hồ sơ nguồn `04 Bằng chứng/` của vault; mỗi bản vào đúng một hàng; phép cộng kiểm
  cả hai chiều; không đo được (kho, manifest, trang hồ sơ, dashboard đã xuất) ⇒ mã 2, không bao giờ «khớp».
- Đo thật: kho 432 cặp Word/PDF = **413** có hồ sơ vault + **14** chỉ được nhắc ngoài nguồn chính của mục (đúng thiết kế: không
  thành hồ sơ) + **5** không dashboard đã xuất nào nhắc. Vault 416 hồ sơ «có bản tóm tắt» = 413 + **3 hồ sơ đôi** (cùng một bài có
  cả hồ sơ khoá PMID lẫn khoá DOI: PMID 36272764, 38490803, 41582814). 0 🔴; kết luận KHỚP, mã 0. Chênh 432 − 416 = 16 = 19 bản
  ngoài vault − 3 hồ sơ đôi; không mất bản nào.

## Kiểm
- Test mới: `test_endnote_anh_chup_20261213.py` (7), `test_endnote_trung_lap_20261213.py` (5), `test_doi_chieu_tom_tat_vault_20261213.py` (4)
  — 16 passed. Ruff sạch.
- Đột biến 35/35 bị bắt (16 I5 gồm 5 ở `khoa_ghi_endnote`, 10 I6, 9 I8); lượt đầu sót 4 (vân tay bỏ nhóm, lý do đường dẫn không
  an toàn, mã bỏ qua PDF, dashboard chưa xuất vẫn tính) ⇒ thêm khẳng định, đo lại 35/35; nguồn phục hồi đúng byte.
- 14 chốt thêm vào ma trận §6.6 (chỉ THÊM, chèn theo dòng): KN-01/03/05/08/09/11 cột EndNote, KN-02/09 cột Obsidian.
  `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅ · 0 🔴 · khoá v2 giữ · 237 chốt pytest · 265 passed.
- Bộ hồi quy EndNote/kết nối/Obsidian/tóm tắt (74 tệp test): 1929 passed, 10 skipped, 0 failed (92 giây, rc=0).

## Còn hở (nói thật)
- I5 chưa có giác quan hòm việc đọc ảnh chụp (KN-06) và chưa đọc trong `doi_chieu_ba_noi`; ảnh chụp chỉ có khi cờ bật.
- I6 chỉ báo; 14 PDF thừa vẫn nằm trong `.Data` tới khi bác sĩ gỡ trong EndNote.
- I8 là công cụ đo tay; chưa nối vào `obsidian_may_chu.py kiem` hay hòm việc.
