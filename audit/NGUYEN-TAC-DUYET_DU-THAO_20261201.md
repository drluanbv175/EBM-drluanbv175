# NGUYÊN TẮC DUYỆT CÁC VẤN ĐỀ THUỘC THẨM QUYỀN BÁC SĨ — DỰ THẢO

**Ngày:** 01/12/2026 · **Trạng thái:** DỰ THẢO chờ bác sĩ duyệt, chỉnh sửa, bổ sung (theo tiền lệ 30/11: chưa nạp vào mã hay agent khi chưa duyệt).

**Yêu cầu của bác sĩ (nguyên văn):** «Xây dựng lại nguyên tắc duyệt các vấn đề của tôi; Hệ thống đã xây dựng hệ thống các nguyên tắc chuẩn mực đầy đủ chưa, nếu chưa hãy hoàn thiện cho đầy đủ giúp tôi».

---

## Phần A — Hệ thống nguyên tắc hiện có đã đầy đủ chưa? (đo sống 01/12/2026)

| # | Bộ nguyên tắc | Nơi định nghĩa | Phủ chốt máy (đo 01/12) | Kết luận |
|---|---|---|---|---|
| 1 | NGUYÊN TẮC TỔNG nghiên cứu | CLAUDE.md §1 | triển khai qua (a)–(e) | ✅ đủ |
| 2 | 58 nguyên tắc riêng của 11 cổng + NTC-XN | `nguyen_tac_cong.py` | `kiem-phu`: 58/58 có chốt máy · ⚪ 0 | ✅ đủ |
| 3 | 10 nguyên tắc giải quyết vấn đề | `_TU-CHINH-SUA-PROTOCOL.md` §0 | 10/10 có công cụ (QMS phủ 3–6, 10) | ✅ đủ |
| 4 | 8 nguyên tắc của đề cương tốt (phần × nguyên tắc) | `tam_nguyen_tac_de_cuong.py` | C1a: 65 xanh · 1 đỏ · **78 ⚪**/144 ô · BTM: 61 xanh · 0 đỏ · **83 ⚪**/144 ô | ❌ CHƯA ĐỦ |
| 5 | Tiêu chuẩn hoàn thiện agent C1–C5 | `tieu_chuan_hoan_thien.py` | C1–C5 ✅ | ✅ đủ |
| 6 | Liêm chính đầu ra R1–R7 · chất lượng Med-PaLM Q1–Q7 | `tham-dinh-dau-ra` | R1–R7 có chốt máy; Q1–Q7 do agent thẩm định chấm (cầu máy ghi rõ «không đánh giá qua cầu này») | ✅ đủ theo thiết kế |
| 7 | Luật chứng cứ (gradeLevel, rút bài 3 tầng, normativeBasis…) | `verify_dashboard.py` + bộ chốt bài học | chốt hồi quy nền: xanh, còn hạn | ✅ đủ |
| 8 | **Nguyên tắc DUYỆT (thẩm quyền bác sĩ)** | rải rác ở CLAUDE.md §0.5, ≥ 14 công cụ, nhiều tệp bộ nhớ | **không có bộ hợp nhất, không có chốt máy chung** | ❌ THIẾU — dự thảo ở Phần C |

**Trả lời câu hỏi của bác sĩ:** chưa đầy đủ, còn hai chỗ hở:

- **(i) Chưa có bộ nguyên tắc duyệt hợp nhất.** Dự thảo ở Phần C chờ bác sĩ duyệt.
- **(ii) Ma trận 8 nguyên tắc đề cương còn hơn một nửa số ô chưa có phép đo.** Đây là việc của hệ: theo luật đã duyệt, ô chưa đo là việc hệ phải xây tiếp, không cần bác sĩ duyệt. Hệ sẽ làm tới khi còn 0 ô.

Ô đỏ duy nhất (C1a, biến số × tái lập) đã được hệ truy tới nguồn:

