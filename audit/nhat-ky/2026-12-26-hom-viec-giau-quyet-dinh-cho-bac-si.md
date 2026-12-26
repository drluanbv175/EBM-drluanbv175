# 26/12/2026 — Hòm việc dán «hệ làm» lên việc của bác sĩ, và không thấy câu hỏi đang chờ trong tệp gói

**Đo trên bảng thật 26/12/2026.**

| Thấy gì | Vì sao |
|---|---|
| «Chủ nhiệm xác nhận lại G1» của một đề tài sắp nộp Hội đồng đứng thứ 49/52, mang nhãn «[NTD-01 ngoài danh mục thẩm quyền — hệ làm]» | giác quan governor sinh dòng 👤 mà không khai mã thẩm quyền; `nguyen_tac_duyet.phan_loai` đoán theo chữ, đoán không ra thì đổi dòng thành việc của máy |
| năm quyết định đã soạn đủ gói trong `audit/`, hai câu có hạn trong một tuần, không hiện ở dòng nào | không cảm biến nào đo một câu hỏi nằm trong tệp `.md` |
| bảng mời nộp hồ sơ G2 và ký G4 của một đề tài còn điểm sửa phải quyết trước khi nộp | dòng mời ký không biết có quyết định đứng trước nó |

Dò mọi dòng 👤 viết trong bộ công cụ: 81 chỗ, 17 chỗ bị đoán nhầm như vậy. Một trong số đó là «tài liệu tham khảo của đề tài bị rút bài».

**Nguyên nhân gốc.** Hai lỗi chung một gốc: hòm việc biết việc nào của ai bằng cách đọc chữ, trong khi nơi sinh dòng đã biết chắc mà không nói ra.

**Sửa.**
- Nơi sinh dòng tự khai mã thẩm quyền. Governor suy mã từ nguồn của phép đo (tiêu chí người ở cổng cứng ⇒ TQ-02, cổng khác ⇒ TQ-01, gói đã phát hành trích bài bị rút ⇒ TQ-06, Hội đồng máy có tính phí ⇒ TQ-08); xác nhận cổng lên ưu tiên 1, bài bị rút lên 0. Một dòng ghi «của bác sĩ» mà thật ra là việc của máy (dựng lại sổ xác minh nguồn) đổi về 🤖.
- Sổ `state/quyet-dinh-cho.json` (`tools/quyet_dinh_cho.py`, ngoài git): câu hỏi, gói, khuyến nghị, hạn, cổng phải quyết trước. Mỗi đề tài một dòng, câu chặn cổng đứng trước, hạn trong 7 ngày lên ưu tiên 1.
- Đề tài còn câu phải quyết trước cổng N thì dòng mời ký cổng N trở đi đổi thành «⏳ chưa tới lượt», chốt xong tự hiện lại.

**Phòng tái diễn.** Một phép thử đọc cây cú pháp của mọi công cụ: dòng 👤 nào không khai mã mà chữ cũng không khớp danh mục thì đỏ, kèm tên tệp và số dòng. Sổ hỏng báo ⚪, không đọc thành «không còn gì chờ quyết».

**Bẫy.** Số cổng chỉ so được trong một đề tài: xếp dòng của các đề tài với nhau theo số cổng thì câu không có hạn chen lên trước câu còn năm ngày; phải xếp theo mức gấp rồi tới hạn. Dòng nào có cảm biến đo rồi mà ghi thêm vào sổ là hỏi bác sĩ hai lần.
