# 26/12/2026 — Skill «đã đồng bộ» nhưng bốn mắt xích vẫn phải làm tay

Bác sĩ hỏi «Các skill đã được xây dựng đồng bộ một cách tự động với hệ thống chưa», rồi «Giải quyết cho trọn vẹn và tự động cho tôi».

| Mắt xích | Đo được | Gốc | Nay |
|---|---|---|---|
| Skill trên claude.ai | Tám skill vừa lưu chỉ được tin theo sổ ghi | Máy so với bản chép `skills/synced/` dừng ở 20/12; ứng dụng Claude giữ bản chép lúc 26/12 10:46 mà không công cụ nào đọc | `tim_guong` lấy bản chép mới nhất, so từng tệp: 46 trong 49 skill khớp nội dung thật, 2 skill lưu sau lúc chép, 1 skill chỉ dành cho Claude Code |
| Agent hai repo | Chín agent mới hơn ở repo y khoa chờ người gương về gốc (PR 977) | Công cụ chỉ chép một chiều và chỉ khi có người gõ lệnh | `guong_agent_tu_dong.py`: hai chiều, mở và gộp PR ở nền |
| Tính năng mới vào skill | 17 trong 278 công cụ không tài liệu nào dạy; 4 cờ lệnh của dây chuyền chứng cứ và 1 script của skill cũng vậy | BH39, BH41 kiểm theo danh sách viết tay, thứ mới không tự vào diện | `kiem_day_he_thong.py` (BH212) tự liệt kê từ mã; 22 chỗ thiếu đã viết phần dạy |
| Máy Windows | Từ Mac không biết | Không máy nào ghi kết quả cho máy kia đọc | `trang_thai_may.py`: mỗi máy tự ghi `state/may/`, hòm việc nêu máy kia còn lệch |

Hai công cụ cũ được ghi rõ là không dùng: `batch_evidence_quality_check.py` và `process_approved_evidence.py` ghi thẳng sổ cái `EBM_MASTER.json`, không qua chuỗi băm của
Cổng B.

Giới hạn: lưu skill lên claude.ai vẫn cần bác sĩ bấm đồng ý ở hộp hỏi của ứng dụng. Agent hai bên cùng sửa thì máy không chọn thay, chỉ nêu tên. Máy Windows chỉ hiện
trạng thái sau khi mở một phiên trên máy đó.

Cần bác sĩ kiểm chứng.
