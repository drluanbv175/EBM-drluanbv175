# 12/12/2026 — Vòng khoảng trống chạy theo lịch tháng: tìm ứng viên (G3) → hàng chờ bản nối tiếp (G5) → đề xuất watchlist (G4)

**Lời bác sĩ (nguyên văn):** «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ giữa hệ thống với
Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn
thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» (12/12/2026 08:50) · «Ghép G vào» (08:55) · sau báo cáo
A–G (mục 6 nêu G3 cần lời TQ-09): «Gộp» rồi «Sau đó hoàn thiện các vấn đè còn lại» (12/12/2026).

## Vấn đề (đo 12/12/2026, chỉ đọc)
- `tools/tim_chung_cu_khoang_trong.py --ghi` (PubMed miễn phí, rút bài chuỗi 3 tầng) chỉ chạy khi một phiên mở ra mà tệp ứng viên đã
  cũ (`tu_sua_chua` → `--phong-nen`). Không phiên ⇒ không tìm: lượt gần nhất 2026-12-05 (20 nguồn, 14 có ứng viên). Trái KN-07
  (đường làm mới phải phủ cả khoảng giữa các phiên).
- Gói duyệt tháng (bước 5, `goi-duyet-tuan-ebm` bước 1d — nhóm G2, PR #724) đọc tệp ứng viên; tìm SAU bước 5 thì ứng viên trễ một tháng.
- Hai công cụ G4 (`de_xuat_watchlist_khoang_trong.py`) và G5 (`hang_cho_ban_noi_tiep.py`, PR #725) chưa được lượt tự động nào gọi —
  rủi ro còn lại agent G4+G5 đã báo.

## Thay đổi
- `sync/scheduled-tasks/cap-nhat-thang-ebm/SKILL.md`:
  - **4c** `python3 tools/tim_chung_cu_khoang_trong.py --ghi` — trước gói duyệt; mã 2 (không hỏi được PubMed) là ⚪, KHÔNG BAO GIỜ
    «không có ứng viên».
  - **4d** `python3 tools/hang_cho_ban_noi_tiep.py --ghi` — sau 4c (đọc tệp 4c vừa ghi); ghi `state/hang-cho-ban-noi-tiep.json`;
    `tran_ngan_sach` null ⇒ KHÔNG chạy agent bản nối tiếp (TQ-08 do bác sĩ đặt), không mạng, không API.
  - **4e** `python3 tools/de_xuat_watchlist_khoang_trong.py --ghi` — chỉ khoá riêng `_de_xuat_khoang_trong` của
    `watchlist.de-xuat.json`; KHÔNG ghi `watchlist.json`; áp dụng là việc phiên có người.
  - Báo cáo bước 7 thêm (c2) và (c3). Mã khác 0 của 4c/4d/4e chỉ ghi vào báo cáo, lượt vẫn làm tiếp bước 5.
- `sync/quyen-lich-nen.json`: khai đúng BA lệnh trên trong `tac_vu.cap-nhat-thang-ebm.lenh`, cùng commit (BH173). Script đã kiểm
  JSON mới = cũ + đúng các dòng khai.
- `tools/test_lich_thang_khoang_trong_20261212.py` (4 test) + 4 chốt vào `sync/nguyen-tac-ket-noi.json` (chỉ THÊM):
  KN-05·obsidian ← thứ tự 4c→4d→4e→5 · lệnh đã khai quyền; KN-08·endnote ← lượt lịch không áp watchlist/không `--goi-api`/không
  ghi EndNote · hai công cụ G4/G5 không nhập module mạng/tiến trình con.

## Thẩm quyền
Thêm việc vào lượt lịch không người trông = cấu hình lịch nền (TQ-09). Lời duyệt: «Sau đó hoàn thiện các vấn đè còn lại», nói sau
báo cáo có dòng «G3 … cần một câu duyệt TQ-09». Lượt lịch chỉ thật sự chạy lệnh mới khi bác sĩ áp quyền máy
(`python3 tools/quyen_lich_nen.py --ap-dung` — sửa quyền của chính Claude nên máy KHÔNG tự chạy); chưa áp thì runtime giữ SKILL cũ
(BH173 điểm 9), lượt tháng không bị cắt ngang.

## Kiểm
- Test mới 4/4; bộ test lịch nền + quyền lịch + phiếu tháng: 235 passed; `ruff` sạch.
- Đột biến 7/7 bị bắt rồi phục hồi xanh: 4d dời sau bước 5 · bỏ 4e · bỏ khai hàng chờ · bỏ khai 4c · lượt lịch tự áp watchlist ·
  hàng chờ nhập `urllib` · đề xuất watchlist nhập `subprocess`.
- `nguyen_tac_ket_noi.py kiem --chay`: ✅ 24/24 · 🔴 0 · khoá v1 · 191 chốt · 216 passed.

## Bổ sung chiều 12/12 — nâng độ phủ 4c lên 180 nguồn/tháng, chạy nền
**Lời bác sĩ (nguyên văn):** «Nâng và mở PR G3» (12/12/2026), trả lời đề xuất «nâng lên 180 nguồn/tháng trên nhánh G3 rồi mở PR».
- **Đo (chỉ đọc):** 817 khoảng trống hiện hành · 721 nguồn riêng biệt · 720 nguồn chưa tìm trong 30 ngày (lượt 05/12 mới phủ 20).
  Mặc định 20 nguồn/lượt tháng ⇒ ~36 tháng mới phủ hết. Chạy thử 3 nguồn (không ghi): 45 giây ⇒ ≈ 9 giây/nguồn kể cả kiểm rút
  bài ⇒ 180 nguồn ≈ 27 phút, vượt trần 10 phút của một lệnh trong lượt lịch.
- **Quyết định máy:** 4c đổi thành `python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top 180` — phóng một lượt `--ghi` ở
  nền (cơ chế `phong_nen` có sẵn, nay nhận `top`) rồi trả ngay; in trạng thái tệp hiện có để báo cáo (c2) có số. Lượt nền tự gia
  hạn khoá sau mỗi nguồn (`_giu_khoa`) nên `--phong-nen` của phiên khác không phóng chồng dù lượt kéo dài quá `HAN_KHOA_GIAY`.
  4d/4e/bước 5 của lượt tháng dùng tệp hiện có; gói duyệt tuần (bước 1d) dùng kết quả mới trong ≤ 7 ngày. 180 nguồn ≈ 540 lời gọi
  PubMed cách 0,4 giây (dưới ngưỡng 3 lời gọi/giây của NCBI không khoá) ⇒ ~4 tháng phủ hết 720 nguồn. Đường `--phong-nen` của
  `tu_sua_chua` (20 nguồn khi cũ) giữ nguyên.
- `sync/quyen-lich-nen.json`: thay lệnh 4c đã khai bằng lệnh mới (cùng commit, BH173).
- `tools/test_tim_khoang_trong_phong_ngay_20261212.py` (6 test, không mạng, không tiến trình thật) + 6 chốt THÊM vào sổ:
  KN-05·obsidian ← SKILL/khai quyền chỉ lệnh nền · `--top` đi tới lượt con · tiến trình cha không gọi tìm/mạng; KN-07·obsidian ←
  lượt nền gia hạn khoá · không phóng chồng khi khoá còn hiệu lực; KN-09·obsidian ← phóng hỏng ⇒ ⚪ mã 2.
- **Kiểm:** test mới 6/6; 4 tệp khoảng trống 104 passed; bộ lịch nền + quyền lịch 227 passed; `ruff` sạch; đột biến **9/9** bị bắt
  rồi phục hồi xanh (bỏ `--top` · bỏ kiểm khoá · phóng hỏng trả 0 · không gia hạn khoá ×2 · không truyền top · cha gọi tìm · khai
  quyền/SKILL 4c về tiền cảnh).
- **Hoàn tác riêng phần này:** đổi lại 4c và dòng khai về `--ghi` (20 nguồn tiền cảnh); cờ `--phong-ngay` không ai gọi thì vô hại.

## Hoàn tác
Revert PR (SKILL + sổ quyền + test + 4 chốt + nhật ký này). Đã áp quyền thì chạy lại `python3 tools/quyen_lich_nen.py --ap-dung`
(gỡ quyền thừa). Tắt riêng từng bước không cần revert: `EBM_HANG_CHO_NOI_TIEP=tat`, `EBM_DE_XUAT_WATCHLIST_KHOANG_TRONG=tat`.

Cần bác sĩ kiểm chứng.
