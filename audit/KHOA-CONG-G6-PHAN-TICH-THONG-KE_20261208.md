# Hoàn thiện và khoá cổng G6 — khoá HỆ bộ chấm phân tích thống kê (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G6 sau đó khóa lại cho tôi,hãy thực hiện một cách
> trung thực và chuẩn quốc tế gíup dựa trên cơ sở cổng G6 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện
> rất nhiều vòng» kèm 10 câu hỏi.
> Phạm vi: theo tiền lệ cùng ngày của G0 (bác sĩ: «Phải khóa về hoàn thiện hệ thống cho tôi»), «khoá G6» ở đây là
> **khoá HỆ**. Bộ chấm `tools/g6_quality_gate.py` có phiên bản hợp đồng; mỗi dòng quyết định của nó có một đột biến
> trong sổ định kỳ `config/dot_bien_dinh_ky.json`, và test phải đỏ khi dòng đó bị làm yếu. Khoá G6 của TỪNG đề tài
> (sổ `exports/<mã>/qms/SO_KHOA.json`) chưa thể làm hôm nay, xem câu 10.
> Mọi số đo dưới đây là đo sống ngày 08/12/2026, trên nhánh `claude/g6-khoa-he-dot-bien-20261208` tách từ `origin/feat/r1-1-2-design-gap-remediation`
> (c00d33c9).
> Cần bác sĩ kiểm chứng.

## Tóm tắt

| Hạng mục | Trước (sáng 08/12) | Sau khoá hệ |
|---|---|---|
| Phiên bản hợp đồng chất lượng | **không có** — G6 là cổng duy nhất trong G0–G10 thiếu | `G6-2026.1`, ghi vào báo cáo + khối `quality_gate` của checkpoint |
| Đột biến canh `g6_quality_gate.py` | 27 mục, phần lớn là bảng họ mô hình | 27 + 281 mục `G6K-*` |
| Tỷ lệ đột biến bị bắt | chưa đo trên toàn bộ dòng quyết định | 281/281 = 100%; 5 đột biến tương đương có chứng minh (câu 5) |
| Test khoá hệ (`tests/test_g6_khoa_he_dot_bien_20261208.py`) | — | 156 test, ~5 giây |
| Bộ test G6 lõi | 961/961 (33 tệp gọi `g6_quality_gate`) | **2844 đạt · 2 bỏ qua · 0 lỗi** (101 tệp gọi `g6_quality_gate` / `dot_bien_dinh_ky` / `hoi_dong_cong`, 27 phút) |
| Đề tài thật C1a · BTM | G6 BLOCKED (chưa có A7/checkpoint) | không đổi, và đúng như vậy: chưa có dữ liệu đã khoá |

---

## 1. Mục tiêu của cổng G6

Chạy **đúng kế hoạch phân tích (SAP) đã khoá ở G4** trên **bộ dữ liệu đã khoá ở G5** để ra ước lượng hiệu ứng kèm KTC 95%,
**tái lập được**; kiểm giả định và xử lý theo cách SAP định trước; hiệu chỉnh đa so sánh đúng họ SAP; rồi diễn giải
(G6.5) không nói quá. Sáu nguyên tắc riêng của cổng (`config/nguyen_tac_cong.json`), mỗi nguyên tắc gắn tiêu chí máy:

| Nguyên tắc | Tiêu chí máy/người |
|---|---|
| NTC-G6-1 Chạy đúng SAP đã khoá trên dữ liệu đã khoá | AUTO-01 · 06 · 08 · 09 · 13 · 14 |
| NTC-G6-2 Không bỏ kết cục, không thêm nhóm nhỏ ngoài kế hoạch | AUTO-04 · 05 |
| NTC-G6-3 Tham số phân tích khớp SAP | AUTO-02 · 03 · 07 · 11 · 16 |
| NTC-G6-4 Kết quả tái lập được | AUTO-00 · 10 · 17 · HUMAN-01 |
| NTC-G6-5 Diễn giải không nói quá | AUTO-12 |
| NTC-G6-6 Giả định của phương pháp được kiểm và xử lý theo SAP | AUTO-15 |

