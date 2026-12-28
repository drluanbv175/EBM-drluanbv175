# 28/12/2026 — Hệ nghiên cứu có người kiểm mà không có ai vá: thêm tác vụ tuần (BH217)

**Lời bác sĩ.** Hỏi việc bảo trì và vá lỗi của hệ nghiên cứu đã vào tác vụ định kỳ chưa. Sau khi đọc gói `audit/GOI-QUYET-DINH-BAO-TRI-VA-LOI-DINH-KY_20261228.md`: «thêm
tác vụ tuần».

**Đo cùng ngày.** Phần KIỂM có đủ lịch: diễn tập đêm, cài lỗi giả và giám sát hằng tuần ở GitHub, tác vụ kiểm tháng trên máy. Phần VÁ không có lịch nào, chỉ làm khi có người
mở phiên. Năm chỗ không ai canh:

| Chỗ hở | Vì sao không lộ |
|---|---|
| GitHub tự tắt lịch của kho công khai sau 60 ngày không có hoạt động | hòm việc đọc kết quả lượt cuối; lượt cuối vẫn xanh nên im |
| Cảnh báo bảo mật của thư viện, PR nâng thư viện | chỉ thấy khi mở trang GitHub |
| Bản khoá hệ thống hết hiệu lực vì mã đổi | chỉ thấy khi có người chạy lệnh kiểm |
| Rà chuẩn quốc tế | hạn một năm, cả 121 chuẩn được rà trong 03–26/12/2026 nên cùng tới hạn trong tháng 12/2027 |
| Hồ sơ đề tài đổi mà chưa lưu vào kho riêng | phải nhớ chạy lệnh |

**Đã làm.**
- Tác vụ `bao-tri-va-loi-he-nghien-cuu-tuan`, thứ Ba 18:30 (tránh thứ Hai của gói chứng cứ và Chủ nhật của ba tác vụ tháng). Tối đa ba lỗi mỗi lượt; lỗi còn lại ghi thành dòng bàn
  giao, lượt sau đọc.
- `tools/bao_tri_he_nghien_cuu.py`: phép đo dùng chung cho tác vụ và cho mọi phiên. Không đo được thì ra ⚪ và mã 2, không bao giờ thành «sạch».
- Cảm biến `giac_quan_lich_github` trong hòm việc: lịch bị GitHub tắt hay lỡ kỳ ra việc 🤖, lịch bị tắt bằng tay ra việc 👤.
- Lệnh `xet-gop`: tác vụ chỉ tự gộp PR của chính nó khi mọi ô kiểm xanh. PR chạm cách chấm của cổng, thước đo của bản khoá, luật thường trực, hồ sơ, hay lời dặn, quyền và rào của
  chính tác vụ thì thành bản nháp chờ bác sĩ. PR bớt phép thử cũng vậy.
- Quyền: tác vụ chạy ở chế độ «auto» của ứng dụng; lệnh sửa khai ở `lenh_auto` và không bao giờ vào allow (BH173 mục 15, 16).

**Quan hệ với quyết định 23/12/2026.** Hôm đó bác sĩ cho gỡ hai tác vụ tuần `ebm-governor-nghien-cuu-tuan`, `ebm-governor-tu-thi-cong` (`2026-12-23-governor-chay-khi-co-van-de.md`).
Lời 28/12 mới hơn và nêu đích danh tác vụ tuần nên được làm theo; hai việc không trùng nhau: tác vụ mới lo lỗi MÁY, còn rà hồ sơ đề tài vẫn do Governor làm khi có vấn đề. Gói
quyết định ngày 28/12 đã không nhắc tiền lệ này; ghi lại ở đây để lần sau tra được.

**Kiểm.** Hai tệp phép thử (39 phép thử, chạy ngoại tuyến), 117 lỗi giả cài vào mã mới đều bị bắt, chốt BH217 và BH173. Lượt đo thật đầu tiên mất 54 giây và nêu đúng một lỗi có thật
(hòm việc chạy quá ngưỡng 120 giây).

**Bẫy.** Độ trễ của lịch GitHub đo từ 19/10 tới 28/12/2026 lớn nhất là 16 giờ, nên chỉ coi là lỡ kỳ khi đã qua 36 giờ. Số đo là ảnh chụp ngày 28/12/2026.

Cần bác sĩ kiểm chứng.
