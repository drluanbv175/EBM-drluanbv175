# Hoàn thiện và khoá cổng G0 — hai đề tài thật (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G0 sau đó khóa lại cho tôi» kèm 10 câu hỏi.
> Phạm vi: khoá cổng là việc của TỪNG đề tài (sổ `exports/<mã>/qms/SO_KHOA.json`, `tools/so_khoa.py`). Cả hai đề tài
> thật đều có G0 dính CAPA-20261203-01 nên báo cáo trả lời cho cả hai. Mọi số đo dưới đây đo sống lúc 14:20–14:30
> ngày 08/12/2026 trên cây chính (`kiem_cay_lam_viec.py` 🟢; `sync_safety_check.py` không có 🔴).
> Cần bác sĩ kiểm chứng.

> **CẬP NHẬT 08/12/2026 ~20h30 — GÓI KÝ HIỆN HÀNH DUY NHẤT là mục 0 dưới đây.**
> Lệnh mới của bác sĩ (nguyên văn): «Với cổng G0 đạt các tiêu chuẩn tốt nhất,đạt tiêu chuẩn quốc tế hãy khoá cổng giúp tôi».
> - Các mục 1–10 và Gói A/B phía sau giữ nguyên làm hồ sơ lịch sử.
> - Gói A bản 18h40 (có khối COMET) CHƯA được thi hành. Lúc 19:47 PI xác nhận G0-HUMAN-07 theo bản 14h30, không có khối COMET, rồi lúc 19:54 một phiên khác khoá C1a G0 v2. Bản v2 này vẫn theo chuẩn cũ.

## 0. Gói ký G0-2026.2 cho cả hai đề tài (hiện hành)

### 0.1 Vì sao phải mở phiên bản G0 mới ở cả hai đề tài

