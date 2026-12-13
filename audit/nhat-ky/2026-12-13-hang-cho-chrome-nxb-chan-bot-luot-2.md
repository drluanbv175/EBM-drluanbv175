# 13/12/2026 — Hàng chờ làn Chrome lượt 2: trang điều khoản chặn bot của 7 NXB đọc trên Chrome của bác sĩ

**Bối cảnh.** Tiếp `2026-12-13-hang-cho-chrome-nxb-chua-kiem-dieu-khoan.md`. Agent nền không đọc được trang điều khoản của 9 NXB
(Cloudflare/403/không phản hồi) ⇒ các bài đó vẫn «✗ chưa kiểm điều khoản».

**Đo trên Chrome của bác sĩ (13/12, 13:00–13:15; bác sĩ tự qua ô Cloudflare của jospt.org và thejns.org).**
- JOSPT (`10.2519/`) — Terms of Use: chỉ dùng cá nhân phi thương mại, không điều về TDM/AI ⇒ xử như cấm.
- J Clin Psychiatry (`10.4088/`, Physicians Postgraduate Press) — cấm sao chép, truyền dưới mọi hình thức ⇒ cấm.
- Hội Y học Trung Hoa (`10.3760/`, yiigle.com) — 法律声明: cấm đăng lại/trích biên khi chưa được phép ⇒ cấm.
- JNS (`10.3171/`, AANS) — cấm sao chép; «No Generative AI Training Use» ⇒ cấm. Cấm HUẤN LUYỆN, khác thông báo cấm mọi công cụ AI
  của AUA/EAU ⇒ không vào `MIEN_CAM_AI_RIENG`.
- J Peking Univ Health Sci (`10.19723/`) — dòng bản quyền trên bài «All rights reserved»; trang chủ/chndoi.org không phản hồi khi
  VPN bật ⇒ «cấm», CHƯA khai miền (chỉ khớp DOI).
- Pain Physician (painphysicianjournal.com) — CC BY-NC; JCPSP (jcpsp.pk) — CC BY-NC-ND 4.0 ⇒ bảng giấy phép mở cấp NXB.
- De Gruyter — điều khoản 7.6.12 cho TDM phi thương mại theo § 44b UrhG (cùng loại Cambridge) nhưng test
  `test_cambridge_ngoai_bang_cam_de_gruyter_ngoai_moi_bang` cố ý giữ De Gruyter NGOÀI mọi bảng (quyết định 12/11/2026 chỉ cho
  Cambridge) ⇒ không thêm; cần lời bác sĩ như với Cambridge.
- Ontario HTA (34055111, «© Queen's Printer for Ontario», không DOI) và RJIM (Sciendo, giấy phép CC từng bài nhưng sciendo.com
  trả 403 cho máy) chưa có đường vào bảng.

**Sửa.** 5 mục «cấm» + 2 mục giấy phép mở + doctrine §2septies; test `tools/test_dieu_khoan_nxb_luot2_20261213.py` (đột biến 5/5).