- Công thức biến phái sinh **PhieuHopLe** đã đổi ở PR #417 (vòng kín Hội đồng Khoa học máy) **sau** khi được duyệt, nên lời duyệt cũ tự hết hiệu lực. Cơ chế gắn băm hoạt động đúng.
- Nội dung thay đổi: luật loại phiếu (3) từ «bỏ trống toàn bộ một lĩnh vực A–F» thành «bỏ trống toàn bộ một lĩnh vực nhiều câu A–E». Bỏ trống F1, lĩnh vực chỉ có một câu, không còn là lý do loại phiếu nhưng vẫn tính vào ngưỡng 7/30 câu.
- Phần máy đã xong: công thức đã đổi và đã có phép thử. Việc còn lại thuộc thẩm quyền thống kê viên/PI là **duyệt lại**: ghi cột `nguoi_duyet` của `_bien-phai-sinh.csv` theo dạng `<VAI>:<tham chiếu>:<YYYY-MM-DD>:<dấu>`.
- Khoảng hở: việc này **không hiện ở hòm việc** — xem B3.

---

## Phần B — Khoảng hở trong cách hệ trình việc cho bác sĩ hiện nay (đo 01/12/2026)

**B1. Dòng việc 👤 thiếu nội dung để quyết.** Mỗi dòng ở hòm việc (`state/hom-viec.json`) chỉ có 4 trường: ưu tiên · nhãn · mô tả · lệnh. Các trường sau đều thiếu:

- câu hỏi cần quyết;
- các lựa chọn, kể cả «hoãn» và «không»;
- khuyến nghị kèm lý do;
- hệ quả của từng lựa chọn;
- đảo ngược được hay không và chi phí;
- căn cứ để kiểm chứng;
- hạn quyết.

**B2. Giao nhầm vai.** Đo trên 14 dòng 👤:

- «3 PR chờ bác sĩ gộp — gốc #544 · y khoa #458 #459»:
  - Đây là PR do Claude mở. Bác sĩ đã dặn ngày 24/10: «Tất cả các Pr khi phù hợp hãy tự động gộp hết cho tôi»; ngày 27/10: «lần sau hãy tự gộp PR».
  - #458 đã gộp nhưng vẫn bị liệt kê, tức dòng việc đã cũ.
  - Mâu thuẫn gốc: CLAUDE.md §0.5 vẫn ghi «merge PR» là thẩm quyền bác sĩ (xem câu hỏi Q2).
- «Cổng G0 · gia-lap-C1a ĐANG CHẶN: hệ còn việc…»: đề tài GIẢ LẬP, chính dòng này ghi «hệ làm tiếp», vậy mà vẫn mang nhãn 👤.
- Nghi giao nhầm vai, sẽ đo lại bằng công cụ phân loại sau khi duyệt:
  - «9/14 bài tổng thuật quá 90 ngày — rà nguồn mới hơn»: phần rà nguồn máy làm được.
  - «5 bản NỢ provenance» và «4/105 chủ đề provenanceUnknown»: lệnh đi kèm là `ops/orchestrator.py --online`, máy chạy được; bác sĩ chỉ cần duyệt phần kết quả.

**B3. Lời duyệt đã hết hiệu lực nhưng không được trình lại.** Công thức PhieuHopLe (C1a) mang trạng thái HET_HIEU_LUC mà không có dòng nào ở hòm việc. Hệ hiện không có «giác quan» chung cho mọi loại lời duyệt bị băm vô hiệu: công thức, nguyên tắc, cho-qua cổng.

**B4. Danh mục thẩm quyền không đóng.** Danh mục nằm ở CLAUDE.md §0.5 và được bổ sung bằng nhiều lời dặn trong bộ nhớ (tự gộp PR · cho qua cổng · gọi API khi duyệt · làn Chrome uỷ quyền…). Các nguồn này rải rác, có chỗ mâu thuẫn, và không có chốt máy nào kiểm một dòng 👤 có thật sự thuộc thẩm quyền bác sĩ hay không.

**B5. Sổ quyết định rải rác.** Có ít nhất 7 nơi ghi quyết định:

- sổ cái cổng có niêm phong;
- vết kiểm toán QUYET_DINH_BAC_SI;
- sổ lời dặn tự bắt;
- sổ quyết định thẻ tuần;
- sổ duyệt API;
- sổ xác minh URL trình duyệt;
- sổ uỷ quyền Chrome.

