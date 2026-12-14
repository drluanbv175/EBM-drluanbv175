# 14/12/2026 — Làn Chrome: 35 ứng viên khoảng trống kẹt ở «NXB chưa có trong bảng điều khoản» / «chưa có DOI», không có quyết định

**Hiện tượng.** Đo trên master df2ef7d5 (14/12/2026): `python3 tools/lan_chrome.py hang-cho --khoang-trong` cho 183 ứng viên khoảng trống
chưa có toàn văn. 26 bài nằm ở nhóm «NXB chưa có trong bảng điều khoản» và 9 bài ở nhóm «chưa có DOI — mở PubMed». Không bài nào
trong hai nhóm được đọc hay lưu, nhưng cũng không có quyết định: được, cấm (bác sĩ tự đọc) hay chưa rõ vì lý do gì. Bảng dashboard
còn một bài (PMID 34055111, Ontario HTA, europepmc.org) ở trạng thái «✗ chưa kiểm điều khoản».

**Nguyên nhân gốc.** (1) Bảng điều khoản chỉ nhận diện NXB theo tiền tố DOI và miền. Tạp chí đổi NXB nhưng giữ tiền tố của hội
không được nhận ra: Annals ATS 10.1513 nay ở OUP, IOS Press 10.3233 nay ở Sage, Community Dent Health 10.1922 nay ở Sage, Recenti
Prog Med 10.1701 thuộc Il Pensiero. Một số NXB chưa ai đọc điều khoản. (2) Bài không DOI: URL hàng chờ là trang PubMed, nên không
khớp miền nào. Bảng cố ý «không đoán NXB từ tên tạp chí», mà cũng không có bảng ánh xạ ĐÃ ĐỌC để thay. (3) Mục giấy phép mở cấp NXB
chỉ khớp theo URL trang. Ứng viên khoảng trống có URL doi.org, nên NXB đã khai giấy phép mở (Verduci) vẫn rơi vào «chưa có trong
bảng». (4) Không có chỗ ghi «đã thử đọc mà chưa kết luận được» (trang chặn bot; câu khai không phủ bài). Vì vậy chưa rõ lẫn vào
chưa kiểm.

**Đọc điều khoản (14/12/2026, trình duyệt tích hợp; NXB thật tra bằng Crossref works / doi.org API).**
- Thêm tiền tố vào NXB đã có trong bảng:
  - OUP `10.1513/`
  - SAGE `10.3233/` và `10.1922/cdh_`
  - Il Pensiero `10.1701/` + recentiprogressi.it
- 11 NXB «cấm» hoặc «không rõ ⇒ xử như cấm»:
  - Mark Allen Group (Br J Nurs; BJHM loại bằng `doi_tru`)
  - SRUMB (Med Ultrason)
  - Human Kinetics
  - Japan Endocrine Society và Hội Dị ứng Nhật: cả hai trên J-STAGE, không khai miền
  - CJCMM/CNKI (User Agreement cấm TDM)
  - Aerzteverlag medinfo (Praxis)
  - Health Quality Ontario (Ont Health Technol Assess Ser): ontariohealth.ca trả 403, chưa đọc được, chỉ dựa dòng bản quyền trên PMC
  - Società Italiana di Nefrologia
  - Revue Médicale de Liège
  - InnoVision (Altern Ther Health Med)
- Giấy phép mở cấp NXB:
  - AME — Ann Palliat Med, CC BY-NC-ND
  - PAGEPress — chỉ /aiua/, CC BY-NC
  - SciELO Arq Gastroenterol — chỉ /j/ag/, CC BY
  - Kare TJTES — tjtes.org và journalagent.com/travma/, CC BY-NC
- Chưa rõ:
  - RSC: rsc.org/pubs.rsc.org trả 403 Cloudflare, chưa đọc được
  - BJHM: IMR Press ghi bài cũ «CC BY-NC hoặc thuê bao», không nói bài nào thuộc loại nào

Trích nguyên văn ≤ 15 từ cho từng mục nằm trong bảng.

**Phát hiện phụ — câu khai QUÁ RỘNG.** Mục IMR Press khai CC cho toàn miền imrpress.com. Trang BJHM trên chính miền đó lại ghi bài cũ
có thể là thuê bao. Đã thêm `tru_duong_dan` ("/journal/BJHM/",) cho mục IMR Press.

