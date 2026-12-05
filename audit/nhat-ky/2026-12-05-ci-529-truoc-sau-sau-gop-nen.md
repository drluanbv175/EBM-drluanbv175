# 05/12/2026 — CI #529: kịch bản trước–sau trượt sau khi gộp nền (STROBE 1a và G6-AUTO-15 không nhận họ «paired»)

**Phát hiện:** 05/12/2026, lượt CI của PR y khoa #529 (M7 bước 3, `cohort_truoc_sau` trọn vòng) sau khi gộp nhánh
chính đã có #525–#527: `kiem_gia_lap_16` báo G10 BLOCKED (G10-AUTO-02B/04/09/10) và «bản thảo thiếu mục chuẩn báo cáo:
STROBE 2007 1a».

**Nguyên nhân gốc (hai lỗi độc lập):**
1. `THIET_KE_QS` của `tools/tieu_chi_ban_thao.py` chỉ nhận tên ba thiết kế quan sát cổ điển và ITS — bản thảo ghi đúng
   «nghiên cứu trước–sau không nhóm chứng» ở tiêu đề và tóm tắt nhưng K18 vẫn báo STROBE 1a «thiếu».
2. G6-AUTO-15 (giả định mô hình chính, PR #526) vào nền SAU khi có họ «paired»; `gia_dinh_mo_hinh.chan_doan` không có
   nhánh cho phân tích chính trước–sau ⇒ «không nhận ra họ mô hình» ⇒ chưa đo được mãi ⇒ G6 DRAFT ⇒ G7–G10 bị chặn
   theo thứ tự (lỗi STROBE 1a che lỗi này ở lượt CI đầu). Đo trên bản sao giả lập: chấm lại G6 chỉ còn G6-AUTO-15 ◌.

**Cách vá (repo y khoa):**
- STROBE 1a nhận tên thiết kế «nghiên cứu/thiết kế trước–sau», «before-after study/design», «pre-post study/design»;
  lời mô tả «trước và sau …» vẫn không phải tên thiết kế.
- G6-AUTO-15 họ «paired»: nhị phân ⇒ McNemar không có mô hình hồi quy, xấp xỉ tiệm cận đối chiếu bằng mid-p bộ máy luôn
  tính (Fagerland 2013, PMID 23848987 — mid-p không vượt mức danh nghĩa trong 9595 kịch bản); 0 cặp bất tương hợp ⇒
  chưa đo. Liên tục ⇒ `truoc_sau` ghi `chuan_hieu` (Shapiro–Wilk n < 50 / D'Agostino–Pearson n ≥ 50 trên hiệu sau −
  trước); bác bỏ ⇒ bộ máy chưa chạy Wilcoxon dấu-hạng ⇒ chặn, không tự đổi phép kiểm.

**Kiểm hồi quy:** `tests/test_truoc_sau_tron_vong_20261205.py` (3 ca STROBE 1a; 7 ca G6-AUTO-15/bộ máy, 6 đỏ trên mã
cũ). Đột biến định kỳ TS-STROBE-1A-VN/EN, TS-G6A15-*, TS-BM-* trong `config/dot_bien_dinh_ky.json`.

**Bài học:** PR thêm luật cổng mới (G6-AUTO-15) và PR thêm họ/thiết kế mới chạy song song thì CI của PR gộp sau là nơi
duy nhất thấy chỗ chạm nhau — lượt trọn vòng sau mỗi lần gộp nền là bắt buộc trước khi báo xanh.

**Dạy agent:** `phan-tich-thong-ke` (G6-AUTO-15 họ «paired»). Nguyên tắc NTC-G6-6 đã duyệt giữ nguyên văn.
