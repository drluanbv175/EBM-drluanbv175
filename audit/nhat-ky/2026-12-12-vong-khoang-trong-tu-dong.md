# 12/12/2026 — Sổ vòng khoảng trống tự động: phát hiện → ứng viên → duyệt → lấp → đồng bộ (nhóm G1 · G6 · G7)

**Lời bác sĩ (nguyên văn):** «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ giữa hệ thống với
Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn
thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» (12/12/2026 08:50) · «Ghép G vào» (08:55).

## Vấn đề (đo 12/12/2026, chỉ đọc)
- Lớp khoảng trống (`obsidian_khoang_trong`) PHÂN LOẠI khoảng trống ở bản hiện hành và bộ tìm (`tim_chung_cu_khoang_trong`) gắn ứng
  viên PubMed, nhưng KHÔNG nơi nào theo dõi một khoảng trống đi tới đâu: có ứng viên chưa · bác sĩ đã duyệt thẻ tuần chưa · bản nối
  tiếp đã lấp chưa · nguồn mới đã vào EndNote/Obsidian chưa. Khoảng trống tìm mãi không ra cũng không đi tiếp đâu cả.
- Đo chạy khô trên dữ liệu thật (cờ bật tạm trong tiến trình, KHÔNG ghi vault/state): 823 khoảng trống trên 267 chủ đề qua cổng ·
  loại: bất định 402 · chưa đủ 359 · áp dụng trên chứng cứ thấp 61 · nguồn rút 2 · 🔎 phát hiện 808 · 📚 có ứng viên 15 · 0 đã
  duyệt/lấp (sổ mới, chưa có lịch sử) · 7 khoảng trống mà mục không có PMID/DOI · 0 khung PICO (mới có một lượt tìm 05/12).
- `meta.eyebrow` KHÔNG dùng được làm chuyên khoa (781/823 ghi «Cập nhật chứng cứ») ⇒ chuyên khoa lấy từ cây chuyên khoa EndNote.

## Cách làm
- `tools/vong_khoang_trong.py` (mới, hàm thuần, không mạng). Sổ `state/vong-khoang-trong.json` (ngoài git, `ebm.vong_khoang_trong/1`):
  khoá ổn định «chuỗi chủ đề (tên tệp bỏ ngày) | ITEM (`id`, thiếu ⇒ `#thứ tự`) | nguồn (PMID/DOI; không có ⇒ khoá ổn định nhóm F
  `khoa_on_dinh_kdd` khi lớp F có mặt, không ⇒ `-`)».
- Trạng thái TÍNH LẠI từ dữ liệu mỗi lượt, không ai tự khai: `phat_hien` → `co_ung_vien` (ứng viên có PMID + nhãn «✓» rút bài +
  lượt tìm hỏi được PubMed) → `da_duyet` (PMID ứng viên nằm trên thẻ tuần mà quyết định SAU CÙNG ở `state/duyet-the-tuan.jsonl` là
  `ap_dung`; thẻ → PMID đọc ở `queue/tuan-*.md`) → `da_lap` (G6: khoảng trống không còn ở bản HIỆN HÀNH đã qua cổng, và bản đó KHÁC
  bản cuối còn thấy khoảng trống mở) → `da_dong_bo` (G6: mọi nguồn «Áp dụng» của bản nối tiếp `dong_bo` trong ảnh chụp ba nơi).
- Bất đối xứng (không bao giờ «đã lấp» giả): chuỗi chủ đề không có bản qua cổng ⇒ `khong_do_duoc` ⚪ (giữ trạng thái trước); cùng bản
  mà hết phân loại ⇒ giữ trạng thái + ghi chú «không tính là lấp»; mục đổi mã ở bản mới mà cùng nguồn vẫn mở ⇒ `thay_boi`, không lấp,
  không đếm hai lần; tệp ứng viên/sổ duyệt/ảnh chụp không đọc được ⇒ ⚪ ở trường tương ứng, không nâng trạng thái.
- G7: còn trống, tìm ≥ 2 NGÀY khác nhau (PubMed hỏi được) mà 0 ứng viên ✓ ⇒ khung PICO **[DỰ THẢO]** vào
  `state/hang-cho-governor-khoang-trong.json`: `dac_trung_picos` chép PICO NGUYÊN VĂN của dashboard (+ thiết kế, + bối cảnh khi
  mục mang nhãn [CẦN…]) · `ly_do_khoang_trong` theo luật cố định (rút ⇒ `sai_lech`; chưa đủ/áp dụng yếu/bất định ⇒
  `thieu_hoac_khong_chinh_xac`, Robinson 2011 PMID 21937195) · `tong_quan_lam_nen.khong_co` nêu các ngày tìm rỗng ·
  `khong_thay_g0: true`. Kiểm khuôn bằng bộ kiểm TẤT ĐỊNH `g0_tong_hop._kiem_ly_do_robinson` của repo y khoa (cùng nguồn nhãn với
  tầng 1 của `engine_khoang_trong.py`); không có repo y khoa ⇒ ⚪ «chưa kiểm khuôn», KHÔNG «đạt». Không gọi API, không mở đề tài.
