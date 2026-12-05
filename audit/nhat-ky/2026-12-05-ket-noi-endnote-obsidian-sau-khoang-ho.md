# 05/12/2026 — Kết nối EndNote·Obsidian: ma trận KN 24/24 xanh mà vẫn còn 6 khoảng hở không giác quan nào bắt

**Bối cảnh.** Bác sĩ yêu cầu (nguyên văn 05/12/2026): «Kiểm tra và cho đề xuất nâng cấp kết nối hệ thống với
Endnote và Obsidian», sau đó «Tiếp tục nâng cấp các vấn đề được phát hiện và đề xuất». Ma trận nguyên tắc kết nối
§6.6 báo 24/24 ✅, `doi_chieu_ba_noi` báo 311/311. Đo trực tiếp vẫn ra 6 khoảng hở. Bài học: ma trận xanh chỉ nói
về những gì đã có chốt, không nói hệ đã phủ hết.

## Nguyên nhân gốc (đo 05/12/2026, 06:59–07:06)

1. **Nhóm EndNote của đề tài giữ TLTK đã bị thay.** C1a nhóm 135 có 70 bản ghi, trong đó 59 là TLTK hiện hành và
   11 bản ghi thừa (7481 7491 7503 7505 7509 7514 7515 7516 9645 9646 9647). BTM nhóm 133 thừa 1 bản ghi (7470).
   `doi_chieu_ba_noi` chỉ hỏi «TLTK có trong EndNote không», chưa bao giờ hỏi chiều ngược «nhóm có thừa gì không».
2. **Nền Retraction Watch tải 07/11, quá hạn 07/12.** Tác vụ tháng chạy 04/12 chỉ tải lại khi tuổi > 30 ngày (lúc đó
   mới 27 ngày), nên kỳ tải kế là 04/01: khoảng 4 tuần chạy trên nền quá hạn. Nguyên nhân gốc là ngưỡng làm mới đặt
   BẰNG đúng chu kỳ tác vụ. Phần vá nằm ở repo y khoa (`tai_retraction_watch.py`, có dự phòng 7 ngày) và ở mục tự sửa
   mỗi phiên bên gốc.
3. **Trang đề tài trên vault chỉ đọc `buoc_dang_mo`, không đọc SO_KHOA/KIEM_TOAN_KHOA/CAPA.**
   `obsidian_nghien_cuu.dau_van_tay` chỉ băm tệp ở tầng trên cùng nên sửa trong `qms/` không làm vault làm mới. Ba
   nơi cho ba câu trả lời về BTM G3: công cụ đo sống báo chưa khoá, sổ khoá báo đã khoá, kiểm toán ngày 04/12 báo đạt.
4. **Rút bài của TLTK chỉ có DOI hiện «chưa kiểm».** Biên nhận A12 chỉ phủ PMID (BTM 11/62 TLTK, C1a 13/56 TLTK chỉ
   có DOI), trong khi chỉ mục Retraction Watch tra DOI được.
5. **Bảng TLTK chỉ hiện DOI/PMID trần**, người đọc không nhận ra tài liệu nào.
6. **Ảnh chụp đối chiếu đã 11 giờ tuổi (hạn 6 giờ).** Phiên dài không có điểm kích hoạt làm mới nào giữa phiên.

## Cách vá

- (1) `endnote_suc_khoe.nhom_theo_ten_ds` + `doi_chieu_ba_noi.phan_loai_nhom`: tên nhóm lấy từ biên nhận →
  `~/.ebm-endnote.json` → «NC · <mã>». Hai nhóm trùng tên thì `do_duoc` False (không gộp, không đoán). Kết quả hiện ở
  dòng 🛎 hòm việc và khối gập trên trang đề tài. Hệ chỉ đọc: KHÔNG tự dời, KHÔNG tự xoá.
- (2) Mục `VIEC_MAY` «Nền Retraction Watch sắp/đã quá hạn 30 ngày» chạy `--kiem` rồi `--phong-nen`.
- (3) `doi_chieu`/`khoi_qms`: bảng Cổng | Sổ khoá | Kiểm toán khoá (ảnh chụp) | Công cụ đo sống, kèm callout cảnh báo
  khi các nguồn lệch nhau. Vân tay đề tài nay băm cả `qms/` và `qms/CAPA/*.json`.
- (4) `phan_loai_rw`: tín hiệu dương (rút/EoC) luôn hiện và lên dòng 👤 ưu tiên 0. Không thấy thì ghi «chưa thấy
  trong danh mục RW ngày X», KHÔNG BAO GIỜ ghi «chưa bị rút». Nền quá hạn thì ghi «chưa kiểm còn hạn». Ảnh chụp lưu
  NGÀY tải chứ không lưu tuổi, để vân tay nội dung không đổi theo giờ.
- (5) Cột «Tài liệu»: [n] · tác giả đầu · năm · tiêu đề, đọc từ EndNote.
- (6) `hom_viec_mot_cua.phong_doi_chieu`: khi làm mới hòm việc (sau mỗi lần `tu_keo_repo` kéo bản gộp), nếu ảnh chụp
  đối chiếu cũ thì đo lại ở nền.

## Kiểm hồi quy

`tools/test_ket_noi_n1_n6_20261205.py` (30 test, không gọi mạng, không chạm EndNote thật). Đột biến 22/22 bị bắt (đột biến bỏ `tac_gia=True` từng sống sót ⇒ thêm test),
phục hồi xanh. Ma trận KN vẫn 24/24 ✅, có thêm chốt mới ở KN-02/03/06/07/09.

**Chưa làm, có chủ ý:** dời 12 bản ghi thừa sang nhóm «NC · <mã> · TLTK đã thay» là thao tác GHI EndNote, chỉ làm
khi bác sĩ xác nhận và phải chạy khô trước. N7 (ghi chú riêng cho từng TLTK) đang hoãn.
