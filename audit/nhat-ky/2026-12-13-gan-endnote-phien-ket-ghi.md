# 13/12/2026 — Gắn toàn văn từ kho vào EndNote hỏng 7/7 lần: phiên EndNote kẹt ghi, khởi động lại thì hết

**Hiện tượng.** Làn Chrome và lượt gom OA lưu đủ toàn văn vào kho `EBM-Dashboards/toan_van_oa/PMID-<n>_CHR.html|pdf`
(và `_UPW.pdf`). Bước gắn vào EndNote (`--gan-kho` → `_gan_pdf` → `EndNoteMac.gan_tep`) hỏng cả 7 lần trong khoảng
10:07–10:32 ngày 13/12/2026: recNum 9677 · 9662 · 9664 · 9728 · 9669 · 9661 · 5883 (PMID 42692059 · 43020520 · 37229695 ·
42747817 · 40305708 · 43084787 · 36858143). Lần nào cũng cùng một thông điệp:
`RuntimeError: EndNote không nhận tệp đính kèm cho <RecordID database="1" recNum="…" />: đọc lại ''`.

**Đo (13/12/2026).** Trên bản sao `sdb.eni` chỉ đọc, cộng các lần gắn mà bác sĩ cho phép («Đã đóng, gắn lại»):
- Không bản ghi nào được cập nhật sau 12/12 12:21:59. Lần gắn toàn văn thành công cuối là 08/12. Đọc trường qua AppleScript
  vẫn đúng.
- Mã `nap_endnote_chu_de.py` không đổi từ 07/11. EndNote 22.4.1.23104 cài từ 21/10, cũng không đổi.
- Cả 7 bản ghi có thật, không ở thùng rác, chưa có tệp nào.
- 10:46:59: bác sĩ đã đóng hai cửa sổ «Libraries Preferences» và «EndNote™ Preferences». AppleScript vẫn liệt kê chúng nhưng
  `visible=false`. 10:47:14: gắn PMID 42692059 vẫn hỏng, vẫn «đọc lại ''».
- 10:47:25 (giờ khởi động tiến trình theo `ps`): EndNote khởi động lại. Phiên MỚI cũng có sẵn hai cửa sổ Preferences ẩn ấy.
- 10:48:26: gắn PMID 42692059 thành công, rồi 6/6 PMID còn lại cũng thành công. `endnote_tim` đọc lại: mỗi bản ghi có
  1 tệp, vd 9677 → `internal-pdf://4609416829/PMID-42692059.pdf`, 5883 → `internal-pdf://1093680236/PMID-36858143.pdf`.
- Lệnh ghi đi qua khoá ghi (gồm giác quan giao dịch treo BH177) rồi mới hỏng ở bước đọc lại. Vậy đây không phải trạng thái mà
  khoá ghi nhận ra được.

**Nguyên nhân gốc.**
- (a) Phía EndNote: phiên EndNote cũ rơi vào trạng thái kẹt ghi từ khoảng 12/12 12:22. Ở trạng thái đó, `set field` và
  `import` qua AppleScript chạy không lỗi nhưng không lưu gì. Đóng cửa sổ không đỡ; khởi động lại EndNote thì hết. Chưa xác
  định được điều gì làm phiên kẹt. Điều đã đo được chỉ là «khởi động lại thì chữa được».
- (b) Phía hệ, là phần sửa được: đọc lại sau khi ghi vẫn bắt được lỗi, nhưng thông báo chỉ là «đọc lại ''» trơ trọi, trái
  KN-09 «lỗi phải lộ ra». Lượt nào cũng chép PDF, ghi, đọc lại rỗng, dọn PDF rồi dừng. Không ai biết phải khởi động lại
  EndNote, và không có lệnh chạy lại cho các PMID đang chờ.

