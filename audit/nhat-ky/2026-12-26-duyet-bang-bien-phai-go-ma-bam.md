# 26/12/2026 — Duyệt bảng bộ biến phải gõ tay mã băm, gõ xong G3 vẫn không khoá được

**Phát hiện.** Diễn tập trọn chuỗi duyệt rồi khoá trên bản chép của một hồ sơ, làm đúng từng bước tài liệu dặn. Chủ nhiệm phải mở `study_meta.json`, gõ một chuỗi hex và một mốc giờ. Gõ đúng rồi sổ khoá vẫn từ chối.

| Chỗ hỏng | Vì sao |
|---|---|
| Sửa tay tệp JSON | Chưa có lệnh nào ghi được xác nhận này |
| Phải duyệt bảng hai lần | Chữ ký công thức nằm trong bảng: duyệt bảng trước rồi duyệt công thức thì bảng đổi |
| Sổ khoá từ chối dù mọi thứ đã duyệt | Định nghĩa biến nhắc một con số mà công thức không có. Phép đối chiếu ghi «cần người xem», nhưng không có cách nào để người xem khép lại |
| Dừng giữa chừng | Để lại hồ sơ dở |

**Cách vá** ([PR y khoa 788](https://github.com/drluanbv175/medical-ebm-automation/pull/788)). `tools/bang_bien_g3.py duyet --study <mã>` in từng ô khác bản đã duyệt và việc phải làm trước; thêm `--xac-nhan` thì chủ nhiệm đọc bảng, gõ `DONG-Y` ở terminal, máy ghi xác nhận gắn dấu nội dung rồi đo lại. Còn công thức chưa duyệt thì chưa mời duyệt bảng. Điểm «cần người xem» được nêu đích danh trong bảng và khép khi chính bảng ấy được duyệt. Không gõ thì mọi tệp trở lại từng byte.

**Điều rút ra.** Trạng thái «cần người xem» mà không có chỗ cho người xem ký là một ngõ cụt. Mỗi khi thêm một trạng thái như vậy phải viết luôn cách nó khép lại, và diễn tập đến hết bước khoá.

**Kiểm hồi quy.** 23 đột biến ở sổ `config/dot_bien` của repo y khoa, đều bị bắt.

Cần bác sĩ kiểm chứng.
