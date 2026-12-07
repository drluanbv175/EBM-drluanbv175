# 07/12/2026 — Đường Claude API cho bước ⑨: quyền gửi xét theo ĐÚNG tệp mà cổng đối chiếu, có DOI

**Bối cảnh:** bác sĩ yêu cầu «Làm cả 13 bài bằng API Claude nên hãy ước tính chi phí trước;». Sau khi xem gói ước tính,
bác sĩ duyệt nguyên văn «duyệt API tóm tắt 13 bài theo phương án B, tối đa 30 USD». Trước đó bước ⑨
(`tools/tom_tat_chung_cu_word.py`) chỉ chạy bằng agent trong phiên; chưa có đường API.

**Ba điều phát hiện khi đo trước lúc gọi (0 USD):**
1. `kiem_ngu_nghia_api.quyen_gui_toan_van(tệp, doi)` gọi với DOI rỗng thì bản `_UPW`/`_BANIN` bị TỪ CHỐI nhầm
   («NXB chưa xác định»). Lượt ước tính đầu tiên vì thế báo 2 bài không gửi được. Truyền đúng DOI của bản ghi thì
   uỷ quyền NXB của bác sĩ được nhận: 13/13 bài có nguồn được phép.
2. Với 11/13 bài, PDF gắn trong EndNote là bản in `_BANIN`, và cổng `kiem_tom_tat` đối chiếu số liệu theo số trang của
   chính tệp đó.
   - 3 bài ACG (Wolters Kluwer: PMID 32773454, 35926490, 38857482) có `_BANIN` KHÔNG được gửi.
   - Chỉ bản PMC (bản thảo tác giả) được gửi; bản này không có số trang.
   - Vá: gửi chữ PMC XML, chèn mốc `=== TRANG n ===` theo trang PDF EndNote bằng đối chiếu 3-gram cục bộ. Chỉ số
     trang đi ra ngoài, chữ PDF không bị gửi.
3. Bảng trong PDF bị xáo chữ.
   - Từng dòng bảng hiếm khi khớp trang: trung vị 0,14–0,40, trong khi đoạn văn có trung vị 1,0.
   - Có bài (35926490) mà bảng thử nghiệm không có lớp chữ: trang 13–15 chỉ khoảng 500 ký tự.
   - Vá: dòng bảng nhận trang chung của cả bảng (gộp mọi dòng cùng nhãn). Không định vị được thì vào khối «NGOÀI TRANG»,
     ghi rõ số ở đó không được dùng. Không bao giờ đoán trang.

**Đã giao:** `tools/tom_tat_chung_cu_api.py`.
- Chạy khô mặc định. Muốn gọi API phải có `--goi-api --tran-usd N --duyet "<nguyên văn>"`.
- Phân vai model: soạn bằng Sonnet 5.5; kiểm chéo độc lập bằng Opus 5.5 (ngữ cảnh mới); sửa chỉ thay khoá cấp 1, khoá
  định danh bị khoá.
- Kiểm chéo lại TOÀN BỘ bản mới, dùng băm mới. Tối đa 2 vòng sửa; còn lỗi thì «chưa đạt», không dựng Word.
- Trần ép HAI lớp:
  - (a) đã chi của lô + ước TỐI ĐA của batch kế > trần ⇒ dừng;
  - (b) đặt `EBM_API_CLAUDE_TRAN_USD_THANG` = đã chi tháng + trần cho tiến trình, nên cầu nối dùng chung tự chặn.
- Cổng `kiem_tom_tat` và `kiem_ket_qua_kiem_cheo` giữ nguyên; công cụ này không thay cổng nào.

**Kiểm hồi quy:**
- `tools/test_tom_tat_chung_cu_api_20261207.py`: 18 test, ngoại tuyến, lô giả. 6 test cần cầu nối y khoa nên ⚪ bỏ qua
  trên CI một repo.
- Đột biến tay 15/15 bị bắt, phục hồi xanh. Các đột biến gồm:
  - gửi PDF khác byte;
  - bỏ cổng quyền XML;
  - sửa được khoá định danh;
  - băm sai bản;
  - thiếu ước tối đa vẫn nộp;
  - bỏ lời duyệt;
  - không đặt trần cầu nối;
  - bỏ suy nghĩ thích ứng;
  - bỏ trang chung của bảng;
  - đoán trang cho bảng ngoài lớp chữ;
  - không gửi lại;
  - mặc định gọi API;
  - hết vòng sửa vẫn «xong»;
  - vượt trần vẫn nộp;
  - không đặt lại định danh.

**Số đo chạy khô 07/12/2026 (ảnh chụp):** 13/13 bài gửi được, ước 10,9–33,1 USD theo mô hình của công cụ. Trần 30 USD
của bác sĩ chặn cứng; lượt thí điểm 1 bài sẽ cho số thật.