**Đính chính `2026-12-13-gan-endnote-cua-so-preferences.md` (PR #741, gộp vào master 851831b0 lúc 10:59 cùng ngày).**
- Tệp ấy quy lỗi cho hai cửa sổ Preferences, dựa trên ghi chép cũ «nhập hụt vì cửa sổ Preferences đang mở» (19/10 và
  12/12). Bản vá của nó chặn mọi lần ghi khi thấy cửa sổ mang tên ấy.
- Đo lại cho thấy hai cửa sổ ẩn này có ở MỌI phiên EndNote 2025, kể cả phiên vừa khởi động và đang ghi bình thường. Bản vá
  đó vì vậy chặn nhầm MỌI lần `--gan-kho`.
- Tự gộp đã tắt lúc 10:49, nhưng PR vẫn được gộp tay lúc 10:59. Tệp này cùng bản vá dưới đây thay nó. Tệp gốc giữ nguyên
  theo quy ước nhật ký.
- Các ghi chép 19/10 và 12/12 cũng không phân biệt được hai cửa sổ ẩn ấy với trạng thái bình thường, vì `ten_cua_so` khi đó
  liệt kê cả cửa sổ ẩn.

**Không phải nguyên nhân.**
- Loại tệp: chỉ `.pdf` đi vào đường gắn. `gan_kho` lọc `PMID-<n>_*.pdf`; `phien_uy_quyen_chrome` chỉ gọi khi có `_CHR.pdf`.
- Đường dẫn có dấu cách hay Unicode: URL gắn là `internal-pdf://<10 số>/PMID-<n>.pdf`, chỉ gồm ký tự ASCII. Cùng thư viện
  OneDrive ấy gắn thành công ngay sau khi khởi động lại.
- Thời gian chờ đọc lại: đọc lại nằm trong cùng lệnh AppleScript với lệnh ghi.
- Bản ghi đã có đính kèm: cả 7 bản ghi có 0 tệp.
- Cửa sổ Preferences: xem phần đính chính ở trên.

**Vá.** Tệp `tools/nap_endnote_chu_de.py` (chỉ đường gắn EndNote; không đụng nội dung y khoa):
- `EndNoteBoQuaGhi(RuntimeError)`: ném khi đọc lại không thấy tệp vừa ghi, ở cả `gan_tep` và `them_tep`. Thông báo nêu cách
  chữa đã đo (`CACH_CHUA_KET_GHI`: thoát hẳn EndNote bằng ⌘Q rồi mở lại). Nó chỉ kể hộp thoại ĐANG HIỆN, không kể cửa sổ thư
  viện. Kế thừa `RuntimeError`, nên mọi chỗ đang bắt lỗi ghi vẫn bắt được.
- `them_tep`: vẫn ghi trả trường cũ TRƯỚC khi báo. Tệp mới đã vào mà tệp cũ mất là lỗi khác, nên vẫn ném `RuntimeError` thường.
- `ten_cua_so`: chỉ lấy cửa sổ `visible`.
- `_gan_pdf`: dừng cả lô ở bài đầu tiên hỏng, vì lệnh sau cũng sẽ bị bỏ qua. Nó dọn PDF vừa đặt và gắn vào lỗi các PMID còn
  chờ, theo thứ tự lô.
- `main --gan-kho`: in cách chữa cùng lệnh chạy lại cho đúng các PMID còn chờ (mã 2).
- Báo cáo nhập hụt: nói «cửa sổ đang hiện» thay cho «đang mở», và thêm dòng «Vẫn hụt ⇒» kèm cách chữa đã đo.

**Kiểm.**
- `tools/test_endnote_gan_phien_ket_ghi_20261213.py` có 7 test, dùng `EndNoteMac` thật với `_chay` giả lập đúng hành vi đã
  đo. Có hai chốt chống bản sửa sai: phiên mới có sẵn hai cửa sổ Preferences ẩn vẫn gắn bình thường, và `ten_cua_so` chỉ lấy
  cửa sổ đang hiện.
- Trên mã master trước #741 (5df7125f): 7 đỏ (gồm test sửa ở `test_nap_endnote_chu_de_20261011`), 1 xanh. Chốt «phiên mới có sẵn cửa sổ ẩn» đỏ trên
  bản vá sai 44e03704.
- Đột biến bắt 15/15 (`python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive); khôi phục khớp băm.
- 24 tệp test EndNote (sau khi nhập master 851831b0): 566 passed, 2 skipped. `chot_hoi_quy_bai_hoc.py` 🟢 (BH165 ✓). `nguyen_tac_ket_noi.py kiem --chay`:
  24/24 ✅, 269 chốt · 297 passed. Chốt mới gắn vào ô KN-04·endnote và KN-09·endnote.

**Đã xử lý dữ liệu.** 7/7 PMID đã gắn vào thư viện thật lúc 10:48 ngày 13/12, sau khi EndNote khởi động lại; bác sĩ cho phép.

**Bẫy cho lần sau.** «Đọc lại ''» khi gắn tệp, hoặc nhập hụt toàn bộ, thì thoát hẳn EndNote (⌘Q) rồi mở lại. Đóng cửa sổ là
chưa đủ. Đừng chẩn đoán theo tên cửa sổ: «Libraries Preferences» và «EndNote™ Preferences» ẩn luôn có mặt.
