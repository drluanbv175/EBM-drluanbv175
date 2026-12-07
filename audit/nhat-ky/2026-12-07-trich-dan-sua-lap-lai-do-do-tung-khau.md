# 07/12/2026 — Một vấn đề trích dẫn sửa đi sửa lại: mỗi lượt đo chỉ lộ MỘT việc mới

**Phát hiện:** bác sĩ hỏi (nguyên văn, 07/12/2026): «Đã xây dựng và hoàn thiện nguyên tắc sao lại để một vấn đề trích
dẫn sửa đi sửa lại nhiều lần,hãy thực hiện đúng với nguên tắc hệ thống». Đây là lần thứ hai bác sĩ hỏi đúng câu này.
Lần trước (03/12) dẫn tới bốn bước chuẩn khoá (`chuan_khoa.py`, `2026-12-03-mo-khoa-lap-chuan-khoa-bon-buoc.md`).

**Bằng chứng (đếm trên nhật ký và CAPA, 07/12):**
- Từ 18/11 có hơn 10 tệp nhật ký về toàn văn/trích dẫn của đề tài; riêng C1a: 21/11, 02/12, sáu tệp ngày 03/12,
  `2026-12-07-lan-gom-bo-sot-dinh-danh-luan-cu.md` và `2026-12-07-ban-quet-khong-lop-chu-o-ma-tran-treo-mai.md`.
- CAPA-20261203-01 (C1a G0) mở từ 03/12, 4/9 hành động khắc phục xong. G0 đứng ở «mở có kiểm soát» suốt bốn ngày.
- Riêng ngày 07/12, ba việc nối đuôi nhau lộ ra:
  - làn gom bỏ sót 8 định danh luận cứ (#663);
  - TLTK 2 là bản quét không có lớp chữ (làn OCR);
  - dòng biên nhận in «67 TLTK — có 59 … (DAT)», trộn hai tập: 67 là số mục biên nhận, 59 và DAT là của riêng TLTK,
    nên 3 luận cứ chưa có toàn văn không hiện ở đâu.

**Nguyên nhân gốc (4 tầng «tại sao»):**
1. *Vì sao sửa lặp?* Mỗi lượt sửa đóng một khoảng hở. Lượt đo sau mới lộ khoảng hở kế tiếp.
2. *Vì sao mỗi lượt chỉ lộ một khoảng hở?* Cùng một chuẩn «trích dẫn đạt» nhưng mỗi công cụ tự tính tập định danh
   và làn riêng:
   - gom: chỉ TLTK đề cương nộp, tới #663;
   - biên nhận: TLTK + bản thảo G7 + luận cứ G0–G10;
   - `danh_gia` G10-AUTO-12: chỉ TLTK của văn bản;
   - `chuan_khoa kiem`: luận cứ của MỘT khâu đang khoá;
   - `kiem_so_lieu_toan_van`: chỉ tệp có lớp chữ.

   Khi thêm luật ở cổng đo (luật toàn văn 18/11, chuẩn khoá luận cứ 03/12), làn cấp dữ liệu không được nối cùng lúc.
3. *Vì sao không bắt được sớm?*
   - `chuan_khoa kiem` chỉ chấm khâu đang khoá, nên việc của khâu sau chỉ lộ SAU khi khâu trước khoá.
   - Mục «còn làn chưa thử» không nói làn nào, nên không ai biết việc tiếp theo là gì cho tới lượt chạy sau.
4. *Vì sao quy trình không chặn?* Các phiên, kể cả phiên 07/12 này, vá từng ⚪ khi nó hiện ra, thay vì lập danh sách
   đủ việc chưa đạt của mọi khâu trước khi bắt đầu. Đây là lỗi thực thi NGUYÊN TẮC TỔNG (a), «sửa đúng khâu rồi khoá
   … trình MỘT gói», không phải thiếu nguyên tắc.

**Hiệu chỉnh tại nguồn (PR cặp 07/12):**
- Repo y khoa:
  - `chuan_khoa.py trich-dan --study <mã>`: trục trích dẫn của MỌI khâu G0…G10 trong một lượt, chỉ đọc. Đo hỏng thì
    khâu đó ⚪.
  - Mỗi mục «còn làn chưa thử» ghi đúng làn thiếu và lệnh chạy (`toan_van_trich_dan.lan_con_thieu` dùng chung phép đếm
    với `ket_luan_muc`). Mục «chưa đo» ghi lệnh đo.
  - `kiem GN` in một dòng ℹ khi khâu khác còn việc. Dòng này chỉ là thông tin, không đổi kết luận khoá GN.
- Repo gốc: `nap_endnote_de_tai._chay_bien_nhan` in hai dòng cho hai tập (TLTK · luận cứ), mỗi dòng đếm đúng tập
  của nó. Mô-đun y khoa cũ thì nói «chưa phân loại làn», không đoán.

**Phòng tái diễn:**
- 8 test mới ở repo y khoa và 3 test ở gốc. Kiểm đột biến 7/7 (y khoa) và 4/4 (gốc).
- 6 đột biến khai vào sổ định kỳ `config/dot_bien_dinh_ky.json` dưới R-26.
- Dạy `dieu-phoi-nghien-cuu`: chạy `trich-dan` trước khi sửa, làm HẾT danh sách trong một lượt, gom phần cần bác sĩ
  thành MỘT gói.

**Đánh giá lại trên dữ liệu thật C1a (07/12, chỉ đọc):** `trich-dan` cho danh sách đủ một lần.
- G0 còn 3 định danh luận cứ, cả 3 chỉ thiếu làn trình duyệt: Tạp chí Y học Cộng đồng 2026 (DOI 10.52163/yhc.v67i2.4385),
  JST Nguyễn Tất Thành 2025 (DOI 10.55401/y8fmp830), Soc Sci Med 2006 (PMID 16162387).
- G1–G10: 0 việc trích dẫn trên văn bản hiện tại.

Cùng với ô DC-SO-LIEU-TOAN-VAN (đóng bằng làn OCR) và G0-HUMAN-07 (gói ký PI), đây là toàn bộ việc còn lại để khoá
G0 v2.

**Giới hạn:** danh sách đúng cho văn bản hiện tại. Khi sinh lại khâu sau (sau khi G0 khoá) thì chạy lại `trich-dan`.
