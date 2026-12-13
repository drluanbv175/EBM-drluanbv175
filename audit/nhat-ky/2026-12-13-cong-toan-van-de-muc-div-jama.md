# 13/12/2026 — Cổng nội dung toàn văn mù đề mục dạng div của JAMA (PMID 35608574)

Cùng họ với `2026-12-13-cong-toan-van-loai-nham-tom-luoc-guideline.md` (PR #742, 7cfde41e).

**Hiện tượng.** Ngày 13/12, làn Chrome chạy lệnh `python3 tools/lan_chrome.py nhan --pmid 35608574 --url
https://jamanetwork.com/journals/jama/fullarticle/2792609 --doi 10.1001/jama.2022.7013` và từ chối tệp
`~/Downloads/PMID-35608574_phien.html` (145 599 byte, dấu phiên 20261213-095203). Thông báo: «thân bài KHÔNG phải toàn văn
(không đủ dấu hiệu toàn văn (4937 từ thân bài, 0 nhóm đề mục IMRaD, 0 mục))». Bài là JAMA 2022, USPSTF «Screening for Primary
Open-Angle Glaucoma: Recommendation Statement». Tệp là toàn văn thật: trang ghi `data-userhasaccess="True"` và có đủ các mục
khuyến cáo, cân nhắc thực hành, chứng cứ hỗ trợ.

**Nguyên nhân gốc.** Hàm `phan_tich_trang_html` của cổng `gom_toan_van_dashboard.la_toan_van_html` chỉ nhận đề mục là thẻ
`<h1>`–`<h6>`. Hàm này dùng chung cho tầng Unpaywall, phiên Chrome, bộ đếm kho `doc_toan_van_co_nguoi.la_html_toan_van` và RAG
toàn văn. Bản sao của nó là `verify_dashboard._phan_tich_than_bai_kho`, tức cổng BH161.

JAMA Network (nền Silverchair) không dùng thẻ h nào. Mỗi đề mục là một khối `<div class="h3 cb section-type-section">` bọc ngoài
`<div class="heading-text">…</div>`. Đo trên tệp thật có 26 khối như vậy:

| Lớp | Loại | Số khối |
|---|---|---|
| h3 | `section-type-section` | 8 |
| h4 | `section-type-section` | 10 |
| h5 | `section-type-section` | 5 |
| h3 | abstract | 1 |
| h3 | acknowledgements («Article Information») | 1 |
| h3 | references | 1 |

Vì không thấy thẻ h nào, cổng đếm ra 0 mục nên không luật cấu trúc nào đạt. Sàn ≥ 3 mục của ngoại lệ tóm lược guideline (#742)
cũng không thể đạt.

Mặt ngược nguy hiểm hơn: References cũng không bị bỏ khỏi thân bài. Một trang tường phí JAMA có danh mục tham khảo dài sẽ lọt
qua ngưỡng «≥ 6000 từ = guideline dài» như một toàn văn.

**Cách vá (hẹp, không nới ngưỡng).** Thêm hàm `chuan_hoa_de_muc_div`, có bản sao `_chuan_hoa_de_muc_div_kho` ở hai bản
`verify_dashboard` (đồng bộ byte). Trước khi đọc cấu trúc, hàm đổi khối `heading-text` thành thẻ `<hN>`, chỉ khi đủ cả ba điều
kiện sau:

1. Khối bọc có đủ một lớp `h1`–`h6` và một lớp `section-type-*`.
2. Khối `heading-text` không chứa div lồng.
3. Khối `heading-text` nằm trong 3000 ký tự sau khối bọc và trước khối bọc kế tiếp.

Hàm chỉ thay khối `heading-text`, mọi chữ khác giữ nguyên chỗ. Ba trường hợp không được coi là đề mục: `div.h3` trơn (kiểu chữ
Bootstrap ở thanh bên hay quảng cáo), khối bọc không có `heading-text` gần nó (khung hình, bảng), và lớp `section-type-*` thiếu
lớp `hN`.

Đề mục div đi qua đúng các luật của thẻ h: tường phí, hậu bài, tóm tắt, cấp lồng nhau. Thêm «Article Information» (hậu bài của
JAMA: tác giả, xung đột lợi ích, tài trợ) vào danh sách hậu bài; thay đổi này theo chiều chặt hơn.

Kết quả trên tệp thật:

| | Kết luận | Lý do |
|---|---|---|
| Trước khi vá | ✗ | 4937 từ, 0 mục |
| Sau khi vá | ✓ | Bài không IMRaD có cấu trúc: 3541 từ thân bài, 15 mục nội dung, bỏ 2 khối hậu bài |

Bài qua cổng bằng luật chung (≥ 2500 từ + ≥ 8 mục), không cần metadata guideline.

**Đo tác động trên kho (13/12).** Chạy cổng cũ và cổng mới trên cả 1 555 tệp HTML của `EBM-Dashboards/toan_van_oa`:

- 0 tệp đổi kết luận.
- 79 tệp `_CHR.html` có đề mục div vẫn ✓. Lý do đổi từ «≥ 6000 từ thả nổi» sang «đủ nhóm IMRaD / có cấu trúc», vì References
  nay bị bỏ khỏi thân bài.
- Bản `gom` và bản `verify_dashboard` cho cùng kết luận trên cả 1 555 tệp.

**Kiểm hồi quy.** Tệp `tools/test_cong_toan_van_de_muc_div_jama_20261213.py` có 14 ca. Fixture là HTML tổng hợp cùng hình với
trang thật, không chép nội dung bài. Các ca đã kiểm:

- Bài JAMA có cấu trúc qua cổng bằng luật chung.
- Đếm đúng cấp mục; tiểu mục trong tóm tắt không tính.
- Trang tường phí JAMA bị chặn: dạng danh mục tham khảo dài, và dạng đề mục «Get Access» dạng div. Cả hai dạng mã cũ đều để lọt.
- `div.h2` trơn và khối bọc không có `heading-text` gần nó không thành đề mục.
- Chuẩn hoá không mất hay thêm chữ.
- Hai bản cổng cùng luật; hai bản `verify_dashboard` trùng byte.
- `--nhan` đầu-cuối: bài vào kho mà không tra PubMed, kiểm kho ngoại tuyến đồng ý; trang tường phí bị từ chối.

Kiểm đột biến 10/10 đều đỏ đúng test rồi xanh lại:

- M0: mã cũ origin/master, 13 ca đỏ.
- Trên bản `gom`: bỏ lời gọi chuẩn hoá; bỏ điều kiện lớp `section-type-*`; bỏ vùng 3000 ký tự; bỏ cấp lấy từ lớp `hN`; bỏ
  «article information».
- Trên bản `verify_dashboard`: bỏ lời gọi; bỏ điều kiện lớp; bỏ vùng; bỏ «article information».

Chốt đã khai ở `sync/nguyen-tac-ket-noi.json` ô KN-02 (EndNote · Obsidian).

**Bẫy.**

- Bản `verify_dashboard.py` ngoài git (`EBM-Dashboards/tools/`, EBM_MASTER) chỉ nhận luật mới sau lượt đồng bộ skill. Trước đó
  cổng BH161 chạy bản cũ vẫn mù đề mục div.
- Trang Silverchair khác (OUP Academic, ASH) dùng thẻ h thật nên không bị ảnh hưởng.
- Gặp một nền tảng mới đặt đề mục bằng div theo kiểu khác thì phải đo tệp thật trước, rồi mới thêm mẫu. Không nới điều kiện
  hai lớp.
