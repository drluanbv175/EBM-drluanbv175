# 25/12/2026 — Hai trang vấn đề biến mất khỏi vault vì OneDrive đổi tên tệp vừa ghi

**Lời bác sĩ (25/12/2026):** «Giải quyết cho hoàn thiện».

**Chuyện gì xảy ra.** Lúc 23:16:33 một lượt ghi vault vừa ghi xong hai trang «Sốt xuất huyết Dengue ở người lớn ngoại trú» và «Sỏi thận–niệu quản ở người lớn khám
ngoại trú» thì OneDrive đổi tên cả hai thành «… .md (2026-12-25 16:16:33 +0000)». Đuôi tệp không còn là `.md` nên Obsidian không hiện, mọi liên kết tới hai trang gãy.

**Vì sao không tự hết.** Lượt ghi 23:24 thấy hai tệp vắng nhưng cố ý không tạo lại: từ 21/12/2026, tệp hệ đã sinh mà vắng thì coi là bác sĩ dời hoặc xoá. Luật đó đúng, chỉ
thiếu cách nhận ra trường hợp chính OneDrive làm tệp biến mất.

**Bằng chứng phân biệt.** Nội dung hai bản bị đổi tên trùng đúng băm mà hệ ghi lần cuối trong sổ của vault. Năm bản xung đột cũ khác trong vault thì không trùng.

**Cách làm nay** (`tools/xuat_obsidian.py::ban_onedrive_doi_ten`). Tệp hệ vắng, ngay cạnh có bản «<tên tệp> (thời điểm +0000)» mang đúng băm bản ghi cuối ⇒ tạo lại đúng tên và
nói ra trong báo cáo. Mỗi bản đổi tên chỉ làm bằng chứng một lần, nên bác sĩ xoá trang sau đó thì hệ vẫn tôn trọng. Bản đổi tên không bị xoá, không bị đổi tên.

**Kiểm.** `tools/test_obsidian_tep_vang_20261221.py` thêm 4 ca; 8 đột biến đều bị bắt; 1.274 test Obsidian xanh. Hai trang được dựng lại bằng lượt chạy `--tao-lai-tep-vang` tối cùng ngày.
