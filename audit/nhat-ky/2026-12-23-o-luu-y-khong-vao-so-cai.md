# 23/12/2026 — Ô «Lưu ý» của dashboard không vào sổ cái

**Hiện tượng.** `sync/ebm-master-tools/ingest_dashboard.py` chỉ đọc `safety`, không đọc `flag`. Mười hai dashboard mới ghi
ngoại lệ và chống chỉ định vào ô «⚠ Lưu ý» (`flag`). Chạy thử `sync_all.py` trên bản sao: 161/164 mục «Áp dụng» chờ duyệt
vào thẻ mà mất hẳn phần này. Bảng trình bác sĩ duyệt cũng dựng từ thẻ nên không có cột lưu ý.

**Vì sao không thấy sớm.** Các lượt đối chiếu trước chỉ so tiêu đề, PMID, mức và khuyến cáo giữa thẻ với danh sách đã duyệt.
Cả hai đều lấy từ thẻ, nên trường mà cầu nạp không đọc thì vắng ở cả hai phía.

**Đã sửa.**
- Thẻ có trường riêng `practice.flag`. Không trộn vào `safety`: ô lưu ý có cả nhãn thường («Dữ liệu Việt Nam»).
- Trường mới đi qua quét PII và trộn ba chiều `--noi-tiep` (thẻ cũ thiếu trường thì được bù).
- `gen_links_html.py` (trang `EBM_LIENKET.html`) vào nguồn chuẩn trong git và hiện ô «⚠ Lưu ý».
- Lỗi cũ tìm thấy khi đo: mục CUỐI của dashboard kéo tới hết khối DATA nên nhận câu an toàn chung của cả bản làm `safety`
  của riêng nó (23 mục ở các bản của bốn chủ đề; hai bản đã nạp sổ cái). Nay cắt ở dấu `}` của mục.

**Đo lại.** Đọc bằng JS thật rồi so với cầu nạp trên 784 dashboard, 25.251 mục: `safety` khớp hết; `flag` lệch 15 mục, đều do
năm bản `CKM_TimThanChuyenHoa` ghi hai khoá `flag` trong một mục (JS lấy khoá sau, cầu nạp lấy khoá trước; hai câu cùng nghĩa).

**Bài học.** Muốn biết thẻ có mất gì không thì so thẻ với DASHBOARD GỐC theo mọi trường, không so thẻ với thẻ.

Thẻ đã nạp trước bản vá vẫn chưa có `practice.flag`; trang liên kết lấy ô này từ dashboard nên vẫn hiện.
