# 05/12/2026 — 16 mục vô hình với cổng liêm chính và sổ cái vì khai khoá khác trước `id` (BH187)

**Mã:** BH187 · cùng họ BH182 (mục khoá nháy vô hình), BH21/BH62 (parser là nơi lỗi an toàn ẩn), BH08 («không kiểm được» ≠ «đạt»).

## Phát hiện

Đang lấp khoảng trống K04 của trang «Dòng chảy chứng cứ» (nguồn chưa có trong sổ xác minh nguồn): sau lượt `so_xac_minh_nguon.py
--vong 3` vẫn còn 14 mục / 5 nguồn của `WebDashboard_EBM_VanDeCuThe_RoiLoanTuongTacNaoRuot_VanDong_20261129.html` vắng khỏi sổ.
Sổ gom nguồn bằng chính `split_items` của cổng. Bộ tách đó chỉ cắt mục ở `{` mà NGAY SAU là `id:`; 16/26 mục của dashboard này khai
`pmid`/`doi`/`design` TRƯỚC `id` ⇒ bị GỘP vào mục đứng trước:

- vẫn HIỆN trên trang và trong bản Word (bộ dựng Word có parser riêng);
- nhưng KHÔNG qua luật cấp mục nào của cổng (PMID có thật, DOI khớp PubMed, rút bài, `apply` trên chứng cứ yếu, toàn văn…) —
  cổng PASS 29/11 khi chỉ thấy 10 mục;
- cầu nạp sổ cái hub (`ingest_dashboard.parse_dashboard`), `build_library`, `make_derivatives` dùng CÙNG mốc ⇒ sổ cái chỉ có
  10 thẻ của chủ đề; slide/tờ dặn/kịch bản phái sinh thiếu 16 mục; sổ xác minh nguồn thiếu 5 nguồn.

Đo toàn kho bằng phép đếm cân ngoặc độc lập: 1/249 dashboard lệch (26 mục thật, bộ tách thấy 10). 248 dashboard còn lại khớp.

## Cách vá

- **Cổng (luật 2c, `verify_dashboard.py` 2 bản khớp byte):** `muc_theo_ngoac()` đếm đối tượng cấp 1 của `items[]` bằng cân ngoặc,
  bỏ qua chuỗi `'…' "…" \`…\`` và chú thích — KHÔNG dùng mốc của `split_items` (bất biến BH182 để lại nay thành luật). CHẶN CỨNG khi
  có mục không mở đầu bằng `id` (nêu đích danh; mục không có `id` ghi «mục thứ k không có id») hoặc khi bộ tách cắt ra số đoạn khác
  số mục (`{id:` lồng trong mục / trong chuỗi). Mảng chưa đóng trong khối đã lấy ⇒ cảnh báo «CHƯA ĐO ĐƯỢC», không xanh, không đỏ.
  Mục khoá nháy vẫn do 2b chặn, 2c không báo trùng. Như BH182: không dạy riêng bộ tách — buộc dữ liệu về MỘT kiểu (`id` là khoá
  ĐẦU TIÊN) mà mọi bộ parse đều đọc đúng.
- **Dạy agent:** `cap-nhat-chung-cu-y-khoa/SKILL.md` v1.64.0 (+ CHANGELOG) — «`id` là khoá ĐẦU TIÊN của mỗi mục».
- **Dữ liệu (cây OneDrive, ngoài git):** 16 mục đưa dòng `id: "ITEM-xx",` lên đầu — chỉ đổi thứ tự dòng. Kiểm trước khi ghi: đa tập
  dòng từng mục trùng; phần ngoài 16 mục giữ nguyên từng byte; node đánh giá object DATA trước/sau ⇒ JSON (khoá sắp xếp) TRÙNG;
  đếm 26 = `split_items` 26. Sao lưu `….html.bak-20261205-truoc-dua-id-len-dau`.
- **Lần đầu được kiểm:** cổng `--strict-sources --online` PASS, 0 lỗi cứng, 16 PMID khớp PubMed, 12/12 mục `apply` có bằng chứng đọc
  toàn văn; `so_xac_minh_nguon.py --quet` ⇒ 48/48 định danh có bản ghi còn hiệu lực (thêm 14), 0 tín hiệu rút bài từ các nguồn đã
  lấy được bản ghi. Bộ năm chạy lại (`--online --khong-api`) mã 0.
- **Sổ cái (Cổng B — chờ bác sĩ):** xem trước trên BẢN SAO sổ cái (`--hub` thư mục tạm, băm sổ thật trước = sau): +16 thẻ mới,
  10 trùng bỏ qua, 0 thẻ cũ bị đổi, 11 thẻ mới cùng DOI/PMID với thẻ chủ đề khác nhưng khác nội dung ⇒ không gộp.

## Kiểm hồi quy

- `tools/test_cong_muc_mo_dau_id_20261205.py` — 13 ca: CLI thật của cổng (mục gộp ở giữa / ở đầu mảng / không có id / `{id:` lồng ⇒
  dòng «✗», không phải «⚠»; ngoặc trong chuỗi + chú thích + khoá `items` lồng trong meta ⇒ không báo oan; khoá nháy ⇒ chỉ 2b; khối
  bị cắt ⇒ «⚠ CHƯA ĐO ĐƯỢC») + phép đếm đơn vị + hai bản trùng byte.
- BH187 — hành vi trên CLI thật + quét DỮ LIỆU SỐNG: phép đếm độc lập khớp bộ tách ở mọi dashboard trong kho (đỏ trước khi sửa dữ
  liệu, xanh sau).
- Đột biến 11/11 bị bắt (áp vào CẢ HAI bản cổng để chốt trùng byte không che kết quả), phục hồi xanh. `pytest tools/` 7270 đạt.

## Bẫy

- Fixture thiếu trường ⇒ cổng đã có lỗi khác ⇒ «mã thoát ≠ 0» KHÔNG chứng minh luật mới chặn: phải đọc ký hiệu «✗» của chính dòng
  luật (đột biến «hạ lỗi thành cảnh báo» sống nếu chỉ kiểm mã thoát).
- `Path.write_text(newline="\\n")` (chuỗi hai ký tự) ném lỗi SAU KHI đã mở tệp ghi ⇒ tệp bị cắt trắng; đã khôi phục từ git.

## Bài học

Bất biến BH182 viết ra từ 17/11 nhưng chưa thành chốt ⇒ cùng họ lỗi quay lại sau 18 ngày, ở một biến thể khác. Một bất biến «đáng
canh» chỉ có giá trị khi có chốt đo nó trên dữ liệu sống.