Chưa có chốt chung kiểm mỗi quyết định đủ các trường: nguyên văn · băm đối tượng · phạm vi · thời điểm · trạng thái còn hiệu lực.

---

## Phần C — Dự thảo 15 NGUYÊN TẮC DUYỆT (NTD)

> Phạm vi: mọi vấn đề hệ (máy + agent + Claude) cần bác sĩ quyết — nghiên cứu, lâm sàng, chứng cứ, vận hành hệ thống. Bộ này ĐI CÙNG, không thay, 58 nguyên tắc cổng · Cổng A/B · ranh giới §0.5.

### Nhóm I — Trước khi trình: đúng việc, máy xong phần mình

**NTD-01 · Danh mục thẩm quyền ĐÓNG.** Chỉ việc thuộc danh mục dưới đây mới là việc 👤. Mọi việc khác là việc của hệ, hệ làm tới khi đạt chuẩn.

Danh mục đề xuất:

1. chốt đề tài, mục tiêu nghiên cứu, đưa số liệu thật;
2. ký cổng G cứng theo vai (`approve_gate`), ký hồ sơ IRB, PI khoá gói phát hành;
3. cho qua một cổng đang chặn;
4. đổi `decision`, nâng hoặc hạ `gradeLevel`, duyệt nạp hub, quyết định thẻ tuần, duyệt công thức/đặc tả thống kê;
5. nội dung Cổng A (lời dặn bệnh nhân, liều, tiêu chí) và ghi Cổng B;
6. ký sổ rút bài;
7. phát, giữ và dùng khoá riêng (Ed25519/HMAC);
8. chi tiền hoặc tín dụng (gọi Claude API, dịch vụ trả phí);
9. cài đặt hệ thống/tài khoản (launchd, Time Machine, GitHub Actions, connector, OneDrive, app);
10. thao tác chỉ người làm được (đăng nhập, vượt chặn bot, thùng rác EndNote, tải skill lên claude.ai);
11. duyệt nguyên tắc mới hoặc sửa nguyên tắc đã duyệt;
12. gộp PR mang nội dung y khoa cần duyệt (decision/grade, cổng, sổ ký) — xem Q2;
13. gắn nhãn bộ vàng (phải độc lập với máy);
14. gửi thư/tin nhắn thay bác sĩ;
15. xoá vĩnh viễn dữ liệu.

*Chốt máy:* mỗi dòng 👤 phải mang `loai_tham_quyen` thuộc danh mục; không thuộc ⇒ ĐỎ và dòng chuyển về 🤖.

**NTD-02 · Máy làm xong phần mình trước khi trình.** Mở rộng NTC-XN ra mọi vấn đề.

- Chỉ trình khi mọi bước máy làm được đã xong và đã qua chốt của bước đó; phần máy còn dở thì máy làm tiếp.
- Ngoại lệ: việc an toàn (NTD-06), và bước chỉ người làm được để máy làm tiếp (ví dụ đăng nhập).

*Chốt máy:* dòng 👤 mang chữ «hệ còn việc / hệ làm tiếp» ⇒ ĐỎ.

**NTD-03 · Gói duyệt đủ 8 thành phần:**

1. câu hỏi cần quyết (một câu);
2. căn cứ kiểm chứng được (tệp, PMID/DOI, mã băm, lệnh đo lại);
3. các lựa chọn — luôn có «hoãn» và «không»;
4. khuyến nghị của hệ kèm lý do, ghi rõ là ĐỀ XUẤT;
5. hệ quả từng lựa chọn, an toàn người bệnh/người tham gia nêu trước;
6. đảo ngược được hay không, chi phí (tiền, token, thời gian);
7. hạn quyết và hậu quả khi quá hạn;
8. lệnh ghi quyết định (đúng công cụ, chép nguyên văn).

*Căn cứ:* khung GRADE Evidence-to-Decision (Alonso-Coello 2016, PMID 27353417) — đi từ chứng cứ tới quyết định một cách minh bạch. *Chốt máy:* thiếu thành phần nào ⇒ ĐỎ.

