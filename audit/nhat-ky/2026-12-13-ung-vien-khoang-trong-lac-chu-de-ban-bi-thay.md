# 13/12/2026 — Ứng viên khoảng trống lạc chủ đề và bản Cochrane đã bị thay vẫn vào hàng chờ làn Chrome

**Hiện tượng (đo 13/12/2026 khi mở trang Cochrane trong làn Chrome).** Bộ tìm `tools/tim_chung_cu_khoang_trong.py` (đầu ra
`state/khoang-trong-ung-vien.json` → hàng chờ làn Chrome để bác sĩ lấy toàn văn) đưa vào danh sách hai loại ứng viên sai:

1. **Bản bị thay.** Nguồn PMID 17314337 (TORCH, COPD) nhận ứng viên 20464758. Bài này là CD007891.pub2 (2010). Trang Cochrane
   ghi «This is not the most recent version»; bản hiện hành là pub3, ngày 31/05/2013. Esummary thật của 20464758 có
   `"references": [{"reftype": "Update in", "pmid": 23728670, …}]`; bản 23728670 mang «Update of» 20464758.
2. **Lạc chủ đề.** Nguồn 35536541 «Antibiotic prophylaxis for preventing bacterial endocarditis following dental procedures»
   (chủ đề BenhVanTim) nhận các bài sau:
   - 38483067 «Antibiotic prophylaxis for leptospirosis», `khop` = antibiotic + prophylaxis;
   - 40231786 «Prophylactic antibiotics for uterine evacuation procedures…», `khop` = antibiotic + procedure;
   - cùng nguồn đó còn có 41017778 (trầy giác mạc) và 40856178 (chuyển dạ).

**Nguyên nhân gốc.**
- (1) Bộ tìm chỉ lọc theo năm, loại bài và từ chung. Nó không đọc trường `references` (CommentsCorrections) mà esummary trả sẵn,
  nên không biết bài đã có bản cập nhật.
- (2) Luật `khop_chu_de` chấp nhận bất kỳ ≥ 2 từ chung nào. Hai từ đó có thể chỉ là từ CAN THIỆP («antibiotic prophylaxis»,
  «botulinum toxin», «cognitive behavioural») hoặc từ KHUNG THIẾT KẾ («double blind», «open label», «long term»). Các từ này
  không cho biết hai bài bàn cùng một vấn đề. Đo trên bản sao tệp lúc 09:35 (734 nguồn, 459 nguồn có ứng viên, 1910 ứng viên):
  909 ứng viên khớp đúng 2 từ. Các cặp lạc gặp nhiều nhất là «double+blind» (7), «long+term» (5) và «short+term» (5).

**Cách vá (tại nguồn, tất định, không thêm lời gọi mạng khi không có bản cập nhật).**
- **Từ neo.** Từ chung phải gồm ít nhất một TỪ NEO của nguồn hoặc một từ thuộc đoạn đối tượng của chính ứng viên (đối xứng).
  - Từ neo là từ của đoạn ĐỐI TƯỢNG: phần sau giới từ đầu tiên «for/in/among/on», tính tới «: . ; ?». Nếu giới từ đứng sau
    «:», nhãn trước dấu «:» cũng tính.
  - Đoạn rỗng thì lùi về cả tiêu đề. Từ trong `_TU_KHONG_NEO` (khung thiết kế, tên hội, nhóm can thiệp chung, kết cục chung,
    bối cảnh, quần thể) không bao giờ làm neo.
  - Khi so khớp (KHÔNG đổi câu tìm PubMed), hệ mở viết tắt bệnh (COPD, OSA, CKD, PTSD…) và chuẩn chính tả Anh–Mỹ.
  - Phía đối xứng cứu các ca bệnh nằm ở đầu tiêu đề nguồn. Ví dụ nguồn «Vitamin C to Prevent CRPS in Patients With Distal Radius
    Fractures» và ứng viên «Effect of Perioperative Vitamin C on the Incidence of CRPS».
- **Bản hiện hành.** Ứng viên có «Update in» được thay bằng bản cuối chuỗi; theo tối đa 4 bước, mỗi bước một lời gọi esummary.
  - Ứng viên mới mang `thay_ban_cu`; bản cũ ghi vào `ban_bi_thay`. Nhãn rút bài tra lại cho bản mới.
  - Bản hiện hành đã có trong danh sách ⇒ chỉ bỏ bản cũ, không gọi thêm.
  - Không lấy được bản mới ⇒ bản cũ RA KHỎI danh sách, `ly_do` nói rõ «không hỏi được PubMed phần bản cập nhật». Nếu không còn
    ứng viên nào thì `do_duoc: false`, không bao giờ thành «không có bài mới».
  - Hai bản cùng mã Cochrane (`DOI …CDxxxxxx.pubN`) trong một nguồn ⇒ giữ `pubN` cao nhất.
