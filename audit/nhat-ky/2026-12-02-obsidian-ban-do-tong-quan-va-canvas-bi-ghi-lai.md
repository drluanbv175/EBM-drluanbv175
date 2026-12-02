# 02/12/2026 — Obsidian: bản đồ tổng quan (sơ đồ liên kết vấn đề ↔ trích dẫn ↔ đề tài) + canvas bị Obsidian ghi lại khi mở

**Yêu cầu (bác sĩ, nguyên văn):** «Obsidian có thể tạo sơ đồ liên kết giữa các vấn đề,giữa các trích dẫn để tôi có cái nhìn
tổng quát áp dụng cho thực hành lâm sàng và cho nghiên cứu y khoa ;Hãy giúp tôi vấn đề này một cách tốt nhất».

## Đo trước khi làm (dữ liệu thật 02/12/2026)

- Vault 117 chủ đề hiện hành · 2.550 hồ sơ nguồn; Graph view gốc của Obsidian là một «cục len» ~2.800 nút — không thấy chủ đề
  nào gần chủ đề nào, nguồn nào nối các mảng, đề tài nghiên cứu chạm tới đâu.
- Phân bố số chủ đề hiện hành cùng trích một nguồn: 1 chủ đề 2.233 nguồn · 2: 207 · 3: 41 · 4: 18 · 5: 1 · 6: 4 · 8: 2 ·
  32: 1 (AGS Beers 2023, PMID 37139824 — nguồn «nền», nối mọi thứ với mọi thứ nếu dùng để gom).
- Cờ «khác quyết định» thô bắt 78/117 chủ đề (vô nghĩa để cảnh báo); 148/177 cặp lệch là chênh nhẹ «Áp dụng ngay» ↔ «Cân nhắc».
  Đổi sang ĐỐI NGHỊCH («Áp dụng ngay» ↔ «Chưa đủ thay đổi») ⇒ 22 chủ đề.

## Đã làm

- `tools/obsidian_ban_do.py` (thuần, tất định, số nguyên): gom nhóm Clauset–Newman–Moore trên số nguồn chung (≥ 2, bỏ nguồn
  nền > 12 chủ đề) ⇒ 14 nhóm + 43 chủ đề riêng lẻ; trang `01 Chỉ mục/Bản đồ tổng quan.md` (Mermaid), `Bản đồ chủ đề.canvas`,
  `02 Nghiên cứu/Bản đồ đề tài.canvas`; mục «Chủ đề liên quan» ở mỗi chủ đề, «Thường được trích cùng» ở mỗi nguồn, thuộc tính
  `nhom_chu_de` + khung nhìn Bases «Theo nhóm chứng cứ». Nối vào `xuat_obsidian.py`; `da_cu` báo cũ khi chưa có trang bản đồ.

## Hai lỗi chỉ thấy khi mở trong Obsidian THẬT (test chuỗi không bắt được)

1. **Đường nối cắt ngang bản đồ, nhãn đè tiêu đề khung.** Xếp khung theo hàng như xếp sách: đường Nhóm 08 → Nhóm 12 chạy từ mép
   phải sang mép trái cả canvas; khe 120/150 px quá hẹp cho nhãn. Vá: xếp trên LƯỚI ô, nhóm có đường nối ở ô KỀ nhau (tham lam
   + cải thiện cục bộ có trọng số), khe 360/260. Dữ liệu thật: 8/8 đường nối kề. Quy tắc thứ tự được CHỌN bằng đo 16 tổ hợp
   (3.000 đồ thị ngẫu nhiên + 1.000 đồ thị dạng cụm thật): tổ hợp giữ lại ít cạnh không kề nhất trên dạng cụm thật (36); các tổ
   hợp khác chỉ thắng trên đồ thị ngẫu nhiên dày. Hạng «số bước vượt ô kề» trong chi phí cho kết quả y hệt ⇒ bỏ; bước «nén
   hàng/cột trống» không bao giờ đổi kết quả (0/20.000) ⇒ bỏ (bố cục pixel vốn chỉ tính cột/hàng có khung).
2. **Chỉ MỞ canvas là Obsidian ghi lại tệp** theo kiểu riêng (mỗi nút một dòng JSON gọn, thụt tab, mảng rỗng `[]`, không dòng
   trống cuối). Nội dung y hệt nhưng byte khác ⇒ băm manifest lệch ⇒ lượt sinh sau coi là «sửa tay», cất `.bak` vô ích MỖI lượt.
   Bằng chứng: chính `Ghi chú của tôi/Bản đồ của tôi.canvas` (sinh bằng `indent=2`) đã ở kiểu Obsidian. Thử có kiểm soát: tệp
   `indent` bị ghi lại khi mở; tệp đúng kiểu Obsidian giữ nguyên byte khi mở, khi thao tác phóng/thu và khi bị ghi đè lúc Obsidian
   đang mở. Vá: `json_canvas()` xuất đúng từng byte kiểu đó (chuỗi mong đợi trong test chép nguyên từ tệp Obsidian ghi).

## Kiểm hồi quy

- `tools/test_obsidian_ban_do_20261202.py` (39 test) — đột biến 44/44 bắt (35 ở module, 9 ở điểm nối `xuat_obsidian`), phục hồi
  xanh; ba đột biến lọt ở vòng đầu (L05/L07/L08) được xử lý bằng ĐO: bỏ quy tắc thừa, quy tắc có tác dụng thì thêm đồ thị nhỏ
  nhất (tìm trong 20.000 đồ thị) làm fixture. Mốc hồi quy: 300 đồ thị ngẫu nhiên ≤ 108 cạnh không kề.
- Toàn bộ test Obsidian 336 đạt; đã xem cả ba bản đồ trong Obsidian thật rồi dời thư mục thử ra khỏi vault.

## Bẫy

- Kiểm canvas phải mở trong Obsidian THẬT và so byte trước/sau — JSON hợp lệ chưa đủ.
- Ảnh chụp cửa sổ Obsidian chạy nền có thể cũ; tin lần chụp đầu sau `open -g "obsidian://open?…"`.
