# 23/12/2026 — Research Governor chạy khi có vấn đề, bỏ hai tác vụ Chủ nhật

**Lời bác sĩ (23/12/2026).** «hai tác vụ Research Governor có cần thiết nữa không,tôi thấy không cần thiết nên gỡ;Research Governor đã được
xây dựng để giải quyết vấn đề nên khi có vấn đề phải thực hiện các bước xác thực và sau đó đưa khuyến nghị tôi xác thực.»

**Đo được.** Hai tác vụ `ebm-governor-nghien-cuu-tuan` và `ebm-governor-tu-thi-cong` không còn trong app nhưng sổ kỳ vọng vẫn khai. Ba kỳ
tuần: một đúng hẹn, hai không trọn. Vòng tự thi công chạy hai lượt (16/12, 21/12), cả hai mã 0. Lệnh rà là Python chỉ đọc, 21 giây đến 5,5
phút, không cần phiên Claude; hòm việc đã biết khi hồ sơ đề tài đổi sau lượt rà nhưng chỉ in ⚪, không ai rà lại.

**Đã làm.**
- `tools/governor_khi_co_van_de.py`: có dấu hiệu ở hồ sơ đề tài (hoặc lượt rà vắng, hỏng, quá hạn) thì rà ở nền rồi làm mới hòm việc. Hòm việc
  phóng công cụ này sau mỗi lần sinh bảng; có khoá, giờ nghỉ 180 phút và công tắc `EBM_KHONG_TU_RA_GOVERNOR=1`.
- Hiến chương (repo y khoa): `nhip.khi_co_van_de` thay `nhip.luot_tuan`; R-31, F-24, YC-26 ghi thứ tự xác thực → khuyến nghị → bác sĩ xác thực;
  R-03 thôi đòi rà mỗi 7 ngày; vòng tự thi công (R-30) chỉ chạy sau lời bác sĩ.
- Gỡ hai thư mục SKILL, mục sổ kỳ vọng và khoá quyền; tên vào `TAC_VU_LICH_DA_BO`.

**Hệ quả.** Bản tóm tắt cổng kẹt và hạn gần (`tools/tom_tat_de_tai_tuan.py`) không còn tự gửi tối Chủ nhật; chạy khi bác sĩ hỏi.

**Giới hạn.** Dấu hiệu chỉ xét khi hòm việc làm mới (lúc mở phiên hoặc kéo mã mới); máy không mở phiên nào thì không ai rà.
