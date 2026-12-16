# Hoàn thiện và khoá cổng G1 — mức hệ + hai đề tài thật (08/12/2026)

> Lệnh của bác sĩ (nguyên văn, 08/12/2026): «Hãy hoàn thiện cổng G1 sau đó khóa lại cho tôi, hãy thực hiện một cách
> trung thực và chuẩn quốc tế gíup dựa trên cơ sở cổng G 1 đã được xây dựng nhưng chưa thể khoá được và đã hoàn thiện
> rất nhiều vòng» kèm 10 câu hỏi. Làm theo tiền lệ G0 («Phải khóa về hoàn thiện hệ thống cho tôi»): khoá ở MỨC HỆ
> (bộ chấm được canh bằng sổ đột biến, chuẩn, agent) VÀ khoá theo TỪNG ĐỀ TÀI (`exports/<mã>/qms/SO_KHOA.json`).
> Mọi số đo đo sống 18:39–19:20 ngày 08/12/2026, cây chính repo y khoa ở 281a8be6 (#563), chỉ đọc.
> Cần bác sĩ kiểm chứng.

## Tóm tắt một dòng

| Phạm vi | Chấm sống G1 | Chuẩn khoá 4 trục | Sổ khoá | Còn gì |
|---|---|---|---|---|
| **Mức hệ** (bộ chấm `tools/g1_quality_gate.py` + guardrail `tools/run_g1_auto.py`) | — | — | Sổ đột biến: 3 → **111 mục G1, 111/111 bị bắt** | PR yk #568 (nháp → CI → gộp) |
| **BTM** (`btm-dtd2-ngoai-tru-BVQY175`) | PASS_G1_CONFIRMED · 23/23 tiêu chí | 🟢 cả 4 trục | **G1 v2 ĐÃ KHOÁ** 05/12 03:03Z · sổ nguyên vẹn · CAPA-20261203-01 ĐÃ ĐÓNG 08/12 11:30Z | Không còn gì ở G1 |
| **C1a** (`hai-long-benh-nhan-C1a-BVQY175`) | DRAFT_READY_NEEDS_HUMAN_REVIEW · **22/23** (cập nhật 19:26) | 🔴 trong khuôn CAPA chỉ còn G1-AUTO-01 (G0 chưa khoá v2) · 3 trục kia 🟢 | G1 mở có kiểm soát (CAPA-20261203-01), bản nháp v2 | **Gói ký C ĐÃ XONG**: PI gõ DONG-Y 19:25:57 (PR yk #573 chờ «Gộp»). Còn: G0 khoá v2 → máy `so_khoa.py chup` khoá G1 v2 |

---

## 1. Mục tiêu của cổng G1

G1 = **Thiết kế & đề cương lõi**. Từ câu hỏi đã chốt ở G0, G1 phải ra:
- một thiết kế **hợp loại câu hỏi**, thuộc từ vựng chuẩn, đúng thiết kế người đã ghim, có so sánh ≥ 3 phương án và
  bảng kiểm soát sai lệch (NTC-G1-1, NTC-G1-2 — ICH E8(R1), ICH E6(R3) quality-by-design);
- mục tiêu, kết cục chính, quần thể, tiêu chí chọn/loại, tuyển mẫu, bối cảnh, thời gian, phơi nhiễm/can thiệp, đối
  chứng, lịch theo dõi được **vận hành hoá**; estimand đủ 5 thuộc tính khi là RCT (NTC-G1-3 — ICH E9(R1), SPIRIT 2025);
- **chuẩn báo cáo và chuẩn đề cương chọn đúng từ đầu** (NTC-G1-4 — EQUATOR: STROBE/CONSORT/STARD/TRIPOD+AI/PRISMA/
  GRAMMS…);
- trích dẫn trung thực, truy được nguồn (NTC-G1-5 — Singapore Statement 2010, ICMJE 01/2026);
- PI xác nhận gắn đúng nội dung đang chốt (dấu vân tay).

Hợp đồng `G1-2026.1`: 23 tiêu chí = 15 máy (AUTO-00, 01, 02, 02b, 02c, 02d, 03, 03b, 04, 04b, 04c, 05, 06, 07, 08)
+ 8 người (HUMAN-01…08). 5 nguyên tắc NTC-G1-1…5 đã được bác sĩ duyệt và khoá băm (`nguyen_tac_cong.py kiem-phu`:
✅ 59 nguyên tắc / 11 cổng, ⚪ 0). Phạm vi tuyên bố của bộ chấm: «chỉ xác nhận thiết kế/reporting map và bộ artifact
G1 theo bằng chứng đã ghi; không thay IRB, khoá SAP, dữ liệu thật hoặc thẩm định khoa học độc lập».

## 2. Đầu ra của cổng

### 2a. Mức hệ (PR yk #568, nhánh `claude/g1-khoa-he-dot-bien-20261208`, head 001ae720)

| Đầu ra | Nội dung |
|---|---|
| `tests/test_g1_khoa_he_dot_bien_20261208.py` (MỚI) | 102 test, ngoại tuyến, ~4 s; mỗi test nhắm đúng MỘT dòng quyết định của bộ chấm G1 hoặc guardrail |
| `config/dot_bien_dinh_ky.json` | +108 mục `G1M-*` (sổ 1306 → 1414, sau gộp nhánh chính 1425) |

### 2b. BTM — G1 v2 đã khoá (SHA-256, 16 ký tự đầu)

| Tệp | Băm | So bản lưu v2 |
|---|---|---|
| `G1_A1b_PROJECT_CHARTER_…md` | c1f524e6dc6f6f64 | giống |
| `G1_A2_PROTOCOL_DESIGN_…md` | e0d5e95c01f4545a | giống |
| `G1_A2b_EVIDENCE_LEDGER_…md` (90 PMID/DOI) | 3783e4a07ba3775e | giống |
| `G1_A13_IMPLEMENTATION_PLAN_…md` | ef63c70837a654e7 | giống |
| `G1_A13b_RISK_REGISTER_…md` | 6f46de5463638a9b | giống |
| Kèm: `G1_KINH_TE_Y_TE`, `G1_DE_XUAT_KIEM_DINH_PHIEU_TRICH`, `G1_QUYET_DINH_KIEM_DINH_PHIEU_TRICH`, `G1_DE_XUAT_MT4_TAC_DONG_NGAN_SACH`, 2 tệp xác nhận chủ nhiệm | — | giống |
| Dấu vân tay quyết định G1 | 01bae922182beffc | xác nhận chủ nhiệm 05/12 gắn đúng dấu này |

Thiết kế: cắt ngang (`cross_sectional`), loại câu hỏi G0 «descriptive»; chuẩn báo cáo **STROBE + RECORD**; chuẩn đề
cương «Protocol định trước; đăng ký nếu cần minh bạch»; 7 biện pháp khống chế sai lệch.

### 2c. C1a — bản nháp v2 (CAPA-20261203-01)

| Tệp | Băm | So bản lưu v1 |
|---|---|---|
| `G1_A1b_PROJECT_CHARTER_…md` | 63c7d7f9a29f276d | KHÁC (chỉ dòng ngày sinh) |
| `G1_A2_PROTOCOL_DESIGN_…md` | f67c2469eb74901f | KHÁC (đoạn bằng chứng) |
| `G1_A2b_EVIDENCE_LEDGER_…md` | c6cc00faadf195d5 | KHÁC (bỏ 1 nguồn: 16→15 dòng metadata, 39→38 dòng sàng lọc) |
| `G1_A13_IMPLEMENTATION_PLAN_…md` | b5447450de68773c | giống |
| `G1_A13b_RISK_REGISTER_…md` | 233a0584ae77bccb | giống |
| `gate_params.G1` | dấu vân tay hiện tại **290d121ede21ed84** | 1 trường đổi: `evidence_summary` bỏ PMID 34445940 (Thach 2023) |

Thay đổi duy nhất về nội dung là **bỏ một nguồn không đỡ được mệnh đề** (phân xử trích dẫn của CAPA): mệnh đề
«khoảng cách xa hơn ⇒ hài lòng thấp hơn» nay dựa vào Dibba 2025 (PMID 40295132, aOR 0,40; KTC 95% 0,18–0,87), câu BHYT
của Dang 2026 (PMID 42625778) viết lại đúng phạm vi. Thiết kế, mục tiêu, quần thể, kết cục: **không đổi**.

## 3. Đầu ra có đáp ứng mục tiêu nghiên cứu không?

- **BTM: CÓ.** 15/15 tiêu chí máy + 8/8 tiêu chí người. Thiết kế cắt ngang hợp câu hỏi mô tả; mục tiêu/kết cục/quần
  thể/bối cảnh/thời gian vận hành hoá đủ (HUMAN-02…04); HUMAN-05 N/A đúng luật (không phải RCT); chủ nhiệm xác nhận
  bảng sai lệch, tính khả thi và rà bằng chứng (HUMAN-06/07).
- **C1a: CÓ về nội dung khoa học, CHƯA về thủ tục.** 14/15 tiêu chí máy + 7/8 người. Hai tiêu chí còn REVIEW đều là
  thủ tục: G1-AUTO-01 (G0 chưa khoá lại v2) và G1-HUMAN-08 (xác nhận của PI ngày 29/11 gắn dấu cũ bc3d57b0d6e08644,
  nội dung nay là 290d121ede21ed84 — đổi do bỏ nguồn ở mục 2c).
- **Mức hệ: CÓ.** Mọi dòng quyết định của bộ chấm và guardrail nay có test bắt được khi bị gỡ/đảo (mục 4).

## 4. Bằng chứng chứng minh đầu ra đúng

**Mức hệ — kiểm đột biến (chuẩn §0.8 của hệ):**
- Đo «trước»: 109 ứng viên, chạy với 8 tệp test G1 nhanh hiện có ⇒ **21/109 bị bắt**. Sổ định kỳ trước PR chỉ canh 3
  mục G1 (`G1-DAU-VAN-TAY`, `KC-ITS-G1-NHAN`, `PT-A2-GRRAS`). Giới hạn đo nói thật: chưa chạy với trọn 71 tệp có chữ
  «g1» (>7 phút/đột biến), nên KHÔNG khẳng định 88 dòng kia không có test ở nơi khác — chỉ chắc chắn rằng sổ định kỳ
  trước đây không canh chúng.
- Đo «sau» bằng công cụ chuẩn `tools/kiem_dot_bien_dinh_ky.py --chi <111 mã>` trên worktree tạm của HEAD 8512d58b:
  **«KẾT: mọi đột biến bị bắt» — 111/111**.
- Sau khi gộp nhánh chính (001ae720): sổ 1425 mục, mọi chuỗi `cu` xuất hiện đúng 1 lần, mọi tệp test tồn tại; 157
  test đạt. Đo lại 111 mục trên chính 001ae720: **111/111 bị bắt** («KẾT: mọi đột biến bị bắt»).
- Một ứng viên bị loại vì **tương đương** (không đầu vào nào phân biệt được): `G1M-H08-THOI-GIAN` —
  `cong_song.xac_nhan_gan_noi_dung` đã đòi `reviewed_at` là ISO, không ở tương lai.
- Hai lỗi thật lộ ra khi viết test và đã sửa tại test (không nới chốt): cửa sổ dò nhãn R4/R5 «mượn» nhãn của văn
  bản nền ⇒ đệm 200 ký tự; nhãn nháp riêng của G1 (`[CHỜ`, `XXX`, `[DD/MM/YYYY]`…) phải bị coi là CHƯA điền, khác với
  hợp đồng chung chỉ chặn `[TODO`/`___`.

**Từng đề tài — đo bằng đúng công cụ của hệ:**

| Phép đo | BTM | C1a |
|---|---|---|
| `g1_quality_gate.evaluate_study(write=False)` | PASS_G1_CONFIRMED, 23/23 | DRAFT_READY_NEEDS_HUMAN_REVIEW, 21/23 |
| `chuan_khoa.py kiem --cong G1` | 🟢 DAT cả 4 trục | 🔴 CHUA_DAT (chỉ trục ba-trục) |
| — ba trục (tiêu chí · nguyên tắc · QMS) | 🟢 | 🔴 khoa học: G1-AUTO-01 · 🔴 QMS: CAPA mở · 🟢 đạo đức & nguyên tắc |
| — ma trận 8 nguyên tắc | 🟢 | 🟢 |
| — nhất quán xuyên cổng | 🟢 | 🟢 |
| — trích dẫn (toàn văn · rút bài · loại bỏ) | 🟢 | 🟢 |
| `chuan_khoa.py kiem --cong G1 --capa-mo CAPA-20261203-01` (khuôn dùng khi khoá phiên bản mới) | — | 🔴 chỉ còn MỘT lý do: G1-AUTO-01 (G0 chưa khoá v2); 3 trục kia 🟢 |
| `so_khoa.py kiem` | 🟢 nguyên vẹn G0, G1, G3 | 🟡 G0/G1/G3 mở có kiểm soát bởi CAPA |
| `hoi_dong_cong.py trach-nhiem --gate G1` | DAT_TIEU_CHI | chờ PI (HUMAN-08) + chờ cổng trước (AUTO-01) |

**Agent và công cụ:** `tieu_chuan_hoan_thien.py --agent dieu-phoi-g1` ✅ (C1–C6 đạt; agent 64/64, điều phối 13/13).

## 5. Nguy cơ, sai lệch hoặc thiếu sót chưa xử lý

1. **BTM — nhiệm vụ G1-T4 (kiểm định phiếu trích) chỉ được bảo đảm bằng đánh giá chéo**, không có tiêu chí cổng
   riêng; biên bản đánh giá chéo hiện «cũ». Công cụ ghi đúng: «CHẤT LƯỢNG CHƯA ĐƯỢC BẢO ĐẢM: G1-T4». Hệ quyết KHÔNG đề
   xuất họp lại: G1-T4 có kiểm máy cấp nhiệm vụ; bác sĩ đã chọn phương án «Kiểm định phiếu trích» ngày 19/11 và chủ
   nhiệm xác nhận 05/12; hội đồng chỉ là tư vấn; một lượt họp lại tốn ước 11–23 agent ≈ 4,2–8,7 triệu token. Giới hạn
   được ghi ở đây và ở khối bàn giao, không bị giấu.
2. **G1-AUTO-06 chỉ khớp CHUỖI định danh** với sổ bằng chứng, không gọi PubMed. Việc tồn tại/rút bài được đo ở trục
   trích dẫn của chuẩn khoá (🟢 cả hai đề tài) — trạng thái rút bài là ảnh chụp tại thời điểm đo.
3. **Bộ chấm kiểm cấu trúc và tính đầy đủ, không thay thẩm định khoa học độc lập** (đúng phạm vi tuyên bố). Kiểm đột
   biến chứng minh «mỗi dòng luật đều được test canh», không chứng minh luật đủ về mặt khoa học.
4. **C1a**: G0 chưa khoá v2; xác nhận PI G1 hết hiệu lực; trong CAPA còn 2 bước chưa xong ở G4 (SAP — thống kê viên
   ký) và G10 (sinh lại đề cương thống nhất + hồ sơ HĐĐ). Hạn CAPA: 2026-12-20.
5. Một lỗi hệ liên quan RECORD (chuẩn báo cáo dữ liệu thường quy BTM dùng) đang được xử lý ở phiên gốc trong PR riêng
   — phiên này không đụng để tránh trùng việc.

## 6. Nếu tiếp tục nghiên cứu với output hiện tại

- **BTM:** đi tiếp được — khâu đang mở là G2 (đạo đức/đăng ký). Rủi ro duy nhất còn lại là (1) ở mục 5: nếu phiếu
  trích kiểm định chưa tốt, sai số đo sẽ hiện ra ở G5 (đối chiếu nhập liệu/làm sạch). G4 BTM chấm sống đang ra DRAFT vì
  G4-AUTO-13 (SAP đổi sau khi lập hợp đồng SAP) — đó là việc của G4, không do G1.
- **C1a:** nếu đi tiếp khi G1 chưa khoá v2, hệ tự chặn: `so_khoa.chup` không khoá khâu sau khi khâu trước còn mở
  («khoá theo thứ tự G0→G10»), và guardrail `run_gN_auto` không cho ghi đè khâu đang khoá ngoài CAPA. Rủi ro thực tế:
  hồ sơ HĐĐ (G10, phụ lục 11) mang thiết kế PI chưa xác nhận lại ⇒ phải sinh lại sau khi G1 khoá v2 (đã có trong
  bước G10 của CAPA).

## 7. Thay đổi có ảnh hưởng đến cổng khác không?

- **PR #568 (mức hệ):** chỉ thêm test + mục sổ đột biến; không đổi một dòng mã của bộ chấm ⇒ không đổi trạng thái cổng
  nào của đề tài nào. Pre-commit «dự báo phá khoá»: 🟢 không chạm cổng đang khoá. Sổ đột biến cũng được PR #562 (G0),
  #566 (G10) và PR case_series sửa — xung đột JSON gộp tay theo mã như đã làm ở đây.
- **C1a G1 v2:** bỏ PMID 34445940 ⇒ CAPA đã liệt kê khâu phải mở lại G0, G1, G3 (G3 giữ xác nhận vì dấu G3 băm N, không
  đổi) và bước sửa nháp ở G4, G10. `nhat_quan_xuyen_cong` 🟢.
- **BTM:** không có thay đổi mới ở G1 trong lượt này.

## 8. Có vi phạm tiêu chuẩn, quy định hoặc nguyên tắc đạo đức nào không?

**Không phát hiện vi phạm.** Trục «đạo đức & nguyên tắc» 🟢 ở cả hai đề tài; trục trích dẫn 🟢 (không nguồn bịa, không
nguồn đã rút, nguồn bị loại không còn được dẫn); pre-commit quét bí mật/PII 🟢; không ai ký thay PI. Điểm C1a phải sửa
là THỦ TỤC, không phải vi phạm: xác nhận phải gắn đúng nội dung đang chốt (ALCOA+ «attributable/contemporaneous»;
kiểm soát tài liệu theo ICH E6(R3)) — nội dung đã đổi thì xác nhận cũ tự hết hiệu lực, đúng như hệ đang làm.

## 9. Có thể tái lập kết quả của cổng không?

**Có.**
- Bộ chấm tất định: chạy lại `g1_quality_gate.evaluate_study(<mã>, exports/<mã>, write=False)` ra cùng trạng thái và
  cùng dấu vân tay (BTM 01bae922182beffc · C1a 290d121ede21ed84).
- Artifact G1 sinh theo luật (`run_g1_auto.py`, rule-based); bản khoá lưu bất biến ở `qms/luu_tru/G1/vN/` kèm
  `MANIFEST.json` SHA-256; `so_khoa.py kiem` tính lại dấu và so với sổ.
- Mức hệ: `python3 tools/kiem_dot_bien_dinh_ky.py --chi <mã G1>` đo trên worktree tạm của HEAD, không phụ thuộc máy.
- Giới hạn: trạng thái rút bài của nguồn là ảnh chụp theo ngày đo.

## 10. Cổng đã sẵn sàng khoá chưa?

| Phạm vi | Kết luận |
|---|---|
| **BTM** | **ĐÃ KHOÁ** — G1 v2 (05/12 03:03Z, dấu sổ fdd13c39521219af), v1 lưu bất biến; chuẩn khoá 4 trục 🟢; CAPA-20261203-01 đóng 08/12 11:30Z (research-governor, theo uỷ quyền nguyên văn của bác sĩ 03/12 và 08/12). Không cần làm gì thêm. |
| **Mức hệ** | **Khoá khi PR #568 gộp** (PR hệ thống: CI xanh, không xung đột ⇒ tự gộp theo lệnh «Gộp các PR khi xanh cho tôi»). |
| **C1a** | **CHƯA** — chỉ còn thủ tục. Thứ tự bắt buộc: G0 khoá v2 (gói ký A ở `KHOA-CONG-G0-HAI-DE-TAI_20261208.md`) → PI xác nhận lại G1 (gói ký C dưới đây) → máy chạy `so_khoa.py chup` (chuẩn khoá tự kiểm 4 trục trước khi ghi). |

## 11. Gói ký C — PI xác nhận lại G1 của C1a (TQ-02) — ✅ ĐÃ THỰC HIỆN 08/12 19:25:57

> Kết quả: PI tự gõ DONG-Y trong tab terminal; công cụ ghi `reviewed_at`=2026-12-08T19:25:57+07:00 và `dau_van_tay_chot`=290d121ede21ed84; chấm lại G1-HUMAN-08 PASS (người 8/8, máy 14/15). Dữ liệu đưa lên PR yk #573 (xác nhận cổng — TQ-12, chờ bác sĩ «Gộp»). Bảng dưới giữ nguyên để tra vết.

| Thành phần | Nội dung |
|---|---|
| **Câu hỏi** | PI có xác nhận lại các quyết định G1 của C1a theo nội dung hiện tại (dấu **290d121ede21ed84**) không? |
| **Căn cứ** | Thay đổi duy nhất so với lần PI xác nhận 29/11: `gate_params.G1.evidence_summary` bỏ PMID 34445940 (không đỡ được mệnh đề), mệnh đề khoảng cách dựa vào PMID 40295132, câu BHYT của PMID 42625778 viết lại đúng phạm vi; A2b bỏ đúng nguồn đó. Thiết kế, mục tiêu, quần thể, kết cục không đổi (mục 2c). Trích dẫn 🟢, đạo đức & nguyên tắc 🟢, nhất quán xuyên cổng 🟢. |
| **Lựa chọn** | (a) Xác nhận lại sau khi G0 khoá v2 · (b) Hoãn · (c) Không xác nhận — nêu điểm cần sửa, máy sửa tại nguồn rồi trình lại |
| **Khuyến nghị** | (a). Đây là bước cuối để G1 C1a khoá v2; nội dung khoa học đã qua đủ chốt máy. |
| **Hệ quả** | (a) ⇒ máy khoá G1 v2, G1 hết chặn G2/G10; (b)/(c) ⇒ G1 giữ trạng thái mở có kiểm soát, khâu sau không khoá được, CAPA không đóng được trước hạn 2026-12-20. |
| **Đảo ngược / chi phí** | Đảo ngược được: phiên bản mới qua CAPA (P-13). Chi phí: 0 token, một lần gõ. |
| **Hạn** | Trước 2026-12-20 (hạn CAPA). Xác nhận làm được NGAY (đo 19:23: `xac_nhan_lai_cong.py` chạy khô ⇒ «Dự kiến sau khi xác nhận: PASS»; dấu G1 của C1a không kế thừa trường nào từ G0 — `ke_thua_dang_dung` = {} — nên khoá G0 v2 sau đó KHÔNG làm xác nhận này hết hiệu lực). Riêng bước KHOÁ G1 v2 phải đợi G0 khoá v2 (G1-AUTO-01 + thứ tự G0→G10). |
| **Lệnh ghi** (PI tự chạy ở Terminal THẬT — tiền tố `!` trong khung chat không có TTY nên bị từ chối; gõ `DONG-Y`) | `cd medical-ebm-automation && python3 tools/xac_nhan_lai_cong.py --study hai-long-benh-nhan-C1a-BVQY175 --gate G1 --xac-nhan`. Sau khi G0 khoá v2, máy chạy: `python3 tools/so_khoa.py chup --study hai-long-benh-nhan-C1a-BVQY175 --ghi --vai he_thong --ma so_khoa` |

## 12. Nhật ký đo (để tái kiểm)

- Đo «trước»: `/private/tmp/claude-501/s/256132599809/scratchpad/do_truoc/kq_tong.json` (21/109).
- Đo «sau» chính thức trên 8512d58b: `/private/tmp/claude-501/s/256132599809/scratchpad/kiem_chinh_thuc.log`
  («KẾT: mọi đột biến bị bắt», 111 đột biến).
- Đo lại sau gộp trên 001ae720: `/private/tmp/claude-501/s/256132599809/scratchpad/kiem_sau_gop.log` — 111/111 bị bắt.

## 13. Cập nhật 08/12 ~20h — G1 C1a ĐÃ KHOÁ v2

- PI xác nhận G1-HUMAN-08 lúc 19:25:57 (+07) và G0-HUMAN-07 lúc 19:47:47 (+07). Lượt `so_khoa.py chup --ghi` (vai he_thong, ghi trong `qms/VET_KIEM_TOAN.jsonl`; không phải phiên viết báo cáo này) khoá C1a: G0 v2 12:54:12Z · **G1 v2 12:54:36Z, dấu sổ 121412adacf7fab6** · G3 v2 12:54:42Z. `chup` chỉ ghi khoá khi chuẩn khoá 4 trục DAT.
- Đo sau khoá: G1 C1a chấm sống **PASS_G1_CONFIRMED** (23/23), dấu vân tay 290d121ede21ed84; `so_khoa.py kiem` 🟢 nguyên vẹn G0, G1, G3; bản v1 lưu bất biến ở `qms/luu_tru/G1/v1`.
- Dữ liệu xác nhận đi trong PR yk #581 (bao trọn hai trường G1-HUMAN-08). PR #573 đã ĐÓNG vì trùng — gộp cả hai sẽ xung đột 4 tệp G1. #581 mang xác nhận cổng (TQ-12) ⇒ chờ bác sĩ «Gộp».
- Báo trước của phiên G0: sau khi #562 (chuẩn G0-2026.2) gộp, G0 hai đề tài mở phiên bản mới qua CAPA riêng; G1/G3 sẽ vào «khâu phải mở lại» rồi khoá lại đúng thứ tự, KHÔNG sửa gate_params.G1. Dấu G1 của C1a không kế thừa G0 ⇒ xác nhận PI của G1 giữ hiệu lực.

Cần bác sĩ kiểm chứng.
