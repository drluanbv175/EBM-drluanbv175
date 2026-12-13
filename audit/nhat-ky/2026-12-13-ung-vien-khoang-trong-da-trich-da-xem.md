# 13/12/2026 — Hàng chờ lấp khoảng trống trình ứng viên giả: bài đã trích trong chính dashboard, bài đã đọc kết luận lạc đề

## Hiện tượng (đo thật)
- Đọc 6 phiếu (7 ứng viên) của `hang_cho_ban_noi_tiep.py`: hầu hết là ứng viên GIẢ.
  - APAGE 2026 PMID 41057234 đã trích ở ITEM-09 (`pmid`) và ITEM-13 (`references`) của Polyp dạ dày mà vẫn được trình là ứng
    viên mới cho ITEM-05/14. Đo lại bằng mã cũ trên tệp ứng viên 13/12: còn trình 41057234 cho 4 mục của chính bản Polyp
    20261213 (bản này đã trích nó ở ITEM-05/09/13/14) và ITEM-03 Polyp tổng hợp.
  - ESO/EANS 2025 PMID 40401775 nằm trong `references` của ITEM-14…21 BenhMachMauNao mà vẫn là ứng viên cho ITEM-21.
  - 43102106 (ViemGanB — lạc đề: HCV DAA thai kỳ), 42483679 (BeoPhi ITEM-21 — không đủ: trộn T2D với béo phì, không GRADE),
    41761267 · 42100257 (CKM ITEM-18 / DTD ITEM-08 — không đổi được khoảng trống nội tại SURPASS-CVOT).
- Không chỗ nào nhớ kết luận đọc ⇒ lượt tìm sau trình lại đúng các bài đó.

## Nguyên nhân gốc
1. Bộ tìm lọc ứng viên theo NGUỒN (PMID nguồn ≠ ứng viên, năm mới hơn, chung từ chủ đề) nhưng không đối chiếu với những gì
   dashboard HIỆN HÀNH đã trích ở các mục khác — tệp ứng viên được khoá theo nguồn, không theo chủ đề.
2. Kết luận đọc của người/phiên (lạc đề, không đủ) không có nơi lưu; hàng chờ tính lại từ dữ liệu mỗi lượt nên trình lại.

## Khắc phục
- `tim_chung_cu_khoang_trong.py`: `pmid_trich_cua_muc` / `chi_muc_trich` (PMID trong `pmid`/`source`/`references`, theo mã mục),
  `gan_trich_va_khoa` (bộ nạp kho dùng chung gắn `da_trich` + `khoa_vong` vào từng khoảng trống — khoá theo
  `vong_khoang_trong.phan_muc`), MỘT luật `phan_ung_vien` (mới · đã trích · đã xem), sổ
  `state/ung-vien-khoang-trong-da-xem.json` và CLI `--da-xem <PMID…> --ket-luan lac_de|khong_du|da_trich --ly-do … [--chu-de]
  [--item | --khoa-vong] [--ghi]` (chạy thử mặc định; sổ hỏng không bao giờ bị ghi đè).
- `hang_cho_ban_noi_tiep.py`: ứng viên đã trích/đã xem không vào phiếu, liệt kê kèm nhãn ở `ung_vien_khong_trinh`; khoảng trống
  chỉ còn ứng viên như vậy không lập phiếu; `main` đọc sổ. `lan_chrome.py hang-cho --khoang-trong` đọc phiếu cùng cách.
- `vong_khoang_trong.dung_so`: trạng thái `co_ung_vien` và ngày tìm «rỗng» (G7) chỉ tính ứng viên MỚI; nhãn ở
  `ung_vien_khong_trinh`; trang vault báo ⚪ khi sổ không đọc được. `xuat_obsidian`: sổ vào đầu vào sổ vòng và vân tay.
- Bất đối xứng giữ: cờ trích chưa đo (`da_trich` None), sổ ⚪, hay một mục của khoảng trống thiếu khoá vòng ⇒ KHÔNG lọc.
  Bản cập nhật (PMID khác, `thay_ban_cu`) của bài đã trích/đã xem là bài MỚI, vẫn trình.

## Phòng tái diễn
- `tools/test_ung_vien_da_trich_da_xem_20261213.py` (22 test, ca thật làm fixture, không mạng); đột biến 28/28 bị bắt, phục hồi
  xanh. Đo lại hàng chờ thật (mã mới, chưa có sổ): 92 → 91 phiếu, 1.296 → 1.126 lượt ứng viên, 170 ứng viên đã trích không trình.
- Đọc phiếu xong mà ứng viên không dùng được ⇒ ghi sổ bằng `--da-xem … --ghi` ngay, để lượt sau không trình lại.
