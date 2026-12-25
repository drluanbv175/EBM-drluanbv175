# 25/12/2026 — Phép đối chiếu con số vừa gộp sáng nay vẫn cho qua số sai

**Lời bác sĩ:** «Hãy đảm bảo tất cả chứng cứ phải trung thực, có độ tin cậy cao nhất, mới nhất và được trình bày đúng chuẩn từng câu từng chữ và từng con số.»

**Chuyện gì xảy ra.** Phép đối chiếu của BH207 (PR gốc 943, gộp sáng 25/12) hỏi từng con số riêng lẻ: «24,8 có trong bài không». Hai lối cho qua sai:
nhận số làm tròn (24,8% khớp nhầm 0.25) và khớp tình cờ trong bài dài (3,1% khớp nhầm đề mục «3.1. Stroke Scales»). Phép này cũng chỉ soi câu số
liệu của sổ, không soi ô hiệu số, tiêu đề, việc cần làm và khối khuyến nghị đầu bảng.

**Số sai tìm thấy** khi mở lại bài gốc: năm nghiên cứu, chín ô, sáu bảng. Đã sửa đúng theo bài và dựng lại bộ năm; không đổi `decision`, `gradeLevel`.

| Nghiên cứu | Đã ghi | Bài gốc |
|---|---|---|
| EMPEROR-Reduced, nhóm giả dược | 24,8% | 24,7% |
| OPTIMAS, nhóm chống đông muộn; chênh lệch | 3,1%; 0,33% | 3,3%; 0,000 |
| Phân tích gộp ở người cao tuổi suy tim (PMID 42669065) | 0,80 | 0,81 |
| Tập luyện ở viêm khớp dạng thấp (PMID 39179363), đầu trên khoảng tin cậy | 1,90 | 1,91 |
| ACHIEVE-5 (PMID 42251769), hiệu số HbA1c | −1,88 (−2,13; −1,63) | −1,08 (−1,33; −0,83) |

Dòng cuối nặng nhất: mức giảm trong nhóm dùng thuốc bị ghi thành hiệu số so với giả dược.

**Cách làm nay.** So theo CỤM: hai vế «A so với B», hoặc ước lượng và hai đầu khoảng tin cậy, phải đứng cạnh nhau trong một cửa sổ hẹp của bài. Hai
đầu khoảng tin cậy liền nhau, ước lượng đứng ngay trước, xen nhiều nhất một số; số của đơn vị (1,73 m²), nhãn «95% CI» và cỡ mẫu không tính là số
xen. Không nhận số làm tròn. Kết quả của phép cũ hết hiệu lực (`PHEP_MAY = 2`). Lệnh `--moi-o` soi mọi ô của một bảng và chạy ở bước ④-septies của mỗi
lượt dựng bộ năm (chỉ cảnh báo). Câu so hai con số mà không nói số nào của nhóm nào thì phải có ô `ro` mới vào sổ.

**Đo toàn kho hiện hành (223 bảng).** 6.329 câu ở ô kết quả, 1.218 câu ở ô khác, 1.555 ô hiệu số có cấu trúc. Sau khi sửa: 357 câu ô kết quả chưa khớp cụm;
phần lớn là câu «trên 1.000 người» do máy tính từ số ca hoặc đổi thang đo, các câu còn lại đã mở nguồn đọc tay.

**Kiểm đột biến.** Lượt đầu lọt 11/44: viết thêm phép thử riêng cho từng điều kiện và bỏ hai đoạn mã thừa. Sau khi phép bóc số được sửa tiếp, lượt cuối 64/64 bị bắt.

**Bài học.** «Tìm thấy số trong bài» không chứng minh «bài nói số đó về điều này». Phép so nào cũng phải thử bằng số sai một chữ số ở cuối, và phải thử
trên bài dài. Khớp cụm vẫn không chứng minh đúng kết cục hay đúng nhóm: bước đó là lượt đọc của người.
