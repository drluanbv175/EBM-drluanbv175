# 27/12/2026 — Skill và plugin tự đổi bản mà không gì đọc lời dặn mới (BH216)

**Lời bác sĩ:** gửi trang một khoá học về AI cho nghiên cứu, kèm câu «đọc liên kết trên có thể bổ sung hoàn thiện thêm cho hệ thống nghiên cứu y khoa giúp tôi».
Trang đó có một buổi nói về kiểm an toàn skill trước khi cài. Đối chiếu với hệ thì đây là chỗ thiếu thật.

**Chỗ hở:** skill là lời dặn mà mô hình làm theo; plugin còn mang lệnh tự chạy và máy chủ MCP. Kho plugin của tài khoản tự đổi phiên bản giữa phiên (đo từ 16/08),
mà nghi thức `sau_cap_nhat_plugin.py` chỉ dựng lại danh mục rồi ghi mốc. `kiem_plugin_day_du.py` đếm số skill, `check_plugin_health.py` soi đường dẫn gãy. Không gì
đọc bản mới dặn mô hình làm gì. Skill lưu trên claude.ai còn không có mốc nào.

**Đo ngày 27/12/2026 trên Mac:** 144 gói, 2.677 tệp đang nạp. Có 38 chỗ phải đọc, không chỗ nào nguy hiểm: 24 chỗ khai máy chủ MCP, 9 chỗ nhắc lệnh cài đặt trong lời hướng
dẫn, 3 câu trích để dạy cách nhận ra lời dặn giả, 1 chỗ nhắc nơi cất khoá của chính hệ, 1 mục máy chủ để trống. Cả 38 đã đọc từng chỗ và ghi vào
`sync/quet-skill-da-xem.json` kèm lý do.

**Điều đáng nhớ:** máy chủ của plugin `desktop-commander` tải bản mới nhất từ npm mỗi lần mở, không ghim phiên bản, và có quyền chạy lệnh trên máy.

**Cách vá:** `tools/quet_an_toan_skill.py`, chỉ đọc, 11 dấu hiệu.
- Trước khi cài: `--truoc-khi-cai <thư mục hoặc tệp nén>`, đọc tệp nén trong bộ nhớ, không giải nén.
- Sau khi kho đổi: bước ④ của `sau_cap_nhat_plugin.py`; còn chỗ chưa ai đọc thì không ghi mốc.
- Hằng ngày: cảm biến `giac_quan_skill_chua_doc` ở bảng việc.
- Mã của mỗi chỗ tính theo nội dung dòng, nên gói đổi phiên bản mà dòng còn y nguyên thì không báo lại; dòng đổi chữ thì báo.
- Chỗ 🔴 chỉ bỏ qua khi có nguyên văn lời bác sĩ.

**Giới hạn:** quét theo mẫu chữ nên không bắt được mọi cách giấu. «Không có chỗ mới» không có nghĩa là skill an toàn.

**Kiểm hồi quy:** `tools/test_quet_an_toan_skill_20261227.py`; đột biến trên từng dấu hiệu, sổ đã xem, nghi thức và cảm biến; chốt BH216.
