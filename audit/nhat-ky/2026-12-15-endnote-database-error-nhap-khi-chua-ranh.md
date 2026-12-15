# 15/12/2026 — Lệnh nhập EndNote phát ra khi EndNote chưa rảnh ⇒ hộp thoại «Database error», nhập hụt

Mã BH: **BH191** (mới). Liên quan: BH190 (giác quan đọc hộp thoại «Database Is Read-Only» / «Database error»,
`2026-12-15-endnote-hop-thoai-database-read-only.md`), BH177 (giao dịch ghi EndNote treo), BH165 (đếm lại thư viện sau
lệnh nhập — nhập hụt ⇒ mã 2).

## Đo được (15/12/2026)

Đây là ảnh chụp lúc đo, không phải hiện trạng:

- Lượt nạp nối tiếp 24 chủ đề (bản nối tiếp 29 chủ đề làn Chrome) chạy `tools/nap_endnote_chu_de.py --file … --ap-dung`
  lần lượt từng chủ đề, KHÔNG chờ giữa các chủ đề.
- Trong 4 chủ đề đầu, EndNote 2025 hai lần mở hộp thoại modal «Database error. Please verify that no other user has
  this library open simultaneously with write access…» (05:38:56 và 07:51). Mỗi lần lệnh nhập hụt 0/1; bác sĩ phải tự
  bấm OK (máy không bấm thay).
- Ngay trước lần lỗi 07:51, bước tra thùng rác (`doc_thung_rac`, sqlite `mode=ro` trên `sdb.eni`) báo
  `OperationalError: database is locked`. Nghĩa là khi lệnh nhập kế tiếp phát ra, EndNote vẫn giữ khoá ghi việc của
  chủ đề trước: gắn PDF, ghi Abstract, đánh chỉ mục PDF vào `pdb.eni`.
- Phiên chính chạy lại phần còn lại bằng một vòng có bước chờ (kịch bản tạm `vong_nap_20.sh`, hàm `cho_ranh`). Điều kiện
  «rảnh»: (1) không có `sdb.nal`; (2) `sdb.eni` và `pdb.eni` có mtime cũ ≥ 45 giây; (3) mở `sdb.eni` `mode=ro`,
  timeout=0, `select count(*) from refs` không lỗi. Trần chờ 15 phút. Kết quả: 20/20 chủ đề, 24 bài, 0 lỗi; hai lần phải
  chờ 168 s và 163 s.

## Nguyên nhân gốc

- **Phía EndNote:** sau một lệnh ghi AppleScript (gắn PDF, ghi trường), EndNote còn làm việc nền một lúc sau khi lệnh đã
  trả về — nhất là đánh chỉ mục toàn văn PDF vào `pdb.eni`. Lệnh `import` gửi vào đúng lúc đó thì EndNote không ghi được
  và bật hộp thoại «Database error».
- **Phía hệ (thứ sửa được):** đường ghi chỉ có khoá ghi (`khoa_ghi_endnote.cho_phep_ghi`), đo: bác sĩ đang dùng EndNote,
  tiến trình Claude khác đang ghi, giao dịch treo ≥ 30 phút, phiên kẹt ghi/hộp thoại lỗi. Không phép đo nào hỏi «EndNote
  đã xong việc của lệnh ghi trước chưa». Trái KN-04 (chỉ ghi khi đã đo được trạng thái đích).
- **Chưa loại trừ (chưa đo):** chính phép đọc `mode=ro` của hệ (tra thùng rác, đọc nhóm) có thể tranh khoá với EndNote
  đúng lúc EndNote commit. Cổng mới đo theo thứ tự rẻ trước — `sdb.nal`, rồi mtime — và chỉ mở `sdb.eni` khi EndNote đã
  yên 45 giây, nên không thêm tranh chấp lúc EndNote đang ghi.

## Cách vá (gốc, nhánh `claude/endnote-cho-ranh-truoc-nhap-20261215`)

1. `tools/endnote_suc_khoe.py`:
   - `do_ranh(thu_vien, yen_giay, bay_gio)`: một lần đo đúng ba điều kiện trên; trả None khi rảnh, lý do khi bận.
     Thiếu `pdb.eni` không chặn (thư viện chưa có PDF). Không đo được (thiếu `sdb.eni`, lỗi sqlite khác «locked/busy») ⇒
     ném lỗi, KHÔNG BAO GIỜ coi là rảnh.
   - `cho_ranh(...)`: đo mỗi 10 giây tới khi rảnh, trả số giây đã chờ. Quá trần ⇒ `EndNoteChuaRanh` (⚪ «không đo được»,
     bỏ lượt, KHÔNG ghi). Không đo được trong lúc chờ ⇒ coi là chưa rảnh. Đồng hồ (`dong_ho`, `bay_gio`) và `ngu` tiêm
     được; tiến trình chờ in ra stderr (máy chủ MCP dùng stdout làm kênh giao thức).
   - Hằng số: `YEN_GIAY_RANH = 45`, `TRAN_CHO_NHAP = 15 phút` (≤ `HAN_KHOA` của khoá ghi, để khoá còn hiệu lực lúc nhập),
     `TRAN_CHO_GHI = 2 phút`.