Căn cứ (khối `STANDARDS_BASIS` của bộ chấm):
- ICH E9 (1998) và ICH E9(R1) (2019) — phân tích theo kế hoạch ấn định trước;
- Gamble 2017, JAMA (PMID 29260229) — nội dung SAP: seed, α, phương pháp;
- CONSORT 2025 (PMID 40228833) và STROBE (PMID 18064739) — báo cáo đầy đủ;
- TOP Guidelines 2025 — mã và kết quả tái lập;
- ASA Statement 2016 về giá trị p (DOI 10.1080/00031305.2016.1154108);
- SAMPL 2015 (PMID 25441757) — báo cáo thống kê, giả định.

## 2. Đầu ra của cổng

**Tầng đề tài**, sinh khi một đề tài chạy G6:
- bìa script `G6_A7_ANALYSIS_SCRIPTS_<mã>.md` + `scripts/00_setup.R` và các script phân tích;
- đặc tả `G6_DAC_TA_SAP.json`;
- chỉ mục chạy trọn SAP `G6_SAP_ket_qua.json/.md` + nhật ký;
- tóm tắt lượt chính `G6_analysis_summary.json` (chứa sha256 dữ liệu đo lúc chạy);
- môi trường `G6_moi_truong.json`;
- tái chạy tất định `G6_tai_chay_tat_dinh.json`;
- bảng kết quả `.xlsx/.docx`;
- bản diễn giải `G6_DIEN_GIAI_<mã>.md`;
- `G6_QUALITY_REPORT.json/.md` và `G6_checkpoint.json`.

**Tầng hệ** (giao hôm nay):

| Đầu ra | Nội dung |
|---|---|
| `tools/g6_quality_gate.py` 1.12.0 | thêm `QUALITY_CONTRACT_VERSION = "G6-2026.1"` ghi vào `G6_QUALITY_REPORT.json` và `quality_gate.contract_version` của checkpoint; **không đổi luật chấm nào** |
| `tests/test_g6_khoa_he_dot_bien_20261208.py` | 156 test nhắm từng dòng quyết định; dựng đề tài G6 tối giản trong `tmp_path` |
| `config/dot_bien_dinh_ky.json` | +281 mục `G6K-*` (+2 mục canh tầng trách nhiệm ở `hoi_dong_cong.py`) |
| Báo cáo này | trả lời 10 câu hỏi |

**Hai đề tài thật**: chưa có đầu ra G6 nào, và **không được có**. Chấm sống (write=False) cả hai đều BLOCKED vì
G6-AUTO-00 (thiếu A7 + checkpoint).

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

- **Về hệ: có.** Cả 6/6 nguyên tắc đều có tiêu chí máy, cộng thêm một tiêu chí người là thống kê viên xác nhận
  script, gắn dấu vân tay nội dung. Các dòng quyết định nay đều có đột biến; sửa luật theo hướng nới lỏng sẽ làm kiểm
  định kỳ báo đỏ.
- **Về từng đề tài thật: chưa áp dụng được.** Hai đề tài chưa có dữ liệu khoá (C1a G5
  `DRAFT_READY_NEEDS_REAL_DATA`, BTM G5 chưa chạy), G2 và G4 chưa ký. Chạy G6 lúc này nghĩa là phân tích khi chưa
  khoá dữ liệu và chưa khoá SAP, trái với chính mục tiêu của cổng.

## 4. Bằng chứng chứng minh đầu ra đúng

1. Bộ test G6 lõi (33 tệp gọi `g6_quality_gate`, đã loại các bộ mô phỏng trọn vòng chạy lâu): **961/961 đạt**, 19:47,
   đo trên mã gốc trước thay đổi; sau thay đổi, mở rộng sang mọi tệp gọi `g6_quality_gate` / `dot_bien_dinh_ky` /
   `hoi_dong_cong` (101 tệp): **2844 đạt · 2 bỏ qua · 0 lỗi** (27 phút; bản test khoá hệ lúc đó chưa thêm `newline=` —
   không đổi assertion; bản cuối 156/156 chạy riêng xanh).