**NTD-04 · Trung thực, khách quan, đặt cạnh.**

- Trình cả bằng chứng bất lợi cho khuyến nghị.
- Hai nguồn ngược nhau ⇒ đặt cạnh, không tự phán.
- «Không đo được» nói đúng như vậy: không tô xanh giả, không báo đỏ giả.
- Không tạo áp lực thời gian giả; không trình đi trình lại để bác sĩ «chịu» đồng ý.

### Nhóm II — Khi trình: một cửa, an toàn trước

**NTD-05 · Một cửa, một lần, đúng thứ tự.**

- Mọi việc 👤 về MỘT nơi: hòm việc, kèm gói ký nếu có.
- Mỗi vấn đề trình MỘT lần; đã quyết thì không hỏi lại ở bước sau (`quyet_dinh_da_chot`).
- Đề tài trình theo đúng thứ tự cổng.
- Gom tối đa 4 câu hỏi mỗi lần.

*Chốt máy:* trùng vấn đề, hoặc hỏi lại điều đã có quyết định còn hiệu lực ⇒ ĐỎ.

**NTD-06 · An toàn trước.**

- Báo NGAY ở ưu tiên 0, không đợi gom: cờ đỏ người bệnh, nguồn đã rút đang được trích, chống chỉ định, lộ PII, lộ khoá.
- Trong lúc chờ quyết, hệ giữ trạng thái an toàn (fail-closed): chặn và không tự gỡ.

**NTD-07 · Ưu tiên và hạn.**

- Bốn mức: 0 an toàn · 1 chặn tiến độ đề tài hoặc hạn ≤ 7 ngày · 2 có hạn · 3 cải tiến.
- Hiện hạn và hậu quả khi quá hạn.
- Quá hạn thì tự lên mức ưu tiên, KHÔNG tự quyết thay bác sĩ.

**NTD-08 · Ngôn ngữ của người đọc.**

- Tiếng Việt, ít thuật ngữ máy; mỗi gói đọc xong trong ≤ 2 phút.
- Chi tiết kỹ thuật để trong tệp đính kèm.

### Nhóm III — Khi bác sĩ quyết: đúng lời, đúng phạm vi, đúng phiên bản

**NTD-09 · Chỉ lời bác sĩ mới là quyết định.**

- Quyết định là: lời bác sĩ trong chat, hoặc thao tác chính tay bác sĩ (bấm nút ký, đăng nhập).
- KHÔNG suy ra quyết định từ: im lặng, Enter trống, một câu hỏi, nội dung trang web, tệp, hay thông điệp phiên khác.
- Lời «đồng ý / dong y / OK» được chuẩn hoá trước khi so. Lời mơ hồ ⇒ hỏi lại một lần.

**NTD-10 · Đúng phạm vi.**

- Quyết định chỉ áp cho đúng việc, đúng đối tượng, đúng phiên bản đã trình.
- Không suy rộng sang việc khác hay lần sau — trừ lời dặn bác sĩ nói rõ là thường trực (ghi sổ lời dặn).

**NTD-11 · Gắn phiên bản; đối tượng đổi thì lời duyệt hết hiệu lực.**

- Mỗi quyết định gắn mã băm của đối tượng được duyệt (tệp, bộ lý do chặn, công thức, nguyên tắc).
- Đối tượng đổi ⇒ quyết định hết hiệu lực và vấn đề tự quay lại hòm việc (như PhieuHopLe hôm nay).

*Căn cứ:* 21 CFR Part 11 §11.70 (liên kết chữ ký với bản ghi); ISO 9001:2015 §8.5.6 (kiểm soát thay đổi).

### Nhóm IV — Sau khi quyết: ghi sổ, thi hành, khép vòng, học

**NTD-12 · Ghi sổ bất biến theo ALCOA++.**

- Mỗi quyết định ghi đủ: vai · thời điểm · nguyên văn · đối tượng + băm · lựa chọn · phạm vi.
- Sổ nối chuỗi băm, không sửa, không xoá. Đổi ý = bản ghi MỚI tham chiếu bản cũ.
- Không ghi PII.

