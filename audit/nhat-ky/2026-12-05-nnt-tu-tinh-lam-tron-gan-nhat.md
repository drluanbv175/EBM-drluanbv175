# 05/12/2026 — NNT tự tính ở lời văn (làm tròn gần nhất, bậc thang từ hiệu số thô) — luật ý nghĩa lâm sàng G6-AUTO-12 làm lộ

**Phát hiện:** khi cài Đ6 (mở rộng G6-AUTO-12, NTC-G6-5; bác sĩ duyệt phương án (b) cùng ngày) — bản diễn giải phải chép
NNT/NNH đúng số engine ghi — rà các kịch bản giả lập thấy: (1) lời văn của giả lập trọn vòng tự tính `round(1/hiệu số)`
— làm tròn GẦN NHẤT (1/0,22 = 4,5 ⇒ 4), trong khi quy ước là làm tròn LÊN (⌈4,5⌉ = 5; Laupacis 1988, PMID 3374545; Altman
1998, PMID 9804726); (2) biến thể bậc thang thừa hưởng câu «NNT khoảng {nnh}» của RCT cụm, quy đổi NNT từ hiệu số THÔ —
hiệu số bị thời gian lịch gây nhiễu; (3) RCT nhị phân ghi «(NNT)» không kèm số ⇒ không đối chiếu được với tệp kết quả.

**Nguyên nhân gốc:** engine chưa ghi NNT vào tệp kết quả nên mỗi khâu sau (giả lập, agent diễn giải) tự tính theo cách
riêng; không có điều kiện áp dụng (biến thể G1, giả thuyết so với biên) nên NNT được quy đổi cả ở thiết kế mà so sánh thô
hai nhóm không đúng phương pháp. Bộ dò thử nghiệm đầu tiên của luật cũng có hai lỗ: cửa sổ ký tự tự do đọc «(NNT) | G6» của
ô bảng kế bên thành «NNT 6», và dung sai ±0,5 của số không lẻ nhận «NNT 4» cho 1/hiệu số = 4,5 — đúng lỗi cần chặn.

**Cách vá:** engine (`run_stats_analysis.them_nnt`) ghi `nnt` = ⌈1/|hiệu số|⌉, `nnt_chinh_xac` (4 lẻ), `nnt_ci_95`
(nghịch đảo hai cận, ưu tiên hiệu số theo cụm), chỉ cho rct/cohort song song chuẩn, giả thuyết vượt trội; KTC chứa 0 ⇒
`nnt_ghi_chu` (dạng «NNTB → vô cực → NNTH» vẫn được phép). Giả lập và agent chép số engine; bậc thang ghi «không quy đổi
NNT». Bộ dò chỉ nhận số NGAY sau «NNT/NNH»; số nguyên phải đúng bằng `nnt`.

**Kiểm hồi quy:** `tests/test_g6_auto_12_y_nghia_lam_sang_20261205.py` (repo y khoa) + đột biến; CI giả lập trọn vòng.

**Bài học:** một con số lâm sàng mà nhiều khâu cùng cần phải được ENGINE tính và ghi vào tệp kết quả một lần, kèm điều
kiện áp dụng — để khâu sau chép, không tự tính lại; bộ dò văn bản phải chịu được ô bảng kế bên và cách viết số nguyên.
