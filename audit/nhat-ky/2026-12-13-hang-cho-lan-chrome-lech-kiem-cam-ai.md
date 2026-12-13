# 13/12/2026 — Bảng hàng chờ làn Chrome in «✓» cho miền mà `--kiem` từ chối (AUA cấm AI)

## Hiện tượng
Đo trên phiên uỷ quyền 20261213-095203:
- `python3 tools/lan_chrome.py hang-cho` in miền `www.auajournals.org` (13 bài) với cột «phạm vi phiên» là «✓».
- `python3 tools/phien_uy_quyen_chrome.py --kiem <PMID> --url https://www.auajournals.org/...` lại TỪ CHỐI các bài này.
  Lý do: AUA có thông báo riêng cấm dùng nội dung với AI (`MIEN_CAM_AI_RIENG`).

Hệ quả: bảng dẫn agent (và bác sĩ) tới một miền mà máy không được mở.

Đo từng bài trong cùng ngày bằng `kiem()` thật: **23/56 bài lệch**.
- 13 bài là AUA (cấm AI).
- 10 bài ở `doi.org`, `www.ncbi.nlm.nih.gov`, `researchonline.lshtm.ac.uk`, `publications.goettingen-research-online.de`
  và `escholarship.org`.

## Nguyên nhân gốc
`lan_chrome.pham_vi_nhom` **chép lại một phần luật** của `kiem`, thay vì gọi chính `kiem`:
- Nó chỉ tra NXB theo DOI rồi so với `nxb_duoc_luu`.
- Nó chỉ xét luật miền cho mục TDM (Cambridge).
- Nó bỏ sót hai luật mà `kiem` áp dụng:
  1. Miền có điều khoản riêng cấm AI, xét **trước** mọi uỷ quyền. Miền AUA vẫn có cấu hình DOM «aua», vì cấu hình chỉ chứng
     nhận cấu trúc trang, không chứng nhận điều khoản.
  2. Trang bên thứ ba nằm ngoài miền đã khai của NXB (luật 06/11/2026).
- Cột của cả nhóm miền chỉ tính trên **bài đầu nhóm**, nên nhóm `doi.org` và `www.ncbi.nlm.nih.gov` (gồm DOI của nhiều NXB)
  được ghi «✓» theo bài đầu.

## Cách vá
- `phien_uy_quyen_chrome.pham_vi_trang(url, doi, …)`: phần TĨNH của `kiem`, tách nguyên văn, giữ đúng thứ tự và lời lý do cũ.
  - Không xét phiên, trần hay nhịp.
  - Trả về loại `PV_*` cùng lý do. Nhãn bảng nằm ở `NHAN_PHAM_VI`, trong đó loại cấm AI có nhãn «✗ cấm AI — bác sĩ tự đọc».
  - `kiem` gọi hàm này. Từ nay đây là MỘT nguồn sự thật.
- `lan_chrome.pham_vi_nhom` gọi `pham_vi_trang` và không còn luật riêng. Loại chưa có nhãn được in «✗ <loại>», không bao giờ «✓».
- `lan_chrome.tom_pham_vi` xét TỪNG bài và ghi `pham_vi` cho từng bài vào JSON.
  - Nhóm có kết quả lẫn được in «nhãn ×n», không bao giờ «✓» trơn.
- `lenh_hang_cho` dùng `tom_pham_vi` với cùng cấu hình làn Chrome đã nạp.
- Bảng khoảng trống theo NXB (`nhom_khoang_trong_theo_nxb`) KHÔNG đổi. Bảng này nhóm theo NXB trước khi chuyển hướng
  (URL là doi.org), nên miền thật chỉ biết khi mở bài; `--kiem` vẫn là cổng cuối.

## Kiểm
- Đo lại 13/12/2026 bằng mã mới trên dữ liệu và phiên thật: **52/52 bài khớp** giữa nhãn bảng và `kiem()`.
  - Hàng chờ còn 52 bài vì kho đã nhận thêm bài trong ngày.
  - `www.auajournals.org` 13 bài ⇒ «✗ cấm AI — bác sĩ tự đọc».
  - `doi.org` ⇒ «✗ chưa kiểm điều khoản ×2 · ✗ ngoài miền NXB ×1».
- `tools/test_lan_chrome_cam_ai_hang_cho_20261213.py`: 6 chốt (19 ca), chạy ngoại tuyến với bộ điều khoản giả.
  Bộ chốt khẳng định: với mọi loại kết quả, bảng in «✓» khi và chỉ khi `kiem` trả 0. Các chốt đã khai vào
  `sync/nguyen-tac-ket-noi.json` ô KN-02/endnote.
- Đột biến **10/10 bị bắt**: chốt đỏ đúng chỗ, phục hồi thì xanh. Các đột biến đã thử:
  - bỏ chặn cấm AI;
  - đưa `pham_vi_nhom` về luật chép;
  - chỉ xét bài đầu nhóm;
  - nhóm lẫn mà có một bài ✓ thì in ✓;
  - đổi nhãn cấm AI thành ✓;
  - `kiem` bỏ qua loại cấm AI;
  - loại lạ thành ✓;
  - đảo nhãn ngoài phạm vi / chưa kiểm;
  - không ghi `pham_vi` từng bài;
  - bỏ luật miền TDM.
- 533 test có dùng làn Chrome hoặc phiên uỷ quyền: xanh.
- `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅, 275 chốt, 316 passed.
- `khoa_nguyen_tac.py`: 8 khoá, 0 đỏ.

## Bài học
Bảng tóm tắt dẫn người dùng tới một hành động thì phải gọi CHÍNH cổng của hành động đó, cho TỪNG phần tử; không chép lại luật.
Lặp lại mẫu đã gặp ở `nhom_khoang_trong_theo_nxb`: docstring của nó nói «bảng nói ✓ thì `--kiem` cũng cho», nhưng điều đó chỉ
đúng ở mức NXB, chưa đúng ở mức trang.