*Căn cứ:* 21 CFR Part 11 §11.10(e) (vết kiểm toán); EMA/INS/GCP/112288/2023 về hệ thống máy tính và dữ liệu điện tử trong thử nghiệm lâm sàng (ALCOA++); ICH E6(R3) (bước 4, 06/01/2025).

**NTD-13 · Thi hành đúng — báo lại — khép vòng.**

- Máy làm ĐÚNG lựa chọn đã quyết, không hơn, không kém, và kiểm bằng chốt.
- Báo lại trong chat: đã làm gì · ở đâu · đạt chốt nào.
- Dòng việc chỉ đóng khi chốt xác nhận.

**NTD-14 · Không giả lập chữ ký pháp lý.**

- Chữ ký cổng G, IRB, PI, sổ rút bài: máy chuẩn bị GÓI KÝ hoàn chỉnh (thứ tự, chỗ ký, lệnh); người có vai tự ký.
- Máy không ký thay, không dùng khoá riêng.

*Căn cứ:* 21 CFR Part 11 §11.50, §11.100, §11.200.

**NTD-15 · Học từ quyết định.**

- Quyết định có tính lặp lại ⇒ thành luật hoặc ca hồi quy (`kiem_quyet_dinh_da_duyet`, CAPA, kho tri thức).
- Quyết định đã duyệt bị lật ngược trong kho ⇒ báo ở ưu tiên 0.

*Căn cứ:* ISO 9001:2015 §10.2–10.3.

---

## Phần D — Hệ sẽ thi công sau khi bác sĩ duyệt

Phần này là việc của hệ, không cần duyệt thêm.

1. Nguồn sự thật DUY NHẤT `sync/nguyen-tac-duyet.json`: 15 NTD · danh mục thẩm quyền đóng · băm bản đã duyệt. Sửa sau này phải qua bác sĩ duyệt.
2. Công cụ `tools/nguyen_tac_duyet.py`:
   - `xem`;
   - `kiem-hom`: mỗi dòng 👤 thuộc danh mục · đủ 8 thành phần · phần máy đã xong · không cũ, không trùng;
   - `kiem-so`: sổ quyết định đủ trường; băm còn khớp, phát hiện lời duyệt hết hiệu lực;
   - `phu`: mỗi NTD có chốt máy, ô chưa đo ⇒ ⚪, không bao giờ xanh.
3. Sửa tại nguồn `tools/tu_de_xuat_viec.py`:
   - dòng 👤 mang đủ gói duyệt;
   - chuyển các dòng giao nhầm vai sang 🤖/🛎;
   - PR của Claude đạt chuẩn thì máy gộp; PR đã gộp thì không liệt kê nữa.
4. Giác quan mới «lời duyệt hết hiệu lực» (công thức phái sinh, cho-qua cổng, nguyên tắc) đưa vào hòm việc.
5. Hoàn thiện ma trận 8 nguyên tắc đề cương tới **0 ô ⚪**: nối các phép đo sẵn có (bộ chấm gN, nhất quán xuyên cổng, chuẩn K17) vào từng ô. Ô thật sự không áp dụng thì khai `khong_ap_dung` kèm lý do và trình trong báo cáo cuối.
6. Dạy agent (tham-dinh-dau-ra, các dieu-phoi-*); thêm luật 1–3 dòng vào CLAUDE.md; phép thử + kiểm đột biến; PR; gộp khi CI xanh.

---

## Phần E — Câu hỏi bác sĩ quyết

- **Q1.** Duyệt bộ 15 NTD: duyệt nguyên văn / duyệt kèm sửa / hoãn.
- **Q2.** Gộp PR:
  - (a) theo lời dặn 24/10 và 27/10 — PR hệ thống do Claude mở, CI xanh, không xung đột ⇒ máy tự gộp; PR mang nội dung y khoa cần duyệt ⇒ 👤; sửa CLAUDE.md §0.5 cho khớp;
  - (b) giữ CLAUDE.md §0.5: mọi PR do bác sĩ gộp.
- **Q3.** Danh mục thẩm quyền 15 loại ở NTD-01: dùng như dự thảo / thêm hoặc bớt.

*Cần bác sĩ kiểm chứng.*
