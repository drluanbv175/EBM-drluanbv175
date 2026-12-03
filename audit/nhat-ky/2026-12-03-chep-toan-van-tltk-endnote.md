# 03/12/2026 — Ô DC-SO-LIEU-TOAN-VAN của BTM vẫn ⚪ dù toàn văn có đủ trong EndNote: thiếu làn đưa toàn văn vào thư mục đề tài

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp».

## Sự cố

- CAPA-20261203-01 (BTM, phạm vi G0 + G1) có bước G0 «kiểm toán khoá». Ô ma trận 8 nguyên tắc DC-SO-LIEU-TOAN-VAN của
  BTM vẫn ⚪ «chưa đo được», trong khi hai số đo khác nói toàn văn đã đủ:
  - đối chiếu kèm EndNote (`kiem_so_lieu_toan_van.py`): 0 vế có con số chưa thấy, 0 vế chưa đối chiếu được;
  - biên nhận `TOAN_VAN_TLTK_<mã>.json`: 62/62 TLTK «có toàn văn — EndNote».
- Ô này CỐ Ý không đọc EndNote: phép đo phải tất định trên tệp của chính đề tài, vì thư viện đổi theo ngày. Thư mục
  `exports/btm…/` chỉ có 21 toàn văn, và không công cụ nào đưa toàn văn từ EndNote vào đó. Kết quả: ô kẹt ⚪ vĩnh viễn,
  không có việc máy nào được xếp.

## Nguyên nhân gốc

- Biên nhận A12 ghi «có toàn văn trong EndNote» (cầu nối cho CI) nhưng không đưa TỆP vào thư mục đề tài. Hai phép đo
  dùng hai nguồn khác nhau mà không có làn nối.
- Luật tìm tệp lệch giữa hai công cụ: `kiem_trich_dan_toan_van.py` nhận `toan_van_tltk/PMID-<pmid>*.pdf`,
  `kiem_so_lieu_toan_van.py` thì không.

## Cách vá

- **Repo y khoa:**
  - Công cụ mới `tools/chep_toan_van_tltk.py`; chạy khô mặc định, `--ap-dung` mới chép.
  - Chỉ chép khi PDF ≥ 2 trang và ≥ 2000 ký tự lớp chữ, để loại bản tóm tắt và ảnh quét.
  - Định danh phải khớp, theo thứ tự: DOI có trong toàn văn → PMID có trong toàn văn → ≥ 60% CẶP từ liền nhau của tiêu
    đề TLTK.
  - Tên tệp theo định danh, không theo số TLTK; không ghi đè. Băm SHA-256 nguồn phải bằng bản chép mới nhận. Biên nhận
    nối tiếp `CHEP_TU_ENDNOTE.jsonl`.
  - `kiem_so_lieu_toan_van.py` nhận thêm `PMID-<pmid>*.pdf`, khớp luật của `kiem_trich_dan_toan_van.py`.
  - Ô DC-SO-LIEU-TOAN-VAN và lời hướng xử lý của `kiem_so_lieu_toan_van.py` chỉ tới công cụ, để công cụ có người gọi.
    Công cụ vào sổ `config/phan_cong_cong_cu.json`: chủ `kiem-chung-trich-dan`, dùng phụ `thu-thu-tai-lieu`.
- **Repo gốc:** dạy agent `kiem-chung-trich-dan` (chủ) và `thu-thu-tai-lieu` (dùng phụ).

## Bài học khi chạy khô trên dữ liệu thật (BTM, 62 TLTK)

- **Từ lẻ không phân biệt được bài tiếng Việt.** Luật ban đầu «≥ 60% từ ≥ 5 chữ cái» hỏng vì tiếng Việt đơn âm: một tiêu
  đề tiếng Việt chỉ còn 4 từ ≥ 5 chữ cái. Còn từ lẻ ngắn («benh», «than», «duong») thì có trong mọi bài cùng chủ đề. Đổi
  sang CẶP từ liền nhau («benh than», «than man»), có test chứng minh bài khác cùng chủ đề không lọt.
- **Đoạn dài nhất chưa chắc là tiêu đề.** Luật «tiêu đề = đoạn dài nhất trong ba đoạn đầu» chọn nhầm danh sách tác giả ở
  TLTK 23: Byrt 1993 «Bias, prevalence and kappa» ngắn hơn «Byrt T, Bishop J, Carlin JB». Bài bị chặn oan với 0/5 dù PDF
  đúng. Đổi thành đoạn dài nhất trong HAI đoạn sau đoạn tác giả; hai đoạn vì tiêu đề ADA mở bằng số chương
  («Committee. 11. Chronic Kidney Disease…»). Soát tiêu đề trích ra của cả 62 TLTK: đúng hết.
- Chạy khô sau sửa: 21 TLTK đã có toàn văn, 41 chép được (35 khớp đúng DOI trong toàn văn, 6 khớp cặp từ tiêu đề).
- **Chưa chép thật.** OneDrive 🔴 lúc đo (log +23 MB/phút, đĩa giảm 346 MB/phút). Chép 41 PDF vào cây OneDrive lúc đó
  chỉ làm nặng thêm vòng đồng bộ, nên chờ `sync_safety_check.py` 🟢 rồi mới `--ap-dung`.

## Kiểm

- `tests/test_chep_toan_van_tltk_20261203.py`: 23 test, ngoại tuyến, thư viện EndNote giả.
- Đột biến 16/16 bị bắt, phục hồi xanh.
- 26 tệp test liên quan ma trận và số liệu toàn văn đạt, sau khi đăng ký sổ phân công.
- Sức khoẻ agent: PASS.
