# 13/12/2026 — Cổng nội dung toàn văn loại nhầm toàn văn tiếng Trung (PMID 35435192)

Cùng họ với `2026-12-13-cong-toan-van-de-muc-div-jama.md` (PR #746) và `2026-12-13-cong-toan-van-loai-nham-tom-luoc-guideline.md`
(PR #742): cổng đọc sai một HÌNH trang có thật, không phải ngưỡng sai.

**Hiện tượng.** Ngày 13/12, làn Chrome tải `~/Downloads/PMID-35435192_phien.html` (53 819 byte). Bài là Beijing Da Xue Xue Bao Yi
Xue Ban, toàn văn tiếng Trung trên Europe PMC (PMC9069046). Vùng `#fulltextcontent` có 10 793 ký tự, đề mục «1. 资料与方法 ·
2. 结果 · 3. 讨论». Lệnh `python3 tools/lan_chrome.py nhan` từ chối với thông báo «không đủ dấu hiệu toàn văn (1270 từ thân bài,
2 nhóm đề mục IMRaD, 5 mục; bỏ 1 khối hậu bài)».

**Nguyên nhân gốc.** Hai lỗi trong `gom_toan_van_dashboard` và bản sao của nó ở `verify_dashboard` (cổng BH161):

1. Đếm từ bằng `len(x.split())`. Chữ Hán không có khoảng trắng, nên cả một đoạn tiếng Trung chỉ được tính là một «từ». Lỗi nằm ở
   cả ba chỗ cổng đếm từ: thân bài, mỗi mục (`SO_TU_MOT_MUC`) và nhánh chữ thô không thẻ.
2. `NHOM_IMRAD` chỉ có đề mục tiếng Anh. Trên tệp thật, 0 nhóm đến từ thẻ đề mục. Hai nhóm «đếm được» là từ khoá cũ
   «Methods/Results» nằm trong tóm tắt tiếng Anh.

**Hiệu chỉnh (hẹp, không đổi ngưỡng).**

- Một hàm đếm «từ tương đương» dùng chung: `gom_toan_van_dashboard.dem_tu`, bản sao `verify_dashboard._dem_tu_kho`. Công thức:
  token khoảng trắng của phần không phải CJK, cộng số ký tự CJK (Hán · Kana · Hangul) chia 2. Dấu câu CJK (「，。：（）」) không
  tính là từ. Văn bản không có ký tự CJK cho đúng bằng `len(x.split())`.
- Chia 2 là ước bảo thủ, đo trên chính ca thật: tóm tắt tiếng Trung có 332 chữ Hán, cộng token Latin ra 282 từ tương đương. Tóm
  tắt tiếng Anh song song có 394 từ. Hàm được dùng ở MỌI chỗ cổng đếm từ, trong cả hai bản cổng.
- Đề mục IMRaD tiếng Trung, giản thể và phồn thể, thêm vào `NHOM_IMRAD_CJK` theo đúng nhóm:

  | Nhóm | Đề mục |
  |---|---|
  | mở bài | 引言 · 前言 · 背景 |
  | phương pháp | 资料/資料/材料/对象/對象 + 与/與/和 + 方法 · 方法 |
  | kết quả | 结果 · 結果 |
  | bàn luận | 讨论 · 討論 |

  Đề mục chỉ được tính khi là THẺ đề mục (fullmatch, có thể có số thứ tự «1.», «1 », «一、»). Không thêm vào `_NHOM_TU_KHOA_CU`:
  luật đó khớp chuỗi con trong thân bài, mà «方法/结果/讨论» có trong câu văn thường, nên thêm vào đó là nới.
- Chiều chặt đi kèm. Chữ Hán nay được đếm, nên danh mục tham khảo tiếng Trung cũng bị bỏ khỏi thân bài như References
  (`DE_MUC_HAU_BAI_CJK`: 参考文献 · 參考文獻). «摘要» được nhận là tóm tắt (`DE_MUC_TOM_TAT_CJK`), nên tiểu mục 方法/结果 trong tóm
  tắt không tính. Nếu thiếu hai luật này, một trang tường phí có 13 000 chữ Hán tham khảo sẽ lọt qua ngưỡng 6000 «guideline dài».
- Không đổi hằng số hay ngưỡng nào; hằng số tiếng Anh giữ nguyên từng byte.

**Kết quả trên tệp thật (chỉ đọc).**

| | Kết luận | Lý do |
|---|---|---|
| Trước khi vá | ✗ | 1270 từ thân bài, 2 nhóm IMRaD, 5 mục |
| Sau khi vá | ✓ | 2737 từ thân bài, 3 nhóm đề mục IMRaD (bằng thẻ), 8 mục nội dung, bỏ 1 khối hậu bài |

Chỉ tính phần từ «1. 资料与方法» trở đi (bỏ hai tóm tắt và đoạn mở bài), thân bài còn 1 900 từ tương đương, vẫn đạt luật bài ngắn
(≥ 1500 từ, 3 nhóm bằng thẻ, 8 mục). `verify_dashboard` cũng kết luận ✓.

**Đo tác động trên kho (13/12).** Chạy cổng cũ (origin/master 0c52f951) và cổng mới trên cả 1 563 tệp HTML của
`EBM-Dashboards/toan_van_oa`; 103 tệp trong đó có ký tự CJK.

- 0 tệp đổi kết luận.
- Hai bản cổng mới (`gom` và `verify_dashboard`) cho cùng kết luận trên cả 1 563 tệp.

**Kiểm hồi quy.** Tệp `tools/test_cong_toan_van_cjk_20261213.py`, 81 ca. Fixture là HTML tổng hợp cùng hình trang Europe PMC; chữ
Hán sinh từ một bảng chữ cố định, không chép bài. Các nhóm ca:

- Hàm đếm trên chuỗi trộn Anh–Trung–Nhật–Hàn, chữ Hán mở rộng B; chuỗi không có CJK đếm đúng như cũ.
- Toàn văn tiếng Trung qua cả hai bản cổng, đọc đúng 3 nhóm, 7 mục, bỏ References.
- 22 dạng đề mục vào đúng nhóm ở cả hai bản; câu chứa chữ «结果/方法» không thành đề mục.
- Trang tiếng Trung chỉ có tóm tắt («摘要» hoặc «Abstract») bị cả hai bản từ chối.
- Bài ngắn tiếng Trung 3 mục ≈ 1 950 từ tương đương bị từ chối, giống bài tiếng Anh cùng cỡ.
- Tham khảo tiếng Trung dài là hậu bài; «摘要» là tóm tắt.
- 12 trang tiếng Anh (Nature tường phí, SAGE, CMAJ, guideline dài, trang giới thiệu kho, chữ thô…) giữ nguyên kết luận ở cả hai bản.
- Hai bản cổng cùng mẫu, cùng kết luận; hai bản `verify_dashboard` trong git trùng byte.
- `--nhan` đầu-cuối: toàn văn tiếng Trung vào kho không cần tra PubMed, kiểm kho ngoại tuyến đồng ý; trang chỉ tóm tắt bị từ chối.

Kiểm đột biến 28/28 đỏ đúng test rồi xanh lại:

- Trên bản `gom` (13): bỏ chia 2; bỏ đếm CJK; bỏ tách dấu câu CJK; bỏ từng nhóm đề mục Trung (×4); bỏ hậu bài 参考文献; bỏ tóm tắt
  摘要; đếm mục bằng `split`; đếm thân bài bằng `split`; nhánh chữ thô bằng `split`; bỏ cộng `NHOM_IMRAD_CJK`.
- Trên bản `verify_dashboard` (13): cùng 13 đột biến, áp vào cả hai bản trong git.
- Chỉ sửa một bản cổng (2): `verify_dashboard` để mã cũ; `gom` để mã cũ.
- Mã cũ origin/master ở cả hai bản: 59 ca đỏ.

Chốt đã khai ở `sync/nguyen-tac-ket-noi.json` ô KN-02 (EndNote · Obsidian).

**Phòng tái diễn.**

- Mọi ngưỡng số từ của cổng đi qua MỘT hàm đếm, cả hai bản cổng. Test khoá mẫu CJK, nhóm đề mục và kết luận của hai bản bằng nhau.
- Chiều chặt luôn đi cùng chiều đếm: đếm được chữ của một ngôn ngữ thì phải bỏ được danh mục tham khảo của ngôn ngữ đó.

**Bẫy.**

- Bản `verify_dashboard.py` ngoài git (`EBM-Dashboards/tools/`, `EBM_MASTER/skill_assets/`) chỉ nhận luật mới sau
  `python3 tools/dong_bo_scanner_giam_sat.py --ap-dung` trên cây chính sau khi gộp. Trước đó cổng BH161 bản chạy vẫn mù chữ Hán.
- Chưa thêm đề mục tiếng Nhật/Hàn (vd 考察, はじめに, 서론). Hàm đếm đã đúng cho cả ba ngôn ngữ, nhưng trang tiếng Nhật/Hàn chỉ qua
  luật cấu trúc chung. Gặp ca thật thì đo tệp trước rồi mới thêm mẫu.
- Cổng ĐỊNH DANH của tầng Unpaywall (`kiem_dinh_danh_upw`) vẫn cắt «trang» bằng `split()`. Đó là cổng khác (đối chiếu tiêu đề, không
  phải cổng nội dung) và không đổi ở đây.
