# 02/12/2026 — Đề xuất watchlist từ thư mục EndNote: phần máy đã soạn bị phiếu tháng xoá, và không có lệnh ghi cho quyết định của bác sĩ

**Sự cố.** Sau khi #578 chuyển dòng «2 thư mục chưa có watchlist» thành việc 🤖 (NTD-02), agent làm phần của máy cho hai
đề xuất (GanMatTuy, RoiLoanTuongTacNaoRuot): soạn truy vấn 4 tầng theo đúng khuôn bộ lọc của các mục watchlist hiện có,
đo sản lượng 90 ngày bằng `tools/kiem_san_luong_giam_sat.py --watchlist <bản nháp>`, đo độ phủ PMID của dashboard. Khi chuẩn
bị ghi kết quả vào `EBM-Dashboards/watchlist.de-xuat.json`, agent đọc lại bộ sinh của phiếu tháng và thấy ba lỗ hổng:

1. `ghi_de_xuat` ghi đè cả khối `_de_xuat_thu_muc_endnote` bằng bản phiếu mới sinh, trong đó `queries: null` và trạng thái
   `CHUA_SOAN_TRUY_VAN`. Truy vấn và số đo đã soạn mà chưa kịp duyệt sẽ bị xoá ở lượt phiếu tháng kế tiếp (chỉ còn trong tệp
   `.bak`), và việc quay lại thành 🤖.
2. `tools/ap_dung_de_xuat_watchlist.py` chỉ đổi tầng của chủ đề ĐÃ có. Thêm chủ đề MỚI + khai ánh xạ
   `giam-sat-chu-de.json` là việc chép tay sau khi bác sĩ duyệt. Gói quyết định NTD-03 vì thế không có «lệnh ghi» xác định
   cho loại việc này.
3. Dòng 👤 «bác sĩ duyệt đề xuất» hiện ngay khi mục có `queries`, kể cả khi chưa có số đo sản lượng — tức là trình bác sĩ
   trước khi máy xong phần mình.

**Nguyên nhân gốc.** Vòng đời của một đề xuất (phiếu sinh → phiên Claude soạn + đo → bác sĩ duyệt → áp dụng) chưa bao giờ
được viết thành mã. Bộ sinh chỉ biết bước đầu; bước áp dụng chỉ có cho loại «đổi tầng chủ đề có sẵn».

**Cách vá.**
- `tools/cap_nhat_thang_thu_muc_endnote.py`:
  - Hằng `TT_CHUA_SOAN`, `TT_DA_AP_DUNG`.
  - `giu_ban_da_soan()`: khi ghi khối mới, mục ĐÃ SOẠN của cùng `chu_de_goc` được giữ; chỉ cập nhật thư mục, `group_id`,
    dashboard từ phiếu mới. Mục không còn trong phiếu (đã có watchlist canh) rơi khỏi khối như cũ.
  - Dòng (b): chưa soạn HOẶC chưa có `san_luong_90_ngay.tong` ⇒ 🤖. Đã soạn + đo ⇒ 👤 kèm số đo từng chủ đề và lệnh xem trước
    (chạy khô). Mọi mục `DA_AP_DUNG` ⇒ không còn dòng việc.
- `tools/ap_dung_de_xuat_watchlist.py --thu-muc-endnote` (chạy khô mặc định, `--ap-dung` mới ghi):
  - chỉ THÊM chủ đề chưa có; bộ tầng đúng {guideline, sr_ma, rct, moi_vao_pubmed} cùng các bất biến cú pháp/datetype cũ;
  - bắt buộc có số đo sản lượng và không «mù» (cùng `NGUONG_MU` với công cụ đo);
  - chủ đề gốc đã ánh xạ tới mục khác ⇒ từ chối;
  - ghi watchlist + ánh xạ + đánh dấu `DA_AP_DUNG`, sao lưu cả ba tệp có so byte, ghi nguyên tử; hỏng giữa chừng ⇒ chép bản
    sao lưu đè lại tệp đã ghi.
- `tools/nguyen_tac_duyet.py`: `_LENH_GHI_TQ04` có lệnh ghi cho dòng «chưa có watchlist».

**Kiểm hồi quy.**
- `tools/test_de_xuat_watchlist_thu_muc_20261202.py`: 25 test, gồm khoá hằng số khớp giữa ba công cụ và gói TQ-04 dựng từ
  chính dòng 👤 phải «sẵn sàng quyết» với lệnh ghi đúng.
- Fixture «đã soạn» của `test_ntd00_hoan_thien_goi_20261202.py` thêm số đo sản lượng — yêu cầu mới có chủ ý, không nới
  assertion.
- Đột biến 17/17 bị bắt, phục hồi xanh. 1604 test liên quan xanh. `khoa_nguyen_tac.py`: 🔒 7 · 🔴 0.

**Bài học.**
- Một bước «máy soạn, người duyệt» phải có đủ hai đầu: dữ liệu máy soạn không bị bước tự động sau ghi đè, và quyết định của
  người có một lệnh ghi xác định, chạy khô được.
- «Đã soạn» chưa phải «xong phần máy»: phải có số đo khách quan (ở đây là sản lượng 90 ngày) đi kèm thì mới trình.

Cần bác sĩ kiểm chứng.