**Sửa tại nguồn.**
- `tools/doc_toan_van_co_nguoi.py`:
  - thêm các mục nêu trên
  - trường `doi_tru` (DIEU_KHOAN_NXB)
  - trường `doi` (chỉ nhận diện) và `tru_duong_dan` (GIAY_PHEP_MO_CAP_NXB)
  - bảng `NXB_THEO_TAP_CHI` (tên NLM → NXB, kèm căn cứ)
  - bảng `NXB_CHUA_RO` (kèm URL đã thử và lý do)
  - hàm `nxb_giay_phep_mo_theo_doi`, `nxb_theo_tap_chi`, `nxb_chua_ro`
- `tools/phien_uy_quyen_chrome.py`:
  - `nxb_cua_lan` nhận diện theo DOI của mục giấy phép mở, rồi theo tên tạp chí, CHỈ khi không DOI
  - `pham_vi_trang` có mã `PV_CHUA_RO` («✗ chưa rõ điều khoản» kèm lý do), xét trước «thiếu URL»
  - NXB giấy phép mở nhận diện theo DOI/tên tạp chí vẫn đòi URL trang khớp ĐÚNG mục đó (miền + đường dẫn − phần loại trừ)
  - CLI `--kiem … --tap-chi "<tên>"`
- `tools/lan_chrome.py`:
  - hàng chờ khoảng trống mang `tap_chi`
  - dashboard lấy `source` làm tên tạp chí CHỈ cho bài không DOI
  - bảng theo NXB in «✗ cấm AI — bác sĩ tự đọc» cho NXB «cấm» chưa có uỷ quyền
  - bảng theo NXB in «✗ chưa rõ điều khoản — <lý do>» cho mục chưa rõ
- Doctrine `.claude/agents/_CONNECTOR-CHUNG-CU.md` §2septies (mục 1 và mục 4) dạy agent cùng lúc. `lech_doctrine` = [].

**Không làm.** Không ghi uỷ quyền đọc cho NXB nào; uỷ quyền chỉ từ lời bác sĩ. Không mở bài nào, không lưu bài nào. Không đoán điều
khoản của trang không đọc được (RSC, ontariohealth.ca).

**Đo sau (14/12/2026, mã nhánh này trên dữ liệu thật).** 183/183 bài có quyết định; không còn nhóm «NXB chưa có trong bảng» hay
«chưa có DOI».

| Quyết định | NXB / tạp chí |
|---|---|
| ✓ | Elsevier 114 · Wiley/Cochrane 30 · OUP 6 · ASIPP 3 · BMJ 3 · CMA 3 · SAGE 2 · Verduci 2 · AME 1 · SciELO 1 · Il Pensiero 1 · Kare 1 · PAGEPress 1 |
| ✗ cấm AI — bác sĩ tự đọc | 14 bài / 11 NXB |
| ✗ chưa rõ điều khoản | RSC 1 · BJHM 1 |

Dashboard: PMID 34055111 chuyển từ «chưa kiểm» sang «✗ ngoài phạm vi» (Health Quality Ontario, «cấm», chưa uỷ quyền).

**Kiểm hồi quy.**
- `tools/test_dieu_khoan_nxb_khoang_trong_20261214.py`: 62 test.
- Kiểm đột biến 17/17 bị bắt, gồm: bỏ `doi_tru` · bỏ `tru_duong_dan` · khớp chuỗi con tên tạp chí · dùng tên tạp chí khi có DOI · bỏ
  chốt URL giấy phép mở · bỏ khối chưa rõ · đổi nhãn cấm · bỏ tra tên tạp chí · bỏ `tap_chi` ở hàng chờ · bỏ nhận diện theo DOI ·
  không bỏ dấu · gắn tên tạp chí cho bài có DOI · bỏ `source` · CLI không chuyển `--tap-chi` · chưa rõ sau thiếu URL · bỏ
  `10.1513/` · bỏ `/aiua/`.
- 635 test làn Chrome/điều khoản hiện có xanh. Hai test ghim dòng CLI `kiem(a.kiem, a.url, a.doi)` được giữ nguyên bằng nhánh riêng
  cho `--tap-chi`, không sửa test.
