# 25/12/2026 — Cổng dashboard bỏ cuộc khi PubMed trả «quá nhiều yêu cầu»

**Phát hiện.** Dựng lại bộ năm cho 20 bảng, bốn bảng một lúc: 9 trên 11 bảng đầu ra mã 1, «CHƯA XÁC MINH ĐƯỢC (mạng)». Chạy riêng cổng trên một bảng cho thấy cả bảng chỉ vướng hai
PMID có thật (20843247, 16235285), PubMed trả HTTP 429. Bản Word của các bảng đó vì thế ghi «chưa xác minh nguồn sống» dù mọi nguồn đều đúng.

**Nguyên nhân gốc.** `verify_pmid_online` có sẵn đường hỏi Europe PMC khi PubMed trả trang HTML hoặc JSON trống. Hai nhánh «lỗi HTTP» và «mất kết nối» không đi đường đó: hết ba
lượt thử là trả «không xác minh được» ngay.

**Cách vá.** `_hoi_europe_pmc_khi_ncbi_loi`: hết lượt thử thì hỏi Europe PMC. Chỉ nhận khi Europe PMC có bản ghi MEDLINE mang đúng PMID; còn lại vẫn là «không xác minh được», không
bao giờ thành «không tồn tại». Tiêu đề, năm, DOI lấy được vẫn qua đủ các luật tráo trích dẫn, lệch năm, cặp PMID–DOI. Kiểm rút bài không dùng đường này.

**Kiểm.** Giả lập PubMed trả 429 cho mọi yêu cầu, gọi Europe PMC thật: hai PMID trên được xác minh kèm DOI; PMID không có thật (99999999) vẫn «không xác minh được».
125 phép thử của cổng qua. 6 đột biến đều bị bắt.

**Giới hạn.** Bài vừa vào PubMed vài ngày có thể chưa có ở Europe PMC; khi đó 429 vẫn ra «không xác minh được» và phải chạy lại.
