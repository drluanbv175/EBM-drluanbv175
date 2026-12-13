# 13/12/2026 — Hàng chờ bản nối tiếp tụt 579 → 0: tra rút bài một lô quá trần, nhãn «chưa kiểm» không bao giờ tra lại

## Hiện tượng (đo thật)
- Lượt `tim_chung_cu_khoang_trong.py --lam-lai --ghi` (PID 13260, xong 14:06) ghi 734 nguồn · 1.730 ứng viên (1.704 có DOI).
- 1.724/1.730 ứng viên mang «⚠️ chưa kiểm rút bài» (chỉ 6 «✓») ⇒ `hang_cho_ban_noi_tiep.py --ghi` ra **0 phiếu** («chưa rõ
  rút bài 1258»), hàng chờ làn Chrome cho khoảng trống (`lan_chrome.py hang-cho --khoang-trong`) = 0, trước đó 579.

## Nguyên nhân gốc
1. `dat_canh_chung_cu_moi._tra_rut_bai` gọi CLI `check_citation_retraction.py` MỘT lần cho mọi PMID, trần 240 giây. Đo cùng
   ngày: chạy trọn 1.594 PMID mất **704 giây** (1.592 ok · 1 rút · 1 quan ngại) — Europe PMC qua VPN nhiều lần «Read timed out
   (30 s)». Quá trần ⇒ `TimeoutExpired` ⇒ mọi PMID giữ «chưa kiểm». 30 PMID chạy 1,9 giây — lỗi chỉ lộ khi lượt lớn.
2. `tim_chung_cu_khoang_trong.gan_rut_bai` chỉ tra ứng viên CHƯA có nhãn; «chưa kiểm» bị coi là đã có nhãn ⇒ không lượt nào
   tra lại. `main` chỉ gắn nhãn cho bản ghi MỚI; lượt không còn nguồn để tìm thì thoát sớm, không tra gì.

## Khắc phục
- `_tra_rut_bai` theo lô `LO_RUT_BAI = 50`, trần `TRAN_GIAY_LO_RUT = 240` giây MỖI lô; hai lô liền nhau không ra phán quyết nào
  (`DUNG_SAU_LO_HONG = 2`) thì dừng — phần còn lại giữ «chưa kiểm» cho lượt sau, không treo hàng giờ khi nguồn sập.
- `gan_rut_bai` tra cả nhãn «⚠️ chưa kiểm…»; nhãn ✓/🔴 giữ nguyên. Lượt `--ghi` tra lại mọi «chưa kiểm» của tệp sau khi gộp.
- `--kiem-rut [--ghi]`: chỉ tra lại rút bài cho tệp đã có, không tìm lại PubMed, GIỮ `do_luc` (đổi ngày tìm khi không tìm sẽ che
  tín hiệu «cũ»), ghi `rut_tra_lai_luc`; dùng chung khoá với lượt nền (không ghi chồng).
- `tinh_trang`/`--kiem` báo «cũ ⇒ tra lại rút bài» khi còn ứng viên «chưa kiểm» ⇒ `--phong-nen` tự phóng lượt nền tra lại.
- `hang_cho_ban_noi_tiep.py` in lệnh sửa khi còn «chưa rõ rút bài».

## Phòng tái diễn
- `tools/test_rut_bai_chia_lo_khoang_trong_20261213.py` (18 test, không mạng); đột biến 17/17 bị bắt, phục hồi xanh.
- Nguyên tắc giữ: KHÔNG BIẾT không bao giờ thành ok — lô hỏng ⇒ «chưa kiểm», không phải «✓».