- `xuat_obsidian.py`: `chuan_bi_vong` (cờ) · `trang_vong` dựng sổ + trang `01 Chỉ mục/Vòng khoảng trống.md` theo chuyên khoa EndNote
  (`ck_theo_slug`, cùng luật nối nhóm↔chủ đề của «Bản đồ chuyên khoa EndNote») · trang đi qua bộ quét PII của nhóm C như mọi ghi chú ·
  `state/` CHỈ ghi trong lượt `--ap-dung` thật (lượt bị hạ xuống chạy khô vì không phải máy chủ ghi vault — nhóm A — không ghi) ·
  sổ/hàng chờ không đổi nội dung ⇒ không chạm tệp, giữ ngày đo cũ (KN-11) · vân tay `van_tay_vong` (sổ duyệt + gói tuần) trong
  manifest ⇒ `da_cu` báo cũ khi bác sĩ duyệt thẻ, nhịp nền B làm mới.
- `tu_de_xuat_viec.giac_quan_vong_khoang_trong` (G6): 🛎 bản nối tiếp đã lấp mà nguồn chưa đồng bộ EndNote ⇒ lệnh `nap_endnote_chu_de.py
  --file …` CHẠY KHÔ (bước ⑧ — ghi EndNote chỉ ở phiên có người, KN-08) · 👤 khung PICO [DỰ THẢO] chờ bác sĩ xem. Cờ tắt/chưa có sổ ⇒
  im lặng; sổ hỏng/cảm biến lỗi ⇒ giác quan chết ⚪ (KN-06).

## Cờ — TẮT mặc định
`EBM_VONG_KHOANG_TRONG` = `bat`/`1` · `tat`/`0`; giá trị lạ ⇒ tắt + lời báo. Vắng ⇒ khoá `"vong_khoang_trong": true` (đúng kiểu
boolean) trong `~/.ebm-obsidian-vault.json` (lượt nền launchd không thấy biến môi trường). Cờ tắt ⇒ vault, manifest, `state/` y hệt
bản không có lớp này (chốt so từng byte).

## Kiểm
- `tools/test_vong_khoang_trong_20261212.py` — 23 test (1 bỏ qua có lý do: bộ kiểm Robinson thật khi máy không có repo y khoa). Đo
  riêng trên cây chính (chỉ đọc): khung dự thảo đủ PICO ⇒ bộ kiểm Robinson thật «đạt»; khung không PICO ⇒ «chưa đạt» đúng lỗi.
- Kiểm đột biến 41/41 trên ba tệp (`vong_khoang_trong.py`, `xuat_obsidian.py`, `tu_de_xuat_viec.py`); lần đầu 40/41 — «giác quan chạy
  khi cờ tắt» lọt vì test chỉ thử cờ tắt khi CHƯA có sổ ⇒ thêm ca cờ tắt khi sổ/hàng chờ còn trên đĩa.
- 9 chốt THÊM vào sổ chốt (bánh cóc): KN-02·obsidian (3) · KN-05·obsidian (4) · KN-06·obsidian (2).

## Giới hạn nói thật
- Phần nối vào CHÍNH Research Governor ở repo y khoa (đọc hàng chờ, xếp vào lượt governor) CHƯA làm — `governor_nghien_cuu.py` không có
  hàng chờ sẵn; hàng chờ G7 hiện là tệp `state/` + dòng 👤 ở hòm việc + mục trên trang vault.
- Khoá nguồn của mục không PMID/DOI đổi từ `-` sang khoá F khi PR nhóm F gộp ⇒ bản ghi cũ thành «cùng bản hết phân loại» (giữ trạng
  thái, ghi chú), không thành «đã lấp».
- Trạng thái `da_duyet` dựa vào khuôn thẻ «**[Wnn-kk]** … PMID n» của gói tuần; thẻ không ghi PMID ⇒ không nối được (không nâng).

## Hoàn tác
`git revert <commit>`; dọn `state/vong-khoang-trong.json` + `state/hang-cho-governor-khoang-trong.json` (ngoài git) nếu đã sinh. Hoặc
chỉ tắt cờ: lượt `--ap-dung` kế tiếp gỡ trang khỏi vault theo manifest; tệp `state/` để nguyên (không ai đọc khi cờ tắt).

Cần bác sĩ kiểm chứng.
