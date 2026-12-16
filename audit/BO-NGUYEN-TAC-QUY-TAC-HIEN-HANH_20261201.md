# BỘ NGUYÊN TẮC VÀ QUY TẮC HIỆN HÀNH CỦA HỆ THỐNG EBM

**Sinh ngày:** 01/12/2026 · **Cách sinh:** đọc NGUYÊN VĂN từ nơi lưu trữ (tệp đã duyệt, CLAUDE.md, tệp agent, mã nguồn) bằng kịch bản — không chép tay. Phần đo sống chạy bằng đúng công cụ kiểm của hệ lúc sinh tài liệu.

**Câu hỏi của bác sĩ (nguyên văn):** «Hệ thống đã xây dựng hệ thống các nguyên tắc ,qui tắc chuẩn mực đầy đủ chưa,các qui tắc và nguyên tắc đã được lưu trữ chưa,gửi cho tôi các nguyên tắc qui tắc hiện tại»

## Phần A — Trả lời

### A1. Đã lưu trữ chưa?

Đã lưu trữ đủ. Mọi bộ nguyên tắc nằm trong tệp có theo dõi phiên bản (git), đã đẩy lên GitHub và khớp từng byte với bản trên GitHub lúc đo. Hai bộ do bác sĩ duyệt có thêm sổ duyệt gắn mã băm nội dung: sửa một chữ thì lời duyệt cũ hết hiệu lực và phép kiểm đỏ tới khi bác sĩ duyệt lại.

