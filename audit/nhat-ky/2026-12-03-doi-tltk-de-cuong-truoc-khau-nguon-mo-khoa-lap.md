# 03/12/2026 — Đổi TLTK đề cương nộp trước khâu nguồn ⇒ G0/G1/G3 phải mở khoá lặp lại (CAPA-20261203-01 C1a)

**Bối cảnh.** Bác sĩ không đăng nhập được các nhà xuất bản, nên dặn tìm nguồn thay đủ chuẩn. PR y khoa #490 đã thay
11 TLTK không lấy được toàn văn trong `DE_CUONG_NOP_HOI_DONG_<C1a>.md`. Sau khi gộp, trục `trich_dan_tong_quan` lên
🟡 vì ba khâu ĐÃ KHOÁ vẫn dẫn nguồn đã bỏ:
- G0 `tong_hop`: Thach 2023, PMID 34445940;
- G1 A2 và `gate_params.G1`: cũng PMID 34445940;
- G3 `*_source`: Campbell 2005 (PMID 16279131) và Eldridge 2006 (doi:10.1093/ije/dyl129).

Bác sĩ duyệt phương án A: «Gộp G0 vào cùng CAPA». Bác sĩ cũng yêu cầu xem lại «cách chốt có đúng, điều phối đã thực
hiện đúng vai trò của mình».

**Đo (03/12/2026).**
- Cơ chế khoá, CAPA và dấu vân tay xác nhận chạy đúng.
- Lịch sử xác nhận người cho thấy đã ghi lại nhiều lần: G0 6 lần, G1 5 lần, G3 3 lần, G4 4 lần.

**Nguyên nhân gốc (3 tầng).**
1. Trực tiếp: đề cương nộp đổi TLTK trước, khâu nguồn đổi sau — thứ tự ngược NGUYÊN TẮC TỔNG (sửa tại nguồn → khoá → mới
   sinh lại khâu sau). Điều phối ngày 03/12 chưa đúng vai: đã sửa văn bản khâu cuối trước khâu cần hoàn thiện.
2. Hệ thống: chuẩn trích dẫn (toàn văn, rút bài) chỉ được áp ở khâu cuối (G10-AUTO-12, `trich_dan_tong_quan`), không
   áp ở khâu nơi nguồn đi vào (G0/G1/G3/G4). Vì vậy mỗi lần đổi danh mục ở khâu cuối lại kéo các khâu đã khoá mở ra.
3. Phòng vệ: `so_khoa.py du-bao` chỉ bắt thay đổi chạm trực tiếp tệp hoặc `gate_params` của khâu khoá. Nó không bắt
   thay đổi ở khâu sau làm khâu đã khoá trở nên sai luận cứ (nguồn bị loại mà khâu khoá vẫn dẫn).

**Khắc phục.** Các thay đổi dưới đây nằm trong PR y khoa cùng ngày.
- Thi công đúng thứ tự trong CAPA-20261203-01: mở G0/G1/G3 → sửa tại nguồn → chạy quality gate → sinh lại G2/G3/G4 theo
  thứ tự để giữ độ tươi.
- SAP sửa nháp: Rutterford 2015 · Goldsmith 2018 · Tingley 2014 · Smith & VanderWeele 2019, kèm ghi chú polr/bootstrap.
- Sinh lại G10; neo lại đặc tả G6.

**Phòng tái diễn.**
- Chốt mới trong `so_khoa.py du-bao --staged|--so-voi` (pre-commit) so mục TLTK đề cương nộp trước/sau. Nguồn bị bỏ mà
  văn bản luận cứ của khâu ĐANG KHOÁ còn dẫn ⇒ 🔴 và mã 1. Văn bản luận cứ gồm:
  - G0 `tong_hop` (không tính vết sàng lọc);
  - tệp khâu trong `danh_muc_trich_dan.VAN_BAN_CONG_TRICH`;
  - chuỗi trong `gate_params.GN`.

  Khâu đang mở bởi CAPA ⇒ 🟡.
- Dạy agent `dieu-phoi-nghien-cuu` (PR này + bản sao y khoa) hai luật:
  - nguồn đi vào ở khâu nào thì chuẩn trích dẫn áp ở khâu đó;
  - bỏ nguồn khỏi TLTK ⇒ sửa khâu nguồn trước.

**Kiểm hồi quy.**
- `tests/test_so_khoa_bo_nguon_tltk_20261203.py` (repo y khoa): 10 test.
- Kiểm đột biến: 8/8 đột biến bị bắt, phục hồi xanh.
- Phát lại sự cố thật (#490, sổ khoá trước CAPA): 🔴 G0 (34445940) · G1 (34445940) · G3 (10.1093/ije/dyl129, 16279131).
