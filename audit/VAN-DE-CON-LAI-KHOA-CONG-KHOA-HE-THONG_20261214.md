# VẤN ĐỀ CÒN LẠI — khoá cổng hai đề tài thật + khoá hệ thống nghiên cứu · 14/12/2026 (đo 18:40–19:50)

> Bác sĩ, nguyên văn (14/12/2026): «Ghi lại các vấn đề còn lại để hoàn thiện khóa cổng,khoá hệ thống một cách trung thực và
> chi tiết».
>
> Mọi dòng dưới đây là số ĐO SỐNG lúc soạn, trên cây chính repo y khoa HEAD `7f191028` (chưa có ba PR đang chờ CI). Không
> trích số cũ. Ký hiệu: 🤖 máy làm được · 👤 thẩm quyền bác sĩ (ghi rõ vai) · ⏳ chờ bên ngoài (CI GitHub, Hội đồng Đạo đức,
> dữ liệu thật). Gói ký kèm lệnh: `audit/GOI-KY-CONG-VA-KHOA-HE-THONG_20261214.md`.
> Cần bác sĩ kiểm chứng.

## 0. Kết luận một đoạn

- **Khoá hệ thống v2: CHƯA khoá.** 7/9 điều kiện 🟢; (8) `ci-ok` và (9) trục chất lượng (lượt đột biến toàn sổ) ⚪ — chỉ đo
  được sau khi ba PR y khoa đang chờ CI gộp xong và chạy một lượt đột biến ≈1,5 giờ trên HEAD cuối.
- **Khoá cổng: không cổng nào của hai đề tài đang khoá ở phiên bản hiện hành mới.** G0/G1 của cả hai đề tài đang MỞ CÓ KIỂM
  SOÁT (CAPA-20261214-01, P-13); G3 giữ khoá v2. G2, G4 chưa ký; G5–G10 chờ dữ liệu thật sau phê duyệt đạo đức.
- **Một chỉ tiêu đã ĐỎ và không tự xanh lại bằng việc sửa thêm:** «0 lần mở khoá do lỗi hệ thống sau mốc 03/12» (bước 4 bác
  sĩ duyệt 03/12) — vi phạm ở cả hai đề tài ngày 14/12 (mục 1.2).

## 1. Khoá hệ thống nghiên cứu v2

### 1.1 Chín điều kiện (`khoa_he_thong.py kiem`, đo 18:40 trên `7f191028`)

| Điều kiện | Kết quả | Còn gì |
|---|---|---|
| (1) Bốn lớp Research Governor | 🟢 kiểm chứng 30 · giám sát agent 7 · quy chuẩn 8 · yêu cầu hoàn thiện 29 | — |
| (2) Tiêu chuẩn hoàn thiện | 🟢 agent 64/64 · điều phối 13/13 · công cụ 6/6 | — |
| (3) Nguyên tắc khoá bằng lời bác sĩ | 🟢 8/8 | — |
| (4) CAPA hệ thống mở | 🟢 3 CAPA hệ thống đều đóng/huỷ | — |
| (5) Sổ đột biến | 🟢 4.243 mã, không trùng | #653 thêm 13 mã (mảnh `g0-toan-van-capa-20261214.json`) |
| (6) Bản sao agent | 🟢 100/100 | gốc #771 và y khoa #653 phải cùng gộp thì bản sao mới trùng byte lại |
| (7) Cây sạch, HEAD = nhánh theo dõi | 🟢 | — |
| (8) `ci-ok` của HEAD | ⚪ | ⏳ CI của HEAD cuối |
| (9) Năm trục | ⚪ chất lượng (khoa học · đạo đức · truy vết · tái lập 🟢) | 🤖 phóng `dot-bien-dinh-ky.yml` trên HEAD cuối |
| Kiểm soát thay đổi sau khoá v1 | 🟢 81 tệp, 17 mục TD | #653 mang TD-20261214-v1-18 |

