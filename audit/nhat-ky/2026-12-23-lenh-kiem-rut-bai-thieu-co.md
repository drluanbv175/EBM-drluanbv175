# 23/12/2026 — Lệnh kiểm rút bài trong tác vụ tuần thiếu cờ `--pmids`

- **Hiện tượng:** bước 4 của `sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md` và bước 2 của skill `tong-thuat-chung-cu` ghi
  `check_citation_retraction.py <PMIDs>`. Công cụ bắt buộc cờ `--pmids`/`--pmid`, nên gõ đúng nguyên văn thì argparse thoát mã 2
  và không tra bài nào.
- **Vì sao đáng sửa trước 28/12/2026:** đó là kỳ tuần đầu chạy không người; bước kiểm rút bài sẽ hỏng cho cả gói.
- **Sửa:** thêm cờ ở hai chỗ; `tools/test_lenh_kiem_rut_bai_co_co_20261223.py` quét mọi hướng dẫn agent, skill, tác vụ lịch.
- **Kiểm đột biến:** bỏ cờ ở từng tệp ⇒ test đỏ đúng tệp; phục hồi ⇒ xanh.