2. Test khoá hệ: **156/156 đạt**, ~5 giây; ruff sạch; bất biến newline vùng ký 🟢.
3. Đột biến: **286 đột biến** áp lên từng dòng quyết định. Có 157 đột biến sinh theo luật:
   - đảo phán quyết `add()`: 92;
   - bỏ cờ chặn: 26;
   - bỏ hạ bản nháp hoặc trả bản nháp: 39.
   Thêm 129 đột biến điều kiện viết tay: ngưỡng, cửa sổ, nhánh thiết kế, mốc khoá, mã thoát, ghi tệp…
   Kết quả:
   - lượt 1 (bản sao, test như lúc đầu): **268/286 bị bắt**, 18 sống sót;
   - **13 là lỗ hổng test thật**: test chỉ kiểm câu thông báo mà không kiểm phán quyết ◌/❌ hay cờ chặn. Gồm:
     - AUTO-15 (6 nhánh) và AUTO-14 (2 cờ chặn);
     - AUTO-03: `can_hep`, và nhánh «không áp dụng» dứt khoát thắng ô [CẦN] ngoài dòng alpha;
     - hợp đồng «tóm tắt hỏng không gỡ trạng thái chặn» và nhánh «tóm tắt chỉ có siêu dữ liệu»;
     - tệp dẫn đường F14 không vào danh sách script.
     Đã **siết 17 assertion + thêm 6 test**, không nới cái nào; chạy lại: **13/13 bị bắt**;
   - **5 là đột biến tương đương** (câu 5);
   - vào sổ: 281 mục `G6K-*` (153 sinh theo luật + 128 viết tay) + 2 mục canh `hoi_dong_cong.py`, cả hai bị bắt;
   - kiểm định kỳ `kiem_dot_bien_dinh_ky.py --chi G6K-…` trên HEAD đã commit `6e97004e` (worktree tạm, phục hồi nguyên byte): **283/283 bị bắt** · sổ lệch 0 · nền đỏ 0 · mã vắng 0 · mã thoát 0.
4. CI trên PR drluanbv175/medical-ebm-automation#570: 46 job đang xếp hàng lúc ~19:58 ngày 08/12. Gồm test ngoại tuyến
   ubuntu + windows, 4 mảnh kiểm đột biến toàn sổ, các bộ giả lập theo thiết kế. Ứng dụng đã bật tự gộp; nhánh gốc
   bắt buộc check `ci-ok` nên GitHub chỉ gộp khi mọi job xanh.
5. Chấm sống hai đề tài thật: cả hai BLOCKED **đúng lý do** — chưa có script vì chưa có dữ liệu khoá.
6. Rủi ro «G6 báo PASS khi chưa có diễn giải» đã đo tới tầng khoá:
   - G6-AUTO-12 ◌ được `hoi_dong_cong.hang_tieu_chi` đọc thành REVIEW, giao cho nhiệm vụ G6-T3 của agent
     `dien-giai-ket-qua`;
   - kết luận vì thế là AGENT_CON_VIEC, nên `nguyen_tac_cong.trinh_ky` từ chối và `chuan_khoa` không cho
     `so_khoa chup` khoá;
   - đã có test ghim chuỗi này, kèm 2 đột biến trong sổ.

## 5. Nguy cơ, sai lệch hoặc thiếu sót chưa xử lý

