# 13/12/2026 — Cổng nội dung toàn văn loại nhầm bản tóm lược guideline ngắn (PMID 39903866)

**Hiện tượng.** Làn Chrome (`tools/lan_chrome.py nhan` → `phien_uy_quyen_chrome.py --nhan`) từ chối PMID 39903866 ba lượt
(phiên 20261114-081341, 20261120-045831, 20261213-095203; mỗi lượt cùng tệp 39 556 byte). Bài: Annals of Internal Medicine,
«Assessment and Management of Patients at Risk for Suicide: Synopsis of the 2024 VA/DoD Clinical Practice Guidelines»
(doi 10.7326/ANNALS-24-01938). PubMed ghi loại bài «Journal Article; Practice Guideline». Thông điệp từ chối: «thân bài KHÔNG
phải toàn văn (không đủ dấu hiệu toàn văn (3570 từ thân bài, 2 nhóm đề mục IMRaD, 5 mục))». Hệ quả: bài kẹt trong hàng chờ
«Cân nhắc», kho không có toàn văn.

**Nguyên nhân gốc.** Cổng `gom_toan_van_dashboard.la_toan_van_html` (dùng chung cho tầng Unpaywall, phiên Chrome, bộ đếm kho
`doc_toan_van_co_nguoi.la_html_toan_van`; bản sao `verify_dashboard._la_toan_van_kho` là cổng BH161) chỉ nhận theo CẤU TRÚC:
IMRaD (≥ 3 nhóm), bài ngắn IMRaD, hoặc bài không IMRaD ≥ 2500 từ + ≥ 8 mục. Một bản tóm lược guideline đặt đề mục theo chủ đề
khuyến cáo (Abstract có cấu trúc · Screening and Assessment · Interventions · Post-Acute Care · Knowledge Gaps · Discussion): đủ
chữ nhưng chỉ 5 mục, nên rơi vào khe giữa hai luật. Đo 13/12 trên tệp thật: 3 570 từ thân bài, 5 mục nội dung, 0 đề mục tường
phí, 0 dấu trang giới thiệu kho.

**Cách vá (không nới ngưỡng chung).** Ngoại lệ có CĂN CỨ METADATA: chỉ khi metadata thật nói đây là guideline / tóm lược /
tuyên bố khoa học / đồng thuận — PubMed publication type «Practice Guideline» · «Guideline» · «Consensus Development
Conference[, NIH]», hoặc tiêu đề PubMed mang cụm chỉ thể loại (synopsis, clinical practice guideline, scientific statement,
consensus statement, expert consensus, position statement…) — thì nhận thân bài ≥ 2500 từ + ≥ 3 mục nội dung ngoài tóm tắt.
- Chốt chống trang không phải toàn văn GIỮ NGUYÊN và xét TRƯỚC ngoại lệ: đề mục tường phí, dấu trang giới thiệu kho. Sàn 2 500 từ
  cao gấp ~1,7 lần trang tường phí/giới thiệu dài nhất đã đo (1 463 từ, hiệu chỉnh 15/10 trên 303 tệp). Trang chỉ có tóm tắt
  trong log gom OA đo được 1–233 từ, 0–1 đề mục.
- `--nhan` chỉ tra PubMed (esummary, NCBI chặn ⇒ Europe PMC; bản ghi phải đúng PMID; không gửi email) khi luật chặt từ chối VÀ
  metadata đổi được kết luận (`cho_qua_neu_la_guideline`). Trang tường phí / chỉ tóm tắt không bao giờ kéo theo lượt tra. Tra
  hỏng ⇒ giữ luật chặt (chưa biết ≠ guideline).
- Metadata đã tra được NHÚNG vào bản lưu kho dưới dạng dấu loại bài (`<!-- ebm-loai-bai {…} -->`, ngay sau dấu phiên), và sổ
  phiên ghi `loai_bai`. Nhờ vậy lúc kiểm kho ngoại tuyến (`la_html_toan_van`, BH161 `verify_dashboard`) cổng kết luận giống lúc
  nhận. Dấu chỉ có hiệu lực khi tệp mang dấu phiên CÙNG PMID. Tầng Unpaywall (`_UPW.html`, không có dấu phiên) giữ luật chặt.
- Không đụng nội dung y khoa, `decision`, `gradeLevel`.

**Kiểm hồi quy.** `tools/test_cong_toan_van_tom_luoc_guideline_20261213.py` (fixture tổng hợp cùng HÌNH với trang thật): tóm lược
có metadata ⇒ nhận; không metadata / metadata không phải guideline ⇒ từ chối; trang chỉ tóm tắt · gần như trống · tường phí ·
trang giới thiệu kho · trang dài nhất đã đo · đủ chữ mà 2 mục ⇒ vẫn từ chối dù CÓ metadata guideline; dấu loại bài lệch PMID /
thiếu dấu phiên / JSON hỏng ⇒ luật chặt; hai bản cổng cùng kết luận. Kiểm đột biến 15/15 đỏ đúng test rồi xanh lại (bỏ nhánh
ngoại lệ, bỏ sàn chữ, bỏ sàn mục, cho ngoại lệ vượt tường phí, bỏ đối chiếu PMID, bỏ đòi dấu phiên, nhận «Review», bỏ «synopsis»,
không nhúng dấu vào bản lưu, tra PubMed cả trang không thể là toàn văn, bỏ kiểm metadata, ba đột biến trên bản `verify_dashboard`,
bỏ đối chiếu uid esummary).

**Bẫy.** Bản `verify_dashboard.py` ngoài git (`EBM-Dashboards/tools/`, bản trong EBM_MASTER) chỉ có luật mới sau lượt đồng bộ
skill — trước đó cổng BH161 chạy từ bản cũ vẫn chưa tính tệp tóm lược guideline là «đã đọc».
