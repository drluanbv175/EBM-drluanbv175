# 27/12/2026 — Canh OneDrive báo đỏ giả vì trừ hai mẫu đo có quyền đọc khác nhau (BH149)

**Đo được.** Hook đầu phiên báo 🔴 «log đang TĂNG NÓNG» lúc 10:15 (+192 tệp/phút) và 10:22 (+108 tệp/phút), kèm việc cho
bác sĩ làm ở OneDrive. Đếm trực tiếp thì cả thư mục nhật ký chỉ sinh 4–5 tệp trong 10 phút, tổng 504 tệp, 57 MB. Mẫu do
tác vụ nền ghi lúc 10:27:37 là 11 tệp, 0,2 MB; cùng phút đó phiên Claude đếm được 11 tệp ở `~/Library/Logs/OneDrive` và 504
tệp ở `FileProviderLogs`. Tác vụ nền thấy thư mục thứ hai nhưng không mở được.

**Quy mô.** Đọc lại nhật ký phiên bốn ngày 23–27/12: hook chạy 862 lượt thì 264 lượt báo đỏ kiểu này, trung vị +101
tệp/phút. Tính lại từ số tệp ở hai lượt đỏ liên tiếp thì tốc độ thật cao nhất là 24 tệp/phút, chưa cặp nào chạm ngưỡng 30.

**Nguyên nhân.** `dem_thu_muc` bỏ qua lỗi mở thư mục, nên mẫu của tác vụ nền thiếu cả một thư mục mà không ghi là thiếu.
`phan_loai` lấy tổng của mẫu đủ trừ tổng của mẫu thiếu. Con số khớp: 504 tệp chia cho 192 là 2,6 phút, chia cho 108 là 4,7
phút, đúng khoảng cách từ lượt nền gần nhất (chu kỳ 5 phút) tới lúc mở phiên.

**Mặt nguy hiểm hơn.** OneDrive ghi nhật ký chủ yếu ở `FileProviderLogs`: lúc 10:47 có 515 tệp, 26 tệp được ghi trong 10
phút, còn `Logs/OneDrive` giữ nguyên 11 tệp suốt buổi sáng. Vòng lặp nhật ký mà xảy ra ở đó thì tác vụ nền vẫn báo 🟢.

**Đã vá** (`tools/canh_dia_onedrive.py`).

- Mẫu ghi số đo riêng của từng thư mục. Không mở được thì ghi «không đo được» kèm tên lỗi, không ghi 0 tệp.
- Tốc độ chỉ tính trên thư mục mà cả hai lần đo cùng mở được, và lần đo trước phải đếm trọn thư mục đó.
- Mỗi thư mục giữ mốc đo trọn gần nhất (`moc_log`). Tác vụ nền ghi đè mẫu mỗi 5 phút; nếu chỉ so với mẫu liền trước thì
  phiên Claude không bao giờ còn cặp số cho `FileProviderLogs`, tức là hết đỏ giả nhưng mất luôn khả năng thấy vòng lặp thật.
- Mức mới ⚪ `THIEU`, mã thoát 3: phần đo được đều ổn nhưng còn thư mục không mở được. Tác vụ nền thông báo đúng một lần cho
  mỗi thư mục; phiên Claude chen giữa không làm nó báo lại. Chạy tay thì in thêm dòng nói tác vụ nền không canh được ở đâu.
- Nhịp nền EndNote · Obsidian (KN-07) vốn chỉ chạy khi 🟢 nay chạy cả ở mức `THIEU`. Tác vụ nền đo thiếu ở mọi lượt, nên
  giữ điều kiện cũ thì nhịp này dừng hẳn từ ngày công cụ biết nói thật.
- Mẫu cũ chưa có trường mới vẫn đọc được: không suy tốc độ log từ nó, tốc độ giảm của đĩa thì vẫn tính.

**Kiểm.** Cùng một mẫu nền thật lúc 11:02:52, cùng thời điểm 11:05: mã cũ báo 🔴 «+243 tệp/phút», mã mới im lặng; đếm tay
thì 10 phút đó chỉ có 2 tệp được ghi. `tools/test_canh_dia_onedrive.py` dựng lại đúng hai lần báo giả, vòng lặp thật ở thư mục tác
vụ nền không mở được, và thông báo một lần. BH149 thêm cặp mẫu 27/12. 23 đột biến đều bị bắt, bản đối chứng xanh; bỏ điều
kiện cùng thư mục và nuốt lỗi mở thư mục đều làm đỏ cả pytest lẫn BH149.

**Giới hạn.** Bản vá không cho tác vụ nền thêm quyền. Giữa hai phiên Claude, tốc độ nhật ký ở `FileProviderLogs` vẫn không ai
đo; lúc đó chỉ còn ngưỡng đĩa trống và tốc độ đĩa giảm. Muốn hết chỗ mù phải cấp quyền đọc cho Python chạy nền, là cài đặt
máy do bác sĩ quyết và tự làm.