| # | Điều | Mức | Xử lý |
|---|---|---|---|
| a | Bộ chấm cho nhãn `PASS_G6_SCRIPTS_CONFIRMED` khi G6-AUTO-12 ◌ (chưa có bản diễn giải G6.5). Có chủ ý: script và kết quả là khâu đã xong. | Nhãn dễ hiểu nhầm, nhưng **không khoá được**: tầng khoá chặn (câu 4.6). | Đã có test và đột biến; G7 đọc lại G6-AUTO-12. |
| b | Kiểm chéo SPSS↔R (Đ5b) không phải tiêu chí chặn. | Theo phương án (b) bác sĩ đã duyệt 05/12: Đ5b giữ vai tư vấn; Đ5a (tái chạy tất định, G6-AUTO-17) là tiêu chí chặn. | Quyết định của bác sĩ, không phải miễn trừ. |
| c | 5 đột biến tương đương, không đưa vào sổ vì không có phép thử nào phân biệt được: (1–4) bốn dòng `trang_thai = _DRAFT` ở nhánh hợp đồng SAP hỏng của AUTO-02/03/04/05 — AUTO-09 chặn vô điều kiện ở nhánh đó, không có `return` chen giữa, nên cổng BLOCKED dù các dòng ấy có hạ bản nháp hay không; (5) `Path(rel) if rel and Path(rel).is_absolute() else thu_muc / rel` → `thu_muc / rel` — pathlib trả đúng `rel` khi `rel` tuyệt đối (đã kiểm cả PurePosixPath lẫn PureWindowsPath). Ngoài ra nhánh trong `elif al.get("khong_ap_dung")` của AUTO-03 là mã không bao giờ tới được (nhánh «không áp dụng» dứt khoát phía trên luôn bắt trước) — không sinh đột biến, ghi lại để minh bạch. | Không phải lỗ hổng: có chứng minh trên mã, và test `test_auto09_hop_dong_khong_dung_duoc_…` canh bất biến làm chúng tương đương. | Bất biến gãy thì test đỏ, khi đó phải thêm đột biến. |
| d | G6 mới đo trên đề tài giả lập và fixture; **chưa có lượt nào trên dữ liệu thật**. | Hiệu lực trên dữ liệu thật: ⚪ chưa đo được. | Lượt thật đầu tiên chạy khi G5 khoá. |
| e | G6-HUMAN-01 là xác nhận của thống kê viên trong `gate_params.G6`, gắn dấu vân tay script; G6 không phải cổng ký mật mã. | Kỷ luật vận hành; sửa script sau xác nhận sẽ làm xác nhận hết hiệu lực (đã có test). | Không đổi. |
| f | PR #564 (fixture Poisson SPSS+R) ĐÃ GỘP (7bd076f3); CI ubuntu + windows + ci-ok xanh trên đúng commit đầu. | Test chỉ chạy được trên máy có IBM SPSS + R, CI bỏ qua. | Xong — không còn treo. |

## 6. Nếu nghiên cứu tiếp tục với đầu ra hiện tại

- **Hệ**: dùng được khi có dữ liệu thật. Mọi lần sửa sau này làm yếu một dòng quyết định G6 đều bị kiểm đột biến định
  kỳ bắt.
- **Đề tài thật, nếu chạy G6 ngay**:
  - phân tích trên dữ liệu chưa khoá sẽ bị G6-AUTO-06 chặn (thứ tự khoá, v2 theo mốc sinh ghi trong tệp kết quả);
  - G6-AUTO-14 chặn (sha256 không truy được về bộ khoá);
  - G6-AUTO-01 chặn (SAP chưa khoá).
  Đây là sai lệch kiểu phân tích theo dữ liệu (data-driven), trái với ICH E9(R1); kết quả sinh ra không có căn cứ cho
  G7.
- **Bỏ qua G6.5**: G6 không khoá được (câu 4.6); G7 cũng báo xem lại.

## 7. Thay đổi có ảnh hưởng tới cổng khác không?

- **Không đổi phán quyết nào.** Luật chấm giữ nguyên, chỉ thêm trường phiên bản. Hai đề tài thật vẫn BLOCKED đúng lý
  do cũ; các bộ test liên quan không đổi kết quả (2844 đạt · 2 bỏ qua · 0 lỗi trên 101 tệp; CI).
- Trường mới nằm **trong** khối `quality_gate` của checkpoint, không thêm `quality_contract_version` cấp cao. Vì thế
  nhánh đọc G6 của `audit_research_gates.py` (vòng 32), vốn khoá theo sự có mặt của khối `quality_gate`, không đổi;
  có test ghim.
- `VERSION` 1.11.0 → 1.12.0: hai test hiện có so phiên bản theo `>=`, không gãy.
- Sổ khoá: G6 chưa khoá ở đề tài nào, nên không phá khoá. `so_khoa.py du-bao` không có cổng bị chạm (không đổi tệp
  `G6_*` hay `gate_params.G6` của đề tài).
- `hoi_dong_cong.py`: không sửa, chỉ thêm 2 đột biến canh.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc đạo đức không?

Không. Cụ thể:
- không dữ liệu bệnh nhân, không PII;
- không ký cổng, không ghi sổ cái, không chạm khoá riêng;
- không ghi `gate_params` hay tệp `exports/` của đề tài thật (chấm sống ở chế độ write=False);
- không đổi `decision` hay `gradeLevel`; không dùng `--no-verify`.

