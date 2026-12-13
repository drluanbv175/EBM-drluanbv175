# 13/12/2026 — Làn Chrome chạy theo NXB trước khi kết nối máy (PubMed/PMC + Unpaywall) hỏi hết hàng chờ

## Hiện tượng
Lượt «giải quyết hết hàng chờ Chrome» chiều 13/12 mở làn Chrome theo nhà xuất bản (ACP, OUP, Thieme, Cambridge, ARD…) và lưu/ghi
«không quyền» từng bài. Hàng chờ làn Chrome (`lan_chrome.py hang-cho`) có in dòng gợi ý «① gom OA trước», nhưng không ai kiểm: đo lại
cùng ngày, 8/425 PMID của hàng chờ chưa từng qua tầng PMC trong 30 ngày, và lượt Unpaywall không để lại dấu vết gì nên không thể biết
bài nào đã hỏi. Lượt gom PMC bổ sung cho 39 PMID lấy thêm được 5 toàn văn — tức là các bài đó đã có thể chiếm nhịp/trần 20 bài/miền
của làn Chrome mà không cần.

Bác sĩ nói nguyên văn: «Kết hợp làn Chrome và Pubmed,làn Chrome chỉ thực hiện khi các kết nối khác không thể có được trích dẫn và
toàn văn».

## Nguyên nhân gốc
1. Thứ tự «kết nối máy trước, làn Chrome sau» chỉ là CHỮ in ra (gợi ý trong `hang-cho`), không phải cổng ở lối vào làn Chrome.
2. Tầng Unpaywall của `gom_toan_van_dashboard.py` không ghi sổ những PMID đã hỏi mà không có bản mở (tầng PMC thì có `khong-oa.txt`)
   ⇒ không có dữ kiện để chặn.

## Hiệu chỉnh và phòng tái diễn
- `phien_uy_quyen_chrome.ket_noi_may` là MỘT nguồn luật: được vào làn chỉ khi PubMed/PMC VÀ Unpaywall đã hỏi trong 30 ngày mà không cho
  toàn văn; kho có XML PMC hoặc Unpaywall «ok» ⇒ không cần làn; kho vắng ⇒ fail-closed.
- Cổng đặt ở hai lối vào thật: `lan_chrome.py toan-van` (trước phép kiểm phiên, không in mã JS) và `phien_uy_quyen_chrome.py --kiem`
  (mã 3). `hang-cho` tách bài chưa qua kết nối máy ra dòng ① kèm lệnh gom đủ PMID; JSON giữ cả hai nhóm (cờ `san_sang_chrome`).
- `tang_unpaywall` ghi sổ `toan_van_oa/upw-da-thu.txt` — chỉ kết luận chắc; lỗi mạng không ghi; mục quá 30 ngày rơi khỏi sổ.
- Luật vào tầng 2 `.claude/rules/chung-cu-chi-tiet.md` §6.4; test `tools/test_lan_chrome_ket_noi_may_truoc_20261213.py`; kiểm đột
  biến 11/11 bị bắt, phục hồi xanh.

## Đánh giá lại sau sửa
Sau khi gộp: chạy `gom_toan_van_dashboard.py --pmid <toàn bộ hàng chờ> --unpaywall` để sổ Unpaywall có dữ kiện (trước lượt này cổng chặn
MỌI PMID — đúng chiều an toàn), rồi đo lại `lan_chrome.py hang-cho` và `--khoang-trong`.