**Đường găng:** ⏳ yk #652 · #653 · #654 tự gộp (đã bật, CI GitHub đang xếp hàng — lúc 19:44 job ubuntu của #652 chạy hơn
40 phút, các lượt của #653/#654 còn «queued») → 🤖 `tu_keo_repo.py --ap-dung` → 🤖 `gh workflow run dot-bien-dinh-ky.yml
--ref feat/r1-1-2-design-gap-remediation` (≈1,5 giờ) → 🤖 `khoa_he_thong.py kiem` → nếu 9/9 🟢: 🤖 `khoa_he_thong.py ghi
--loi-bac-si "Duyệt Claude API cho hai việc này và đảm bảo hoàn thiện mọi vấn đề sau đó kí cổng và hệ thống giúp tôi"`
(lời đã có, không cần hỏi lại) → PR tệp sổ khoá. Bất kỳ PR nào gộp vào vùng khoá SAU lượt đột biến đều làm (9) hết hiệu lực —
phải đo lại.

### 1.2 Chỉ tiêu hiệu lực biện pháp khoá — 🔴 KHÔNG ĐẠT ở cả hai đề tài (`so_khoa.py hieu-luc`)

- Chỉ tiêu bác sĩ duyệt 03/12/2026 (bước 4): «không còn lần mở khoá nào do lỗi hệ thống», tính từ mốc `2026-12-03T13:00Z`.
- Sau mốc: C1a 2 lần mở do lỗi hệ thống + 3 do quyết định bác sĩ; BTM 2 lần do lỗi hệ thống + 4 do quyết định bác sĩ. Bốn lần mở
  lỗi hệ thống đều là G0/G1 ngày 14/12 (CAPA-20261214-01), ghi cơ chế `LH-04` «cơ chế khác — chưa có biện pháp», và công cụ
  báo «TÁI DIỄN cùng loại» vì hai đề tài cùng một cơ chế.
- Theo thiết kế, lần mở sau mốc là bản ghi vĩnh viễn trong vết kiểm toán — sửa thêm KHÔNG làm chỉ tiêu xanh lại. Hệ quả:
  - Research Governor xếp vào nhóm «vỡ khoá — BIỆN PHÁP KHOÁ CHƯA HIỆU LỰC» của từng đề tài;
  - khoá ĐỀ TÀI (`khoa_de_tai.py`, Study Lock) có điều kiện «hiệu lực biện pháp khoá» ⇒ 🔴, nên Study Lock của cả hai đề tài
    không thể ĐẠT theo luật hiện hành;
  - KHÔNG nằm trong 9 điều kiện của khoá HỆ THỐNG (đo 18:40: (1) vẫn 🟢 sau các lần mở) và KHÔNG chặn khoá lại từng cổng
    (`chuan_khoa.py`/`so_khoa.py chup` không đọc chỉ tiêu này).
- 🤖 Việc máy: danh mục cơ chế `LOI_HE_THONG` (`tools/so_khoa.py`) chưa có mã cho cơ chế «soạn/kiểm khâu từ TÓM TẮT khi kho
  đề tài đã có toàn văn». Biện pháp đã dựng (chốt toàn văn của #653) nhưng chưa gắn vào danh mục ⇒ thêm mã mới (đề xuất
  `LH-05`, biện pháp = `kiem_tong_quan_g0_api` đọc đoạn phương pháp toàn văn + miễn trừ có khai ở `nhat_quan_xuyen_cong`),
  kèm test + đột biến + mục TD. Vết đã ghi `LH-04` không sửa (vết bất biến). Làm SAU khi #653 gộp.
- 👤 Quyết định của bác sĩ (thuộc TQ — đổi luật đã duyệt): (A) giữ nguyên chỉ tiêu và mốc — vi phạm 14/12 được ghi nhận vĩnh
  viễn, Study Lock hai đề tài không đạt điều kiện này; (B) đặt mốc biện pháp MỚI sau khi `LH-05` có hiệu lực, lần mở 14/12 thành
  đường nền; (C) hoãn. Hệ chưa đổi gì; khuyến nghị **A** — chỉ tiêu được đặt để phát hiện đúng loại sự cố này, dời mốc sau khi
  vi phạm sẽ che kết quả đo. Khoá cổng và khoá hệ thống vẫn đi tiếp được dưới A.
- **Cập nhật 19:15:** thêm phương án **D — đóng vòng theo cơ chế** (PR nháp yk #655 + gốc #775; mã LH-05 đã có trong PR): không
  dời mốc, không xoá lần lỗi, chỉ tiêu nguyên văn luôn in số thật; 🔴 khi biện pháp chưa dựng/chưa hiệu lực hoặc lỗi tái diễn
  sau biện pháp. Khuyến nghị chuyển sang **D** vì A không có lối ra cho khoá đề tài. Trình ở
  `audit/GOI-QUYET-DINH-LOI-RA-KHOA_20261214.md` Q1.

### 1.3 Báo cáo kiểm đề cương bằng Claude API là ảnh chụp TRƯỚC khi sửa

- Sáu báo cáo (A12 · phản biện máy · kiểm tổng quan G0, × hai đề tài; lượt 14/12 16:57–17:02, 3,26 USD) đang 🟢 «mã băm khớp»
  trên cây chính — vì cây chính chưa có bản sửa. Khi #652/#654 gộp, nội dung đổi ⇒ báo cáo không còn khớp bản mới.
- Kiểm lại bằng API trên bản đã sửa ≈3,3 USD — 👤 chỉ chạy khi bác sĩ duyệt chi mới. Phần cục bộ của chốt mới (#653) đã đo
  chạy khô 0 USD: C1a 25/25, BTM 18/18 bài có tệp toàn văn tìm được đoạn phương pháp.

## 2. Đề tài C1a `hai-long-benh-nhan-C1a-BVQY175`

Sổ khoá: G0 v3 hiện hành (bản nháp v4) · G1 v2 hiện hành (bản nháp v3) · G3 v2 hiện hành. Sổ cái phê duyệt: 11 bản ghi, tất cả
ký `ed1` theo vai; G2 chưa từng ký.

| Cổng | Trạng thái đo | Việc còn lại theo thứ tự |
|---|---|---|
| G0 | `PASS_G0_CONFIRMED` (chấm sống), đang mở bởi CAPA-20261214-01 | ⏳ #652 gộp · 👤 PI sửa `novelty_justification` (gói ký 2.0a — câu hiện tại khẳng định «chưa thấy nghiên cứu gắn hài lòng với thời gian chờ lấy từ mốc HIS», trái toàn văn [7] doi:10.52163/yhc.v67i7.5934) rồi ghi `dau_van_tay_chot` mới (`e5da2ebb3bc8910f` nếu dán đúng câu đề xuất) · 🤖 `so_khoa.py chup --ghi` ⇒ G0 v4 |
| G1 | `PASS_G1_CONFIRMED` (đo cả trên nhánh #652: G1-HUMAN-08 vẫn gắn đúng nội dung) | 🤖 khoá lại cùng lượt chụp ⇒ G1 v3 |
| G3 | khoá v2, giữ | CAPA ghi `ly_do_khong_mo` G3 (nguồn G3 không đổi); `chuan_khoa` kiểm lại khi chụp |
| G2 | `READY_FOR_IRB_SUBMISSION` trên bản CŨ | 🤖 sinh lại hồ sơ G2 sau khi G0/G1 khoá (đề cương nộp đổi ở #652) và chấm lại · ⏳ quyết định thật của Hội đồng Đạo đức · 👤 ký G2 vai IRB (gói ký 2.1). 8 ô giữ chỗ chỉ điền SAU phê duyệt (số IRB, ngày, mã OSF…) — không chặn nộp |
| G4 | `DRAFT_NEEDS_HUMAN_CONTENT` | 👤 ba ô SAP: §5 thống kê viên chọn cách tính KTC trung gian (hệ khuyến nghị bootstrap theo cụm bàn khám — Tingley 2014), §19 họ tên/đơn vị nhà thống kê, §19 SOP đơn vị · 👤 G4-HUMAN-08 xác nhận lại dấu vân tay · 👤 **ký lại G4 vai STATISTICIAN**: sổ cái có bản ký G4 ngày 18/11 nhưng gắn SAP cũ (băm `d854c16f…` ≠ hiện tại `08d34072…`) nên không còn hiệu lực |
| G5–G9 | chưa tới lượt / chờ dữ liệu | ⏳ dữ liệu thật thu sau phê duyệt đạo đức; G6 đặc tả phân tích 🟠 (SAP đổi sau khi soạn đặc tả) — 🤖 soạn lại sau khi G4 khoá (bản sửa `partial_po` đã đo GO 12/12) |
| G10 | `DRAFT_ASSEMBLED_NEEDS_COMPLETION` | 🤖 sinh lại gói từ nguồn đã sửa sau G4 · 👤 PI ký G10 mới. Sổ cái còn bản PI duyệt G10 ngày 28/10 gắn gói cũ — không còn hiệu lực theo băm; khi ký lại nên kèm bản thu hồi (REJECTED) cho gói cũ như các lần 17/10, 18/10, 28/10 |

CAPA của C1a:
- **CAPA-20261214-01** (`DANG_KHAC_PHUC`, hạn 13/01/2027): khắc phục G0 · G1 (xong khi #652 gộp) + G0 bước chủ nhiệm (2.0a);
  phòng tái diễn chốt máy + dạy agent (xong khi #653 và gốc #771 gộp) → 🤖 `CHO_DANH_GIA_HIEU_LUC` → 🤖 `danh-gia` (chạy lại
  chốt, mã 0) → khoá lại G0/G1 → 🤖 `dong`.
- **CAPA-20261203-01** (`DANG_KHAC_PHUC`, **hạn 20/12/2026 — còn 6 ngày**): còn khắc phục G4 (SAP đã sửa nguồn trích, chờ
  thống kê viên ký) và G10 (sinh lại sau G4). Không thể xong trước khi G0/G1 khoá lại, G2 có quyết định đạo đức và G4 được ký
  ⇒ gần như chắc QUÁ HẠN. 👤 Lựa chọn: dời hạn bằng `capa.py cap-nhat` kèm lý do (chuỗi phụ thuộc CAPA-20261214-01 + quyết định
  đạo đức), hoặc để quá hạn và hệ báo đỏ. Khuyến nghị: dời hạn, ghi rõ phụ thuộc.

Nhất quán xuyên cổng (đo 19:20): 28/29 🟢; trục mở duy nhất là đặc tả G6 (🟠, khâu sau — chưa tới lượt).

Research Governor (lượt 11:45Z, `governor_nghien_cuu.py luot --study …`): **🔴 vỡ khoá 2 · việc hệ 5 · chờ tới lượt 5 · chờ
người 0 · chưa đo được 0.**
- Vỡ khoá 2 = hai lần mở G0/G1 do lỗi hệ thống (mục 1.2).
- Việc hệ ngoài các mục đã nêu: ma trận 8 nguyên tắc còn ô ⚪ **TN-DD-04** (riêng tư ở khâu ghép mốc HIS — «đạt có điều kiện»,
  chưa có phép đo) — 🤖 hệ phải dựng phép đo.
- Ma trận 8 nguyên tắc đề cương: 128 🟢 · **2 🔴** · 14 ⚪. Cả hai ô đỏ thuộc khâu G6 (chưa tới lượt): (1) công thức biến phái sinh
  `PhieuHopLe` đổi sau khi duyệt ⇒ 👤 thống kê viên/PI duyệt lại công thức (`bien_phai_sinh`) khi G6 tới lượt; (2) đặc tả phân
  tích G6 lệch SAP hiện tại ⇒ 🤖 soạn lại sau khi G4 khoá. 14 ô ⚪ là phép đo hệ còn phải xây — không bao giờ tính là đạt.
- Chờ tới lượt: G5-AUTO-14 (ngưỡng sai nhập liệu chưa khai), TN-KQ-01 (chưa có dữ liệu), phiếu Hội đồng Khoa học HDKH:1–4 ⚪
  (mục 5), hai mục G6 ở trên. Quản trị dữ liệu: D3 «cần xem».
- Bảng điểm nội bộ 91,7/100 (thang nội bộ, không phải chuẩn quốc tế; G0 83,3 vì đang mở).

## 3. Đề tài BTM `btm-dtd2-ngoai-tru-BVQY175`

Sổ khoá: G0 v2 hiện hành (bản nháp v3) · G1 v2 hiện hành (bản nháp v3) · G3 v2 hiện hành. Chưa có sổ cái phê duyệt.

| Cổng | Trạng thái đo | Việc còn lại theo thứ tự |
|---|---|---|
| G0 | trên nhánh #654: mọi tiêu chí máy ✅, chỉ G0-HUMAN-07 🟡 | ⏳ #654 gộp · 👤 PI đọc lại bảng G0 đã sửa rồi chốt lại PICO: `dau_van_tay_chot = "1dac6dadc7bebc1c"`, `reviewed_at` mới (gói ký 2.0b) · 🤖 chụp khoá ⇒ G0 v3 |
| G1 | trên nhánh #654: mọi mục ✅ trừ «hoàn thiện G0 trước» | 🤖 khoá lại cùng lượt ⇒ G1 v3 |
| G3 | khoá v2, giữ | như C1a |
| G2 | `DRAFT_NEEDS_HUMAN_COMPLETION` | 👤 một ô trước khi nộp: `gate_params.G2.tra_dang_ky_khac` «đăng ký trong nước: [CẦN BÁC SĨ TỰ TRA]» (ghi ngày tự tra) · 🤖 sinh lại hồ sơ G2 + chấm · ⏳ quyết định Hội đồng Đạo đức · 👤 ký G2 vai IRB, `--g2-recruitment-mode RETROSPECTIVE_SECONDARY_DATA`. 3 ô chỉ điền sau phê duyệt |
| G4 | `DRAFT_NEEDS_HUMAN_CONTENT` | 🤖 soạn §19 «Khung quản trị và báo cáo SAP» (Gamble 2017/Hiemstra 2019 — hiện VẮNG, như C1a đã chèn 13/12) · 🤖 ghi lại hợp đồng SAP `hop_dong_sap.py ghi` (SAP đổi sau khi lập hợp đồng — đây cũng là trục 🔴 duy nhất của nhất quán xuyên cổng) · 👤 năm xác nhận của thống kê viên/PI ở `gate_params.G4`: rà EPV/VIF (§5), cơ chế dữ liệu thiếu (§6), subgroup/đa so sánh tiền định, `reviewed_by_role`, `reviewed_at` · 👤 ký G4 vai STATISTICIAN. Hai việc 🤖 làm SAU khi G0/G1 khoá và G2 xong (NGUYÊN TẮC TỔNG — không sửa khâu sau trước) |
| G5–G10 | chưa tới lượt | ⏳ dữ liệu thật hồi cứu sau phê duyệt đạo đức |

CAPA của BTM: **CAPA-20261214-01** (`DANG_KHAC_PHUC`, hạn 13/01/2027) — khắc phục G0 · G1 (xong khi #654 gộp), phòng tái diễn
2 chốt máy + dạy agent (xong khi #653, gốc #771 gộp) → đánh giá hiệu lực → khoá lại → đóng. Bốn CAPA cũ của BTM đều `DONG`.

Research Governor (lượt 11:45Z): **🔴 vỡ khoá 2 · việc hệ 3 · chờ tới lượt 12 · chờ người 1 · chưa đo được 0.** Ma trận 8
nguyên tắc đề cương: 125 🟢 · 0 🔴 · 19 ⚪ (⚪ = phép đo hệ còn phải xây). Chờ tới lượt gồm 7 mục G5 (cổng G5 chưa chạy), TN-KQ-01
(chưa có dữ liệu), **TN-QC-05** (luật kiểm dữ liệu DQ01 cần ngày phê duyệt đạo đức T0 — 👤 PI nhập `study_meta.json →
irb_approval_date` SAU khi có quyết định), hợp đồng SAP, alpha, phiếu HDKH:1–4. Chờ người 1 = MT-09 dưới đây.

Nhất quán xuyên cổng (đo 19:20 trên cây chính, trước #654): 🔴1 🟡1 ⚪1 / 27 trục —
- 🔴 hợp đồng SAP máy đọc lệch SAP (thuộc G4, «chưa tới lượt»);
- ⚪ alpha chỉ ghi ở ≤ 1 nơi — chưa đủ để so (KHÔNG phải khớp); nguồn còn thiếu ở G4 và G10, so được khi hai khâu đó được làm lại;
- 🟡 ma trận mục tiêu: MT-09 «SAP chưa gọi đúng tên biến» ×1 (MT-08 = công thức biến phái sinh chờ thống kê viên/PI duyệt) —
  sửa ở G4.
Trước #654 còn thêm 🟡 «TLTK trích bài G0 đã sàng là lạc đề: 41358893»; đo bản công cụ #653 trên dữ liệu #654 ⇒ 🟢.

Bộ kiểm đề cương nộp: K14 đỏ vì 3 mục tiêu — đã có quyết định cho qua TQ-03 của bác sĩ trong sổ QMS (stt 88, 13/12); K20 21
ô ⚪ «chưa đo được» (ma trận 8 nguyên tắc — ô chưa có phép đo, việc hệ xây tiếp; không bao giờ tính là đạt); K21 đọc 1134/1134.

## 4. Việc chung đang dở của lượt này

| Việc | Ai | Trạng thái |
|---|---|---|
| yk #652 dữ liệu C1a | ⏳ CI → tự gộp squash | windows 3/3 pass, ubuntu đang chạy |
| yk #653 chốt toàn văn G0 + TD-v1-18 | ⏳ CI → tự gộp squash | đang xếp hàng |
| yk #654 dữ liệu BTM | ⏳ CI → tự gộp squash | đang xếp hàng (thứ tự gộp không đổi kết quả cuối: nhánh đích `strict=false`) |
| gốc #771 bản gốc agent `tong-quan-y-van` | ⏳ CI → tự gộp merge | đang xếp hàng |
| Đánh «xong» các mục khắc phục/phòng ngừa có PR của hai CAPA-20261214-01 | 🤖 | sau khi các PR gộp và cây chính kéo về |
| Mã cơ chế `LH-05` cho danh mục lỗi hệ thống | 🤖 | sau #653 (mục 1.2) |
| Lượt đột biến toàn sổ + đo/ghi khoá hệ thống v2 | 🤖 | sau ba PR y khoa (mục 1.1) |

## 5. Thứ tự đề xuất để khoá cổng (đường ngắn nhất)

1. ⏳ Ba PR y khoa + gốc #771 gộp → 🤖 kéo cây chính, cập nhật hai CAPA.
2. 👤 PI: 2.0a (C1a — sửa câu tính mới, chốt lại) và 2.0b (BTM — chốt lại PICO). Hai bước này độc lập, làm cùng lúc được.
3. 🤖 Chụp khoá G0/G1 hai đề tài → đánh giá hiệu lực → đóng CAPA-20261214-01.
4. 👤 BTM: tra đăng ký trong nước. 🤖 Sinh lại hồ sơ G2 hai đề tài, chấm `g2_quality_gate`.
   👤 Hội đồng Khoa học máy: cả hai đề tài **chưa có biên bản Hội đồng Khoa học còn hiệu lực cho đúng bản đề cương hiện hành**
   (phiếu HDKH:1–4 ⚪) — sau #652/#654 đề cương đổi lần nữa. Triệu tập là quyết định của bác sĩ (Batch API, tính phí). Ước chi
   đo 19:50 bằng `hoi_dong_khoa_hoc.py uoc-tinh` (0 gọi API): C1a ≈1,06 USD điển hình, trần 3,87 USD; BTM ≈0,95 USD, trần
   3,41 USD. Nên triệu tập trên bản đề cương SAU khi G0/G1 khoá lại, để biên bản gắn đúng bản nộp.
5. ⏳ Nộp Hội đồng Đạo đức → 👤 ký G2 (IRB) khi có quyết định.
6. 👤 C1a: ba ô SAP + ký lại G4 (STATISTICIAN). 🤖 BTM: §19 + hợp đồng SAP; 👤 năm xác nhận + ký G4.
7. 🤖 Sinh lại G6 đặc tả (C1a), G10 (C1a) → 👤 PI ký G10 → 🤖 đóng CAPA-20261203-01 (C1a).
8. ⏳ Dữ liệu thật → G5 … G10 theo trình tự.

Song song, không phụ thuộc đề tài: khoá hệ thống v2 (mục 1.1) và quyết định chỉ tiêu hiệu lực (mục 1.2).

Các ô hồ sơ Hội đồng Đạo đức bác sĩ đã dặn để trống và tự điền sau — không tính vào danh mục trên.

Cần bác sĩ kiểm chứng.