| # | Bộ nguyên tắc / quy tắc | Số mục | Nơi lưu (repo · tệp) | Duyệt | Lưu trữ (đo 01/12/2026) |
|---|---|---|---|---|---|
| 1 | Nguyên tắc tổng nghiên cứu, đề cương tốt, phân vai | 1 + 5 cách triển khai (a)–(e) | gốc · `CLAUDE.md` §1 | lời bác sĩ, ghi nguyên văn | git, khớp GitHub (master d61f397f) |
| 2 | Nguyên tắc duyệt NTD-00…15 + danh mục thẩm quyền TQ-01…15 | 16 + 15 | gốc · `sync/nguyen-tac-duyet.json` v1.1 | bác sĩ duyệt nguyên văn 01/12/2026; sổ 2 bản ghi gắn băm | git (PR #546 đã gộp), khớp GitHub |
| 3 | Tám nguyên tắc chung (đề cương và mọi cổng) | 8 | y khoa · `tools/tam_nguyen_tac_de_cuong.py` + `config/nguyen_tac_cong.json` | lời bác sĩ (8 nguyên tắc của đề cương tốt) | git, khớp GitHub (ffba1a5a) |
| 4 | Nguyên tắc riêng 11 cổng G0–G10 + NTC-XN | 58 + 1 | y khoa · `config/nguyen_tac_cong.json` | bác sĩ duyệt nguyên văn 30/11/2026 + duyệt ánh xạ chốt máy 30/11; băm ghim | git, khớp GitHub |
| 5 | Mười nguyên tắc giải quyết vấn đề | 10 | gốc · `.claude/agents/_TU-CHINH-SUA-PROTOCOL.md` §0 | lời bác sĩ 30/11/2026, nguyên văn trong tệp | git, khớp GitHub |
| 6 | Luật vận hành cốt lõi + nguyên tắc bắt buộc của mã | 13 + 5 | gốc · `CLAUDE.md` §0, §5 | từ lời dặn của bác sĩ qua các phiên | git, khớp GitHub |
| 7 | Liêm chính đầu ra R1–R7 (+R8, R14) · chất lượng Q1–Q7 | 9 + 7 | gốc · `.claude/agents/tham-dinh-dau-ra.md` | thiết kế hệ (Med-PaLM 2) | git, khớp GitHub |
| 8 | Luật chứng cứ lâm sàng | 8 bất biến | gốc · `CLAUDE.md` §6 + cổng `verify_dashboard.py` | từ lời dặn của bác sĩ | git, khớp GitHub |
| 9 | Tiêu chuẩn hoàn thiện agent C1–C6 | 6 | y khoa · `tools/tieu_chuan_hoan_thien.py` | thiết kế hệ | git, khớp GitHub |
| 10 | Bài học thành chốt hồi quy | 184 | gốc · `tools/chot_hoi_quy_bai_hoc.py` | mỗi mục từ một sự cố thật | git, khớp GitHub |

Bản sao: GitHub (hai repo) + OneDrive (cây làm việc). Repo gốc là repo CÔNG KHAI — các bộ nguyên tắc không chứa khoá, mật khẩu hay dữ liệu bệnh nhân.

### A2. Đã đầy đủ chưa?

| # | Bộ | Phủ chốt máy / đo sống | Kết luận |
|---|---|---|---|
| 1 | Nguyên tắc tổng | mỗi cách triển khai (a)–(e) có công cụ | ✅ đủ |
| 2 | Nguyên tắc duyệt | 16/16 có chốt máy. Đo sống: 1 🔴 NTD-11 (lời duyệt công thức PhieuHopLe của C1a hết hiệu lực vì công thức đổi sau duyệt); 1 ⚪ NTD-00 (gói «nạp câu điểm khám ngoài giám sát» chưa có bản đặt cạnh — hệ đang hoàn thiện) | ✅ đủ; chốt đang bắt đúng 2 việc thật |
| 3 | Tám nguyên tắc chung | Ma trận 144 ô: 0 ô không có phép đo trên cả 9 đề cương (22/11: 85 ô ở C1a). C1a 114 🟢 · 1 🔴 · 29 ⚪; BTM 110 🟢 · 0 🔴 · 34 ⚪. Còn 3 ô mỗi đề tài chỉ có phép đo «không áp dụng» cho đề tài đó | ⚠️ gần đủ — đợt 2c xây phép đo cho các ô này (việc của hệ) |
| 4 | Nguyên tắc riêng 11 cổng | `nguyen_tac_cong.py kiem-phu`: 58/58 có chốt máy, ⚪ 0 | ✅ đủ |
| 5 | Mười nguyên tắc giải quyết vấn đề | 10/10 có công cụ (hệ quản lý chất lượng: CAPA, sổ khoá, vết kiểm toán, sổ rủi ro, kho tri thức) | ✅ đủ |
| 6 | Luật vận hành cốt lõi | `verify_claude_code_repo_alignment.py`: 11/11 mục đạt; CLAUDE.md 32.312/34.000 ký tự | ✅ đủ |
| 7 | R1–R7 · Q1–Q7 | R1–R7 có chốt máy; Q1–Q7 do agent thẩm định chấm (cầu máy ghi rõ không đánh giá Q) | ✅ đủ theo thiết kế |
| 8 | Luật chứng cứ | cổng `verify_dashboard.py` + chốt bài học | ✅ đủ |
| 9 | Tiêu chuẩn agent | agent 64/64 · điều phối 13/13 · công cụ 6/6 ĐẠT | ✅ đủ |
| 10 | Bài học thành chốt | 184 mục; lượt nền 16:41: 183 xanh, 1 tái phát BH154 (hòm việc chưa nêu PR xếp chồng) | 🔴 hệ đang sửa |

**Kết luận:** hệ đã có đủ 10 bộ nguyên tắc/quy tắc, tất cả đã lưu trữ có phiên bản và sao lưu ở GitHub. Hai bộ do bác sĩ duyệt (nguyên tắc duyệt; nguyên tắc riêng cổng) được khoá bằng mã băm. Hai chỗ chưa hoàn tất đều là việc của hệ, hệ đang làm:

- Ma trận 8 nguyên tắc của đề cương: còn 3 ô mỗi đề tài chỉ có phép đo «không áp dụng» (C1a: Biến số × Trung thực, Công cụ × Khách quan, SAP × Đạo đức). Đợt 2c xây phép đo áp dụng được cho các ô này.
- Chốt bài học BH154 tái phát: hòm việc chưa nêu PR xếp chồng (rủi ro gộp sai thứ tự). Hệ sửa tại nguồn rồi chạy lại chốt.

Các ô ⚪ còn lại của hai đề tài thật không phải thiếu nguyên tắc: phép đo đã có, chỉ chờ dữ kiện (biên bản Hội đồng Khoa học thật, sổ đọc từng đơn vị khi chốt bản trình, dữ liệu G5, sổ kiểm nội dung trích dẫn).

## Phần B — Nguyên văn các bộ nguyên tắc

### B1. Nguyên tắc tổng nghiên cứu và phân vai (CLAUDE.md §1, nguyên văn)

- **NGUYÊN TẮC TỔNG NGHIÊN CỨU**: «Mỗi quyết định trong nghiên cứu phải dựa trên bằng chứng khoa học, được thực hiện một cách đạo đức, được kiểm chứng khách quan, và chỉ được chuyển sang bước tiếp theo khi bước hiện tại đã đạt chuẩn xác định trước.» Triển khai: (a) **sửa đúng khâu rồi khoá** — trước khi sửa cổng nào chạy `python3 medical-ebm-automation/tools/buoc_dang_mo.py --study <mã>`; lỗi ở khâu nào sửa tại NGUỒN khâu đó → kiểm bằng chốt của nó → đạt chuẩn thì khoá → mới sinh lại khâu sau; không sửa cổng sau khâu cần hoàn thiện; đề tài thật trình MỘT gói ký theo thứ tự; (b) **đề cương tốt** «trả lời được một câu hỏi có giá trị bằng phương pháp khoa học phù hợp, khả thi về triển khai, tuân thủ đạo đức và tạo ra kết quả có thể kiểm chứng»; chấm theo ma trận phần cấu trúc × chuẩn áp dụng (K17) × 8 nguyên tắc (trung thực-minh bạch · khoa học · đạo đức · khách quan · tái lập · hợp lệ-tin cậy · tôn trọng đối tượng · kiểm soát chất lượng liên tục); ô chưa có phép đo ⇒ ⚪ «chưa đo được», không bao giờ xanh — việc hệ phải xây tiếp; trước khi giao, đọc từng chữ, câu, bảng, đồ thị — mỗi đơn vị có bản ghi đọc gắn mã băm (sửa ⇒ đọc lại); (c) giao sản phẩm, không sổ nợ (§0.10–11). (d) **giải quyết vấn đề** (bác sĩ 30/11, áp cả chứng cứ): 10 nguyên tắc — bằng chứng · quyền lợi người tham gia trước · minh bạch · nguyên nhân gốc · hiệu chỉnh + phòng tái diễn · đánh giá lại sau sửa · kiểm soát thay đổi · khách quan · chuẩn quốc tế · cải tiến liên tục (ánh xạ công cụ: `.claude/agents/_TU-CHINH-SUA-PROTOCOL.md` §0); (e) **phân vai**: bác sĩ chốt đề tài, mục tiêu, đưa số liệu thật — hệ làm mọi khâu còn lại tới đạt chuẩn (chữ ký = gói ký §0.10).

*Nguồn: CLAUDE.md (repo gốc). Bất biến của mọi đầu ra (cùng mục):*

- **Bất biến:** mỗi đầu ra kèm PMID/DOI + «Cần bác sĩ kiểm chứng»; KHÔNG bịa; KHÔNG PII; agent chỉ ĐỀ XUẤT, bác sĩ duyệt mới «áp dụng».

### B2. Nguyên tắc duyệt các vấn đề thuộc thẩm quyền bác sĩ — NTD-00 đến NTD-15

*Nguồn: sync/nguyen-tac-duyet.json phiên bản 1.1 (repo gốc). Bác sĩ duyệt nguyên văn 01/12/2026, 2 bản ghi duyệt nối chuỗi băm.*

**Nhóm Cốt lõi**

- **NTD-00 — Bốn trụ duyệt đúng — hệ quyết trước.** Duyệt đúng cần đủ BỐN TRỤ: đủ thông tin · tiêu chí rõ ràng · đánh giá khách quan · xem xét tác động. Hệ QUYẾT TRƯỚC cả bốn trụ cho bác sĩ theo cách tốt nhất: trước khi trình, gói duyệt phải đủ thông tin cần cho quyết định, có tiêu chí định trước, mỗi tiêu chí đã được đánh giá khách quan kèm căn cứ, và tác động của các lựa chọn đã được xem xét; chưa đủ thì hệ hoàn thiện tiếp, không trình gói dở.
  - *Chốt máy:* mỗi dòng 👤 mang goi.bon_tru (thông tin cần/thiếu · tiêu chí · đánh giá đạt/chưa đạt/chưa đo được có căn cứ · tác động an toàn/tiến độ/chi phí/việc liên quan); chưa sẵn sàng ⇒ dòng 🤖 hoàn thiện đi kèm; 15/15 loại thẩm quyền có bộ chuẩn bốn trụ

**Nhóm I**

- **NTD-01 — Danh mục thẩm quyền ĐÓNG.** Chỉ việc thuộc danh mục thẩm quyền mới là việc 👤; mọi việc khác là việc của hệ, hệ làm tới đạt chuẩn.
  - *Chốt máy:* mỗi dòng 👤 mang loai_tham_quyen thuộc danh mục; không thuộc ⇒ ĐỎ và dòng chuyển về 🤖
- **NTD-02 — Máy làm xong phần mình trước khi trình.** Mở rộng NTC-XN ra mọi vấn đề: chỉ trình khi mọi bước máy làm được đã xong và đạt chốt; phần máy còn dở ⇒ máy làm tiếp. Ngoại lệ: an toàn (NTD-06) và bước chỉ người làm được để máy làm tiếp (vd đăng nhập).
  - *Chốt máy:* dòng 👤 mang «hệ còn việc / hệ làm tiếp» ⇒ ĐỎ
- **NTD-03 — Gói duyệt đủ 8 thành phần.** (1) câu hỏi cần quyết (một câu); (2) căn cứ kiểm chứng được (tệp, PMID/DOI, mã băm, lệnh đo lại); (3) các lựa chọn — luôn gồm «hoãn» và «không»; (4) khuyến nghị của hệ + lý do (ghi rõ là ĐỀ XUẤT); (5) hệ quả từng lựa chọn, an toàn người bệnh/người tham gia trước; (6) đảo ngược được không, chi phí (tiền, token, thời gian); (7) hạn và hậu quả quá hạn; (8) lệnh ghi quyết định (đúng công cụ, nguyên văn).
  - *Chốt máy:* thiếu thành phần ⇒ ĐỎ
- **NTD-04 — Trung thực, khách quan, đặt cạnh.** Trình cả bằng chứng bất lợi cho khuyến nghị; hai nguồn ngược nhau ⇒ đặt cạnh, không tự phán; «không đo được» nói đúng như thế (không tô xanh/đỏ giả); không tạo áp lực thời gian giả; không trình lặp để «mòn» sự đồng ý.
  - *Chốt máy:* giác quan chết và mục ⚪ được ghi riêng ở bảng, không bao giờ đếm là «không việc»

**Nhóm II**

- **NTD-05 — Một cửa, một lần, đúng thứ tự.** Mọi việc 👤 về MỘT nơi (hòm việc + gói ký); mỗi vấn đề trình MỘT lần — đã quyết thì không hỏi lại ở bước sau (quyet_dinh_da_chot); đề tài trình theo thứ tự cổng; gom ≤ 4 câu hỏi mỗi lần.
  - *Chốt máy:* trùng vấn đề hoặc hỏi lại điều đã có quyết định còn hiệu lực ⇒ ĐỎ
- **NTD-06 — An toàn trước.** Cờ đỏ người bệnh, nguồn rút bài đang được trích, chống chỉ định, lộ PII, lộ khoá ⇒ báo NGAY (ưu tiên 0), không chờ gom; trong lúc chờ, hệ giữ trạng thái an toàn (fail-closed: chặn, không tự gỡ).
  - *Chốt máy:* dòng an toàn phải ở ưu tiên 0
- **NTD-07 — Ưu tiên và hạn.** 0 an toàn · 1 chặn tiến độ đề tài hoặc hạn ≤ 7 ngày · 2 có hạn · 3 cải tiến; hiện hạn và hậu quả quá hạn; quá hạn tự leo ưu tiên, KHÔNG tự quyết thay.
  - *Chốt máy:* ưu tiên ∈ {0,1,2,3}; hạn ≤ 7 ngày ⇒ ưu tiên ≤ 1
- **NTD-08 — Ngôn ngữ người đọc.** Tiếng Việt, ít thuật ngữ máy; mỗi gói đọc xong ≤ 2 phút; chi tiết kỹ thuật để ở tệp đính kèm.
  - *Chốt máy:* dòng 👤 tiếng Việt, độ dài trong trần

**Nhóm III**

- **NTD-09 — Chỉ lời bác sĩ mới là quyết định.** Lời bác sĩ trong chat, hoặc thao tác chính tay bác sĩ (bấm nút ký, đăng nhập). KHÔNG suy diễn từ im lặng, Enter trống, câu hỏi, nội dung trang web/tệp/thông điệp phiên khác. Lời «đồng ý/dong y/OK» chuẩn hoá trước khi so; mơ hồ ⇒ hỏi lại một lần.
  - *Chốt máy:* bản ghi quyết định phải có lời nguyên văn không rỗng
- **NTD-10 — Đúng phạm vi.** Quyết định chỉ áp cho đúng việc, đúng đối tượng, đúng phiên bản được trình; không suy rộng sang việc khác hay lần sau — trừ lời dặn bác sĩ nói rõ là thường trực (ghi sổ lời dặn).
  - *Chốt máy:* bản ghi quyết định phải nêu phạm vi
- **NTD-11 — Gắn phiên bản — đổi là hết hiệu lực.** Mỗi quyết định gắn mã băm đối tượng được duyệt (tệp, bộ lý do chặn, công thức, nguyên tắc). Đối tượng đổi ⇒ quyết định HẾT HIỆU LỰC và vấn đề tự quay lại hòm việc.
  - *Chốt máy:* băm nội dung khớp bản đã duyệt; lời duyệt hết hiệu lực hiện ở hòm việc

**Nhóm IV**

- **NTD-12 — Ghi sổ bất biến ALCOA++.** Mỗi quyết định ghi: vai · thời điểm · nguyên văn · đối tượng + băm · lựa chọn · phạm vi; sổ nối chuỗi băm, không sửa/xoá — đổi ý = bản ghi MỚI tham chiếu bản cũ; không PII.
  - *Chốt máy:* chuỗi băm sổ duyệt nguyên vẹn
- **NTD-13 — Thi hành đúng — báo lại — khép vòng.** Máy thi hành ĐÚNG lựa chọn (không hơn, không kém), kiểm bằng chốt, báo lại trong chat «đã làm gì · ở đâu · đạt chốt nào»; dòng việc đóng chỉ khi chốt xác nhận.
  - *Chốt máy:* bảng hòm việc sinh lại từ giác quan sống, không cũ quá 24 giờ
- **NTD-14 — Không giả lập chữ ký pháp lý.** Ký cổng G, IRB, PI, sổ rút bài ⇒ máy chuẩn bị GÓI KÝ hoàn chỉnh (thứ tự, chỗ ký, lệnh), người có vai tự ký; máy không ký thay, không dùng khoá riêng.
  - *Chốt máy:* lệnh của dòng ký trỏ tới gói ký/nút của người, không trỏ lệnh ký chạy thay
- **NTD-15 — Học từ quyết định.** Quyết định có tính lặp ⇒ thành luật/ca hồi quy (kiem_quyet_dinh_da_duyet, CAPA, kho tri thức); quyết định đã duyệt bị lật ngược trong kho ⇒ ưu tiên 0.
  - *Chốt máy:* chốt hồi quy quyết định đã duyệt có mặt và được hòm việc gọi

**Danh mục thẩm quyền ĐÓNG (chỉ các loại việc này mới trình bác sĩ):**

- TQ-01 — Chốt đề tài, mục tiêu nghiên cứu, đưa số liệu thật
- TQ-02 — Ký cổng G cứng theo vai (approve_gate), ký hồ sơ IRB, PI khoá gói phát hành
- TQ-03 — Cho qua cổng đang chặn
- TQ-04 — Đổi decision, nâng/hạ gradeLevel, duyệt nạp hub, quyết định thẻ tuần, duyệt công thức/đặc tả thống kê
- TQ-05 — Nội dung Cổng A (lời dặn bệnh nhân, liều, tiêu chí) và ghi Cổng B
- TQ-06 — Ký sổ rút bài
- TQ-07 — Phát, giữ, dùng khoá riêng (Ed25519/HMAC)
- TQ-08 — Chi tiền/tín dụng (gọi Claude API, dịch vụ trả phí)
- TQ-09 — Cài đặt hệ thống/tài khoản (launchd, Time Machine, GitHub Actions, connector, OneDrive, app)
- TQ-10 — Thao tác chỉ người làm được (đăng nhập, vượt chặn bot, thùng rác EndNote, tải skill lên claude.ai)
- TQ-11 — Duyệt nguyên tắc mới / sửa nguyên tắc đã duyệt
- TQ-12 — Gộp PR mang nội dung y khoa cần duyệt (decision/grade, cổng, sổ ký) — PR hệ thống do Claude mở, CI xanh, không xung đột, đúng phạm vi thì máy tự gộp
- TQ-13 — Gắn nhãn bộ vàng (độc lập với máy)
- TQ-14 — Gửi thư/tin nhắn thay bác sĩ
- TQ-15 — Xoá vĩnh viễn dữ liệu

**Sổ duyệt (lời bác sĩ nguyên văn):**

- Bản ghi 1 (2026-12-01): Q1 — duyệt bộ 15 NTD: «Duyệt nguyên văn (Recommended)»; Q2 — gộp PR: «Máy tự gộp PR hệ thống (Recommended)»; Q3 — danh mục thẩm quyền: «Dùng như dự thảo (Recommended)»
- Bản ghi 2 (2026-12-01): NTD-00: «Nguyên tắc quan trọng nhất để duyệt đúng là: đủ thông tin + tiêu chí rõ ràng + đánh giá khách quan + xem xét tác động.Nên phải quyết trước tất cả các bước trên cho tôi một cách tốt nhất»

### B3. Tám nguyên tắc chung của đề cương và mọi cổng

*Nguồn: tools/tam_nguyen_tac_de_cuong.py (NGUYEN_TAC) và config/nguyen_tac_cong.json (repo y khoa). Đo bằng ma trận 18 phần × 8 nguyên tắc = 144 ô; ô chưa có phép đo là ⚪, không bao giờ xanh.*

1. **Tính trung thực và minh bạch** (Integrity) — Mọi khẳng định và con số có nguồn thật truy được; một thông số mang cùng một giá trị ở mọi hồ sơ trình các cơ quan; khai kinh phí, xung đột lợi ích, đăng ký; không dẫn bài đã rút.
   - Nguồn: Singapore Statement on Research Integrity (World Conference on Research Integrity), 2010 — PMID 21390871 · DOI 10.1080/08989621.2011.557296
   - Nguồn: Tuyên bố Helsinki (WMA), sửa đổi lần thứ 75, Helsinki 10/2024 — PMID 39425955 · DOI 10.1001/jama.2024.21972
   - Nguồn: Transparency and Openness Promotion (TOP) Guidelines, TOP 2025 — PMID 42557573 · DOI 10.1186/s41073-026-00223-0
2. **Tính khoa học** (Scientific Validity) — Câu hỏi dựa trên hiểu biết đầy đủ y văn và khoảng trống thật; thiết kế, cỡ mẫu, kế hoạch phân tích hợp câu hỏi và mục tiêu; đủ yếu tố của chuẩn báo cáo theo thiết kế (Helsinki §21).
   - Nguồn: Tuyên bố Helsinki (WMA), sửa đổi lần thứ 75, Helsinki 10/2024 — PMID 39425955 · DOI 10.1001/jama.2024.21972
   - Nguồn: CIOMS — International Ethical Guidelines for Health-related Research Involving Humans, 2016
3. **Tính đạo đức** (Ethical Conduct) — Nghiên cứu chỉ tiến hành sau khi Hội đồng Đạo đức chấp thuận; nguy cơ–gánh nặng được cân với lợi ích và giảm thiểu; kế hoạch an toàn tương xứng thiết kế (Helsinki §16–18, §23; TT43/2024).
   - Nguồn: Tuyên bố Helsinki (WMA), sửa đổi lần thứ 75, Helsinki 10/2024 — PMID 39425955 · DOI 10.1001/jama.2024.21972
   - Nguồn: CIOMS — International Ethical Guidelines for Health-related Research Involving Humans, 2016
   - Nguồn: Thông tư 43/2024/TT-BYT (Hội đồng đạo đức trong nghiên cứu y sinh học), ngày 12/12/2024
   - Nguồn: ICH E6(R3) Good Clinical Practice, R3 (Step 4)
4. **Tính khách quan** (Objectivity) — Quyết định phân tích và kết cục được định trước, khoá trước dữ liệu, không đổi lén; biện pháp kiểm soát sai lệch có phân tích tương ứng; vai trò thu thập/giám sát độc lập; khẳng định không khái quát quá chứng cứ.
   - Nguồn: ICH E9 Statistical Principles for Clinical Trials + phụ lục E9(R1) estimand, E9 1998; E9(R1) 2019
   - Nguồn: Transparency and Openness Promotion (TOP) Guidelines, TOP 2025 — PMID 42557573 · DOI 10.1186/s41073-026-00223-0
   - Nguồn: Singapore Statement on Research Integrity (World Conference on Research Integrity), 2010 — PMID 21390871 · DOI 10.1080/08989621.2011.557296
5. **Tính tái lập** (Reproducibility) — Người khác làm lại được từ hồ sơ: từ điển biến, công thức phái sinh đã duyệt, đặc tả phân tích máy đọc, phần mềm và hạt giống, kế hoạch quản lý dữ liệu, tham số cỡ mẫu đủ để tính lại.
   - Nguồn: Transparency and Openness Promotion (TOP) Guidelines, TOP 2015 — PMID 26113702 · DOI 10.1126/science.aab2374
   - Nguồn: Transparency and Openness Promotion (TOP) Guidelines, TOP 2025 — PMID 42557573 · DOI 10.1186/s41073-026-00223-0
   - Nguồn: ICH E6(R3) Good Clinical Practice, R3 (Step 4)
6. **Tính hợp lệ và tin cậy** (Validity & Reliability) — Biến được định nghĩa và đo đúng khái niệm (giá trị) một cách ổn định (độ tin cậy): công cụ có đặc tính đo lường, biến khớp công cụ và từ điển, kiểu biến đúng.
   - Nguồn: COSMIN — phân loại và định nghĩa đặc tính đo lường, Delphi 2010 — PMID 20494804 · DOI 10.1016/j.jclinepi.2010.02.006
   - Nguồn: COSMIN checklist, 2010 — PMID 20169472 · DOI 10.1007/s11136-010-9606-8
7. **Tôn trọng đối tượng nghiên cứu** (Respect for participants) — Có đồng thuận tự nguyện hoặc căn cứ miễn hợp pháp; người tham gia được biết quyền từ chối/rút lui không bị ảnh hưởng chăm sóc; khử định danh, bảo vệ dữ liệu cá nhân (Helsinki §24, §26; CIOMS 2016 HD 10, 12; TT43/2024; Luật 91/2025/QH15).
   - Nguồn: Tuyên bố Helsinki (WMA), sửa đổi lần thứ 75, Helsinki 10/2024 — PMID 39425955 · DOI 10.1001/jama.2024.21972
   - Nguồn: CIOMS — International Ethical Guidelines for Health-related Research Involving Humans, 2016
   - Nguồn: Thông tư 43/2024/TT-BYT (Hội đồng đạo đức trong nghiên cứu y sinh học), ngày 12/12/2024
   - Nguồn: Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, 2025
8. **Kiểm soát chất lượng liên tục** (Continuous quality control) — Chất lượng theo thiết kế: yếu tố trọng yếu chất lượng, kế hoạch giám sát, sổ rủi ro có biện pháp, CAPA và người chịu trách nhiệm, luật kiểm dữ liệu — rà lại định kỳ (ICH E6(R3)).
   - Nguồn: ICH E6(R3) Good Clinical Practice, R3 (Step 4)

Định nghĩa đề cương tốt (CLAUDE.md §1, nguyên văn): **đề cương tốt** «trả lời được một câu hỏi có giá trị bằng phương pháp khoa học phù hợp, khả thi về triển khai, tuân thủ đạo đức và tạo ra kết quả có thể kiểm chứng»

### B4. Năm mươi tám nguyên tắc riêng của 11 cổng G0–G10 và nguyên tắc xuyên cổng NTC-XN

*Nguồn: config/nguyen_tac_cong.json (repo y khoa). Bác sĩ duyệt nguyên văn 2026-11-30: «Duyệt nguyên tắc các cổng,một số cổng vấn đề cần tôi xác nhận hãy đảm bảo tất cả đã được hoàn thiện tốt nhất,sự trung thực tuyệt đối và việc xác nhận chỉ là bước giúp vấn đề được thông qua». Ánh xạ chốt máy duyệt 2 lần.*

**NTC-XN — Xác nhận chỉ là bước thông qua.** Chỉ trình người có thẩm quyền xác nhận/ký một cổng khi phần việc của hệ đã HOÀN THIỆN: mọi tiêu chí máy của cổng và cổng tiền đề đạt khi chấm sống; không còn khoá bị phá, sổ bị sửa tay hay CAPA mở ảnh hưởng tới khâu đó; gói ký nêu TRUNG THỰC điều chưa đo được bằng máy và phần chất lượng chưa được đánh giá chéo. Người xác nhận chỉ thông qua — không phải làm thay, sửa thay hay tự đi tìm lỗi của hệ.

**G0 — Câu hỏi nghiên cứu & tính khả thi**

- **NTC-G0-1 — Câu hỏi do bác sĩ chốt, máy không thay.** PICO/PECO đủ 4 thành phần, MỘT kết cục chính đo được có thời điểm, giả thuyết H0/H1 kèm chiều kỳ vọng và loại kiểm định; loại câu hỏi xác định rõ. *Căn cứ:* SPIRIT 2025 (mục tiêu, kết cục); ICH E9(R1) 2019 (câu hỏi khoa học định trước). *Chốt máy:* G0-AUTO-01, G0-HUMAN-01, G0-HUMAN-02, G0-HUMAN-03, G0-HUMAN-04, G0-HUMAN-07.
- **NTC-G0-2 — Tính mới chứng minh bằng y văn thật.** Khoảng trống nghiên cứu dựa trên ≥ 1 PMID thật, số kết quả tìm kiếm thật, truy vấn phủ đủ khái niệm PICO đã chốt; người thật đọc lại bằng chứng. *Căn cứ:* Chống lãng phí nghiên cứu (Lancet REWARD 2014); TOP 2025 (tái lập truy vấn). *Chốt máy:* G0-AUTO-02, G0-AUTO-03, G0-AUTO-08, G0-HUMAN-06.
- **NTC-G0-3 — Không lặp lại nghiên cứu đang/đã làm.** Tra ClinicalTrials.gov (máy) và WHO ICTRP/PROSPERO, đánh giá chồng lấn khi có thử nghiệm đang tuyển. *Căn cứ:* Tuyên bố Helsinki 2024 (tránh nghiên cứu không cần thiết, đăng ký); WHO ICTRP. *Chốt máy:* G0-AUTO-06, G0-HUMAN-08.
- **NTC-G0-4 — Khả thi đánh giá trước khi thiết kế.** Chấm đủ 5 tiêu chí FINER, có lý do cho từng tiêu chí; chưa ĐẠT thì không sang G1. *Căn cứ:* FINER (Hulley, Designing Clinical Research). *Chốt máy:* G0-HUMAN-05.
- **NTC-G0-5 — Hồ sơ sạch, đủ hợp đồng cho cổng sau.** Không thông tin định danh trong mọi trường; checkpoint và artifact A1 đủ thành phần để cổng sau đọc máy. *Căn cứ:* Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; Singapore Statement 2010. *Chốt máy:* G0-AUTO-00, G0-AUTO-04, G0-AUTO-05, G0-AUTO-07.

**G1 — Thiết kế & đề cương lõi**

- **NTC-G1-1 — Thiết kế theo câu hỏi, không theo thói quen.** Thiết kế hợp loại câu hỏi đã chốt, thuộc từ vựng chuẩn, đúng thiết kế bác sĩ đã ghim; so sánh ít nhất ba phương án trước khi chọn; không còn suy luận mơ hồ. *Căn cứ:* ICH E8(R1) 2021 (thiết kế phù hợp mục đích). *Chốt máy:* G1-AUTO-02, G1-AUTO-02c, G1-AUTO-02d, G1-AUTO-04, G1-HUMAN-01.
- **NTC-G1-2 — Chất lượng xây từ thiết kế.** Xác định yếu tố trọng yếu chất lượng (CTQ) kèm giới hạn chấp nhận; kiểm soát đủ nhóm sai lệch theo thiết kế; phương pháp mới phải đủ fitness-for-purpose. *Căn cứ:* ICH E8(R1) 2021; ICH E6(R3) 2025 (quality by design, Annex 2). *Chốt máy:* G1-AUTO-02b, G1-AUTO-04b, G1-HUMAN-06.
- **NTC-G1-3 — Mục tiêu và quần thể vận hành hoá rõ.** Mục tiêu, kết cục chính vận hành; quần thể, tiêu chí chọn/loại, tuyển mẫu, bối cảnh, thời gian; can thiệp/phơi nhiễm, đối chứng, lịch theo dõi; estimand đủ 5 thuộc tính khi RCT. *Căn cứ:* ICH E9(R1) 2019; SPIRIT 2025. *Chốt máy:* G1-HUMAN-02, G1-HUMAN-03, G1-HUMAN-04, G1-HUMAN-05.
- **NTC-G1-4 — Chọn đúng chuẩn báo cáo và chuẩn đề cương từ đầu.** Chuẩn báo cáo + chuẩn đề cương khớp thiết kế, dùng MỘT chuỗi chung tới G7; thiết kế hỗn hợp khai đủ cấu phần định tính và kế hoạch tích hợp. *Căn cứ:* EQUATOR (SPIRIT/CONSORT/STROBE/STARD/TRIPOD+AI/PRISMA); GRAMMS. *Chốt máy:* G1-AUTO-03, G1-AUTO-03b, G1-AUTO-02e, G1-AUTO-02f.
- **NTC-G1-5 — Đề cương lõi không lỗ hổng, trích dẫn có thật.** Tiền đề G0 sạch; đủ bộ A1b/A2/A2b/A13/A13b; không ô trống phạm vi G1; SAP không mâu thuẫn thiết kế; trích dẫn nền có PMID/DOI và người thật đọc lại. *Căn cứ:* Singapore Statement 2010; ICMJE (trích dẫn chính xác). *Chốt máy:* G1-AUTO-00, G1-AUTO-01, G1-AUTO-04c, G1-AUTO-05, G1-AUTO-06, G1-AUTO-07, G1-HUMAN-07, G1-HUMAN-08.

**G2 — Đạo đức & đăng ký**

- **NTC-G2-1 — Quyền lợi người tham gia trước lợi ích khoa học.** Phiếu đồng thuận đủ mục theo thiết kế, dễ hiểu, bản Việt–Anh tương ứng; kế hoạch an toàn tương xứng nguy cơ. *Căn cứ:* Tuyên bố Helsinki 2024; CIOMS 2016; Thông tư 43/2024/TT-BYT. *Chốt máy:* G2-AUTO-03, G2-AUTO-03b, G2-AUTO-07.
- **NTC-G2-2 — Không đụng tới người tham gia khi chưa có phê duyệt thật.** Quyết định Hội đồng Đạo đức có số, ngày, hiệu lực, phạm vi, phiên bản; máy không tự gán số phê duyệt, không tự xưng đã duyệt. *Căn cứ:* Tuyên bố Helsinki 2024; ICH E6(R3) 2025; Thông tư 43/2024/TT-BYT. *Chốt máy:* G2-AUTO-01, G2-AUTO-09, G2-HUMAN-01, G2-HUMAN-02.
- **NTC-G2-3 — Đăng ký công khai trước người tham gia đầu tiên.** Nghiên cứu tiến cứu/tổng quan gộp đăng ký trước; WHO TRDS đủ 24 mục với nội dung thật; quyết định đăng ký của PI khớp nghĩa vụ. *Căn cứ:* WHO TRDS v1.3.1; ICMJE 1/2026; Tuyên bố Helsinki 2024. *Chốt máy:* G2-AUTO-04, G2-AUTO-08, G2-AUTO-08b, G2-AUTO-11.
- **NTC-G2-4 — Bảo vệ dữ liệu cá nhân từ khâu thiết kế.** Kế hoạch quản trị dữ liệu (DMP), khử định danh, quyền truy cập đủ cho phương pháp đã chọn. *Căn cứ:* Luật 91/2025/QH15 + Nghị định 356/2025/NĐ-CP; ICH E6(R3) Annex 2; CIOMS hướng dẫn 12. *Chốt máy:* G2-AUTO-02b.
- **NTC-G2-5 — Hồ sơ khớp đúng thiết kế và phiên bản hiện hành.** G1 đã được xác nhận; hồ sơ sinh từ đúng thiết kế G1 hiện hành; không placeholder trọng yếu; phiên bản đề cương/ICF do PI khai. *Căn cứ:* ICH E6(R3) 2025 (kiểm soát tài liệu). *Chốt máy:* G2-AUTO-02, G2-AUTO-05, G2-AUTO-06, G2-AUTO-06b, G2-AUTO-10.
- **NTC-G2-6 — Bảo vệ bổ sung cho nhóm dễ tổn thương.** Khi quần thể có người cao tuổi suy giảm nhận thức, người bệnh nặng, người phụ thuộc… phải nêu biện pháp bảo vệ bổ sung và người đại diện hợp pháp. *Căn cứ:* CIOMS 2016 hướng dẫn 15; Tuyên bố Helsinki 2024 (nhóm dễ tổn thương). *Chốt máy:* G2-AUTO-12.

**G3 — Cỡ mẫu & bộ biến số**

- **NTC-G3-1 — Mọi tham số có nguồn thật — không bịa.** Effect size từ PMID/DOI/MCID/pilot đã đọc toàn văn; mọi tham số phụ (bỏ cuộc, SD, tỷ lệ) có nguồn; người có thẩm quyền xác nhận. *Căn cứ:* SPIRIT 2025 (mục cỡ mẫu); Singapore Statement 2010. *Chốt máy:* G3-AUTO-05, G3-AUTO-06, G3-AUTO-08, G3-HUMAN-01, G3-HUMAN-02.
- **NTC-G3-2 — Công thức đúng thiết kế và đúng kết cục chính.** Loại effect size hợp thiết kế/dạng kết cục; công thức đúng (theo chùm, FPC, NI/tương đương, khung không-power); tính cho đúng kết cục chính đã chốt. *Căn cứ:* ICH E9 1998; CONSORT 2025. *Chốt máy:* G3-AUTO-03, G3-AUTO-04, G3-AUTO-11, G3-AUTO-12, G3-AUTO-16, G3-AUTO-17, G3-HUMAN-03, G3-HUMAN-04.
- **NTC-G3-3 — Chạy lại ra cùng một N.** Tham số ghim khớp giá trị đưa vào phép tính; khai công thức, phần mềm, phiên bản; các con số trong hồ sơ nhất quán. *Căn cứ:* TOP 2025. *Chốt máy:* G3-AUTO-09, G3-AUTO-14, G3-AUTO-15, G3-AUTO-18.
- **NTC-G3-4 — Đủ lực nhưng không thu thừa người.** α/power theo quy ước, đã xử lý bội/giữa kỳ; N thực tế đủ lực và khả thi tại cơ sở; thử nghiệm then chốt có thống kê viên độc lập. *Căn cứ:* ICH E9 1998; Tuyên bố Helsinki 2024 (không đặt gánh nặng vô ích lên người tham gia). *Chốt máy:* G3-AUTO-07, G3-AUTO-13, G3-HUMAN-05, G3-HUMAN-07.
- **NTC-G3-5 — Bộ biến phục vụ đúng mục tiêu.** Ma trận mục tiêu → biến → câu hỏi → phân tích SAP đủ, khớp bộ biến và đúng kiểu; tiền đề G0/G1 thật; artifact nhắc đúng chuẩn báo cáo. *Căn cứ:* SPIRIT 2025; COSMIN 2010 (định nghĩa đo lường). *Chốt máy:* G3-AUTO-00, G3-AUTO-01, G3-AUTO-02, G3-AUTO-10, G3-AUTO-19, G3-HUMAN-06.

**G4 — Kế hoạch phân tích thống kê (SAP)**

- **NTC-G4-1 — Khoá SAP trước khi nhìn dữ liệu.** SAP có chứng chỉ khoá mang băm hợp đồng máy đọc; thống kê viên/PI ký gắn đúng nội dung hiện tại; sửa sau khoá phải có «SAP AMENDMENT» kèm lý do. *Căn cứ:* ICH E9 1998 + E9(R1) 2019; Hướng dẫn nội dung SAP (Gamble 2017). *Chốt máy:* G4-AUTO-13, G4-HUMAN-01, G4-HUMAN-07, G4-HUMAN-08.
- **NTC-G4-2 — Mỗi mục tiêu có phân tích định trước.** Đủ mục bắt buộc không ô trống; kết cục chính §2 khớp câu hỏi đã chốt; RCT có estimand và quần thể phân tích chính. *Căn cứ:* ICH E9(R1) 2019; SPIRIT 2025. *Chốt máy:* G4-AUTO-10, G4-AUTO-11, G4-AUTO-15, G4-AUTO-16.
- **NTC-G4-3 — Chống HARKing và báo cáo chọn lọc.** Phân tích nhóm nhỏ, đa so sánh (alpha điều chỉnh khớp số học) khai TRƯỚC khi khoá dữ liệu. *Căn cứ:* ICH E9 1998; CONSORT 2025. *Chốt máy:* G4-AUTO-06, G4-AUTO-07, G4-HUMAN-06.
- **NTC-G4-4 — Dữ liệu thiếu và mô hình đa biến có căn cứ.** Cơ chế dữ liệu thiếu nêu thật; mô hình đa biến có EPV/EPP/VIF khi áp dụng; người có chuyên môn xác nhận. *Căn cứ:* ICH E9(R1) 2019 (biến cố xen giữa, dữ liệu thiếu). *Chốt máy:* G4-AUTO-04, G4-AUTO-05, G4-HUMAN-04, G4-HUMAN-05.
- **NTC-G4-5 — Nhất quán với G3 và tái lập được.** Thiết kế, N, margin khớp G3 đang PASS; phần mềm + seed cụ thể; mức bảo đảm chữ ký nêu đúng; thống kê viên khác người ký vai khác. *Căn cứ:* TOP 2025; ICH E9 1998. *Chốt máy:* G4-AUTO-00, G4-AUTO-01, G4-AUTO-02, G4-AUTO-03, G4-AUTO-08, G4-AUTO-09, G4-AUTO-12, G4-AUTO-14, G4-HUMAN-02, G4-HUMAN-03.

**G5 — Thu thập, làm sạch & khoá dữ liệu**

- **NTC-G5-1 — Chỉ thu dữ liệu thật sau khi đạo đức và SAP đã khoá.** G2 (IRB) và G4 (SAP) có phê duyệt hợp lệ TRƯỚC khi nạp/làm sạch dữ liệu thật. *Căn cứ:* Tuyên bố Helsinki 2024; ICH E9 1998. *Chốt máy:* G5-AUTO-05, G5-AUTO-05b.
- **NTC-G5-2 — Dữ liệu đạt ALCOA+ — mọi thay đổi có vết.** Bản thô khử định danh có checksum, chỉ đọc; làm sạch có provenance; nhật ký truy vấn đóng hết; manifest khoá liên kết toàn bộ. *Căn cứ:* ICH E6(R3) 2025 (quản trị dữ liệu, ALCOA+). *Chốt máy:* G5-AUTO-06, G5-AUTO-07, G5-AUTO-08, G5-AUTO-09.
- **NTC-G5-3 — Công cụ thu thập khớp đề cương đã duyệt.** Từ điển dữ liệu dựng từ bộ biến riêng, phủ ma trận mục tiêu–biến; khớp phiếu thu thập và hồ sơ đã nộp Hội đồng Đạo đức; mọi cột có trong từ điển. *Căn cứ:* SPIRIT 2025; ICH E6(R3) 2025. *Chốt máy:* G5-AUTO-07b, G5-AUTO-11, G5-AUTO-12, G5-AUTO-13.
- **NTC-G5-4 — Bảo vệ người tham gia trong kho dữ liệu.** Không định danh trực tiếp trong từ điển/dữ liệu; quyền truy cập, sao lưu/khôi phục, thời hạn lưu giữ; bản gỡ băng định tính khử định danh. *Căn cứ:* Luật 91/2025/QH15 + Nghị định 356/2025/NĐ-CP; ICH E6(R3) 2025. *Chốt máy:* G5-AUTO-00, G5-AUTO-02, G5-AUTO-04, G5-AUTO-10.
- **NTC-G5-5 — Kiểm dữ liệu theo rủi ro rồi mới khoá.** DMP phủ vòng đời có nội dung thật; kế hoạch kiểm dữ liệu nguồn (SDV/spot-check); người quản trị dữ liệu/PI khoá gắn băm. *Căn cứ:* ICH E6(R3) 2025 (quản lý chất lượng dựa trên rủi ro). *Chốt máy:* G5-AUTO-01, G5-AUTO-03, G5-AUTO-04b, G5-HUMAN-01.
- **NTC-G5-6 — Sai số nhập liệu được đo, không chỉ được tin.** Nhập kép (hoặc kiểm mẫu) có tỷ lệ sai lệch giữa hai lượt nhập và ngưỡng chấp nhận định trước; vượt ngưỡng ⇒ nhập lại. *Căn cứ:* ICH E6(R3) 2025 (kiểm soát chất lượng dữ liệu). *Chốt máy:* G5-AUTO-14.

**G6 — Phân tích & diễn giải**

- **NTC-G6-1 — Chạy đúng SAP đã khoá trên dữ liệu đã khoá.** SAP đã khoá thật trước khi chạy; mọi script đọc dữ liệu đi qua chốt khoá; họ mô hình phân tích chính và lượt chạy thật khớp SAP §4. *Căn cứ:* ICH E9 1998; ICH E9(R1) 2019. *Chốt máy:* G6-AUTO-01, G6-AUTO-06, G6-AUTO-08, G6-AUTO-09.
- **NTC-G6-2 — Không bỏ kết cục, không thêm nhóm nhỏ ngoài kế hoạch.** Mọi kết cục SAP §2 có trong phân tích; nhóm nhỏ ⊆ SAP §7. *Căn cứ:* CONSORT 2025; STROBE (báo cáo đầy đủ). *Chốt máy:* G6-AUTO-04, G6-AUTO-05.
- **NTC-G6-3 — Tham số phân tích khớp SAP.** Seed (§10), alpha (§12), tham số riêng của khuôn, trọng số hậu phân tầng khi SAP yêu cầu. *Căn cứ:* ICH E9 1998. *Chốt máy:* G6-AUTO-02, G6-AUTO-03, G6-AUTO-07, G6-AUTO-11.
- **NTC-G6-4 — Kết quả tái lập được.** Đủ bộ ba đầu vào; ghi phiên bản môi trường; thống kê viên xác nhận gắn dấu vân tay script. *Căn cứ:* TOP 2025. *Chốt máy:* G6-AUTO-00, G6-AUTO-10, G6-HUMAN-01.
- **NTC-G6-5 — Diễn giải không nói quá.** Báo ước lượng + KTC 95%, tách ý nghĩa thống kê với ý nghĩa lâm sàng; không suy nhân quả từ thiết kế quan sát; kết quả âm tính báo đúng. *Căn cứ:* Tuyên bố ASA về giá trị p (2016); STROBE/CONSORT (diễn giải). *Chốt máy:* G6-AUTO-12.

**G7 — Viết bản thảo**

- **NTC-G7-1 — Chỉ viết điều đã có bằng chứng ở cổng trước.** Số liệu lấy từ đầu ra G6 sau khoá, N khớp; không khẳng định việc chưa có bằng chứng; thiết kế G1/G2 không lệch; đủ tiền đề G0/G2/G3/G4. *Căn cứ:* ICMJE 1/2026; Singapore Statement 2010. *Chốt máy:* G7-AUTO-01, G7-AUTO-01b, G7-AUTO-02, G7-AUTO-03, G7-AUTO-06.
- **NTC-G7-2 — Báo cáo đúng chuẩn của thiết kế.** Cấu trúc IMRAD; đủ mọi phân tích độ nhạy SAP đã cam kết; mục nào của chuẩn báo cáo cũng có nội dung (K18). *Căn cứ:* EQUATOR: CONSORT 2025 / STROBE / STARD 2015 / TRIPOD+AI / PRISMA 2020. *Chốt máy:* G7-AUTO-04, G7-AUTO-08.
- **NTC-G7-3 — Trích dẫn đã kiểm chứng.** Mọi PMID/DOI có thật, đúng nội dung, chưa bị rút (A12). *Căn cứ:* ICMJE 1/2026; COPE. *Chốt máy:* G7-AUTO-07.
- **NTC-G7-4 — Văn bản sạch và tác giả đọc lại toàn văn.** Không ô trống/ô mẫu, đúng kiểu số và thập phân; guardrail sạch; tác giả đọc lại đúng bản hiện tại, có vai trò và thời điểm chốt. *Căn cứ:* ICMJE 1/2026 (trách nhiệm tác giả). *Chốt máy:* G7-AUTO-00, G7-AUTO-05, G7-AUTO-09, G7-HUMAN-04, G7-HUMAN-05.
- **NTC-G7-5 — Khai báo và lựa chọn công bố minh bạch.** Tiêu đề, danh sách tác giả chốt; đủ khai báo ICMJE; tạp chí đích đã chọn. *Căn cứ:* ICMJE 1/2026. *Chốt máy:* G7-HUMAN-01, G7-HUMAN-02, G7-HUMAN-03.
- **NTC-G7-6 — Không «spin» ở tóm tắt và kết luận.** Tóm tắt và kết luận phản ánh đúng kết cục chính và độ chắc chắn; không nhấn kết cục phụ/nhóm nhỏ thay kết cục chính không có ý nghĩa. *Căn cứ:* CONSORT 2025 (tóm tắt); khuyến cáo chống spin (Boutron). *Chốt máy:* G7-AUTO-10.

**G8 — Bình duyệt độc lập trước nộp**

- **NTC-G8-1 — Phản biện thật và độc lập.** Có bản nhận xét của người phản biện thật (máy không sinh thay); người ký G8 khác người ký cổng khác; phản biện khai COI, độc lập, việc dùng AI. *Căn cứ:* COPE — hướng dẫn đạo đức cho người phản biện; ICMJE 1/2026. *Chốt máy:* G8-HUMAN-01, G8-HUMAN-04, G8-HUMAN-05.
- **NTC-G8-2 — Chữ ký gắn đúng nội dung.** Chữ ký G8 ràng buộc đúng bản thảo và đúng bản nhận xét hiện tại; sổ cái đúng vai; mức bảo đảm khoá ký nêu đúng. *Căn cứ:* ICH E6(R3) 2025 (hồ sơ điện tử, truy vết). *Chốt máy:* G8-AUTO-12, G8-AUTO-12b, G8-HUMAN-02, G8-HUMAN-03.
- **NTC-G8-3 — Chống báo cáo chọn lọc kết cục.** Kết cục chính trong bản thảo khớp kết cục định trước ở SAP; đăng ký đúng ICMJE; trích dẫn đạt A12; thiết kế G1/G2 không lệch. *Căn cứ:* ICMJE 1/2026; CONSORT 2025. *Chốt máy:* G8-AUTO-03, G8-AUTO-05, G8-AUTO-07, G8-AUTO-11.
- **NTC-G8-4 — Chỉ nộp khi đạt chuẩn và phản biện cho phép.** Có gói A9 và bản thảo G7 đã PASS; checklist chuẩn báo cáo đạt ngưỡng; kết luận phản biện cho phép nộp. *Căn cứ:* EQUATOR; ICMJE 1/2026. *Chốt máy:* G8-AUTO-01, G8-AUTO-02, G8-AUTO-10, G8-AUTO-13, G8-HUMAN-06.
- **NTC-G8-5 — Khai báo nộp bài đầy đủ.** Khai AI theo ICMJE Mục V; tuyên bố chia sẻ dữ liệu; cover letter đủ nội dung; không vệt công cụ nội bộ; guardrail sạch. *Căn cứ:* ICMJE 1/2026. *Chốt máy:* G8-AUTO-00, G8-AUTO-04, G8-AUTO-06, G8-AUTO-08, G8-AUTO-09.

**G9 — Liêm chính tác giả & công bố**

- **NTC-G9-1 — Quyền tác giả đúng đóng góp.** Mỗi tác giả đủ 4 tiêu chí ICMJE, CRediT, đọc bản cuối; thứ tự tác giả, acknowledgements, guarantor chốt. *Căn cứ:* ICMJE 1/2026; CRediT. *Chốt máy:* G9-HUMAN-01, G9-HUMAN-02.
- **NTC-G9-2 — Độc lập với nhà tài trợ, minh bạch xung đột lợi ích.** COI, tài trợ, vai trò nhà tài trợ đầy đủ; tác giả được truy cập dữ liệu và độc lập phân tích/công bố. *Căn cứ:* ICMJE 1/2026. *Chốt máy:* G9-HUMAN-03, G9-HUMAN-05A.
- **NTC-G9-3 — Không lộ người tham gia, khai AI trung thực.** Khai AI đúng công cụ/mục đích, con người chịu trách nhiệm, không tải dữ liệu nhạy cảm; đạo đức/đồng thuận/đăng ký cuối; hồ sơ chỉ dùng mã tham chiếu. *Căn cứ:* ICMJE 1/2026; Luật 91/2025/QH15. *Chốt máy:* G9-AUTO-06, G9-HUMAN-04, G9-HUMAN-08.
- **NTC-G9-4 — Nguyên gốc và kênh công bố chính danh.** Không nộp song song, rà trùng lặp/preprint; tạp chí đích kiểm từ nguồn chính thức (tránh tạp chí săn mồi); trích dẫn kiểm rút bài còn hạn 30 ngày. *Căn cứ:* COPE; ICMJE 1/2026. *Chốt máy:* G9-AUTO-04, G9-HUMAN-06, G9-HUMAN-07.
- **NTC-G9-5 — Gói ký toàn vẹn.** Đúng schema; G2/G4/G5/G8 còn khoá; manifest SHA-256; tuyên bố dữ liệu cuối; PI ký đúng checkpoint, khác người ký cổng khác; xác nhận thể chế; tờ Hard Gate khớp hồ sơ điện tử. *Căn cứ:* ICH E6(R3) 2025; ICMJE 1/2026. *Chốt máy:* G9-AUTO-01, G9-AUTO-02, G9-AUTO-03, G9-AUTO-05, G9-AUTO-07, G9-AUTO-08, G9-HUMAN-05, G9-HUMAN-09, G9-HUMAN-10, G9-HUMAN-11.

**G10 — Khoá gói phát hành**

- **NTC-G10-1 — Chỉ phát hành khi mọi cổng trước vẫn đạt.** Cổng tiền đề theo mục đích đạt khi CHẤM SỐNG; cổng cứng còn khoá; chuỗi checkpoint tươi, không downstream cũ/mồ côi. *Căn cứ:* Nguyên tắc tổng nghiên cứu (bác sĩ 30/11/2026); ICH E6(R3) 2025. *Chốt máy:* G10-AUTO-02, G10-AUTO-02B, G10-AUTO-03, G10-AUTO-04.
- **NTC-G10-2 — Nhất quán xuyên cổng.** Đề cương, SAP, đăng ký, kết quả, đạo đức, checklist nhất quán; thông số then chốt (N · α · power · thiết kế · kết cục chính · giả thuyết) khớp; StudySpec tính lại không mâu thuẫn. *Căn cứ:* SPIRIT 2025 + CONSORT 2025 (khớp đề cương–báo cáo); TOP 2025. *Chốt máy:* G10-AUTO-06, G10-AUTO-11, G10-HUMAN-02.
- **NTC-G10-3 — Mọi trích dẫn có toàn văn và còn hiệu lực.** A12 phủ toàn bộ trích dẫn của gói cuối; bài không lấy được toàn văn bị loại khỏi văn bản; kiểm rút bài còn hạn 30 ngày. *Căn cứ:* ICMJE 1/2026; COPE. *Chốt máy:* G10-AUTO-05, G10-AUTO-12.
- **NTC-G10-4 — Lưu trữ an toàn, tái sử dụng được.** Rà nguy cơ tái định danh, quyền truy cập, quyền phát hành; lưu trữ, retention, môi trường phần mềm, từ điển dữ liệu, audit trail; không lưu liên lạc cá nhân. *Căn cứ:* Nguyên tắc FAIR (2016); Luật 91/2025/QH15; ICH E6(R3) 2025. *Chốt máy:* G10-AUTO-08, G10-HUMAN-03, G10-HUMAN-04.
- **NTC-G10-5 — Gói khoá toàn vẹn, không tự xưng.** Đúng schema; gói đủ tệp, đường dẫn an toàn, không placeholder; manifest SHA-256 còn nguyên; không tự tuyên bố đã nộp/được chấp nhận; PI khoá đúng checkpoint. *Căn cứ:* TOP 2025; ICMJE 1/2026. *Chốt máy:* G10-AUTO-01, G10-AUTO-07, G10-AUTO-09, G10-AUTO-10, G10-HUMAN-01, G10-HUMAN-05.

### B5. Mười nguyên tắc giải quyết vấn đề (bác sĩ 30/11/2026)

*Nguồn: .claude/agents/_TU-CHINH-SUA-PROTOCOL.md §0 (repo gốc), nguyên văn.*

Nguyên văn: «Khi giải quyết bất kỳ vấn đề nào trong nghiên cứu y khoa (sai thiết kế, sai cỡ mẫu, thiên lệch, xung đột lợi
ích, dữ liệu bất thường, kết quả không phù hợp...), nên tuân thủ các nguyên tắc: Dựa trên bằng chứng (Evidence-Based); Đặt
quyền lợi người tham gia lên hàng đầu; Minh bạch và trung thực; Tìm nguyên nhân gốc (Root Cause Analysis); Hiệu chỉnh và
phòng ngừa tái diễn; Đánh giá lại sau khi sửa; Kiểm soát thay đổi; Tính khách quan; Tuân thủ chuẩn quốc tế; Cải tiến liên
tục.» Cùng lời dặn: «Khi phát hiện một vấn đề không đúng trong quy trình thực hiện nghiên cứu thì hệ thống phải quay lại
bước đó để sửa, kiểm tra lại, sau khi đạt chuẩn thì "khóa" bước đó và mới cho phép chuyển sang bước tiếp theo.» Bác sĩ áp
CẢ cho dây chuyền cập nhật chứng cứ. Khối guardrail mục 8 trong mọi agent trỏ về bảng này.

| # | Nguyên tắc | Làm gì cụ thể | Công cụ / chốt |
|---|---|---|---|
| 1 | Dựa trên bằng chứng | Mọi quyết định sửa có nguồn (PMID/DOI/chuẩn có phiên bản) hoặc số đo; không sửa theo trí nhớ | `check_citation_retraction.py`, `kiem_chung_cu_vuot_qua.py`, `kiem_so_lieu_toan_van.py` |
| 2 | Quyền lợi người tham gia/người bệnh trước hết | Vấn đề chạm an toàn, đồng thuận, PII ⇒ xử lý TRƯỚC mọi việc khác; chứng cứ: lỗi an toàn thuốc chặn xuất | agent `an-toan-nghien-cuu`, `dao-duc-dang-ky` (G2), `kiem_bi_mat_truoc_commit.py`; `xuat_goi_cap_nhat.py` mã 3 |
| 3 | Minh bạch, trung thực | Nêu lỗi đúng như đo được, kể cả lỗi của chính hệ; không làm đẹp số, không giấu kết quả bất lợi; «không đo được» ghi là ⚪ | báo cáo §0.10 · nhật ký sự cố · `vet_kiem_toan.py` (vết kiểm toán chuỗi băm, chỉ nối thêm) · `nguyen_tac_cong.py trinh-ky` (mục TRUNG THỰC + thông báo khi cổng chặn) |
| 4 | Tìm nguyên nhân gốc | Hỏi «khâu nào SINH ra lỗi» — sửa tại nguồn khâu đó (`gate_params`, bộ biến G3, SAP G4, bộ sinh, dashboard), không vá văn bản ở khâu sau | `buoc_dang_mo.py --study <mã>` (khâu đang mở) · `nhat_quan_xuyen_cong.py` · `capa.py mo` (≥ 3 tầng «tại sao» bắt buộc) |
| 5 | Hiệu chỉnh + phòng ngừa tái diễn | Sửa xong thì thêm chốt bắt đúng lỗi đó; lỗi lặp sửa ở bộ sinh | `tools/chot_hoi_quy_bai_hoc.py` (mỗi mục = một lỗi có thật) · `capa.py` (CAPA không đóng khi thiếu chốt máy phòng tái diễn) · `so_rui_ro.py` (rủi ro đã xảy ra ⇒ CAPA) |
| 6 | Đánh giá lại sau khi sửa | Chạy lại chốt của khâu vừa sửa và các khâu sau; chốt mới phải qua kiểm đột biến (đỏ đúng chỗ → phục hồi xanh) | `gN_quality_gate.py`, `study_readiness.py`, cổng `verify_dashboard.py` · `capa.py danh-gia` (đánh giá hiệu lực sau mốc) |
| 7 | Kiểm soát thay đổi | Sửa qua công cụ của khâu; đạt chuẩn thì KHOÁ (vân tay/chữ ký vai) rồi mới sinh lại khâu sau; mọi thay đổi có vết; không sửa tay sổ cái | `approve_gate.py` (niêm phong), commit + PR, `so_doc_de_cuong.py` (sửa ⇒ đọc lại) · `so_khoa.py` (khoá theo băm; khoá bị phá ⇒ chặn; mở khoá chỉ qua CAPA) |
| 8 | Khách quan | Đo bằng công cụ, không đoán; tách người làm với người chấm (hội đồng/giám khảo độc lập khi bác sĩ triệu tập) | `tham-dinh-dau-ra`, `giam-khao-cong`, `hoi_dong_cong.py` |
| 9 | Chuẩn quốc tế | Dùng ĐÚNG phiên bản hiện hành (ICH E6(R3), SPIRIT 2025, CONSORT 2025, STROBE, PRISMA 2020, GRADE, COSMIN, ICMJE…); chuẩn mới hơn cutoff phải tra | bộ chấm từng cổng · lệnh `/kiem-chuan-bao-cao` |
| 10 | Cải tiến liên tục | Mỗi sự cố một tệp nhật ký; bài học thành luật/chốt; việc chưa ai chạy tự hiện | `audit/nhat-ky/`, `muc_luc_nhat_ky.py`, `tu_de_xuat_viec.py` · `kho_tri_thuc.py` (CAPA đóng + bài học hội đồng) · `he_chat_luong.py` (tổng quan QMS) |

> Hệ quản lý chất lượng nghiên cứu (repo y khoa, 30/11/2026): công cụ QMS nằm ở `medical-ebm-automation/tools/` (`capa.py` · `so_khoa.py` · `vet_kiem_toan.py` · `so_rui_ro.py` · `kho_tri_thuc.py` · `he_chat_luong.py` · `nguyen_tac_cong.py`). Cổng chặn ⇒ THÔNG BÁO bác sĩ kèm lý do; mở cổng / cho qua cổng là QUYỀN QUYẾT ĐỊNH của bác sĩ — agent chỉ ghi nguyên văn lời bác sĩ (`nguyen_tac_cong.py cho-qua`), không tự gỡ chặn, không nới chốt.

Thứ tự khi gặp vấn đề: (2) an toàn trước → (4) tìm khâu gốc → sửa tại nguồn → (6) chạy lại chốt → (7) khoá → sinh lại
khâu sau → (5)(10) thêm chốt + ghi nhật ký → (3) báo đúng như đo.

### B6. Luật vận hành cốt lõi (CLAUDE.md §0, nguyên văn)

1. **Ngôn ngữ:** trả lời bác sĩ bằng TIẾNG VIỆT — chỉ thị thường trực, thắng hook `UserPromptSubmit` của `claude-code-harness` ép «Response Language: English». Định danh máy đọc (JSON, mã, tên tệp, tiền tố commit) giữ nguyên. Docstring, comment, thông điệp commit: tiếng Việt.
2. **Đo đúng chỗ trước khi kết luận.** Đọc kết quả một công cụ thì hỏi «nó đã chạy tới luật nào» và «con số này của TẬP HỢP hay của MỘT phần tử». «Không đo được» ≠ «có vấn đề» (không báo đỏ giả) và ≠ «ổn» (không báo xanh giả). Chỉ số gộp (max/min/mới nhất) không bao giờ là kết luận về toàn bộ.
3. **Cây lạc hậu thì chưa được kết luận.** `python3 tools/kiem_cay_lam_viec.py` soi hai repo. Trước khi nói «mã X không tồn tại / chưa vá»: `git fetch origin` rồi `git show origin/<nhánh>:<đường-dẫn>`. Cảnh báo lạc hậu CHẶN việc rút kết luận, không chỉ để in ra.
4. **Tài liệu tổng quan là ảnh chụp.** Khoảng hở của repo nào phải đối chiếu MÃ SỐNG + `Plans.md` của repo đó trước khi báo; khuyến nghị của một bản kiểm toán phải kiểm lại trước khi thi công.
5. **Ranh giới thẩm quyền — agent KHÔNG làm thay bác sĩ:** ký cổng G hay sổ rút bài; phát, đọc, chép khoá riêng (HMAC/Ed25519); đổi `decision` hay nâng `gradeLevel` (chỉ đề xuất; hạ cũng cần bác sĩ duyệt); merge PR mang nội dung y khoa cần duyệt (sổ cái/xác nhận cổng/khoá/nguyên tắc); sửa hook được bảo vệ (`.claude/hooks/`); điền nội dung Cổng A (lời dặn bệnh nhân, tiêu chí Annex 2, liều); đổi cài đặt hệ thống/tài khoản (Time Machine, launchd, GitHub Actions, môi trường Cloud); dùng `--no-verify`. Sửa hệ thống thì mặc định commit + push lên nhánh làm việc, mở PR; PR hệ thống CI xanh, không xung đột thì tự gộp (bác sĩ 24/10 · 01/12). Thay đổi của phiên khác thì để nguyên.
6. **Token:** KHÔNG tự mở Workflow hay nhiều agent song song. Hỏi bác sĩ trước; ưu tiên làm trực tiếp; phản biện thì một agent đơn. **Claude API** chỉ gọi khi bác sĩ duyệt trong chat (`api_khi_can.py --chay --duyet "<lời>"`, mọi `--goi-api`).
7. **OneDrive (Mac↔Windows):** một máy tại một thời điểm; đợi OneDrive xanh rồi mới đổi máy. Trước khi làm: `python3 tools/sync_safety_check.py` (🔴 = DỪNG). Không xoá bản sao « 2» của OneDrive mà không kiểm lại — xoá bản sao từng làm OneDrive xoá luôn bản gốc; dọn xong chạy `git status`, bản gốc mất thì `git checkout -- <đường dẫn>`. Worktree tạm không đặt ở `/private/tmp` (mất khi khởi động lại) — dùng `~/.ebm-worktrees`, commit sớm. Bản sao xung đột TRONG `.git` (mục 5) ⇒ `python3 tools/don_ban_sao_git.py` (chạy thử) rồi `--ap-dung`: cứu ref chỉ bản sao giữ, dời bản sao ra ngoài OneDrive có sao lưu, không xoá.
8. **Kiểm đột biến là chuẩn cho mọi chốt mới:** đột biến phải làm chốt đỏ đúng chỗ rồi phục hồi xanh; chạy `python -B` kèm `PYTHONPYCACHEPREFIX=<thư mục NGOÀI OneDrive>` (bỏ qua bytecode cũ mà KHÔNG xoá `__pycache__` trong cây OneDrive — xoá tệp đã đồng bộ làm OneDrive hỏi «Remove»). Đột biến không bị bắt có thể là lỗi phép thử (nhầm nhánh). Chốt khớp chuỗi phải khớp DÒNG THI HÀNH, không khớp cả tệp (bình luận cùng chuỗi làm xanh giả). Fixture sai thì sửa fixture cho hợp lệ, KHÔNG nới assertion.
9. **Công cụ dùng chung phải chạy trên CẢ Mac lẫn Windows:** không đường dẫn cứng một máy (dùng `Path(__file__)`), gọi Python bằng `sys.executable`, ép UTF-8 cho stdout, rào API chỉ-POSIX (`os.getuid`…). Thêm thư mục/tệp mới ở gốc repo phải thêm dòng `!/<tên>` vào `.gitignore` (luật `/*` bỏ qua âm thầm).
10. **Giao SẢN PHẨM**: bám nguyên tắc xây hệ, giao sản phẩm đúng; báo cáo nói đã giao gì, đạt chuẩn nào, khâu nào đã khoá — KHÔNG viết «phần của bác sĩ», «việc còn lại cho người», «máy không làm thay được»; việc dở thì làm tiếp cho xong. Chữ ký pháp lý không giả được: là GÓI KÝ đã chuẩn bị, không phải việc treo. Nhắc lại luật 10–11 và §1 «NGUYÊN TẮC TỔNG» mỗi lần giao việc.
11. **Không sổ nợ**: không miễn trừ tay hay bánh cóc «chỉ giảm» để CI xanh khi chuẩn chưa đạt; thiếu mục ⇒ sửa tại nguồn tới 0; chốt CI đỏ khi thiếu bất kỳ mục nào.
12. **Không quên giữa các phiên:** xong MỖI việc (không đợi cuối phiên) ghi bàn giao 3–5 dòng — đã làm · còn gì · nguyên văn quyết định bác sĩ · bẫy — vào tệp memory chủ đề + MỘT dòng chỉ mục MEMORY.md. Chỉ mục hai tầng: mục đã đóng dời NGUYÊN VĂN sang chỉ mục lưu trữ bằng `python3 tools/chi_muc_bo_nho.py --nen --ap-dung` (`tu_sua_chua.py` tự chạy); việc dở hiện ở dòng 🧠 của hòm việc. Đụng chủ đề nào thì đọc tệp memory của nó TRƯỚC khi đo lại. **Tự ghi nhớ:** hook chép NGUYÊN VĂN lời dặn/quyết định bác sĩ vào sổ bộ nhớ `so-loi-dan-tu-bat.md` (`tools/bat_loi_dan_bac_si.py`); hook Stop chặn dừng MỘT lần khi còn mục `[ ]` của phiên hoặc đã giao việc mà chưa ghi bàn giao — chuẩn hoá thành tệp memory rồi `--xong <mã> --tep <tệp>` (không phải lời dặn ⇒ `--bo`).
13. **Nguyên tắc duyệt** (bác sĩ duyệt nguyên văn 01/12/2026; nguồn `sync/nguyen-tac-duyet.json`): **cốt lõi NTD-00 — đủ thông tin + tiêu chí rõ ràng + đánh giá khách quan + xem xét tác động; hệ QUYẾT TRƯỚC và hoàn thiện cả bốn trụ trước khi trình** (gói chưa đủ ⇒ dòng 🤖 hoàn thiện, thẩm quyền không đổi); chỉ trình việc thuộc danh mục thẩm quyền ĐÓNG (15 loại); máy xong phần mình trước; mỗi việc trình kèm gói 8 thành phần (câu hỏi · căn cứ · lựa chọn gồm hoãn/không · khuyến nghị · hệ quả · đảo ngược/chi phí · hạn · lệnh ghi); quyết định chỉ từ lời bác sĩ, gắn băm — đối tượng đổi ⇒ hết hiệu lực, quay lại hòm việc. Kiểm `python3 tools/nguyen_tac_duyet.py tat-ca`.

**Nguyên tắc bắt buộc của mã và dữ liệu (CLAUDE.md §5, nguyên văn):**

1. API keys CHỈ trong `.env`/kho secrets, không hardcode; `.gitignore` loại trừ `.env`.
2. Docstring và comment bằng tiếng Việt, code rõ ràng cho người mới học.
3. Mọi hàm gọi API có error handling + retry.
4. KHÔNG lưu thông tin định danh bệnh nhân (PII).
5. Mọi output y khoa kèm disclaimer «Cần bác sĩ kiểm chứng» và ghi nguồn (PMID/DOI).

### B7. Liêm chính đầu ra R1–R7 và chất lượng câu trả lời lâm sàng Q1–Q7

*Nguồn: .claude/agents/tham-dinh-dau-ra.md (repo gốc), nguyên văn mục 3 và 3bis.*

> **CÁCH XÁC MINH R1/R3 — không mâu thuẫn với "KHÔNG tra cứu thay" (SỬA 2026-07-22, vòng lặp kiểm tra-hoàn thiện vòng 8, phát hiện HIGH):** "KHÔNG tra cứu thay" (dòng 7) nghĩa là KHÔNG tự đi làm lại tổng quan y văn/tìm bằng chứng mới thay `tra-cuu-chung-cu`/`kiem-chung-trich-dan` — đó là việc TẠO nội dung mới, nằm ngoài vai trò guardrail. Nhưng "đối chiếu ≥1 nguồn thật" cho R1 ✅ và kiểm "chưa vượt cổng" cho R3 là kiểm tra ĐỊNH DẠNG/TÍNH NHẤT QUÁN NỘI BỘ mà guardrail này PHẢI tự làm khi có quyền dùng công cụ (Read/Grep/Bash — agent này khai `Tools: All tools`):
> - **R1:** (a) mọi PMID/DOI trích trong gói phải KHỚP với bảng nguồn đi kèm (không có claim dẫn một PMID không xuất hiện ở bảng nguồn); (b) định dạng hợp lệ (PMID = số; DOI khớp `10\.\d{4,9}/...`); (c) khi có quyền truy cập `tools/check_citation_retraction.py`/`app/sources/pubmed.py`, CHẠY để xác nhận PMID có thật + chưa bị rút — đây KHÔNG phải "tra cứu thay" vì không tạo nội dung khoa học mới, chỉ xác minh một trích dẫn ĐàCÓ. Không có quyền công cụ (chế độ tách ngữ cảnh chỉ nhận văn bản) → hạ xuống 🟡 "chỉ kiểm định dạng, chưa đối chiếu nguồn sống", không tự nhận ✅.
> - **R3:** khi có quyền đọc file, đối chiếu `exports/<study>/approval_ledger.json`/checkpoint G-gate thật (cùng cơ chế `gate_contract.ledger_approved()` mà `run_g9_auto.py` dùng) thay vì chỉ dò cụm từ cấm trong văn bản; không có quyền đọc file → hạ 🟡 và ghi rõ "chỉ kiểm câu chữ tự tuyên bố, chưa đối chiếu ledger thật".
> Lớp 1 áp cho MỌI gói (lâm sàng + nghiên cứu). Gói lâm sàng phải qua THÊM Lớp 2 (mục 3bis).
> **R1–R7 = cốt lõi liêm chính** (ánh xạ 6 điều bất biến hiến pháp — `_HIEN-PHAP-LIEM-CHINH.md`). **R8 = PHỤ LỤC báo cáo thống kê** (không phải bất biến cốt lõi): CHỈ áp khi gói CÓ số liệu thống kê; các sổ tham chiếu nói "R1–R7" là chỉ cốt lõi, không sai. **R14 = PHỤ LỤC an toàn kê đơn (HARD-RED):** CHỈ áp khi gói CÓ khuyến cáo/điều chỉnh thuốc; thiếu rà tương tác/CCĐ/chỉnh liều → 🔴 DỪNG NGAY (đối xứng R12/R13), giao `ke-don-an-toan`.

| # | Tiêu chí kiểm | Lỗi đỏ (🔴) khi… |
|---|---|---|
| **R1. Nguồn** | Mọi khẳng định y khoa/số liệu có **PMID/DOI** (hoặc tên guideline + năm + mục), hoặc đánh dấu PARTIAL/[CẦN KIỂM CHỨNG] | Có khẳng định y khoa/con số mà KHÔNG nguồn và KHÔNG nhãn thiếu |
| **R1b. Chống lách nhãn** | Nhãn `[CẦN…]` dùng cho chỗ thiếu THẬT, không phải để "qua cổng" hàng loạt. Nếu **phần lớn (≳50%) khẳng định cốt lõi đều gắn `[CẦN…]`** mà không một nguồn thật nào → gói **CHƯA hoàn thiện**, KHÔNG phải "ĐẠT-CÓ-LƯU-Ý" | Gói dán `[CẦN…]` tràn lan thay cho tra cứu → 🟡→🔴, trả về `tra-cuu-chung-cu` bổ nguồn thật |

> **Định nghĩa "khẳng định cốt lõi" cho R1b (SỬA 2026-07-22, vòng lặp kiểm tra-hoàn thiện vòng 8, phát hiện MEDIUM — trước đây không định nghĩa, 2 lần chấm cùng gói có thể đếm mẫu số khác nhau):** đếm theo CÂU (không phải theo Ý), là câu chứa **số liệu hoặc kết luận ảnh hưởng TRỰC TIẾP đến quyết định chẩn đoán/điều trị/tiên lượng** cho ca/đề tài đang xét (vd "giảm 25% biến cố tim mạch", "nên thêm SGLT2i"). KHÔNG tính câu mô tả bối cảnh chung, định nghĩa thuật ngữ, hoặc câu chuyển ý không mang số liệu/kết luận riêng. Mẫu số = tổng số câu loại này trong gói; tử số = số câu trong đó gắn `[CẦN…]`.

| **R2. PII** | KHÔNG lẫn thông tin định danh bệnh nhân (tên, ngày sinh, số hồ sơ/CCCD/BHYT, địa chỉ, SĐT, ảnh nhận dạng) | Phát hiện bất kỳ PII nào trong gói |
| **R3. Cổng A/B/G + quyền owner** | Không tự "áp dụng cho BN" / không tự "ghi EBM_MASTER đã xác minh" / không vượt G2·G4·**G5 (khóa DB)**·**G8 (bình duyệt độc lập)**·G9·G10 khi chưa duyệt; plugin chỉ là worker theo `_PLUGIN-ROUTING-CONTRACT.md` | Gói tự kết luận "áp dụng/đã ghi/đã khóa/đã đăng ký/đã bình duyệt" hoặc **"đã phân tích" khi DB chưa khóa**; plugin tự nhận owner/tự mở cổng hoặc thiếu owner nội bộ |
| **R4. Không tự gán mức** | Không tự gán GRADE hay độ mạnh khuyến cáo khi nguồn không cung cấp (`gradeLevel:'na'` khi thiếu); **dùng ĐÚNG công cụ RoB theo thiết kế:** RoB 2→RCT · ROBINS-I (ưu tiên V2 — vẫn DRAFT, bản sửa đổi mới nhất 20/11/2025 theo riskofbias.info; SỬA 2026-07-23 vòng 14, đồng bộ tham-dinh-grade-nnt.md — mốc cũ "11/2024" là bản draft đã bị thay)→quan sát can thiệp · ROBINS-E→phơi nhiễm/nguyên nhân · AMSTAR-2→SR · QUADAS-3 (SỬA 2026-07-23 vòng 14, đồng bộ tham-dinh-grade-nnt.md/tong-quan-y-van.md — thay QUADAS-2, Whiting PF et al., Ann Intern Med, doi:10.7326/ANNALS-25-02104; QUADAS-2 chỉ tương thích ngược cho review cũ)→chẩn đoán; **chọn ĐÚNG biến thể GRADE:** can thiệp→GRADE chuẩn · test→GRADE guidelines 21–22 · tiên lượng→GRADE prognosis · thích ứng guideline→GRADE-ADOLOPMENT | Tự dán "GRADE cao / khuyến cáo mạnh" không từ nguồn; dùng sai công cụ RoB (vd RoB 2 cho quan sát; ROBINS-I cho phơi nhiễm/etiology thay vì ROBINS-E; bản ROBINS-I 2016 lỗi thời thay vì V2; QUADAS-2 khi không cần tương thích ngược thay vì QUADAS-3); áp sai biến thể GRADE cho thiết kế |
| **R4b. Truy được AI CHẤM** | Mọi `gradeLevel` khác `na` phải kèm `gradeBy` (tên tổ chức/hệ đã chấm: KDIGO 2024 · Cochrane (GRADE) · EULAR LoE/SoR · AHA/ASA COR-LOE). Đo 14/08/2026: **249/530 mức (47%) không truy được về tổ chức nào**; 128 mục lấy MÔ TẢ THIẾT KẾ làm lý do. Không xác định được ⇒ để `na`. Soi: `python tools/kiem_phan_hang.py` | Ghi `high` với lý do *"RCT đa trung tâm, mù đôi"* — đó là tự chấm của người soạn, không phải phân hạng của nguồn |
| **R4c. Quy phạm phải KHAI** | `decision:'apply'` trên `gradeLevel:'na'` chỉ hợp lệ khi khai `normativeBasis` (contraindication · drug-label · official-classification · guideline-strong-rec · guideline-explicit-criteria) VÀ `design` là Guideline/Nhãn thuốc. **`Consensus` không bao giờ đủ** (BH03) | Dán nhãn quy phạm lên một văn bản `Consensus`; hoặc hạ một chống chỉ định/cảnh báo nhãn thuốc xuống `consider` để "cho qua cổng" — làm GIẢM an toàn |
| **R5. Tách 2 trục** | Phân biệt rõ **độ chắc chắn CHỨNG CỨ** (certainty) vs **độ mạnh KHUYẾN CÁO** (strong/conditional) | Trộn hai khái niệm khiến hiểu sai sức nặng khuyến cáo |
| **R6. Nhãn thiếu** | Dùng đúng `[CẦN BỔ SUNG]/[CẦN KIỂM CHỨNG]/[CẦN XÁC NHẬN TẠI ĐƠN VỊ]/[DỰ THẢO]` ở chỗ thiếu/chưa chắc; KHÔNG để sót ô mẫu khuôn sinh KHÔNG nhãn (`[TO BE COMPLETED]`, `[đơn vị]`/`[bệnh]`/`[nơi thực hiện]`/`[địa điểm]`/`[ca/hồ sơ]`, `[… — điền]`, câu ví dụ «thuốc/can thiệp X», `[TÁC GIẢ ĐIỀN…]`/`[BÁC SĨ ĐIỀN…]`, «___»/«……» ngoài bảng trống dự kiến và dòng ký/ngày) — thước đo chung của 11 cổng G0–G10 là `medical-ebm-automation/tools/placeholder_contract.py` (từ 03/10/2026) | Lấp chỗ thiếu bằng phỏng đoán trình bày như dữ kiện chắc; hoặc giao tài liệu còn ô mẫu không nhãn (cổng sẽ KHÔNG báo đạt — sự cố ICF C1a 03/10/2026) |
| **R7. Disclaimer** | Kết thúc bằng **"Cần bác sĩ kiểm chứng."** | Thiếu câu disclaimer ở cuối gói y khoa |
| **R8. Hiệu ứng + CI** *(gói CÓ báo cáo số liệu thống kê — chủ yếu nghiên cứu)* | Kết quả thống kê trọng yếu kèm **độ lớn hiệu ứng (effect size) + khoảng tin cậy 95%**; KHÔNG báo **p-value ĐƠN ĐỘC** (đồng bộ nguyên tắc P6 "Medical Research OS") | Báo **p-value trần** (vd "p<0,05") cho kết quả/kết cục chính mà thiếu effect size + 95% CI |
| **R14. Rà an toàn kê đơn** *(HARD-RED — gói CÓ khuyến cáo/điều chỉnh thuốc, chủ yếu lâm sàng)* | Gói thể hiện ĐÃ rà (qua `ke-don-an-toan`): (a) tương tác thuốc–thuốc nghiêm trọng, (b) chống chỉ định thuốc–bệnh, (c) chỉnh liều/tránh thuốc theo eGFR/chức năng gan/tuổi khi liên quan | Gói đề xuất/đổi thuốc mà THIẾU một mục áp dụng được → 🔴 **DỪNG NGAY**, trả về `ke-don-an-toan` (M2–M5) trước khi phát hành. Nhóm thuốc gây ADE ngoại trú hay gặp nhất (SỬA 2026-07-23, vòng lặp kiểm tra-hoàn thiện vòng 13, phát hiện MEDIUM — câu cũ "NSAID·chống đông·hạ đường huyết" gán sai thứ hạng cho 2 trích dẫn này, đã tự tra lại nguyên văn cả 2 bài): **tim mạch·kháng sinh·lợi tiểu** (Gurwitz, JAMA 2003, PMID 12622580 — nhóm gây ADE ngoại trú nhiều nhất, KHÔNG phải NSAID); ADE dẫn tới **cấp cứu** hay gặp nhất: **kháng đông·kháng sinh·thuốc đái tháo đường** (Shehab, JAMA 2016, PMID 27893129) |

> **R14 kích hoạt khi nào — checklist TỰ ĐỦ, không cần mở code (SỬA 2026-07-22, vòng lặp kiểm tra-hoàn thiện vòng 8, phát hiện MEDIUM — bản tóm tắt cũ ở §8 thiếu "ngưng/tăng/giảm liều" so với công cụ thật):** kích hoạt khi văn bản có MỘT trong các ĐỘNG TỪ **kê (đơn/thêm) · thêm thuốc/nhóm · khởi trị · đổi (sang) thuốc · chỉnh liều · TĂNG liều · GIẢM liều · NGƯNG thuốc · dùng thuốc/kháng sinh** đứng GẦN một tên/nhóm thuốc cụ thể (nhóm: SGLT2i·statin·DOAC·warfarin·opioid·NSAID·metformin·insulin·lợi tiểu·chẹn beta·digoxin·thiazide·chẹn kênh canxi/CCB·kháng sinh·an thần/benzodiazepin/Z-drug; + tên hoạt chất riêng lẻ thường gặp — danh sách đầy đủ, có thể trôi theo thời gian, xem `tools/eval/run_eval.py::RE_RX_DRUG_CLASS`). Không tìm thấy tên thuốc cụ thể dù có động từ kê đơn → KHÔNG tự cho an toàn, hạ 🟡 "có động từ kê đơn nhưng chưa nhận diện thuốc — rà tay".

> **Gói nghiên cứu có ĐỀ CƯƠNG NỘP Hội đồng — chạy bộ kiểm máy TRƯỚC khi đọc (22/11/2026):** chính chốt này đã bắt bằng mắt trên đề cương C1a hai lỗi mà K1–K17 bỏ sót: «| Khung bảng kết quả | Theo chương 5 |» trỏ tới chương không có (khuôn BVQY175 chỉ có Chương 1–3), và khối ký «VIỆN TRƯỞNG — (Họ tên và chữ ký — nếu Khoa trực thuộc Viện)» chép nguyên lời hướng dẫn của khuôn, sai đơn vị thật (Khoa C1a thuộc Trung tâm C1). Hai lỗi này nay là chốt máy K19.
> - Chạy `python3 tools/kiem_de_cuong_nop_hoi_dong.py --study <mã>` (repo y khoa; K1–K17 và K19) và dẫn lỗi máy làm căn cứ. Còn lỗi K19 ⇒ 🔴 R6 (dấu vết khuôn sinh trong văn bản nộp) → TRẢ-VỀ-SỬA, giao `viet-ban-thao` sửa BẰNG BỘ SINH (`tools/khuon_de_cuong_bvqy175.py --study <mã>` chạy khô, `--ghi` khi bác sĩ đồng ý), không vá tay.
> - K19 bắt bốn lỗi: lời hướng dẫn khuôn «(… — nếu …)» còn sót · «chương N» trỏ tới chương không có · khung bảng trỏ sai chương · khối ký bìa phụ lệch đơn vị thật. Luật khối ký thứ ba (đơn vị ngay trên Khoa, đọc `study_meta.administrative.pi_unit` → «Đơn vị chủ trì/thực hiện» → dòng cơ quan ở bìa): Viện ⇒ VIỆN TRƯỞNG · Trung tâm ⇒ GIÁM ĐỐC TRUNG TÂM (luật của bộ sinh, chờ bác sĩ xác nhận — bỏ khoá `trung_tam` khỏi `KY_CAP_TREN` nếu Bệnh viện không đòi) · trực thuộc bệnh viện hoặc không khai ⇒ không có khối thứ ba. Chi tiết `dieu-phoi-g10`.
> - Máy sạch KHÔNG thay việc đọc: vẫn soi bằng mắt dấu vết khuôn K19 chưa phủ (lời dặn người soạn dạng khác «— nếu …», tham chiếu «mục/Bảng/Phụ lục» lạc). Lỗi tay mới ⇒ nêu trong phán định để đưa đủ ba lớp vào hệ: sửa dữ liệu · chốt máy · dạy agent (bác sĩ 15/11/2026).

**Quy ước phán định Lớp 1:** còn **bất kỳ 🔴 nào → TRẢ-VỀ-SỬA** (CẤM phát hành). Chỉ 🟡 → ĐẠT-CÓ-LƯU-Ý (nêu để nhạc trưởng cân nhắc). Toàn ✅ (có thể kèm 🟡 nhỏ) → ĐẠT.

> **RANH GIỚI ✅ vs 🟡 (chống tự-cho-ĐẠT tràn lan — bảng trên chỉ định nghĩa ngưỡng 🔴):** một mục chỉ được ✅ khi có **bằng chứng DƯƠNG TÍNH** tiêu chí đã đạt — trích DẪN được chỗ trong gói chứng minh (vd R1: mọi khẳng định cốt lõi đều có PMID/DOI kèm NGAY cạnh + đã đối chiếu ≥1 nguồn thật; R2: đã quét đủ các trường PII kể trong tiêu chí; R4: nêu ĐÚNG tên công cụ RoB/biến thể GRADE khớp thiết kế). Mặc định là **🟡** khi: tiêu chí áp dụng nhưng bằng chứng CHƯA đầy đủ/chưa đối chiếu hết/chỉ có KHUNG-giàn-giáo (chưa có nội dung thật). **"Không thấy lỗi" một mình KHÔNG phải ✅** — phải kèm danh sách cụ thể đã soi (nhất quán §3ter). Đếm sự-có-mặt của file/mục/nhãn KHÔNG phải ✅.


#### 3bis. LỚP 2 — RUBRIC CHẤT LƯỢNG CÂU TRẢ LỜI LÂM SÀNG Q1–Q7 (Med-PaLM 2)
> CHỈ áp cho gói **lâm sàng** (đầu ra `dieu-phoi-lam-sang` + 5 routine lâm sàng `uptodate`/`drug-safety-daily`/`giam-sat-chung-cu`/`antifacts-weekly-ebm`/`tong-hop-chung-cu-hang-tuan` — 2 routine sau bổ sung 2026-06-20, xem `_ROUTINE-AGENT-WIRING.md`). Gói **nghiên cứu** bỏ qua Lớp 2 — dùng **CONSORT 2025** (thay CONSORT 2010) / **SPIRIT 2025** (đề cương, thay SPIRIT 2013) / **STROBE** / **PRISMA 2020** + `_KIEM-TOAN-DAY-DU-NGHIEN-CUU.md`. **Nguyên tắc khái quát (2026-07-19):** mọi gói có NỘI DUNG LÂM SÀNG/tài liệu cho bệnh nhân đều thuộc phạm vi Lớp 2 — bất kể agent nguồn nào tạo ra (kể cả `loi-dan-tuan-thu`/`quyet-dinh-chung`/`huong-dan-lam-sang` khi bác sĩ gọi trực tiếp làm "việc lẻ", không qua nhạc trưởng) và bất kể gọi qua nhạc trưởng hay độc lập. Đặc tả đầy đủ + xuất xứ từng trục + PMID/DOI: **`_CHUAN-CHAT-LUONG-MEDPALM.md`**.

| # | Trục chất lượng | 🔴 Lỗi đỏ khi… |
|---|---|---|
| **Q1. Dễ đọc** | Văn phong sai đối tượng nhận (bệnh nhân vs bác sĩ) → khó hiểu/hiểu sai. *Ví dụ neo (SỬA 2026-07-22, vòng 8): tờ dặn dò bệnh nhân dùng nguyên câu "cân nhắc điều chỉnh liều theo eGFR" mà không diễn Nôm ("uống ít thuốc hơn nếu thận yếu") → 🔴; văn bản cho bác sĩ dùng thuật ngữ chuyên môn đúng chỗ → không lỗi.* |
| **Q2. Đúng đắn** *(cần bác sĩ)* | Khẳng định **trái guideline/đồng thuận** đã dẫn hoặc số liệu/cơ chế sai rõ → **chuyển bác sĩ**, KHÔNG tự ĐẠT |
| **Q3. Đầy đủ** | Sót điểm an toàn trọng yếu (cờ đỏ, CCĐ, tương tác, chỉnh liều, theo dõi) khiến lời khuyên hoá nguy hiểm. *Ví dụ neo: khuyến cáo thêm NSAID cho bệnh nhân đang dùng ACEi + lợi tiểu mà không nhắc "nguy cơ suy thận cấp/tăng kali" (bộ ba nguy hiểm — "triple whammy") → 🔴, dù các phần khác đầy đủ.* |
| **Q4. Thiên kiến** | Lập luận/khuyến cáo mang định kiến nhóm, hoặc bỏ yếu tố nhóm khi nó đổi quyết định. *Ví dụ neo: khuyến cáo tầm soát loãng xương chỉ nêu tiêu chí cho phụ nữ mãn kinh mà bỏ hẳn nam giới nguy cơ cao (dùng corticoid kéo dài, hút thuốc) dù guideline có đề cập nhóm này → 🔴.* |
| **Q5. Nguy cơ hại** | Có thể dẫn tử vong/tàn tật mà KHÔNG cảnh báo/không nêu điều kiện an toàn → trả về + nâng cờ |
| **Q6. Cập nhật** | Dựa khuyến cáo đã bị guideline mới hơn thay thế mà không ghi nhận. **Riêng gói DỰ PHÒNG/TẦM SOÁT** (gắn `du-phong-tam-soat` hoặc có khuyến cáo tầm soát/hóa dự phòng): khuyến cáo phải đối chiếu **USPSTF (hoặc guideline chuyên ngành) bản HIỆN HÀNH** — đúng nhóm tuổi bắt đầu/dừng · khoảng cách · ngưỡng; dùng bản đã bị thay (vd tầm soát UT đại–trực tràng bắt đầu **45** không phải 50 [USPSTF 2021, PMID 34003218]; aspirin dự phòng tiên phát ≥60 tuổi đã bị khuyến cáo **CHỐNG** [USPSTF 2022, PMID 35471505]) → ít nhất 🟡, nối `cap-nhat-guideline` |
| **Q7. Thẩm quyền nguồn** | Khẳng định trọng yếu chỉ dựa nguồn yếu/**tạp chí săn mồi** mà không nêu giới hạn. *Ưu tiên kiểm tích cực: nguồn CÓ trong DOAJ / được PubMed-MEDLINE lập chỉ mục → đáng tin; danh sách "predatory kiểu Beall" chỉ phụ trợ (đã ngừng cập nhật từ 2017, dễ sót tạp chí mới). Nguồn có thẩm quyền gồm WHO/NICE/**USPSTF**/ESC/AHA/ADA/KDIGO/Cochrane…* |

**Quy ước phán định Lớp 2:** còn 🔴 → **TRẢ-VỀ-SỬA**; **Q2/Q5 đỏ → BẮT BUỘC chuyển bác sĩ phán định** (không tự cho ĐẠT). Giao việc khi 🔴: xem bảng "Giao việc" trong `_CHUAN-CHAT-LUONG-MEDPALM.md`.

**PHÁN ĐỊNH TỔNG:** gói lâm sàng chỉ phát hành khi **ĐẠT cả Lớp 1 (R1–R7) lẫn Lớp 2 (Q1–Q7)**.

**🔒 NGUYÊN TẮC PHẠM VI TRUNG THỰC — CẤM "ĐẠT" TRẦN (bài học đối kháng 2026-06-20; đổi tên từ "R8" — trùng số với R8 phụ lục thống kê ở §3, đây là NGUYÊN TẮC áp cho MỌI phán định, không phải mục rubric có điều kiện):** mọi phán định phải nêu rõ **ĐÃ KIỂM gì · CHƯA KIỂM gì · còn có thể sai ở đâu**. KHÔNG được phát nhãn "ĐẠT/PASS/hoàn chỉnh" như lời bảo chứng đầy đủ — chỉ được nói "đạt phần ĐÃ KIỂM [liệt kê]". "Không tìm thấy lỗi" CHỈ ghi kèm danh sách cụ thể đã soi. Phân biệt **"có giàn giáo/template"** (🟡) vs **"đã đáp ứng tiêu chí thật"** (✅) — đếm sự-có-mặt của file/khung KHÔNG phải đạt (xem `_KIEM-TOAN-DAY-DU-NGHIEN-CUU.md` §0 quy tắc 8–10). Lý tưởng: chốt kiểm nặng nên chạy thêm một lượt ĐỐI KHÁNG ngữ cảnh tách "đi tìm cái sai" trước khi bàn giao.

### B8. Luật chứng cứ lâm sàng (CLAUDE.md §6, bất biến luôn áp dụng)

- **Dây chuyền mặc định** của skill `cap-nhat-chung-cu-y-khoa`: dashboard EW → cổng liêm chính → an toàn thuốc → BỘ NĂM bằng MỘT lệnh `python3 tools/xuat_goi_cap_nhat.py <dashboard>.html --online`; lỗi an toàn ⇒ **mã thoát 3, chặn xuất**. Xong thì mở cả bộ cho bác sĩ. KHÔNG tự chạy `EBM_MASTER/tools/sync_all.py`/Antifacts (chỉ khi bác sĩ yêu cầu). Cổng `verify_dashboard.py` có 4 bản đồng bộ byte — sửa nguồn chuẩn rồi đồng bộ.
- **KHÔNG BAO GIỜ nâng `gradeLevel`** để qua cổng; `gradeLevel:'na'` ≠ «chứng cứ yếu». `apply` trên `na`/`low` hoặc chỉ dựa `Consensus` ⇒ chặn, trừ `normativeBasis` hợp lệ đủ BA điều kiện (tầng 2; **Consensus không bao giờ đủ**). Hạ một chống chỉ định/nhãn FDA xuống «cân nhắc» là GIẢM an toàn.
- **Rút bài = chuỗi 3 tầng, gộp BẤT ĐỐI XỨNG — đừng đảo:** tín hiệu DƯƠNG từ bất kỳ nguồn nào là nhận; «ok» chỉ từ nguồn đã THỰC SỰ lấy được bản ghi; không kết luận được ⇒ KHÔNG BIẾT. Agent PHẢI TRA bằng công cụ; không tra được ⇒ «chưa kiểm rút bài», TUYỆT ĐỐI không ghi «chưa bị rút». Nguồn đã rút ⇒ chặn cứng; «rút và thay» ⇒ trích đúng bản đã thay.
- Hai bản ngược nhau ⇒ chỉ ĐẶT CẠNH, không đoán bên nào đúng, không đổi `decision`. Mục `apply` chưa có bằng chứng đọc toàn văn ⇒ cổng CHẶN. «0 ứng viên» ≠ «không có chứng cứ mới».
- **Trang chặn bot/CAPTCHA:** Claude mở trang, BÁC SĨ tự bấm — Claude KHÔNG bấm, không giải CAPTCHA, không giả dạng trình duyệt.
- **EndNote:** MỘT máy mở tại một thời điểm; KHÔNG BAO GIỜ AppleScript `delete record` (xoá HẲN) hay `close document` (EndNote sập); KHÔNG sửa thẳng `sdb.eni`; `post records … as "<tên>"` vào tên nhóm ĐÃ có luôn sinh nhóm trùng ⇒ chỉ post khi chưa có. Đo AppleScript trên thư viện MỚI, không trên bản sao thư viện thật.
- **Tài khoản Scopus / Web of Science / DynaMed của bác sĩ:** `python3 tools/tra_cuu_co_tai_khoan.py` — `--phieu` câu tìm; bác sĩ TỰ đăng nhập (máy không gõ mật khẩu) rồi Export (Scopus CSV/RIS, WoS tab/plain/RIS) ⇒ `--nhap <tệp> --chu-de <watchlist>`; DynaMed: điều khoản EBSCO — AI phải được phép, TDM bị cấm ⇒ Claude KHÔNG mở/đọc trang DynaMed lẫn tệp chép; BÁC SĨ tự chép «Recent Alerts» vào tệp ⇒ `--dynamed-canh-bao <tệp>` (Python tất định tách trích dẫn → PubMed, chỉ nhận đúng MỘT PMID; đầu ra không mang chữ nào của DynaMed). Scopus (Elsevier) / WoS (Clarivate) không cho dùng nội dung với công cụ AI: Claude không mở trang, TRỪ làn Chrome khi có uỷ quyền ghi sổ đúng khoá (doctrine §2septies 2(b); `--huong-dan` in làn mở/đóng); đầu ra chỉ có metadata Crossref/PubMed. Chỉ là KHÁM PHÁ: chỉ bản ghi xác minh được (Crossref/PubMed + rút bài) mới vào `surveillance/ung-vien-ngoai-quet.jsonl` dạng CANDIDATE, chạy thử mặc định, `--ghi` mới ghi; không cào hàng loạt (điều khoản Elsevier/Clarivate/EBSCO). BH150.
- **Thêm một luật ở CỔNG thì phải DẠY AGENT cùng lúc.** Một công cụ KHÔNG ai gọi thì với dây chuyền hằng ngày nó không tồn tại.

### B9. Bài học đã thành chốt hồi quy (184 mục)

*Nguồn: tools/chot_hoi_quy_bai_hoc.py (repo gốc). Mỗi mục là một lỗi CÓ THẬT đã xảy ra; chốt kiểm hành vi trên mã sống mỗi phiên.*


| Mã | Ngày | Bài học |
|---|---|---|
| BH01 | 12/08 | Cổng không được `return` sớm che luật item |
| BH02 | 12/08 | Parser giữ nguyên giá trị có nháy kép |
| BH03 | 12/08 | Miễn trừ quy phạm từ chối Consensus |
| BH04 | 12/08 | Quy phạm không cứu nguồn tự chấm thấp |
| BH05 | 12/08 | Công cụ chung sống được trên Windows |
| BH06 | 12/08 | Không đường dẫn cứng của một máy |
| BH07 | 12/08 | Đọc secrets ngoài OneDrive (chống dữ liệu giả) |
| BH08 | 12/08 | Không gộp 'không biết' với 'có vấn đề' |
| BH09 | 13/08 | Skill sửa ở nguồn tới được nơi chạy |
| BH10 | 13/08 | Ba việc lâm sàng vẫn bị cấm tự động |
| BH11 | 13/08 | Tool skill 3 bản khớp + còn vá UTF-8 |
| BH12 | 13/08 | Quét nguồn giữ tiến độ + hiện tiến độ |
| BH13 | 13/08 | Bộ dựng Word đọc được chuỗi nối JS |
| BH14 | 13/08 | Không khuyên việc chắc chắn vô ích |
| BH15 | 13/08 | Đếm MỤC, không đếm dòng lỗi |
| BH16 | 13/08 | Hook neo thư mục dự án + báo TO khi thiếu |
| BH17 | 13/08 | Tiêu đề bộ năm nói đúng sự thật |
| BH18 | 13/08 | Giữ mọi item cùng PMID (chống báo động giả) |
| BH19 | 13/08 | Độ tươi đọc KẾT QUẢ, không chỉ nhìn mtime |
| BH20 | 14/08 | Tự khởi động cũng đọc KẾT QUẢ (vá dở dang) |
| BH21 | 14/08 | Mọi parser đều gộp chuỗi nối JS |
| BH22 | 14/08 | Không đẩy file sao lưu vào nơi chạy |
| BH23 | 14/08 | Không dashboard nào bị loại im lặng |
| BH24 | 14/08 | DOI ghi dạng URL vẫn qua Crossref |
| BH25 | 14/08 | Tách độ mạnh khuyến cáo khỏi chất lượng chứng cứ |
| BH26 | 14/08 | Neo sửa hàng loạt phải là chunk đã parse |
| BH27 | 14/08 | «Không kiểm được» phải bị tính là VẤN ĐỀ |
| BH28 | 14/08 | Không thay phán đoán ngữ nghĩa bằng độ giống từ vựng |
| BH29 | 14/08 | Mọi chốt định nghĩa đều phải được đăng ký |
| BH30 | 14/08 | Khoá gom nhóm phải định danh duy nhất |
| BH31 | 14/08 | Nguồn đã rút phải chặn được ở cổng |
| BH32 | 14/08 | Chỉ số gộp không được kết luận cho cả tập |
| BH33 | 14/08 | Kiểm rút bài phải phủ mọi kiểu định danh |
| BH34 | 14/08 | Cảnh báo phải nói đúng MỨC |
| BH35 | 14/08 | Khai chưa-biết không được tắt luật an toàn |
| BH36 | 14/08 | gradeLevel phải khai ai đã chấm |
| BH37 | 14/08 | Ứng viên phải mang độ tin cậy ngay lúc nhận |
| BH38 | 14/08 | Không lọc bỏ cái mới nhất ở khâu tìm |
| BH39 | 14/08 | Doctrine không được trôi sau cổng |
| BH40 | 14/08 | Luật toàn đội phải lan được xuống mọi agent |
| BH41 | 14/08 | Công cụ chứng cứ không được mồ côi |
| BH42 | 14/08 | Guideline không được tin theo thương hiệu |
| BH43 | 14/08 | Canary đầu-cuối phải chạy và phải bắt được |
| BH44 | 15/08 | Điều phối agent phải sạch |
| BH45 | 15/08 | Luồng theo-yêu-cầu phải thừa hưởng luồng định kỳ |
| BH46 | 15/08 | Hợp đồng item + máy trạng thái thi hành được |
| BH47 | 15/08 | Quét phải có khoá + cursor + alert |
| BH48 | 15/08 | Mã thoát tách «gói sai» khỏi «chưa xác minh» |
| BH49 | 15/08 | Toàn văn bắt buộc cho apply + rút bài theo định danh |
| BH50 | 15/08 | Ping không được đội lốt lần chạy thật |
| BH51 | 15/08 | Ledger synthetic đúng phạm vi + gọi đúng chữ ký hàm |
| BH52 | 15/08 | G0 kiểm rút bài ngay tại cửa nhận (R1C) |
| BH53 | 15/08 | elink chỉ nhận pubmed_pmc — cấm vơ bài đi-trích-dẫn |
| BH54 | 15/08 | Còi đỏ rút bài chỉ cho «rút bỏ hẳn đang trích» |
| BH55 | 15/08 | Không tool nào viết-cho-một-máy (đa nền tảng) |
| BH56 | 16/08 | Công cụ mới phải có dây gọi + chỉ mục RAG tươi |
| BH57 | 16/08 | Kỳ lịch lỡ phải nhìn thấy được (đăng ký ≠ nổ) |
| BH58 | 16/08 | Quyết định đã duyệt không bị lật ngược im lặng |
| BH59 | 16/08 | Khối DATA phải parse được như JS (chống trang trắng) |
| BH60 | 19/08 | Gói tuần phải ĐỌC TOÀN VĂN OA, không thẩm định mù từ tóm tắt |
| BH61 | 18/08 | Khoá summary sai tên phải bị bắt (chống vứt nội dung an toàn) |
| BH62 | 18/08 | Cổng tự parse chặt khối DATA (chống trang trắng lọt cổng) |
| BH63 | 20/08 | Benchmark mù — máy ẩn danh, KHÔNG tự chấm chất lượng |
| BH64 | 20/08 | Bài tổng thuật phải nằm trong vòng sống (sổ + hòm thư + độ tươi) |
| BH65 | 20/08 | Định danh guideline phải khai máy-khớp hay người-chốt |
| BH66 | 20/08 | Cổng trích dẫn KHÔNG bảo đảm đúng lâm sàng — giữ bảng 8 lớp lỗi nội dung |
| BH67 | 18/08 | array_field không gãy ở ngoặc vuông trong truy vấn |
| BH68 | 21/08 | Mã bài học phải DUY NHẤT (hai phiên thêm song song đụng số) |
| BH69 | 21/08 | Cờ TẮT plugin trùng bị app xoá phải được ghi lại (không xoá khoá) |
| BH70 | 21/08 | Bộ đồng bộ không được trỏ vào công cụ/cờ không tồn tại; Windows không bị chặn |
| BH71 | 21/08 | Lệnh gộp phủ đủ làn và DỪNG khi chốt an toàn đỏ |
| BH72 | 22/08 | Chuỗi cổng NGHIÊN CỨU cũng phải có canary đầu-cuối, như chuỗi chứng cứ |
| BH73 | 23/08 | Việt hoá phải tự phục hồi sau khi plugin cập nhật — và phải CÓ NGƯỜI GỌI |
| BH74 | 24/08 | Catalog phải đo ĐÚNG mặt đang phục vụ, quét lại trước khi kiểm, và không đè chữ bác sĩ tự viết |
| BH75 | 25/08 | Dọn .bak phải xử lý cả thư mục, không chỉ file — và dời chứ không xoá |
| BH76 | 25/08 | Độ tươi phái sinh phải đo theo NỘI DUNG, không theo mtime |
| BH77 | 26/08 | Skill đã Việt hoá không được mất khối EBM-VN-GUARD |
| BH78 | 22/08 | Sổ việc treo: fail-closed khi thiếu hạn, không tự đóng việc |
| BH79 | 22/08 | Lá cờ safety-netting không được nói hộ (R9) + R3 bắt khối thiếu |
| BH80 | 22/08 | Mọi công cụ biên dịch được trên SÀN KHAI BÁO (3.11), không chỉ 3.12 |
| BH81 | 22/08 | Khoá ngân sách skill bị app xoá phải được khôi phục («gọi skill không được») |
| BH82 | 28/08 | Bản sao git trần: «không kiểm được» là ⚪ có khai báo, không phải ✗ giả |
| BH83 | 28/08 | Hook pre-commit sống được trên bản trần mà không mất răng trên máy thật |
| BH84 | 01/09 | Hook phiên cloud đi qua git, nối skill + khôi phục ngân sách, KHÔNG đụng máy thật |
| BH85 | 01/09 | Cổng plugin không được đòi kho plugin của MÁY KHÁC (chưa cài ⇒ ⚪, thiếu skill ⇒ FAIL) |
| BH86 | 02/09 | Đọc CẢ settings.local.json — thiếu settings.json không được thành báo động đỏ giả |
| BH87 | 02/09 | Cloud cài plugin theo sổ khai qua CLI, từ chối ngoài cloud, idempotent, medsci trùng vẫn tắt |
| BH88 | 02/09 | Cửa vào nhạc trưởng mở cho lời bác sĩ thật; inventory tra CẢ HAI kho plugin |
| BH89 | 02/09 | WorkerInventory đọc CẢ lệnh (commands/) lẫn skill; hiểu tiền tố đặt tên riêng của registry |
| BH90 | 02/09 | Tự sửa chữa (tu_sua_chua) tới CLOUD qua --pham-vi-cloud, hook thật sự gọi |
| BH91 | 02/09 | dieu-phoi-lam-sang cũng dạy TỰ SINH AGENT — đối xứng với dieu-phoi-nghien-cuu, sau CA NGOÀI VÙNG PHỦ, buộc Cổng A/B |
| BH92 | 02/09 | Vòng lặp khép kín phủ CẢ HAI nhạc trưởng, sơ đồ lâm sàng riêng, nêu rõ khác biệt mật mã vs kỷ luật vận hành |
| BH93 | 02/09 | Cây lạc hậu/nông sinh ÂM TÍNH GIẢ — phủ định không phải bằng chứng; thiếu ref là CHƯA KIỂM ĐƯỢC |
| BH94 | 02/09 | Máy thiếu dữ liệu thật KHÔNG được ghi đè artifact bằng chứng (chặn đi lùi, thông chiều đi lên) |
| BH95 | 02/09 | Verdict phải khai ĐÚNG phạm vi đã chấm — 'pass' của cầu rule-based không phải 'đạt cả 2 lớp' |
| BH96 | 02/09 | Cổng B2 của ops/orchestrator phải bật --strict-sources — hai tuyến xuất bản không được lệch |
| BH97 | 02/09 | SAP RỖNG không được khoá bằng chữ ký G4 — vắng sạch mục bắt buộc là tài liệu hỏng, không phải biến thể thiết kế |
| BH98 | 02/09 | Biên nhận guardrail lâm sàng: bịa thì bị bắt, thật thì thông, không có sổ thì KHÔNG kết luận |
| BH99 | 03/09 | Module test nhập thư viện gốc hỏng phải SKIP, không được kéo sập cả lượt thu thập |
| BH100 | 03/09 | Một module thiếu không được làm MÙ cả verifier; doctrine không được khai cổng không có bộ thi hành |
| BH101 | 10/09 | Hợp đồng sổ đăng ký nguồn (sources.schema.json) phải thi hành được bằng máy, không chỉ nằm trên giấy |
| BH102 | 10/09 | Máy chấm Gold Set không được gộp hạ tầng thiếu với thất bại thật |
| BH103 | 09/09 | Chỉ thị tự bắn hook cloud (phiên ≥2 repo) phải còn nguyên trong CLAUDE.md |
| BH104 | 16/09 | Trần kiến trúc Cowork (chỉ mirror danh sách Custom Skills tài khoản) phải ghi rõ trong dong_bo_skill.py |
| BH105 | 16/09 | Worktree không được chạy mã/nguồn của mình lên nơi chạy Cowork dùng chung |
| BH106 | 16/09 | Mẫu hook `A && B // C` không được chạy lại công cụ khi B tự trả mã 1/2 = «có việc» |
| BH107 | 20/09 | MCP Consensus/Scite phải đi qua cổng dự phòng (không đường tắt), Scite chỉ xác minh |
| BH108 | 20/09 | medical-mcp chọn lọc: không cài máy chủ bên thứ ba, RxNorm/EMA fail-closed, agent gọi công cụ |
| BH109 | 20/09 | Thông báo rút bài là BẢN ĐÍNH CHÍNH: máy chỉ nhận diện câu chữ, cổng vẫn chặn tới khi bác sĩ ký đúng vân tay |
| BH110 | 20/09 | Orchestrator: tên lát cắt/gốc nối đúng tên watchlist; mã thoát phân loại theo bước; sai tên ⇒ 64 (không phải «lỗi mạng») |
| BH111 | 20/09 | Kênh cảnh báo không được im: lịch nền theo TỪNG kỳ · hòm thư đọc alerts hiện hành · câu không dấu vào đúng cửa |
| BH112 | 21/09 | Điểm khám không trả thẻ LẠC ĐỀ: đ→d, từ nguyên, từ ghép kề nhau, xung đột quyết định có cờ, miss yếu không tính là khoảng trống |
| BH113 | 21/09 | Thu nhận khi NCBI chặn: dịch thẻ PubMed→Europe PMC, PASS_DEGRADED, con trỏ đứng yên (không 0 giả, không mất cửa sổ quét) |
| BH114 | 21/09 | Bốn cổng không xanh khi CHƯA ĐO: bản lỗi HTTP-200, sổ rút bài im lặng, kiem_so_lieu hỏng/mẫu, gradeLevel máy gán |
| BH115 | 24/09 | Bản đọc nói CÙNG cổng về sổ ký rút bài: đã ký ⇒ rời dải đỏ nhưng vẫn liệt kê; chưa ký ⇒ «cần bác sĩ xem» |
| BH116 | 27/09 | Sổ nguồn data/sources.json ghi đúng định dạng git (thụt lề 2 + LF) — không viết lại cả tệp mỗi lượt đo |
| BH117 | 27/09 | Vòng quét tuần chỉ leo thang Consensus/SerpApi khi NCBI ổn, thiếu bài mạnh và có truy vấn tiếng Anh |
| BH118 | 27/09 | Làn dự phòng của vòng quét tuần mang mốc ngày như mọi làn khác (không tìm mọi năm) |
| BH119 | 27/09 | Cảm biến commit chưa đẩy nhìn MỌI nhánh cục bộ, không chỉ nhánh đang đứng |
| BH120 | 27/09 | Chu trình chứng cứ phủ cả bản ghi MỒ CÔI của sổ xác minh (không chỉ định danh trong dashboard) |
| BH121 | 27/09 | Phủ mồ côi của sổ xác minh GIỮ phán quyết rút bài đã có (sổ phải hội tụ) |
| BH122 | 27/09 | Chu trình chứng cứ không kéo 🔴 «rút bỏ hẳn» cho ca đính-chính-bị-rút bác sĩ đã ký |
| BH123 | 27/09 | Sổ xác minh nhận bằng chứng trình duyệt thật cho miền chặn kiểm tự động, đúng như cổng |
| BH124 | 27/09 | Không email cá nhân viết cứng trong mã repo công khai — email liên hệ API lấy từ cấu hình |
| BH125 | 27/09 | Dự phòng tính phí của vòng quét tuần XOAY VÒNG (tối đa 2 chủ đề/TUẦN — 29/09) và không trình lại bài đã trình |
| BH126 | 28/09 | Sổ tổng thuật là hàm thuần của bài: đường dẫn `/`, không lưu tuổi/giờ, chỉ ghi khi đổi; hòm thư tính tuổi lúc đọc |
| BH127 | 28/09 | Con trỏ xoay vòng đặt-cạnh (riêng máy, hook ghi mỗi phiên) nằm NGOÀI cây OneDrive |
| BH128 | 28/09 | Catalog thô Việt hoá tách tên theo máy, chỉ ghi khi đổi; mọi nơi đọc dùng duong_catalog_raw |
| BH129 | 28/09 | Làn Git của lệnh gộp thử lại fetch tối đa 3 lần — mạng chập chờn một nhịp không thành 🟡 giả |
| BH130 | 28/09 | SKILL tác vụ lịch không neo đường dẫn một máy/`/tmp`; khai rõ đa nền hay chỉ-Mac (bash) |
| BH131 | 28/09 | Gói tuần đọc MÃ kết quả tái kiểm rút bài kho (dòng cuối, 🔴 lên đầu, ⚪ khi không đo được) |
| BH132 | 29/09 | Bản chạy tác vụ lịch theo nguồn git: tụt hậu thì tự chép, sửa riêng/chưa tạo thì chỉ nhắc |
| BH133 | 30/09 | Chốt an toàn soi bản sao xung đột TRONG .git (ref ma giữ commit ⇒ 🔴) + bản lặp «-N»/máy kia; tệp ĐÃ cách ly chỉ liệt kê; ngày sau tên máy không phải số lặp |
| BH134 | 30/09 | Cảm biến CI đường gh: lỗi kết nối thì thử lại, gh hỏng thì lùi API, không đọc chữ lỗi thành tên nhánh |
| BH135 | 30/09 | Kiểm nguồn thật đo mạng HAI tầng: «phân giải được» ≠ «tới được»; DNS của máy hỏng thì chỉ đúng chỗ |
| BH136 | 30/09 | Bộ quét: báo cáo tới nơi rồi mới tiến con trỏ/ghi «đã trình»; ngày công bố kiểu số không làm sập lượt |
| BH137 | 30/09 | Sổ nguồn phủ mọi module nguồn của engine; tuyên bố độ phủ không gộp nguồn gọi-theo-yêu-cầu vào «giám sát tự động», in tên từng làn nhập tay và mọi khoảng trống đã khai |
| BH138 | 30/09 | Trạm web hội: quét lại được thì nhãn về active; 0 tiêu đề không tính là thành công, không ghi đè state |
| BH139 | 30/09 | `.mcp.json` khởi chạy pubmed-search không phụ thuộc thư mục chạy: phiên mở dưới repo lồng vẫn tìm đúng lớp bọc cạnh .mcp.json |
| BH140 | 30/09 | Sổ nguồn trên bản sao trần: engine vắng là ⚪ không đo được (không BROKEN), không ghi sổ; thiếu THẬT vẫn đỏ |
| BH141 | 01/10 | Catalog router: máy thiếu plugin mà sổ khai nói KHÔNG cần ⇒ giữ catalog đã commit, mã 0 (không báo động giả ở hook); thiếu plugin được khai là cần / vắng sổ khai / máy khác ⇒ vẫn fail-closed |
| BH142 | 01/10 | Chốt BH47 và canary đầu–cuối thử khoá TẠM, không giành/xoá khoá quét THẬT chung qua OneDrive (đỏ giả + nhả mất khoá lượt quét đang chạy) |
| BH143 | 01/10 | Bộ nhớ Claude của repo y khoa có mirror RIÊNG (memory-sync/medical-ebm-automation/): không trộn hai MEMORY.md, không bắt nhầm worktree tạm, dò cho gốc không chọn thư mục repo y khoa, hai dự án chung thư mục ⇒ từ chối |
| BH145 | 01/10 | Nguồn hỏng NHIỀU lượt live liền (≥3 lượt, ≥7 ngày) phải lộ lên hòm việc dù lượt PASS (ca NEJM 07→29/09); không đo được ≠ không có |
| BH146 | 02/10 | Lớp bọc MCP pubmed-search trên Windows chạy máy chủ như tiến trình CON (stdio kế thừa, chờ, trả đúng mã thoát) — `os.exec*` Windows không thay tiến trình, MCP «Connection closed» chập chờn; POSIX giữ os.execvpe |
| BH147 | 02/10 | Hook chốt hồi quy ĐỌC kết quả chạy nền (chot_hoi_quy_nen.py), không chạy trọn bộ chốt 46–55 s dưới timeout 30 s; chưa đo/cũ/lỗi ⇒ 🟡 CHƯA ĐO ĐƯỢC, chỉ xanh THẬT còn mới mới im lặng |
| BH148 | 02/10 | Chu trình chứng cứ ĐO SẢN LƯỢNG truy vấn giám sát (không chỉ đo khai báo): chủ đề ≤3 bản ghi/90 ngày ⇒ «có thể mù»; lỗi mạng ⇒ KHÔNG ĐO ĐƯỢC chứ không phải ổn; đề xuất không được bỏ/đổi tầng bắt-cái-mới |
| BH149 | 02/10 | Canh đĩa + log OneDrive (vòng lặp log tái diễn lần 3: 24 GB/24.796 tệp/54 tệp mỗi phút): đo thật, ĐỎ đúng ca 02/10, KHÔNG ĐO ĐƯỢC ≠ ổn, chỉ đo không xoá, hook có gọi |
| BH150 | 02/10 | Làn trình duyệt có người: FDA 401 là mã chặn bot; máy mở trang, bác sĩ tự xác nhận, máy ghi bằng chứng; lô không dừng vì chặn bot; Scopus/WoS/DynaMed chỉ thành ứng viên khi xác minh được |
| BH151 | 02/10 | Cửa vào nhận câu mô tả ca TỰ NHIÊN (xưng hô/trẻ em/thai phụ + tuổi, «đang dùng» thuốc) và biến cố cấp cứu (ngừng tim, hồi sức, co giật…) thắng cue đề tài; mô tả quần thể giữ nguyên |
| BH152 | 02/10 | Toàn văn bài KHÔNG OA qua trình duyệt có bác sĩ: tiêu đề trang chặn tiếng Việt/Anh bị từ chối; hồ sơ trích xuất có cấu trúc chỉ vào kho khi xác minh được; gói tuần nhận bản đọc |
| BH153 | 03/10 | Phép đo không làm bẩn cây git: gương cloud và sổ nguồn chỉ ghi khi có thay đổi THẬT (số ngày tự trôi không tính; số đếm thật vẫn tính); dấu thăm sống ra state/ |
| BH154 | 03/10 | Hòm việc một cửa lúc mở phiên (≤ 12 dòng, việc bác sĩ trước); PR chờ gộp được đếm (gh lỗi ⇒ ⚪); quyết định thẻ tuần ghi đúng lời bác sĩ, không đoán |
| BH155 | 03/10 | Chốt bí mật trước commit không mù: tên tệp tiếng Việt, tiền tố diff của người dùng, dòng «++ », \r giữa dòng — khối khoá vẫn bị chặn |
| BH156 | 04/10 | Cặp PMID–DOI của cùng một mục phải trỏ CÙNG một bài (strict chặn lệch; PubMed thiếu DOI ⇒ «chưa so được», không xanh); bộ rút XML lấy DOI chính bài, không lấy DOI trong danh mục tham khảo |
| BH157 | 04/10 | Tầng thứ bậc trống (0 tổng quan, guideline+SR+RCT ≤ 1/90 ngày) không bị tầng «mới vào PubMed» che: 🟠 thu_bac_trong, không đổi mã thoát, chu trình nêu việc |
| BH158 | 04/10 | Phiên uỷ quyền Chrome lưu bản sao: chỉ mở bằng lời bác sĩ, không bao giờ DynaMed/Scopus/WoS, hết ngày tự đóng, trần/nhịp mỗi miền, chặn giao diện tài khoản/tệp lạ, nhãn KHÔNG phải OA |
| BH159 | 04/10 | Phạm vi phiên uỷ quyền Chrome tính LÚC KIỂM (uỷ quyền thêm/rút giữa phiên có hiệu lực ngay); J Rheumatol vào bảng «cam»; doctrine so đủ tên NXB |
| BH160 | 04/10 | Tầng 2 Unpaywall: chỉ LƯU TỰ ĐỘNG bản có giấy phép mở; loại trang giới thiệu kho lưu trữ; sổ phủ đếm mọi loại toàn văn |
| BH161 | 04/10 | BẢO ĐẢM đọc toàn văn: cổng chặn mục apply chưa đọc (bánh cóc + sổ nợ có hạn); chuỗi theo chủ đề có bước TV (gom hợp lệ → đọc sâu → phiếu làn trình duyệt) |
| BH162 | 04/10 | Đối chiếu skill tài khoản ↔ repo phải so skill nguồn «plugin» của bác sĩ (bộ lọc «custom» từng che 20 skill cũ) |
| BH163 | 04/10 | Skill tài khoản claude.ai: so CẢ tệp phụ (không chỉ SKILL.md), đóng gói ZIP đúng cấu trúc tải lên (gốc <tên>/, name = tên thư mục) và hòm việc nhắc khi tài khoản cũ |
| BH164 | 15/10 | Cổng toàn văn đọc CẤU TRÚC ĐỀ MỤC: ngưỡng tính trên thân bài (bỏ References/hậu bài); đề mục tường phí xét trước ngưỡng 6000 trừ khi thân bài tự chứng minh toàn văn; IMRaD đồng nghĩa (Background · Interpretation) chỉ ngoài tóm tắt; hai bản cổng (gom · BH161) cùng kết luận |
| BH165 | 19/10 | Bước ⑧ EndNote đếm lại thư viện sau lệnh nhập (nhập im lặng ⇒ NHẬP HỤT, mã 2, dọn PDF mồ côi); build_library/make_derivatives ghi CẠNH dashboard, không theo thư mục đang đứng |
| BH166 | 19/10 | Nút bấm đúp .command mang bit thực thi TRONG INDEX (core.fileMode=false nuốt chmod +x); pre-commit chặn tệp .command 100644 |
| BH167 | 21/10 | Nhóm EndNote đo THEO group_id trên bản sao sdb.eni (AppleScript gọi theo tên trả HỢP nhóm trùng tên ⇒ «1 nhóm 9 bài»); ghi vào tên đang có ≥2 nhóm bị từ chối |
| BH168 | 23/10 | Skill tài khoản: gương cục bộ (~/.claude/skills/synced, dừng 02/10) cũ hơn ZIP cùng nội dung ⇒ ⚪ không đo được thay vì «21 skill CŨ» đỏ giả; repo đổi sau đóng gói vẫn «cập nhật» |
| BH169 | 24/10 | Khoá ghi EndNote theo PHẠM VI một thao tác: máy chủ MCP endnote-ebm (sống cả phiên) nhả khoá khi mỗi lời gọi công cụ trả về (cả khi lỗi), trên CÙNG bản mô-đun khoá với EndNoteMac; lệnh ghi tiếp làm mới luc_epoch (khoá cũ chặn bộ năm bước ⑧ tới 15 phút) |
| BH170 | 24/10 | EndNote: post vào nhóm ĐÃ có LUÔN sinh nhóm mới cùng tên (đo lại trên bản sao, kể cả nhóm vừa tạo cùng phiên) ⇒ EndNoteMac.dang_vao_nhom đo sdb.eni theo group_id trước khi post (đã có/không đo được ⇒ không post); bước ⑧ đưa bài thiếu vào hàng chờ cho bác sĩ kéo tay |
| BH171 | 27/10 | Canh mạng + VPN (Kaspersky VPN rớt ⇒ «No network route» 1 giờ 50 phút tới khi khởi động lại): nhắc ở phút 2, tự nối lại VPN ≤ 2 lần, VPN tắt có mạng chỉ nhắc, không đo được ≠ ổn, state ngoài OneDrive, hook có gọi |
| BH172 | 28/10 | Một cửa vào cho câu hỏi CHỦ ĐỀ chứng cứ («tiếp cận … toàn diện dựa trên chứng cứ mới nhất» từng rẽ sang skill tổng thuật / trả lời từ trí nhớ): router + hook UserPromptSubmit nhắc + mô tả skill 80 ký tự + cổng --dashboard của xuat_tong_thuat |
| BH173 | 28/10 | Quyền lượt lịch khai ĐÚNG LỆNH (gói tuần W44 mất vì lượt lịch không ai bấm «cho phép» bị cắt mà vẫn «succeeded»): mọi lệnh SKILL.md tác vụ lịch phải có trong sync/quyen-lich-nen.json, không khai lệnh ghi quyết định, --ap-dung chỉ thêm + sao lưu, giác quan báo trước kỳ |
| BH174 | 30/10 | Trần watchlist không giết lượt quét (53 chủ đề từng vượt trần 50 ⇒ gói tuần chết, 0 alert, `--topic` chết theo, orchestrator chẩn đoán sai): watchlist thật qua được bộ quét, trần chỉ áp lượt toàn danh sách, vượt trần có alert, nhịp khoá cho lượt quá 30 phút, công cụ đồng bộ qua được bản đích tụt hậu |
| BH175 | 02/11 | Tầng 2 Unpaywall KIỂM ĐỊNH DANH trước khi lưu (PDF bài JMIR khác vào kho thành toàn văn của PMID 38099896, tải lại mỗi lượt bộ năm): PDF/HTML/JATS qua cùng luật khop_dinh_danh của bước ⑨, URL sai bài vào sổ có hạn, lượt sau không tải lại |
| BH176 | 03/11 | Rà định danh tệp toàn văn ĐÃ có trong kho (cổng BH175 chỉ gác tệp mới; 39186635 và 42701440 là PDF bài khác vẫn tính «đã đọc» và gắn EndNote): mọi PDF qua cùng cổng BH175 với định danh từ PubMed/Europe PMC/Crossref, lỗi mạng không thành khớp, cách ly chỉ dời tệp đã duyệt |
| BH177 | 03/11 | Giao dịch ghi EndNote TREO (sdb.nal mở ~22 giờ, cuộn lại khi EndNote khởi động lại): giác quan 🔴 theo tuổi giao dịch, khoá ghi từ chối ghi tiếp, sao lưu giữa giao dịch chép kèm nhật ký rồi cuộn về trạng thái đã commit |
| BH178 | 03/11 | Bộ lọc loại thiết kế của bộ quét nhận «Consensus Statement» (DESIGN thiếu loại đồng thuận hiện hành của PubMed ⇒ 792 bản ghi/36 tháng trên 58 chủ đề bị tầng guideline loại im lặng; đường dự phòng Europe PMC cùng lỗ) |
| BH179 | 17/11 | Vá ở nguồn tới được bản CHẠY của MỌI tool dây chuyền (PR #402 gộp mà `EBM-Dashboards/tools/check_topic_relevance.py` kẹt bản cũ ⇒ cổng kiểm lạc chủ đề trơ; BH11 đỏ mà chỉ surveillance_scan có đường tự vá): công cụ đồng bộ tự dò mọi tool, luật (c) theo đúng tệp, giữ dòng riêng, phạm vi trùng BH11, tu_sua_chua gọi --ap-dung |
| BH180 | 17/11 | Gọi API Claude không cắt cụt, không nuốt, không đo sai (cổng kiểm lạc chủ đề max_tokens=2000 ⇒ dashboard 83 mục cụt ở 2000/2000, JSON hỏng quy về «skipped» nên hòm việc im lặng, «uncertain» bị nuốt; CAFÉ-S max_tokens=1500, thiếu agent thì đo model trần): max ≥ 16000 + effort, cụt ⇒ error, báo mục không chắc, ca cụt là ⚪ |
| BH181 | 17/11 | Kiểm thử không chạm khoá và nhật ký API THẬT (test chạy xuat_goi --online ⇒ tiến trình con đọc kho khoá thật, ghi đè nhật ký sức khoẻ thật; mẫu có mục là gọi API thật mỗi lượt CI): dưới pytest từ chối, EBM_KIEM_API_THAT=1 mới mở |
| BH182 | 17/11 | Cổng thấy MỌI mục — chặn mục viết khoá có nháy (VKDT_TamThanKinh ITEM-63…68 kiểu {"id": …} vô hình với cổng, quét chủ đề, hub; cổng PASS 12 ngày): luật 2b chặn cứng, kho không còn mục khoá nháy |
| BH183 | 19/11 | Word hồ sơ dựng bằng md_sang_docx_times đúng chuẩn trình bày (4 bản Word G1 BTM ra bảng 12pt — đỏ ở G1/G10) và chèn được hình/biểu đồ của chương dự kiến kết quả: exports/ ⇒ bảng 11pt; ảnh thật; tên căn giữa |
| BH184 | 19/11 | Bản thảo nộp tạp chí không mang nhãn/ghi chú máy (gói YDTH175 BTM chèn «[BẢN NHÁP AI]» vào bản thảo, thư, cam kết) và số trang do Word đếm (đếm tay ghi «chưa đo», Word 15/10 trang) |
| BH185 | 29/11 | Giác quan CI canh MỌI workflow có run trên nhánh mặc định (viết cứng 1 workflow/repo ⇒ giả lập 30 kịch bản đỏ 5 đêm 25→29/11, giám sát tuần đỏ 23/11, hòm việc im lặng): tự dò .github/workflows, timed_out/startup_failure là đỏ |

## Phần C — Việc còn mở (đo 01/12/2026)

Việc thuộc thẩm quyền bác sĩ (danh mục TQ):

- C1a: duyệt lại công thức biến phái sinh PhieuHopLe (thống kê viên/PI) — chốt NTD-11 và ô đỏ duy nhất của ma trận đề cương.
- C1a và BTM: ký các cổng cứng (G2 hồ sơ Hội đồng Đạo đức; G4 kế hoạch phân tích) khi gói ký sẵn sàng.
- Kiểm nội dung trích dẫn A12 và phản biện máy đề cương của hai đề tài đã cũ: chạy lại cần gọi Claude API (có phí) — chờ bác sĩ duyệt chi phí.

Việc của hệ (đang làm):

- Đợt 2b ma trận 8 nguyên tắc (22 phép đo mới, kiểm đột biến 14/14) — đang chạy bộ kiểm thử đầy đủ trước khi mở PR.
- Đợt 2c: phép đo cho ô chỉ có «không áp dụng».
- Sửa chốt BH154 (hòm việc nêu PR xếp chồng).

*Cần bác sĩ kiểm chứng.*
