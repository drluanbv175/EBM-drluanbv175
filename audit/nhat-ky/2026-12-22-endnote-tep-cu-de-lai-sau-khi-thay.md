# 22/12/2026 — EndNote: tệp cũ để lại sau mỗi lần thay tài liệu chi tiết, và đuôi tên do Sync thêm

**Bối cảnh.** Bác sĩ: «Xử lí TQ-04 và TQ-10 một cách triệt để». Phần EndNote: 21 bản ghi gắn hai PDF giống hệt, 3 liên kết gãy.

**Đo được.**

| Hiện tượng | Số đo 22/12/2026 | Nguyên nhân |
|---|---|---|
| Bản ghi tổng hợp mang nhiều bản tài liệu chi tiết | 8 trong 174 bản ghi, 16 bản cũ | EndNote Sync khôi phục bản cũ và thêm đuôi `-<13 chữ số mốc thời gian>` vào tên. `_tep_cua_cong_cu` không nhận đuôi đó, coi là tệp của bác sĩ, nên mỗi lượt chỉ THÊM chứ không THAY |
| Tệp mồ côi trong `.Data/PDF` | 464 tệp, 562 MB; 349 bản là tài liệu chi tiết cũ do hệ sinh | EndNote bỏ liên kết nhưng để tệp cũ lại trên đĩa mỗi lần trường «File Attachments» đổi. Không giác quan nào đếm |

**Đã làm trên thư viện thật.** Bỏ 21 liên kết tới bản giống hệt từng byte và 3 liên kết gãy, qua khoá ghi, có sao lưu `sdb.eni` và bản
chép từng PDF, đọc lại sau mỗi bản ghi. Đo lại: 0 cụm trùng, 0 liên kết gãy. Không xoá tệp nào.

**Vá.**

- `trich_dan_tong_hop_chu_de._tep_cua_cong_cu` nhận thêm đuôi 13 chữ số của Sync; 8 bản ghi tự gọn ở lần cập nhật kế của chủ đề.
- `endnote_trung_lap.py` đếm tệp mồ côi (số tệp, dung lượng; chỉ đọc, không đổi mã thoát). Hòm việc có dòng TQ-15 khi vượt 300 MB.

**Kiểm đột biến.** Bỏ nhận đuôi Sync · nhận mọi đuôi · bỏ chuẩn hoá NFC · tính cả tệp ẩn · nuốt lỗi đọc thư mục · bỏ ngưỡng: đều đỏ đúng test.

**Ranh giới giữ nguyên.** Hệ không tự xoá tệp trong thư viện EndNote (KN-03); xoá tệp mồ côi là quyết định của bác sĩ (TQ-15).
