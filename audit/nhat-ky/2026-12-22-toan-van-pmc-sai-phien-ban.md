# 22/12/2026 — PMC nối PMID với đề cương hoặc tiền ấn phẩm trùng tiêu đề, máy lưu thành toàn văn (BH193)

**Mã:** BH193. **Nối tiếp:** `2026-11-02-unpaywall-pdf-sai-bai.md` (BH175) và `2026-11-03-ra-dinh-danh-kho-toan-van.md` (BH176).

## Chuyện gì đã xảy ra

Khi đọc toàn văn cho gói thẻ tuần W52, tệp của PMID 43203273 không có kết quả nào: đó là ĐỀ CƯƠNG của tổng quan, không phải tổng
quan. Rà 2.723 tệp XML trong kho bằng PMID/DOI do chính tệp khai ở `<article-meta>`:

| PMID cần | DOI cần | Tệp trong kho | Tệp thật ra là |
|---|---|---|---|
| 43203273 | 10.1002/14651858.CD015997.pub2 | PMC11967328 | đề cương 40178181 (CD015997) |
| 43130039 | 10.1002/14651858.CD016048.pub2 | PMC12107403 | đề cương 40420832 (CD016048) |
| 42628577 | 10.1016/j.jad.2026.122402 | PMC13004132 | tiền ấn phẩm medRxiv 41867190 |
| 43038311 | 10.1159/000549259 | PMC12707873 | cùng DOI, bản ghi PubMed 41212824 — ĐÚNG bài |

Hệ quả giống BH175: cổng BH161 tính «đã đọc toàn văn», đọc sâu và đối chiếu số đọc nhầm bài.

## Nguyên nhân gốc

1. Tầng PMC của `gom_toan_van_dashboard.py` đổi PMID → PMCID qua elink rồi lưu thẳng, không kiểm tệp tải về là bài nào.
2. Cổng BH175 so TIÊU ĐỀ. Đề cương, bản cũ và bản mới của một tổng quan Cochrane trùng tiêu đề; tiền ấn phẩm trùng tiêu đề bài đã
   đăng. Bản cũ trên PMC còn nêu cả DOI bản mới ở dòng «Update in», nên phép «DOI có trong văn bản» cũng qua.
3. Công cụ BH176 ghi rõ «XML JATS chưa rà».

## Cách vá

- `kiem_jats_dung_bai`: PMID tự khai trùng ⇒ đúng; DOI tự khai trùng ⇒ đúng (hai bản ghi PubMed của một bài); khác cả hai ⇒ sai bài;
  chưa hỏi được DOI ⇒ không kiểm được, không lưu và không ghi sổ. Dùng ở tầng PMC và ở tầng Unpaywall khi dẫn về PMC.
- Bản sai vào sổ `upw-sai-bai.json` theo khoá `PMC<id>`, 30 ngày không tải lại.
- `lech_phien_ban_cochrane`: PDF/HTML đọc phiên bản ở DÒNG TRÍCH DẪN «Art. No.: CD… DOI: …».
- `ra_dinh_danh_kho_toan_van.py` rà thêm XML JATS; bản in `BANIN` dựng từ XML sai cũng là sai bài; cách ly dời kèm bản đọc sâu.

## Bài học

Bản đầu của phép phiên bản lấy DOI Cochrane gặp ĐẦU TIÊN và báo sai 4/209 PDF đúng bài: mục «Registration» của bài mới nêu DOI đề
cương/bản trước (42863850 · 41919561 · 42754260 · 41548880). Đo trên kho thật trước khi tin quy tắc; neo vào dòng trích dẫn thì
143/143 PDF của nhà xuất bản đọc đúng phiên bản, 0 báo giả (66 bản in không có dòng đó ⇒ không phán).

Cổng chỉ gác tệp mới và chỉ ra tệp cũ. Hai tệp cũ (43130039, 42628577) để nguyên cho tới khi bác sĩ duyệt danh sách cách ly.
