# 13/12/2026 — Gắn toàn văn từ kho vào EndNote hỏng 7/7 lần: cửa sổ Preferences làm EndNote bỏ qua lệnh ghi

**Hiện tượng.** Làn Chrome lưu đủ toàn văn vào kho `EBM-Dashboards/toan_van_oa/PMID-<n>_CHR.html|pdf`, nhưng bước gắn vào
EndNote (`phien_uy_quyen_chrome --nhan` → `nap_endnote_chu_de.py --gan-kho` → `EndNoteMac.gan_tep`) hỏng ở cả 7 lần trong
khoảng 10:07–10:32 giờ Việt Nam ngày 13/12/2026: recNum 9677 · 9662 · 9664 · 9728 · 9669 · 9661 · 5883 (PMID 42692059 ·
43020520 · 37229695 · 42747817 · 40305708 · 43084787 · 36858143). Thông điệp lỗi giống hệt nhau:
`RuntimeError: EndNote không nhận tệp đính kèm cho <RecordID database="1" recNum="…" />: đọc lại ''`.

**Đo (13/12/2026, chỉ đọc).**
- Lần gắn thành công cuối là 08/12/2026. Ngày 13/12 không có lần gắn nào thành công.
- `tools/nap_endnote_chu_de.py` không đổi từ 07/11/2026. EndNote 22.4.1.23104 cài từ 21/10/2026, cũng không đổi.
- Sáu bản ghi tra được đều có thật, không ở thùng rác, chưa có tệp (`endnote_tim`). Đọc trường (Title, File Attachments)
  qua AppleScript vẫn chạy.
- Lúc đo, EndNote đang mở `My EndNote Library.enl` cùng hai cửa sổ **«Libraries Preferences»** và **«EndNote™ Preferences»**.
- `sdb.eni` không có lần ghi nào sau 12/12 19:33. Lần nhập OSA lúc 12/12 11:56 thì thành công.
- Bộ nhớ ngày 12/12 ghi «EndNote NHẬP HỤT 24/24 vì cửa sổ Preferences của EndNote đang mở». `tra_ban_ghi_sau_nhap` đã đo
  hiện tượng này với `import` từ 19/10/2026.

**Nguyên nhân gốc.**
- (a) Phía EndNote: khi cửa sổ cài đặt mở, EndNote bỏ qua mọi lệnh ghi AppleScript mà không báo lỗi. Với `import`, hiện
  tượng đã đo hai lần (19/10 và 12/12). Với `set field "File Attachments"`, kết luận suy từ cùng điều kiện: đọc lại ra rỗng.
  Phiên này không đo đối chứng bằng cách ghi thật, vì ràng buộc cấm ghi thử vào thư viện thật và cấm đóng cửa sổ của
  bác sĩ.
- (b) Phía hệ, là phần sửa được: đường gắn không đo trạng thái cửa sổ trước khi ghi, trái KN-04 «chỉ ghi khi đã đo được
  trạng thái đích». Vì thế lượt nào cũng chép PDF vào `.Data/PDF`, ghi, đọc lại rỗng, xoá PDF, rồi ném một `RuntimeError`
  không nêu nguyên nhân, trái KN-09 «lỗi phải lộ ra». Người chạy không biết phải đóng cửa sổ nào, và lượt sau lặp y hệt.
  Chẩn đoán cửa sổ đã có cho đường nhập (19/10) nhưng chưa có cho đường gắn tệp.

**Không phải nguyên nhân.**
- Loại tệp: chỉ `.pdf` đi vào đường gắn (`gan_kho` lọc `PMID-<n>_*.pdf`; `phien_uy_quyen_chrome` chỉ gọi khi có `_CHR.pdf`).
- Đường dẫn có dấu cách hay Unicode: URL gắn là `internal-pdf://<10 số>/PMID-<n>.pdf`, chỉ gồm ký tự ASCII. Cùng thư viện
  OneDrive ấy đã gắn thành công hàng trăm lần trước 08/12.
- Thời gian chờ đọc lại: đọc lại nằm trong cùng lệnh AppleScript, và ngày 08/12 vẫn chạy.
- Bản ghi đã có đính kèm: 0 tệp. Trường hợp có tệp thì `xet_toan_van` đã bỏ qua từ trước.

**Vá.** Tệp `tools/nap_endnote_chu_de.py`:
- `la_cua_so_chan_ghi`, `EndNoteMac.cua_so_chan_ghi()`: chỉ đọc; cửa sổ thư viện `.enl/.enlp/.enlx` không tính. Không đọc
  được danh sách cửa sổ thì trả [] (không kết luận).
- `gan_kho` đo cửa sổ trước khi chép hay ghi. Có cửa sổ chặn thì ném `CuaSoChanGhi` (mang tên cửa sổ và PMID còn chờ), không
  chép, không ghi. Chạy khô thì báo `cua_so_chan_ghi`.
- `gan_tep` / `them_tep`: khi đọc lại hỏng thì chẩn đoán cửa sổ. Có cửa sổ chặn thì ném `CuaSoChanGhi`; không có thì ném lỗi
  kèm danh sách cửa sổ đang mở. `them_tep` vẫn ghi trả trường cũ.
- `main --gan-kho` in tên cửa sổ cần đóng và lệnh chạy lại cho đúng các PMID đang chờ (mã 2).

**Kiểm.**
- `tools/test_endnote_gan_cua_so_chan_ghi_20261213.py` có 9 test. Trước khi vá: 7 đỏ, và test CLI tái hiện nguyên văn lỗi
  ngày 13/12. Sau khi vá: 9 xanh.
- Đột biến bắt 11/11 (`python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive); khôi phục khớp băm.
- Chốt gắn vào ô KN-04·endnote và KN-09·endnote (`sync/nguyen-tac-ket-noi.json`).

**Việc còn lại.** Đóng hai cửa sổ Preferences trong EndNote, rồi chạy
`python3 tools/nap_endnote_chu_de.py --gan-kho --pmid 42692059 43020520 37229695 42747817 40305708 43084787 36858143 --ap-dung`
(chạy `--gan-kho --ap-dung` không kèm `--pmid` thì quét cả kho).
Đường nhập (`nhap`), đăng nhóm (`dang_vao_nhom`) và ghi trường (`ghi_truong`) chưa đo cửa sổ trước khi ghi. Đường nhập đã
có chẩn đoán sau khi nhập hụt; các đường còn lại vẫn gác bằng đọc lại hoặc đếm lại sdb.eni.
