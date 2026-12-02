# 02/12/2026 — Đồng bộ EndNote ↔ vault chỉ làm mới lúc mở phiên; tóm tắt tiếng Việt chưa vào hồ sơ nguồn; bản đồ thiếu đường nối

**Bác sĩ (nguyên văn, 02/12/2026):** «Tiếp tục nâng cấp và hoàn thiện,đảm sự bảo tự động đồng bộ với hệ thống và với Endnote» ·
«Bản đồ chưa thực sự tốt và không có sự kết nối giữa các vấn đề và giữa các trích dẫn;Trích dẫn áp dụng cho thực hành lâm sàng đã có
bản toàn văn tiếng việt một cách chi tiết chưa được đồng bộ đúng».

## Nguyên nhân gốc (đo trên mã sống 02/12/2026)
1. **Đồng bộ EndNote theo phiên, không theo sự kiện.** `doi_chieu_ba_noi.py` (PR #572) chỉ được làm mới bởi `tu_sua_chua` lúc MỞ PHIÊN.
   Nạp bản ghi / gắn thẻ / gắn tệp giữa một phiên dài không hiện ở đâu cho tới phiên sau; vault cũng không có chỗ nào hiện trạng thái
   EndNote (chỉ dòng lệnh + hòm việc). Trái KN-07 (≥ 1 đường làm mới KHÔNG gắn «phiên mới mở»).
2. **Bản tóm tắt tiếng Việt nằm ngoài vault.** `TomTatChungCu/_nguon/*.json` (đã qua cổng + kiểm chéo) chỉ xuất ra Word; hồ sơ nguồn
   trong Obsidian không có, nên bác sĩ thấy «chưa được đồng bộ».
3. **Bản đồ chỉ nối nhóm ↔ nhóm.** Không có đường chủ đề ↔ chủ đề trong nhóm, không có sơ đồ trích dẫn từng nhóm; hồ sơ nguồn có
   HAI khối Mermaid cùng nội dung (pytest toàn bộ bắt được ở PMID 333).

## Cách vá
- Sự kiện: nhả khoá ghi EndNote THẬT sau ≥ 1 lệnh ghi (`khoa_ghi_endnote._tha_khoa` — chỗ mọi đường ghi cùng đi qua) ⇒ phóng
  `doi_chieu_ba_noi.py --phong-nen` (chỉ ĐỌC) ⇒ ảnh chụp có NỘI DUNG mới ⇒ `xuat_obsidian.py --phong-nen`. Lượt GHI vault ở cây chính
  thấy ảnh chụp thiếu/cũ ≥ 6 giờ/lệch dữ liệu nguồn ⇒ phóng đo lại. Không lặp vô tận (vân tay nội dung bỏ giờ đo + cột Obsidian).
- Vault: trang `01 Chỉ mục/Đồng bộ ba nơi.md`, thuộc tính `dong_bo_endnote` + dòng «EndNote:» ở hồ sơ nguồn «Áp dụng», khung nhìn
  Bases «Áp dụng — chưa đồng bộ EndNote»; `da_cu` so vân tay ảnh chụp.
- Tóm tắt tiếng Việt chép NGUYÊN VĂN vào hồ sơ nguồn (`obsidian_tom_tat.py`); 🇻🇳 trên sơ đồ nhóm.
- Bản đồ v2: đường nối chủ đề ↔ chủ đề trong nhóm, sơ đồ trích dẫn từng nhóm, Mermaid hồ sơ nguồn chỉ còn hình sao «trích cùng».

## Lỗi bắt được trong lúc làm (trước khi gộp)
- `doi_chieu_ba_noi` không nạp được mà `obsidian_dong_bo` nạp được ⇒ khung nhìn Bases vẫn hiện cột `dong_bo_endnote` cho thuộc tính
  không tồn tại (kiểm đột biến lộ ra). Vá: một hàm `lop_dong_bo_bat()` cho mọi chỗ bật lớp đồng bộ.
- Ảnh chụp hỏng (hàng thiếu `trang_thai`, kiểu lạ) làm SẬP cả lượt dựng vault (`KeyError`) — trái KN-09. Vá: hàng lạ ⇒
  «khong_do_duoc», trình bày hỏng ⇒ trang ghi «HỎNG», lượt dựng vẫn xong.

## Kiểm hồi quy
`tools/test_dong_bo_ba_noi_vault_20261202.py` (chuỗi sự kiện, trang, thuộc tính, `da_cu`, ảnh chụp hỏng) ·
`tools/test_xuat_obsidian_20261201.py::test_dong_bo_ba_noi_luot_ghi_mang_van_tay_va_phong_nguoc_chi_khi_ap_dung` ·
chốt gắn vào KN-02/05/07/09 ở `sync/nguyen-tac-ket-noi.json`. Kiểm đột biến: bản đồ v2 54/54; phần đồng bộ 69/69 (lượt đầu 63/68 —
năm đột biến sống đã lấp bằng assertion chính xác hơn, hai chỗ dấu 🔴 in hai lần đã gọn về nhãn).

## Còn hở (nói thật)
Sửa TAY trong EndNote (không qua hệ) chỉ được bắt ở lần kích hoạt kế tiếp (đầu phiên / lượt làm mới vault). Đặt lịch nền hay
launchd là TQ-09 (thẩm quyền bác sĩ).