2. `tools/nap_endnote_chu_de.py`:
   - Hàm mô-đun `cho_endnote_ranh(endnote, ly_do, la_nhap)`, gọi ngay SAU khoá ghi ở MỌI lệnh ghi của `EndNoteMac`.
     Là hàm mô-đun, không phải phương thức: EndNote giả của test chép/thay phương thức ghi vẫn đi qua đúng cửa này.
   - Lệnh NHẬP (`nhap` — dùng chung cho chủ đề, đề tài `nap_endnote_de_tai.py`, bản ghi tổng hợp
     `trich_dan_tong_hop_chu_de.py`): đủ ba điều kiện, trần 15 phút.
   - Lệnh ghi khác (đăng nhóm, gắn tệp, thêm tệp, ghi trường): cổng NHẸ — chỉ chờ giao dịch (`sdb.nal`) và khoá ghi đóng,
     trần 2 phút. Không đòi yên 45 giây: chuỗi nhập → nhóm → PDF → Abstract trong MỘT chủ đề đã chạy 20/20 không chờ mà
     0 lỗi; đòi yên sẽ thêm ≥ 45 giây cho MỖI tệp gắn.
   - `hien_ban_ghi` (show/highlight): không ghi cơ sở dữ liệu ⇒ không qua cổng.
   - EndNote giả (`la_backend_that` sai) không đo thư viện thật.
   - `ghi_truong` trả lý do cho từng bản ghi khi cổng bỏ lượt (giữ hợp đồng cũ).
   - `nap_nhieu`: một chủ đề quá trần ⇒ bỏ CẢ lượt — chủ đề sau không gọi ghi (đi tiếp thì mỗi chủ đề chờ thêm 15 phút vô
     ích), báo ⚪, mã thoát 2; `main` không chạy bước tóm tắt. PDF vừa đặt vào `.Data/PDF` được dọn như nhánh nhập hỏng.
3. Dạy agent: một dòng ở tầng 2 `.claude/rules/chung-cu-chi-tiet.md` (mục EndNote).
4. Sổ nguyên tắc kết nối `sync/nguyen-tac-ket-noi.json`: thêm BH191 và test mới vào ô EndNote của KN-04 và KN-09.

## Kiểm hồi quy

- `tools/test_endnote_cho_ranh_20261215.py` — 28 test hành vi, ngoại tuyến, thư viện giả là sqlite thật trong
  `tmp_path`: có `sdb.nal` ⇒ chờ; mtime `sdb.eni`/`pdb.eni` mới ⇒ chờ; `sdb.eni` bị khoá (`BEGIN EXCLUSIVE` từ kết nối
  khác) ⇒ chờ; quá trần ⇒ bỏ lượt, không gửi `import`; mọi lệnh ghi có đúng một lần cổng ngay trước nó.
- Fixture «đóng vai backend thật» của `test_endnote_ket_ghi_20261214.py` nay dựng thư viện rảnh (sdb.eni thật, mtime cũ)
  thay vì thư mục rỗng. Không assertion nào bị nới.
- Chốt **BH191** (`tools/chot_hoi_quy_bai_hoc.py`): kiểm hành vi, không khớp chuỗi — chạy chính `EndNoteMac.nhap` với
  đồng hồ giả, khoá ghi thật tắt trên thể hiện.
- Kiểm đột biến (16 đột biến: bỏ từng điều kiện, đảo so mtime, quá trần vẫn cho ghi, không đo được coi là rảnh, tắt cổng,
  nhập dùng cổng nhẹ, cổng sau `import`, gắn tệp bỏ cổng, lượt nạp không bỏ cả lượt…): chốt BH191 bắt **16/16**, pytest
  bắt 16/16; phục hồi ⇒ xanh. Chạy `python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive.
- 687 test EndNote/MCP/khoá ghi xanh; `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ô ✅, 344 chốt pytest xanh.

## Chưa đo

- Chưa chạy lệnh ghi thật nào vào thư viện của bác sĩ để thử cổng mới (luật: không thử ghi trên thư viện thật). Bằng
  chứng hiệu lực là vòng 20/20 của phiên chính, dùng đúng ba điều kiện này.
- Cổng nhẹ cho lệnh ghi khác là phòng thủ; chưa có ca lỗi đo được ở các lệnh đó.