Bộ chấm bám ICH E9/E9(R1), Gamble 2017, CONSORT 2025/STROBE, SAMPL, ASA 2016, TOP 2025. Kiểm đột biến theo luật §0.8
(đột biến phải làm chốt đỏ đúng chỗ, rồi phục hồi xanh). Fixture sai thì sửa fixture, không nới assertion: 13 assertion
đã được **siết** thêm, không cái nào bị nới.

## 9. Có tái lập được kết quả của cổng không?

Có. Các lệnh, chạy trong `medical-ebm-automation/`:

```bash
python -B -m pytest -q -p no:cacheprovider tests/test_g6_khoa_he_dot_bien_20261208.py
```

```bash
python tools/kiem_dot_bien_dinh_ky.py --chi G6K-A15-03,G6K-HD-AUTO12-GIAO-G6T3
```

```bash
python tools/kiem_dot_bien_dinh_ky.py
```

Lệnh cuối chạy toàn sổ. Kiểm đột biến luôn chạy trên worktree tạm của HEAD và phục hồi tệp nguyên byte. Ở tầng đề tài,
G6 có tiêu chí tái lập riêng: G6-AUTO-17 tái chạy tất định trọn SAP trên bản sao tạm, ước lượng phải trùng tóm tắt đã
lưu trong dung sai làm tròn.

## 10. Cổng đã sẵn sàng khoá chưa?

- **Khoá HỆ G6: phần kiểm tại máy XONG; khoá có hiệu lực khi PR drluanbv175/medical-ebm-automation#570 gộp.**
  - Đo trên HEAD: 283/283 đột biến bị bắt; 2844 test liên quan đạt.
  - Có phiên bản hợp đồng G6-2026.1.
  - Mọi dòng quyết định có đột biến bị bắt hoặc được chứng minh là tương đương.
  - Tự gộp đã bật, nhánh gốc bắt buộc `ci-ok` ⇒ PR chỉ gộp khi CI xanh.
- **Khoá G6 của từng đề tài thật: CHƯA, và chưa được phép.** Thứ tự cổng bắt buộc (nguyên tắc tổng: «chỉ được chuyển
  sang bước tiếp theo khi bước hiện tại đã đạt chuẩn xác định trước»):

  | Đề tài | Trạng thái các cổng trước G6 (chấm sống) |
  |---|---|
  | C1a | G2 `READY_FOR_IRB_SUBMISSION` (từ 19:54, sau khi G0/G1 khoá v2 — câu 11) · G4 `DRAFT_NEEDS_HUMAN_CONTENT` · G5 `DRAFT_READY_NEEDS_REAL_DATA` |
  | BTM | G2 `DRAFT_NEEDS_HUMAN_COMPLETION` · G4 `DRAFT_NEEDS_HUMAN_CONTENT` · G5 chưa chạy |

  Chuỗi tiếp theo cho mỗi đề tài:
  1. G2 ký (IRB);
  2. G4 ký khoá SAP;
  3. thu dữ liệu thật;
  4. G5 khoá dữ liệu;
  5. hệ chạy `chay_sap_g6` → G6-AUTO-00…17;
  6. bản diễn giải G6.5;
  7. gói ký G6-HUMAN-01 (thống kê viên xác nhận script);
  8. `chuan_khoa` DAT → `so_khoa chup` khoá G6 v1.

## 11. Lượt «khoá mọi cổng đạt chuẩn» của hai đề tài thật (08/12/2026 tối)

Lời bác sĩ (nguyên văn): «Với cổng đạt tiêu chuẩn hãy khoá cổng giúp tôi».

**Cách đo:**
- Chạy trên cây y khoa chính (nhánh `feat/r1-1-2-design-gap-remediation`, `kiem_cay_lam_viec` 🟢 không lạc hậu).
- Chuẩn khoá 4 trục (`chuan_khoa`) chấm cho từng cổng; chỉ cổng DAT mới được `so_khoa chup --ghi`.

**Kết quả:**

