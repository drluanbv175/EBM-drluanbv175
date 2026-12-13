# 13/12/2026 — esummary một lô 534 PMID bị NCBI từ chối · sao lưu lời khai trùng tên trong cùng một giây

Hai lỗi lộ ra khi THI HÀNH việc sau PR #732 (bác sĩ: «Hoàn thiện các vấn đề còn lại để đạt chuẩn», 13/12/2026).

## 1. Lượt tìm ứng viên khoảng trống lớn thành «không hỏi được» toàn bộ

- Đo: `tim_chung_cu_khoang_trong.py --ghi --top 180` chạy tốt (200 nguồn, 119 có ứng viên). Lượt `--top 600` (534 nguồn còn lại)
  xong trong ~1 phút, mã 2, CẢ 534 nguồn `do_duoc: false` — «không hỏi được PubMed (esummary năm xuất bản)». Cùng lúc
  `medical-ebm-automation/tools/do_mang_nguon.py`: NCBI E-utilities OK 1,2 giây ⇒ không phải chặn IP.
- Nguyên nhân gốc: `thong_tin_nguon` gửi MỌI PMID trong MỘT URL esummary GET; NCBI chỉ nhận ~200 UID mỗi GET.
- Vá: chia lô ≤ 200 (`LO_ESUMMARY`), nghỉ giữa lô theo nhịp NCBI; một lô hỏng ⇒ None cho cả lượt (không trả nửa vời — nguồn
  thiếu năm sẽ bị tìm không lọc năm). Không mất dữ liệu: 200 nguồn đã tìm trước đó vẫn nguyên; 534 nguồn hỏng được tìm lại.

## 2. Sao lưu lời khai vault bị đè

- Đo: hai lệnh `obsidian_may_chu.py dat-che-do` (A rồi C, theo lựa chọn bác sĩ «Chặn cả A và C (Khuyến nghị)») cùng giây
  08:02:16 ⇒ cùng tên `.bak-20261213-080216-che-do` ⇒ bản thứ hai đè bản thứ nhất. Trạng thái trước lệnh đầu dựng lại được (chỉ
  khác hai khoá vừa thêm; đã đối chiếu), nhưng công cụ hứa «sao lưu trước khi ghi» thì không được đè.
- Vá: tên sao lưu mang khoá (`.bak-<giờ>-<khoá>-che-do`) và mở chế độ «x»; trùng ⇒ hậu tố -2, -3…

## Kiểm hồi quy

`tools/test_lo_esummary_sao_luu_20261213.py` (4 test, NCBI giả, HOME giả); đột biến 4/4 bắt (gửi một lô · lô hỏng trả nửa vời ·
tên sao lưu cũ · ghi đè khi trùng) — S1 ban đầu là đột biến tương đương, thêm assertion truy vết tên để bắt; +4 chốt KN-02/KN-04.

Cần bác sĩ kiểm chứng.