- Ứng viên vẫn là CANDIDATE. Không ghi `watchlist.json`, không đổi `decision`/`gradeLevel`.

**Số đo luật mới trên bản sao tệp lúc 09:35 (ngoại tuyến).**
- Luật neo loại 286/1910 ứng viên (15,0 %): 71 tổng quan liên kết, 42 RCT tương tự, 173 tìm theo từ chủ đề. 37 nguồn không còn
  ứng viên nào.
- Cả bốn bài lạc của nguồn 35536541 đều bị loại. Hai bài đúng chủ đề (35972680, 42677885) vẫn giữ.
- Mẫu ngẫu nhiên 30 bài bị loại:
  - 26 lạc chủ đề thật;
  - 1 loại oan (37185896 «Management of complex regional pain syndrome in trauma and orthopaedic surgery», vì bệnh của ứng viên
    nằm trước giới từ);
  - 1 sai lệch do cách đo (tệp lưu tiêu đề cắt 200 ký tự);
  - 2 ca ranh giới. Sau đó đã thêm từ quần thể vào `_TU_KHONG_NEO`.
- Đổi lại, một số bài cùng can thiệp mà tiêu đề không nêu bệnh sẽ bị loại. Ví dụ «Rapid versus slow withdrawal of antiepileptic
  drugs» cho nguồn «…for people with epilepsy in remission». Ưu tiên này là có chủ ý: mỗi ứng viên lạc tốn một lượt tải trong
  làn Chrome và có thể dẫn sai chứng cứ.
- Bản bị thay không đo được trên tệp cũ: tệp không lưu `references` hay DOI. 0/1910 ứng viên có DOI, và 179 ứng viên là tổng
  quan Cochrane, thuộc nhóm có nguy cơ. Lượt `--ghi --lam-lai` chạy bằng mã mới sẽ thay hoặc bỏ chúng.
- Một chỗ hở còn lại, nói thật: ứng viên có đoạn đối tượng chứa đúng các từ chung nhưng khác quần thể vẫn được giữ, như luật cũ.
  Ví dụ «Pharmacotherapies for sleep disturbances in dementia» cho nguồn về rối loạn giấc ngủ trong suy tim.

**Kiểm hồi quy.**
- `tools/test_kt_neo_chu_de_ban_thay_20261213.py` có 24 test. Mạng NCBI là giả; bản ghi esummary chép đúng khuôn đo thật của
  20464758 và 23728670.
- Đột biến 18/18 bị bắt, sau phục hồi xanh. Các đột biến gồm:
  - bỏ đòi neo; bỏ phía đối xứng; bỏ lùi về cả tiêu đề; bỏ giới từ «in»;
  - «procedure» làm neo; bỏ mở viết tắt; bỏ chuẩn chính tả; bỏ dấu chấm kết đoạn; bỏ nhãn trước «:»;
  - đọc nhầm «Update of»; giữ bản cũ khi thiếu bản mới; không theo chuỗi; không báo thiếu; giữ `pub` thấp; bỏ khử trùng Cochrane;
  - không truyền neo; bản mới mang PMID cũ; không ghi `ban_bi_thay`.
- Fixture `test_tim_theo_tu_khoa_noi_ve_hai_tu_khi_bon_tu_khong_ra` được sửa cho hợp lệ, không nới assertion. Tiêu đề ứng viên
  giả chỉ chung từ can thiệp với nguồn, nên nay thêm «with cognitive decline».
- Mọi bộ test dùng bộ tìm: 151 passed.
- 8 chốt khai ở `sync/nguyen-tac-ket-noi.json` (KN-02 · obsidian). `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅, 277 chốt,
  305 passed; khoá phiên bản 2 giữ nguyên.

**Việc sau khi gộp.** Sau khi lượt nền `--ghi --lam-lai --top 1000` đang chạy bằng mã cũ kết thúc, chạy lại một lượt
`--ghi --lam-lai` bằng mã mới. Khi đó tệp ứng viên và hàng chờ làn Chrome mới hết bản cũ và bài lạc.