| Đề tài | Cổng | Trước lượt này | Sau lượt này |
|---|---|---|---|
| C1a | G0 | mở có kiểm soát (CAPA-20261203-01), chuẩn CHUA_DAT: G0-HUMAN-07 [PI] | **ĐÃ KHOÁ v2** (dấu `0b1fb69f6384fa45`, 12:54:12Z) |
| C1a | G1 | mở có kiểm soát, CHUA_DAT: cổng tiền đề G0 | **ĐÃ KHOÁ v2** (dấu `121412adacf7fab6`, 12:54:36Z) |
| C1a | G3 | mở có kiểm soát, CHUA_DAT: cổng tiền đề G0/G1 | **ĐÃ KHOÁ v2** (dấu `c8493da891af6208`, 12:54:42Z) |
| BTM | G0 · G1 · G3 | đã khoá v1 · v2 · v1, chuẩn DAT | giữ nguyên: sổ đã khớp, không ghi gì |

**Căn cứ của khoá C1a:**
- PI đã tự chạy `xac_nhan_lai_cong.py` (rào terminal, gõ DONG-Y). Biên nhận ở `XAC_NHAN_LAI_CONG.jsonl`:
  - G1-HUMAN-08 lúc 19:25:57;
  - G0-HUMAN-07 lúc 19:47:47 (dấu `d33688f5…` ⇒ `a37e40de…`).
- Chấm sống sau đó: G0 `PASS_G0_CONFIRMED`; chuẩn khoá G0/G1/G3 (CAPA mở) = DAT cả ba.
- Mỗi bản cũ v1 giữ nguyên dạng bất biến ở `qms/luu_tru/GN/v1` (P-13).
- `so_khoa kiem` 🟢 nguyên vẹn 3 cổng ở cả hai đề tài.
- Chuỗi vết kiểm toán nguyên vẹn: C1a 40 sự kiện, BTM 49.
- `chuan_khoa kiem-toan --ghi` đã ghi lại: C1a ⏳ «đã khoá lại trong CAPA đang mở»; BTM 🟢 DAT.
- Mục khắc phục cuối của CAPA-20261203-01 («khoá lại G0/G1/G3 chỉ khi chuẩn khoá DAT») đã ghi xong kèm bằng chứng
  (`capa.py cap-nhat --vai he_thong`).

**Các cổng còn lại — chưa cổng nào đủ điều kiện khoá; máy không khoá thay chữ ký:**
- **C1a G2: `READY_FOR_IRB_SUBMISSION`.** Đạt chuẩn để trình; gói ký đã chuẩn bị (G2-HUMAN-01/02, vai IRB qua
  `approve_gate.py`). Khoá chỉ sau quyết định thật của Hội đồng Đạo đức.
- **C1a G4: `DRAFT_NEEDS_HUMAN_CONTENT`.** Thiếu G4-AUTO-10, HUMAN-01, HUMAN-08 và nhất quán đặc tả phân tích; dữ kiện
  do thống kê viên/PI cung cấp. Mục khắc phục G4 và G10 của CAPA C1a vẫn mở (hạn 20/12/2026), nên CAPA chưa đóng.
- **BTM G2: `DRAFT_NEEDS_HUMAN_COMPLETION`.** Thiếu G2-AUTO-05 [PI] và HUMAN-01/02 [IRB] (gói ký (a)→(d) trong
  `audit/KHOA-CONG-G2-HAI-DE-TAI_20261208.md`).
- **G5–G10 của cả hai đề tài:** chưa tới lượt (thứ tự khâu).

**Bẫy phát hiện khi đo:** chạy `chuan_khoa.py` bằng `python3` của hệ (thiếu thư viện) cho 🔴 GIẢ ở G0-AUTO-08 trên
cả hai đề tài («hệ còn việc»). Nguyên nhân: không nạp được từ điển VI→EN trong lúc chấm. Đo lại bằng
`~/.ebm-venv/bin/python` thì BTM DAT. PR y khoa #580 của phiên khác đang sửa đúng lỗi này (11 công cụ QMS tự chạy lại
bằng venv). Cho tới khi gộp: luôn gọi công cụ QMS bằng `~/.ebm-venv/bin/python`.

> NGUYÊN TẮC TỔNG NGHIÊN CỨU: «Mỗi quyết định trong nghiên cứu phải dựa trên bằng chứng khoa học, được thực hiện một
> cách đạo đức, được kiểm chứng khách quan, và chỉ được chuyển sang bước tiếp theo khi bước hiện tại đã đạt chuẩn xác
> định trước.» Luật 10–11: giao sản phẩm đạt chuẩn, không sổ nợ. Cần bác sĩ kiểm chứng.