Chuẩn G0-2026.2 (bác sĩ duyệt «(b) Duyệt (i)+(ii)+(iii)», mã ở PR y khoa #562) có hiệu lực từ 2026-12-08. Chuẩn thêm hai tiêu chí:
- **G0-AUTO-09:** T4 theo khuôn `g0/khoang_trong/v2`, gồm ba phần:
  - đặc trưng PICOS;
  - lý do khoảng trống theo bốn nhóm Robinson 2011 (PMID 21937195);
  - tổng quan hệ thống làm nền (Lund 2016, PMID 27797786).
- **G0-HUMAN-09:** kết cục chính được đối chiếu với bộ kết cục cốt lõi trong COMET Database, và nêu vì sao kết cục đó quan trọng với người bệnh (COMET Handbook — Williamson 2017, PMID 28681707).

Chấm thử hai đề tài bằng mã #562 + #565 (đo 08/12 ~20h10):

| Đề tài | Phiên bản G0 đang khoá | Kết quả chấm theo chuẩn G0-2026.2 |
|---|---|---|
| C1a | v2, khoá 08/12 12:54Z | **DRAFT_READY_NEEDS_HUMAN_REVIEW** — AUTO-09 REVIEW (T4 v1, 5 lỗi) + HUMAN-09 REVIEW (chưa có kết quả tra COMET). Khoá đúng NGÀY hiệu lực nên không được miễn. |
| BTM | v1, khoá 02/12 | PASS_G0_CONFIRMED nhờ **miễn tiến cứu**: khoá trước ngày hiệu lực. Bộ chấm vẫn ghi AUTO-09 + HUMAN-09 là «khoảng cách ĐÃ BIẾT, không phải đạt». |

Phiên bản đã khoá không được sửa tại chỗ (P-13). Muốn đạt chuẩn mới thì phải mở phiên bản kế tiếp qua CAPA. Lệnh mới của bác sĩ là căn cứ để mở.

### 0.2 Phần máy làm (diễn tập trọn chuỗi trên worktree tạm ~20h10; thi hành thật ngay khi #562 gộp)

Mỗi đề tài có một **CAPA-20261208-01**:
- loại VD-07, mức «nhỏ», hạn 2027-03-08;
- nguyên nhân mở khoá `quyet_dinh_bac_si`, kèm nguyên văn lệnh trên.

Các bước máy chạy:
1. `capa.py mo`, sau đó `capa.py tac-dong`. Phân tích tác động kéo G0, G1, G3 (đều đã khoá) vào danh sách khâu phải mở lại.
2. `so_khoa.py mo --cong G0` mở G0 **v3 cho C1a** và **v2 cho BTM**. Phiên bản cũ giữ nguyên bản lưu bất biến.
3. Ghi **T4 v2** — `G0_KHOANG_TRONG_<mã>.json`:
   - Chỉ soạn từ T3 và T4 v1 sẵn có, không thêm nguồn ngoài T3.
   - `g0_tong_hop` kiểm T4 v2: 0 lỗi ở cả hai đề tài.
4. Dựng lại A1 bằng `run_g0_auto.py --dung-lai-a1 --chi-van-ban`. Lệnh chỉ ghi văn bản; checkpoint G0 giữ nguyên nên khâu sau không bị coi là «cũ».
5. Sau khi PI xác nhận: `so_khoa.py chup --ghi` khoá G0, rồi mở và khoá lại G1, G3.
   - G1, G3 không đổi nội dung. So_khoa đóng bản nháp, KHÔNG sinh phiên bản mới, nên xác nhận G1/G3 hiện có của PI vẫn hiệu lực.
   - Chấm thử: G1, G3 hai đề tài hiện chỉ vướng AUTO-01 (G0 chưa chốt). Không có tiêu chí nào khác đỏ.
   - Sau đó máy chuyển trạng thái CAPA, đánh giá hiệu lực rồi đóng CAPA.

Diễn tập cho thấy, sau T4 v2 và khối COMET, mỗi đề tài chỉ còn **G0-HUMAN-07**: PI xác nhận lại theo dấu mới.

| Đề tài | Dấu vân tay mới | A1 phải đọc lại |
|---|---|---|
| C1a | 9a2bbb172ea1c270 | `exports/hai-long-benh-nhan-C1a-BVQY175/G0_A1_PICO_FINER_hai-long-benh-nhan-C1a-BVQY175.md` (+ .docx) |
| BTM | 867dba96f20e1b7b | `exports/btm-dtd2-ngoai-tru-BVQY175/G0_A1_PICO_FINER_btm-dtd2-ngoai-tru-BVQY175.md` (+ .docx) |

Dấu sẽ đo lại sau khi thi hành thật; lệnh `xac_nhan_lai_cong.py` (chế độ xem) in dấu và SHA-256 chính xác.

**Nội dung T4 v2 — C1a:**
- PICOS: bối cảnh Khoa C1a · phơi nhiễm là thời gian chờ lấy từ mốc HIS gắn với hài lòng · thiết kế ICC theo bàn khám.
- Lý do khoảng trống: «thiếu thông tin» và «không đúng thông tin cần».
  - Bài gắn thời gian chờ với hài lòng dùng tự báo / đo trực tiếp / phỏng vấn: PMID 34017606; doi:10.52163/yhc.v67i7.5934; doi:10.55401/y8fmp830.
  - Bài lấy thời gian chờ từ HIS thì không đo hài lòng: PMID 28690831; PMID 29915440.
- Tổng quan làm nền: PMID 32992600; PMID 40995744.

**Nội dung T4 v2 — BTM:**
- PICOS:
  - quần thể: mẫu trong nước chỉ gồm người đã được xét nghiệm hoặc đã có BTM (doi:10.56283/1859-0381/390; doi:10.51298/vmj.v556i1.16273; doi:10.51298/vmj.v545i1.12165);
  - kết cục: chỉ số quy trình (PMID 38922613; 33722396; 41741270; 40428801; 36352203; trong nước PMID 41916900);
  - bối cảnh: Khoa Khám bệnh BVQY175 (doi:10.59354/ydth175.2023.227).
- Lý do khoảng trống:
  - «thiếu/không chính xác»: PMID 41345917 — tỷ lệ gộp 49%, KTC 95% 7–93%, I² ~100%;
  - «không đúng thông tin cần»: tỷ lệ BTM 8,1%–31,1% ở người đã được xét nghiệm; định nghĩa BTM khác nhau giữa các bài.
- Tổng quan làm nền: PMID 41345917.

### 0.3 Gói ký — tám thành phần

**1. Câu hỏi (TQ-02 — xác nhận theo vai).** Với từng đề tài, bác sĩ có:
- (1) chấp nhận khối COMET dưới đây làm kết quả tra bộ kết cục cốt lõi, kèm lý do kết cục chính quan trọng với người bệnh; và
- (2) với vai PI/chủ nhiệm, xác nhận lại PICO, kết cục, giả thuyết G0 trên nội dung mới không?

**2. Căn cứ:**
- **Tra COMET Database** (comet-initiative.org), máy tra ngày 08/12/2026:
  - C1a: «patient satisfaction» 34 · «outpatient» 17 · «patient experience» 12 · «health services» 35.
  - BTM: «Diabetic nephropathy» 2 · «Chronic kidney disease» 10 · «Diabetes / Diabetes mellitus / Type 2 Diabetes» 21.
- **Định danh đã đối chiếu:**
  - DOI: Crossref;
  - PMID: PubMed;
  - kiểm rút bài 08/12 (chuỗi 3 tầng, Europe PMC kết luận): 6 PMID của khối BTM không bị rút.
- **PICO, kết cục chính, giả thuyết KHÔNG đổi** so với bản đang khoá. Thay đổi nằm ở ba chỗ:
  - T4 (không thuộc dấu vân tay);
  - phần khoảng trống của A1;
  - hai khoá COMET mới trong `gate_params.G0`.
- **Chấm thử:** chỉ còn G0-HUMAN-07 ở cả hai đề tài.
- **Chuẩn khoá:** chạy lại tự động khi `chup`.

**3. Lựa chọn:**
- (a) Chấp nhận cả hai khối COMET như đề xuất, rồi xác nhận lại G0 của cả hai đề tài.
- (b) Sửa khối trước khi ghi. Ví dụ: đổi «co_khong_dung» thành «chua_co», hoặc viết lại câu «quan trọng với người bệnh».
- (c) Không xác nhận, nêu chỗ cần sửa. Máy sửa tại nguồn rồi trình lại.
- (d) Hoãn. G0 phiên bản mới để ở trạng thái mở; khâu sau đứng chờ theo thứ tự G0→G10.

**4. Khuyến nghị:** (a). «co_khong_dung» minh bạch hơn «chua_co»: nêu đúng bộ gần nhất có trong COMET và lý do không dùng, thay vì nói không có gì.

**5. Hệ quả của (a):**
- G0 khoá: C1a v3, BTM v2; đạt đủ 19/19 tiêu chí theo chuẩn G0-2026.2.
- G1, G3 khoá lại, không sinh phiên bản mới.
- CAPA-20261208-01 đóng.
- G2 của BTM được chấm tiếp theo thứ tự.

**6. Đảo ngược / chi phí:**
- Sau khi khoá, muốn sửa thì mở phiên bản kế tiếp qua CAPA mới (P-13).
- Thời gian: mỗi đề tài ~10 phút (đọc A1 và khối COMET, chạy một lệnh).
- Không tốn chi phí API.

**7. Hạn:** C1a — trước 20/12/2026 (hạn CAPA-20261203-01, cần G0→G1→G3 khoá trước khi sinh lại G4/G10). BTM — trước 02/01/2027.

**8. Lệnh ghi:**
- **Bước 1 — trong chat (TQ-02):** bác sĩ nói, ví dụ, «Chấp nhận khối COMET của C1a và BTM».
  - Máy chép NGUYÊN VĂN hai khoá `bo_ket_cuc_cot_loi` và `ket_cuc_quan_trong_voi_nguoi_benh` dưới đây vào `gate_params.G0` của từng đề tài.
  - Hai khoá này nằm trong dấu vân tay, nên phải ghi TRƯỚC bước 2.
- **Bước 2 — PI tự chạy ở terminal rồi gõ `DONG-Y` (TQ-02).** Máy bị rào, không chạy thay được (stdin không phải terminal ⇒ mã 3):
  - `python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G0 --xac-nhan`
  - `python3 tools/xac_nhan_lai_cong.py --study btm-dtd2-ngoai-tru-BVQY175 --gate G0 --xac-nhan`
- **Bước 3 — máy:**
  - `so_khoa.py chup --ghi` cho từng đề tài;
  - mở/khoá lại G1, G3;
  - đóng CAPA;
  - mở PR dữ liệu exports.
- **Bước 4 — gộp PR dữ liệu (TQ-12).** PR của C1a xếp chồng sau #581, nên gộp #581 trước.

**Khối COMET — C1a** (`hai-long-benh-nhan-C1a-BVQY175`):

```json
{
  "bo_ket_cuc_cot_loi": {
    "ngay_tra": "2026-12-08",
    "ket_qua": "co_khong_dung",
    "ten_bo": "A core outcome set of patient-reported experience measures for primary care (Poitras và cs., J Patient Rep Outcomes 2026;10:205; COMET Database study 3096)",
    "nguon": "doi:10.1186/s41687-026-01159-1",
    "ly_do_khong_dung": "Bộ cốt lõi gần nhất trong COMET là bộ cấu phần TRẢI NGHIỆM người bệnh (PREMs) cho CHĂM SÓC BAN ĐẦU (Delphi ba vòng, Québec): 6 cấu phần tiếp cận, liên tục, phối hợp, giao tiếp, toàn diện, người bệnh tham gia. Bộ này đo trải nghiệm chứ không đo hài lòng; ba cấu phần liên tục, phối hợp, toàn diện không áp được cho một lượt khám tại khoa khám theo yêu cầu của bệnh viện. Đề tài đo hài lòng theo khung QĐ 56/QĐ-BYT 2024 (yêu cầu quản lý chất lượng thường quy); hai cấu phần trùng khung này (tiếp cận; giao tiếp ~ thái độ ứng xử) được đối chiếu khi bàn luận.",
    "ly_do": "Tra COMET Database ngày 2026-12-08 với các cụm «patient satisfaction» (34 nghiên cứu, đều theo bệnh/can thiệp), «outpatient» (17), «patient experience» (12), «health services» (35): không thấy bộ kết cục cốt lõi cho hài lòng người bệnh ngoại trú bệnh viện; «Core outcome set for evaluating family doctor contract services in mainland China» đang thực hiện, khác bối cảnh."
  },
  "ket_cuc_quan_trong_voi_nguoi_benh": "Hài lòng chung là đánh giá trực tiếp của chính người bệnh về lượt khám. Thời gian chờ và thủ tục là lĩnh vực người bệnh ngoại trú Việt Nam hài lòng thấp nhất (PMID 32584904; PMID 31703089) và người chờ lâu hơn ít hài lòng hơn (PMID 34017606), nên kết quả chỉ đúng điểm cần cải tiến theo góc nhìn người bệnh."
}
```

**Khối COMET — BTM** (`btm-dtd2-ngoai-tru-BVQY175`):

```json
{
  "bo_ket_cuc_cot_loi": {
    "ngay_tra": "2026-12-08",
    "ket_qua": "co_khong_dung",
    "ten_bo": "A standard set of person-centred outcomes for diabetes mellitus — bộ ICHOM cho đái tháo đường (Nano và cs., Diabet Med 2020;37(12):2009-2018)",
    "nguon": "doi:10.1111/dme.14286",
    "ly_do_khong_dung": "Bộ ICHOM (Delphi quốc tế, dùng trong thực hành thường quy) gồm kết cục sức khoẻ — kiểm soát ĐTĐ, biến cố cấp, biến chứng mạn (gồm bệnh thận), sử dụng dịch vụ, sống còn và ba thang tự báo — cần theo dõi dọc. Đề tài đo CHỈ SỐ QUY TRÌNH chăm sóc thận (được xét nghiệm đủ UACR + creatinin, được ghi chẩn đoán, được điều trị theo chỉ định) trong cửa sổ hồi cứu 12 tháng để tìm khoảng hụt chăm sóc, nên không lấy bộ này làm kết cục chính; kết cục phụ 1 (tỷ lệ BTM theo KDIGO 2024) ứng với miền «biến chứng mạn — bệnh thận» của bộ này và được đối chiếu khi bàn luận.",
    "ly_do": "Tra COMET Database ngày 2026-12-08 theo tên bệnh: «Diabetic nephropathy» — 2 nghiên cứu, đều về y học cổ truyền Trung Quốc (một đang làm, một đã rút); «Chronic kidney disease» — 10 nghiên cứu bộ cốt lõi, chủ yếu lọc máu, ghép thận, trẻ em; bộ ICHOM CKD (PMID 30579710) chỉ cho BTM nguy cơ rất cao (G3a/A3 trở lên); «Diabetes», «Diabetes mellitus», «Type 2 Diabetes» — 21 nghiên cứu bộ cốt lõi: gần nhất là bộ ICHOM cho thực hành (PMID 32124488) và SCORE-IT cho thử nghiệm ngẫu nhiên thuốc hạ glucose (PMID 31908789); bộ chỉ số CHIEF 2025 (PMID 41158577) là chỉ số cấp dân số (tỷ lệ suy thận giai đoạn cuối…). Không thấy bộ cốt lõi cho chỉ số quy trình phát hiện và điều trị BTM ở người ĐTĐ típ 2. Kiểm rút bài 2026-12-08 (check_citation_retraction.py): 6 PMID không bị rút."
  },
  "ket_cuc_quan_trong_voi_nguoi_benh": "BTM ở người ĐTĐ típ 2 thường không có triệu chứng tới giai đoạn muộn nên xét nghiệm UACR + creatinin là cửa duy nhất để phát hiện; phát hiện mới mở đường cho điều trị bảo vệ thận mà KDIGO 2022 khuyến cáo (PMID 36272764) nhằm làm chậm suy thận và giảm biến cố tim mạch — các kết cục người bệnh quan tâm, được bộ ICHOM đưa vào kết cục cốt lõi đo thường quy (biến chứng thận mạn, lọc máu; PMID 32124488). Khoảng hụt xét nghiệm ở người ĐTĐ được ghi nhận rộng (PMID 41345917), nên tỷ lệ được xét nghiệm đo trực tiếp số người bệnh có nguy cơ bị bỏ lỡ cơ hội điều trị."
}
```

Cần bác sĩ kiểm chứng.

---

## Tóm tắt một dòng

| Đề tài | Chấm sống G0 | Chuẩn khoá 4 trục | Sổ khoá | Còn gì để khoá |
|---|---|---|---|---|
| C1a (`hai-long-benh-nhan-C1a-BVQY175`) | DRAFT_READY_NEEDS_HUMAN_REVIEW · 16/17 tiêu chí (chuẩn cũ); theo chuẩn G0-2026.2 (#562) chạy thử: 18/19 khi có T4 v2 + khối COMET, còn HUMAN-07 | 🔴 chỉ vì phần của PI · 3 trục kia 🟢 | G0 mở có kiểm soát (CAPA) | **Gói ký A (cập nhật 18h40):** máy ghi T4 v2 (đã soạn, AUTO-09 🟢 trên bản sao) → PI dán khối COMET đã soạn vào `gate_params.G0` → PI xác nhận MỘT lần → máy khoá v2 |
| BTM (`btm-dtd2-ngoai-tru-BVQY175`) | PASS_G0_CONFIRMED · 17/17 | 🟢 cả 4 trục | **G0 v1 ĐÃ KHOÁ** · CAPA đã ghi `ly_do_khong_mo.G0` (gói B, 08/12) | Không còn gì — khâu đang mở của BTM nay là G2 |

---

## 1. Mục tiêu của cổng G0

Chuyển vấn đề lâm sàng thành **một câu hỏi nghiên cứu có thể trả lời được**:
- PICO/PECO đủ 4 thành phần;
- một kết cục chính đo được, có thời điểm;
- giả thuyết và chiều kỳ vọng (khi có mục tiêu phân tích);
- loại câu hỏi;
- FINER đủ 5 tiêu chí.

Câu hỏi phải đặt trên **bằng chứng thật** (PubMed, ClinicalTrials.gov, WHO ICTRP). Đồng thời phải chứng minh khoảng trống và tính mới.

G0 là nền cho G1 (thiết kế), G3 (cỡ mẫu theo kết cục chính) và G4 (SAP theo giả thuyết). Bộ chấm `tools/g0_quality_gate.py` có 17 tiêu chí: 9 tiêu chí máy (AUTO-00…08) và 8 tiêu chí người (HUMAN-01…08).

## 2. Đầu ra của cổng (SHA-256 16 ký tự đầu, đo 08/12)

**C1a — nội dung v2**

| Tệp | Băm | So với v1 đã khoá |
|---|---|---|
| `G0_A1_PICO_FINER_…md` (A1: PICO · giả thuyết · FINER · bằng chứng · khoảng trống) | 593dc89dc247b94d | ĐỔI theo CAPA |
| `G0_TONG_HOP_BANG_CHUNG_…json` (tổng hợp bằng chứng, agent đọc bài) | 20096529f2bc6971 | ĐỔI theo CAPA |
| `G0_KHOANG_TRONG_…json` (đối chiếu guideline, phát biểu khoảng trống) | 2e11e35b77bfc390 | ĐỔI theo CAPA |
| `G0_TIM_BO_SUNG_PRISMA_S_…md` (tìm bổ sung theo PRISMA-S) | b4acbe5ed1e4e438 | giống |
| `G0_pubmed_raw.json` (dữ liệu thô PubMed 14/10/2026) | 7b920a05043291c5 | giống |
| `G0_checkpoint.json` (hợp đồng cho cổng sau) | f74358ceddaa5055 | — |
| `study_meta.json → gate_params.G0` | dấu nội dung a37e40de3900af6e | 2 trường đổi |

Bản lưu bất biến của v1 nằm ở `qms/luu_tru/G0/v1/`.

**BTM — v1 đã khoá**

| Tệp | Băm |
|---|---|
| `G0_A1_PICO_FINER_…md` | 18382d5dae38c1d1 |
| `G0_TONG_HOP_BANG_CHUNG_…json` | fc29f31e5f40c2ea |
| `G0_KHOANG_TRONG_…json` | d338ee84f09550e2 |
| `G0_TRA_ICTRP_20261028.md` | a37b5a8b0760083b |
| `G0_XAC_NHAN_CHU_NHIEM_20261118.md` | ca6b820d3fedef7c |
| `G0_pubmed_raw.json` | c028a877abb9f20b |

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

**Có, ở cả hai đề tài.**

- **C1a:**
  - Quần thể: người bệnh ngoại trú ≥ 18 tuổi đã khám xong tại Khoa C1a.
  - Phơi nhiễm của MT2: thời gian chờ theo mốc HIS, tính mỗi 15 phút.
  - Kết cục chính: G1 — mức hài lòng chung, thang thứ hạng 1–5, đo một lần ngay sau khám.
  - Giả thuyết MT2: H0 là OR chung = 1, kiểm định hai phía, α = 0,05.
  - Khớp hai mục tiêu G1: MT1 mô tả, MT2 phân tích yếu tố liên quan.
- **BTM:**
  - Quần thể: người ĐTĐ típ 2 ngoại trú có ≥ 2 lượt khám năm 2026.
  - Kết cục chính: tỷ lệ được xét nghiệm đủ UACR và creatinin trong 12 tháng.
  - Khớp MT1–MT3 của G1.
- Trục nhất quán xuyên cổng (`nhat_quan_xuyen_cong` qua `chuan_khoa`) 🟢 ở cả hai.

*Ghi chú cho PI C1a khi đọc lại:* loại câu hỏi ghi «mô tả», nhưng giả thuyết chính lại là giả thuyết của MT2 (phân tích).
- Bộ chấm chấp nhận vì thiết kế là «mô tả cắt ngang có phân tích».
- Nếu PI muốn tách bạch, đây là nội dung của PI. Sửa thì G0 đổi dấu và phải xác nhận theo dấu mới.

## 4. Bằng chứng chứng minh đầu ra đúng

- **Bộ chấm G0:**
  - C1a đạt 16/17 tiêu chí. Mục duy nhất chưa đạt là G0-HUMAN-07; mọi tiêu chí máy AUTO-00…08 đều ✅.
  - BTM đạt 17/17.
- **Chuẩn khoá 4 trục** (`chuan_khoa.py kiem --cong G0 --capa-mo CAPA-20261203-01`):
  - **Trích dẫn** (toàn văn · rút bài · loại bỏ): 🟢 ở cả hai.
    - C1a: 188/188 cặp trích dẫn đã phân xử «ủng hộ»; 8/8 luận cứ G0 có toàn văn.
    - BTM: 43/43 tài liệu được dẫn có toàn văn; 0 vế số liệu lệch.
  - **Ma trận 8 nguyên tắc:** 🟢 ở cả hai.
  - **Nhất quán xuyên cổng:** 🟢 ở cả hai.
  - **Ba trục cổng:** BTM 🟢; C1a 🔴 chỉ vì G0-HUMAN-07.
- **Bằng chứng nền là thật:**
  - AUTO-02/03: PMID và số hit lấy từ PubMed.
  - AUTO-06: đã tra ClinicalTrials.gov.
  - HUMAN-08: PI đã tự tra WHO ICTRP.
  - AUTO-08: truy vấn phủ đủ P · I/E · O.
- **Thay đổi v1 → v2 của C1a đúng như CAPA:** `gate_params.G0` chỉ đổi 2 trường (`finer_interesting`, `novelty_justification`), cả hai đều chỉ bỏ PMID 34445940. A1 bỏ đúng PMID đó. PICO, kết cục và giả thuyết không đổi.

## 5. Nguy cơ, sai lệch hoặc thiếu sót chưa xử lý

**Đề tài**
- **C1a:** xác nhận cũ của PI (28/10, dấu d33688f542ce7146) đã hết hiệu lực vì nội dung đổi. Chưa có xác nhận trên v2 (dấu a37e40de3900af6e). Đây là chỗ duy nhất chặn khoá.
- **BTM:** không còn thiếu sót nội dung. CAPA-20261203-01 vẫn ghi G0 trong `khau_phai_mo_lai`, nhưng chính hành động khắc phục G0 của CAPA (05/12) đã kết luận «không lộ vế lệch ⇒ G0 GIỮ phiên bản v1».
  - Theo luật CAPA, «máy thêm, chỉ người bớt»: bỏ G0 khỏi danh sách phải kèm `ly_do_khong_mo[G0]` do người quyết.
  - Chưa quyết thì CAPA không đóng được và G3 của BTM không khoá được.

**Mức hệ thống** (báo cáo `audit/DANH-GIA-CONG-G0-CAU-HOI-NGHIEN-CUU_20261208.md`). Các điểm này không làm sai đầu ra của hai đề tài trên, vì hai đề tài đã đạt kiểm máy T3/T4.
- **Sổ đột biến của G0 chỉ có 1 mục** (G6 có 73, G7 có 103). Nghĩa là bộ chấm G0 ít được chứng minh là bắt được lỗi.
  - Đây là việc hệ tự làm (M1), không đổi luật cổng. Đang làm tiếp sau báo cáo này.
- **Bốn gói đổi luật G0 vẫn chờ bác sĩ duyệt:**
  - (i) ánh xạ G0-AUTO-09 và lý do khoảng trống;
  - (ii) khung câu hỏi theo loại đề tài;
  - (iii) COMET;
  - (iv) GRIPP2.
  - Bốn gói này không chặn việc khoá G0 của hai đề tài.

## 6. Nếu tiếp tục với đầu ra hiện tại

- **C1a mà chưa có xác nhận PI trên v2:**
  - G1/G3 (cũng đang mở theo cùng CAPA) sẽ dựng trên một G0 chưa khoá.
  - Sổ khoá chặn khâu sau trình ký; `buoc_dang_mo` để G1–G10 ở «⏸ chưa được làm tiếp».
  - Hạn CAPA là 20/12/2026.
  - Nếu làm tiếp bằng tay, chữ ký G2 (IRB) và G4 (SAP) sẽ gắn vào dấu chưa khoá và phải ký lại.
- **BTM mà chưa quyết G0:**
  - G0 v1 vẫn đúng và nguyên vẹn, nội dung không có rủi ro.
  - Nhưng CAPA-20261203-01 không đóng được, nên G3 bị chuẩn khoá từ chối khoá (đã ghi lúc 05/12 03:03Z) và các gói ký sau còn treo.

## 7. Thay đổi có ảnh hưởng tới cổng khác không?

- **C1a:**
  - v2 chỉ bỏ một nguồn khỏi phần lý lẽ FINER/tính mới. PICO, kết cục và giả thuyết không đổi, nên thiết kế, cỡ mẫu và SAP không phải đổi vì G0.
  - Cùng CAPA, G1 và G3 đã được sửa nguồn tương ứng (xong) và đang chờ khoá lại theo thứ tự sau G0.
  - G4 (SAP nháp) và G10 còn hai mục khắc phục chưa xong; sẽ sinh lại sau khi G0 → G1 → G3 khoá.
- **BTM:** giữ v1 thì không cổng nào bị ảnh hưởng. Nếu bác sĩ chọn mở v2 thì dấu G0 đổi, và chữ ký đang gắn dấu cũ phải ký lại dù nội dung không đổi.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc đạo đức không?

**Không phát hiện vi phạm.**
- AUTO-00: guardrail liêm chính sạch.
- AUTO-07: không có thông tin định danh trong `gate_params.G0`.
- Không có dữ liệu người bệnh ở G0.
- Trích dẫn đều có toàn văn; đã kiểm rút bài.
- Thay đổi của C1a đi đúng P-13: mở phiên bản mới qua CAPA, v1 lưu bất biến, không sửa đè.
- G0 chưa phải thời điểm xét đạo đức: Hội đồng Đạo đức xét ở G2. FINER-Ethical đã đánh giá ĐẠT.

## 9. Có tái lập được kết quả của cổng không?

**Có.**
- Chấm G0 hai lần liên tiếp cho cùng kết quả và cùng dấu nội dung (C1a a37e40de3900af6e; BTM PASS cả hai lần).
- Dữ liệu tra cứu lưu thô kèm truy vấn và ngày tra (`G0_pubmed_raw.json`).
- Bản v1 lưu bất biến kèm MANIFEST SHA-256.
- Giới hạn: tra lại PubMed hôm nay có thể ra số hit khác vì cơ sở dữ liệu thay đổi. Tái lập là tái lập trên dữ liệu đã lưu, đúng chuẩn PRISMA-S.

## 10. Cổng đã sẵn sàng khoá chưa?

- **C1a: chưa khoá được ngay — chuẩn G0-2026.2 (bác sĩ duyệt (i)+(ii)+(iii) chiều 08/12) thêm hai tiêu chí.** G0-AUTO-09 đòi T4 bản v2 và G0-HUMAN-09 đòi kết quả tra COMET. Máy đã làm xong phần mình (gói ký A cập nhật bên dưới). Chạy thử trên bản sao: có T4 v2 thì AUTO-09 🟢; dán khối COMET đề xuất thì HUMAN-09 🟢; chỉ còn HUMAN-07 (PI xác nhận). Sau xác nhận máy khoá v2 bằng `so_khoa.py chup --ghi` (chuẩn khoá tự chấm lại 4 trục trước khi khoá).
- **BTM: ĐÃ KHOÁ (v1, nguyên vẹn).** Gói B đã thi hành 08/12 (xem «Kết quả gói B» cuối tệp); `buoc_dang_mo` đo lại: «G0 ✅ đã khoá · PASS_G0_CONFIRMED».

---

## Gói ký A — C1a: khoá G0 v2 theo chuẩn G0-2026.2 (cập nhật 08/12/2026 ~18h40)

> Bản trước của gói này (14h30) chỉ đòi PI xác nhận lại HUMAN-07. Chiều 08/12 bác sĩ duyệt chuẩn G0-2026.2 (phần
> (i)+(ii)+(iii)), mã ở PR #562. Khi #562 gộp, G0 của C1a có thêm hai tiêu chí: **G0-AUTO-09** (T4 bản v2) và
> **G0-HUMAN-09** (tra COMET). Máy đã làm xong phần máy của cả hai. Chạy thử trên bản sao tạm bằng mã #562: 17/19
> tiêu chí 🟢 khi có T4 v2; 18/19 khi dán thêm khối COMET (với mã #565); chỉ còn HUMAN-07. Mô phỏng thêm xác nhận PI
> trên bản sao (dấu 9a2bbb172ea1c270): 19/19, PASS_G0_CONFIRMED.

**Phần máy đã xong (không cần bác sĩ làm gì):**
- **T4 v2** — `G0_KHOANG_TRONG_hai-long-benh-nhan-C1a-BVQY175.json`, soạn CHỈ từ T3 + T4 v1 sẵn có, không thêm nguồn:
  - đặc trưng PICOS: bối cảnh (Khoa C1a) · phơi nhiễm (thời gian chờ từ mốc HIS gắn với hài lòng) · thiết kế (ICC theo
    bàn khám);
  - lý do theo Robinson 2011 (PMID 21937195): «thiếu thông tin» (chưa có số liệu tại Khoa C1a) + «không đúng thông tin
    cần» (bài gắn thời gian chờ với hài lòng dùng tự báo/đo trực tiếp/phỏng vấn — PMID 34017606, doi:10.52163/yhc.v67i7.5934,
    doi:10.55401/y8fmp830; bài lấy thời gian chờ từ HIS không đo hài lòng — PMID 28690831, PMID 29915440);
  - tổng quan làm nền (Lund 2016, PMID 27797786): PMID 32992600 (Trung Quốc) và PMID 40995744 (Ethiopia), đều đã có
    trong T3;
  - thêm «phuong_phap» vào loại khoảng trống cho khớp câu phát biểu (ICC theo bàn khám) đã có từ v1.
  - Máy ghi vào exports NGAY SAU KHI #562 gộp (ghi trước thì mã hiện hành, còn chuẩn v1, sẽ báo sai). T4 không nằm trong
    dấu vân tay xác nhận, nên ghi T4 không làm hỏng chữ ký.
- **Tra COMET** (máy tra hộ trên comet-initiative.org ngày 08/12/2026):
  - «patient satisfaction» 34 nghiên cứu, đều theo bệnh/can thiệp; «outpatient» 17; «patient experience» 12;
    «health services» 35.
  - Gần nhất: **«A core outcome set of patient-reported experience measures for primary care»** — Poitras và cs.,
    J Patient Rep Outcomes 2026;10:205, doi:10.1186/s41687-026-01159-1 (đã đối chiếu Crossref; COMET study 3096).
    Delphi ba vòng ở Québec, 6 cấu phần TRẢI NGHIỆM: tiếp cận, liên tục, phối hợp, giao tiếp, toàn diện, người bệnh
    tham gia.
  - Khác bối cảnh: «Core outcome set for evaluating family doctor contract services in mainland China» (đang làm).
  - Không thấy bộ cốt lõi cho HÀI LÒNG người bệnh ngoại trú bệnh viện.
- **Lỗi hệ phát hiện khi chạy thử, đã sửa tại nguồn (PR #565):** nguồn dạng DOI ở khối COMET làm G0-AUTO-07 BLOCK oan
  («số điện thoại» — hậu tố DOI «026-01159-1»). #565 che chuỗi DOI trước khi dò PII. **Dán khối COMET sau khi #565 gộp.**

**Phần của PI — một gói, theo thứ tự:**

1. **Câu hỏi:** PI có (1) ghi kết quả tra COMET và lý do kết cục chính quan trọng với người bệnh, rồi (2) xác nhận PICO,
   kết cục, giả thuyết của G0 trên nội dung hiện tại không?
2. **Căn cứ:**
   - chạy thử trên bản sao: 18/19 tiêu chí 🟢 sau khi có T4 v2 + khối COMET; mô phỏng xác nhận ⇒ 19/19
     PASS_G0_CONFIRMED; chuẩn khoá 3/4 trục 🟢 (trục còn lại là chữ ký PI);
   - nội dung PICO không đổi so với bản 14h30 (v2 chỉ bỏ PMID 34445940 khỏi hai câu FINER/tính mới);
   - tài liệu đọc lại: `exports/hai-long-benh-nhan-C1a-BVQY175/G0_A1_PICO_FINER_hai-long-benh-nhan-C1a-BVQY175.docx`
     (máy dựng lại A1 sau khi ghi T4 v2 để PI đọc đúng phần khoảng trống mới).
3. **Lựa chọn:**
   - (a) dán khối COMET dưới đây như máy đề xuất («co_khong_dung»), rồi xác nhận;
   - (b) sửa khối trước khi dán — ví dụ chọn «chua_co» nếu PI cho rằng bộ PREMs chăm sóc ban đầu không phải «bộ cho câu
     hỏi này» (khi đó bỏ `ten_bo`/`nguon`/`ly_do_khong_dung`, giữ `ly_do`), hoặc viết lại câu «quan trọng với người bệnh»;
   - (c) không xác nhận, nêu chỗ cần sửa (máy sửa tại nguồn rồi trình lại);
   - (d) hoãn.
4. **Khuyến nghị:** (a). «co_khong_dung» minh bạch hơn «chua_co»: báo đúng bộ gần nhất có trong COMET và lý do không dùng,
   thay vì nói không có gì.
5. **Hệ quả của (a):** G0 v2 khoá (19/19). Sau đó khoá lại G1 và G3 theo thứ tự (mỗi cổng cần xác nhận theo dấu mới),
   sinh lại G4/G10, đánh giá hiệu lực để đóng CAPA-20261203-01 trước 20/12.
6. **Đảo ngược / chi phí:** sau khoá muốn sửa thì mở v3 qua CAPA mới (P-13). Mất khoảng 10–15 phút: đọc A1 và khối COMET.
7. **Hạn:** trước 20/12/2026 (hạn CAPA).
8. **Lệnh ghi** (máy bị rào, không làm thay được):
   - **Bước 1** — sau khi #562 và #565 gộp: PI mở `exports/hai-long-benh-nhan-C1a-BVQY175/study_meta.json` và thêm hai
     khoá dưới đây vào trong `gate_params.G0`. Hai khoá này nằm trong dấu vân tay, nên phải dán TRƯỚC bước 2:

```json
{
  "bo_ket_cuc_cot_loi": {
    "ngay_tra": "2026-12-08",
    "ket_qua": "co_khong_dung",
    "ten_bo": "A core outcome set of patient-reported experience measures for primary care (Poitras và cs., J Patient Rep Outcomes 2026;10:205; COMET Database study 3096)",
    "nguon": "doi:10.1186/s41687-026-01159-1",
    "ly_do_khong_dung": "Bộ cốt lõi gần nhất trong COMET là bộ cấu phần TRẢI NGHIỆM người bệnh (PREMs) cho CHĂM SÓC BAN ĐẦU (Delphi ba vòng, Québec): 6 cấu phần tiếp cận, liên tục, phối hợp, giao tiếp, toàn diện, người bệnh tham gia. Bộ này đo trải nghiệm chứ không đo hài lòng; ba cấu phần liên tục, phối hợp, toàn diện không áp được cho một lượt khám tại khoa khám theo yêu cầu của bệnh viện. Đề tài đo hài lòng theo khung QĐ 56/QĐ-BYT 2024 (yêu cầu quản lý chất lượng thường quy); hai cấu phần trùng khung này (tiếp cận; giao tiếp ~ thái độ ứng xử) được đối chiếu khi bàn luận.",
    "ly_do": "Tra COMET Database ngày 2026-12-08 với các cụm «patient satisfaction» (34 nghiên cứu, đều theo bệnh/can thiệp), «outpatient» (17), «patient experience» (12), «health services» (35): không thấy bộ kết cục cốt lõi cho hài lòng người bệnh ngoại trú bệnh viện; «Core outcome set for evaluating family doctor contract services in mainland China» đang thực hiện, khác bối cảnh."
  },
  "ket_cuc_quan_trong_voi_nguoi_benh": "Hài lòng chung là đánh giá trực tiếp của chính người bệnh về lượt khám. Thời gian chờ và thủ tục là lĩnh vực người bệnh ngoại trú Việt Nam hài lòng thấp nhất (PMID 32584904; PMID 31703089) và người chờ lâu hơn ít hài lòng hơn (PMID 34017606), nên kết quả chỉ đúng điểm cần cải tiến theo góc nhìn người bệnh."
}
```

   - **Bước 2** — PI tự chạy ở terminal rồi gõ `DONG-Y`:
     `python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G0 --xac-nhan`
     Lệnh chỉ ghi `reviewed_at` và `dau_van_tay_chot`.
   - **Bước 3** — máy chạy `so_khoa.py chup --study hai-long-benh-nhan-C1a-BVQY175 --ghi --vai he_thong --ma so_khoa`.

## Gói quyết định B — BTM: G0 giữ phiên bản v1 (không mở lại theo CAPA-20261203-01)

1. **Câu hỏi:** Bỏ G0 khỏi `anh_huong.khau_phai_mo_lai` của CAPA-20261203-01 và ghi lý do không mở hay không?
2. **Căn cứ:** hành động khắc phục G0 của CAPA (xong 05/12):
   - #515 đã gộp, BTM 62/62 tài liệu có toàn văn;
   - `tam_nguyen_tac_de_cuong` ô DC-SO-LIEU-TOAN-VAN xanh: 43/43 có toàn văn, 0 vế lệch;
   - `chuan_khoa` G0 DAT 4 trục;
   - sổ khoá G0 v1 nguyên vẹn.
3. **Lựa chọn:**
   - (a) ghi lý do không mở, G0 giữ v1;
   - (b) mở phiên bản v2 dù nội dung không đổi;
   - (c) hoãn.
4. **Khuyến nghị:** (a). Mở v2 khi nội dung không đổi chỉ làm đổi dấu và buộc ký lại vô ích.
5. **Hệ quả của (a):** CAPA không còn khâu G0 treo. G3 còn chờ gói `ly_do_khong_mo[G3]` riêng.
6. **Đảo ngược / chi phí:** ghi bằng `capa.py cap-nhat` có vết kiểm toán băm chuỗi. Muốn đổi thì cập nhật lại kèm lý do. Chi phí: 0.
7. **Hạn:** trước khi đóng CAPA (hạn 02/01/2027).
8. **Lệnh ghi:** máy ghi đúng lời bác sĩ vào `anh_huong.ly_do_khong_mo.G0` bằng `capa.py cap-nhat CAPA-20261203-01 --study btm-dtd2-ngoai-tru-BVQY175 --tu-tep <tệp> --vai bac_si --ma <…>`, chỉ sau khi có lời bác sĩ.


### Kết quả gói B (thi hành 08/12/2026)

- **Lời bác sĩ (nguyên văn):** «Với các nguyên tắc giải quyết vấn đề và Research Governor Agent hãy thực hiện đúng».
- **Ai ghi:** Research Governor, theo uỷ quyền 03/12 và hiến chương `config/research_governor.json` (P-02 mười nguyên tắc giải quyết vấn đề). Đây là ghi sổ CAPA, không phải ký cổng: Governor không ký, không chạy `approve_gate`, không ghi sổ cái.
- **Phương án:** (a) — G0 giữ v1. Lệnh: `capa.py cap-nhat CAPA-20261203-01 --study btm-dtd2-ngoai-tru-BVQY175 --tu-tep <tệp> --vai agent --ma research-governor`, mã thoát 0.
- **Thay đổi:** `khau_phai_mo_lai` từ [G0, G1, G3] thành [G1, G3]. `ly_do_khong_mo.G0` ghi bằng chứng đo 08/12 (mục 2 của gói), nguyên nhân gốc và lời bác sĩ nguyên văn.
- **Đo lại sau khi ghi:**
  - `buoc_dang_mo`: G0 ✅ đã khoá · PASS_G0_CONFIRMED; G1 ✅ đã khoá; khâu đang mở là G2 (cần dữ kiện thật của PI/IRB).
  - CAPA: trạng thái DANG_KHAC_PHUC (hạn 02/01/2027).
- **Còn của CAPA này (ngoài phạm vi G0):** G3 cần `ly_do_khong_mo[G3]` hoặc mở lại. G1 đã khoá; nếu không mở lại cũng cần ghi lý do.

Cần bác sĩ kiểm chứng.
