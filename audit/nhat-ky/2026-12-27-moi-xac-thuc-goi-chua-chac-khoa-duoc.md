# 27/12/2026 — Nút xác thực có thể mời bác sĩ một gói mà bước khoá ngay sau đó từ chối

**Vì sao lộ ra.** Giao việc thật cho điều phối tổng trên đề tài giả lập, agent kiểm độc lập thấy hai công cụ nói ngược nhau: `goi_xac_thuc.py` báo G0 có
chín mục «sẵn sàng xác thực», `chuan_khoa.py kiem --truoc-ky` báo G0 chưa đo đủ để khoá.

**Nguyên nhân.** Luật R-26 «gói ký chỉ trình khi chuẩn khoá đạt» chỉ có Governor đo. Hai cửa mời người xác thực là `goi_xac_thuc.py` và nút «Xac Thuc Thong
Qua» không đo. Bác sĩ có thể đọc, gõ đồng ý, rồi máy từ chối khoá ngay sau đó, và phải xác thực lại sau khi hệ sửa xong: đúng điều bác sĩ đã dặn tránh
(«ký là khi hệ thống phải hoàn thiện tất cả vấn đề»).

**Sửa tại nguồn.**
- Nút xác thực làm thử trọn gói trên bản sao hồ sơ, theo đúng thứ tự, rồi chạy đúng bước khoá sổ ở chế độ không ghi. Cổng nào bị từ chối, hoặc không bị từ
  chối mà cũng không khoá, thì gói không được trình: đó là việc của hệ, kèm lý do. Cổng ký sổ cái và hồ sơ nộp Hội đồng thì đo chuẩn khoá như một gói
  sắp trình. Không thử được ⇒ «không đo được», không phải «khoá được».
- `goi_xac_thuc.py` đo thêm chuẩn khoá trước khi báo sẵn sàng. G0, G1 chưa chốt lần nào thì dẫn tới phiếu đề xuất, không trình rời từng mục.
- Chốt câu hỏi lần đầu không đòi chuẩn khoá: bác sĩ quyết đề tài trước, hệ mới bỏ công lấy toàn văn và lập bản ghi nguồn. Đó chưa phải là khoá cổng.

**Đo trên bản sao hồ sơ hai đề tài thật.** Cả hai gói hiện hành đều khoá được sau khi xác thực, hồ sơ gốc không đổi. Đổi lại, xem một gói nay mất từ nửa phút tới gần hai phút.

**Kiểm hồi quy.** `tools/test_ky_mot_lan_20261227.py` ở kho gốc, `tests/test_goi_xac_thuc_tieu_chi_nguoi_20261215.py` ở kho y khoa. Mọi đột biến đều bị bắt.
