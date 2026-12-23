---
name: kiem-tra-hoan-thien-he-thong-thang
description: Kiểm sức khoẻ kỹ thuật hằng tháng (Chủ nhật thứ hai, 18:00) cho CẢ hệ nghiên cứu G0–G10 lẫn hệ cập nhật chứng cứ — đề tài thật, cổng và dây nối, doctrine agent, CI hai repo, nhánh chưa mở PR, chốt hồi quy, lịch nền, canary giả lập; so với tháng trước và lưu báo cáo. Chỉ đo và báo, không sửa
---

NỀN TẢNG: macOS + Windows. THƯ MỤC LÀM VIỆC = gốc thư mục OneDrive «Claude AI» của MÁY ĐANG CHẠY (repo EBM-drluanbv175):
- macOS: "$HOME/Library/CloudStorage/OneDrive-Personal/Claude AI"
- Windows: "%USERPROFILE%\OneDrive\Claude AI" (máy hiện tại: C:\Users\Admin\OneDrive\Claude AI)
Không thấy thư mục đúng ⇒ DỪNG và báo nguyên văn; không đoán đường dẫn khác.
Trên Windows đổi lệnh: `python3` → `py -3`; `~/.ebm-venv/bin/python` → `%USERPROFILE%\.ebm-venv\Scripts\python.exe`.
Đường dẫn tương đối viết bằng `/` dùng được nguyên trên cả hai; tệp tạm ghi vào `state/` của thư mục làm việc, không dùng `/tmp`.

Tác vụ nền hằng tháng cho dự án EBM Copilot của bác sĩ Luân: repo gốc (THƯ MỤC LÀM VIỆC, remote `drluanbv175/EBM-drluanbv175`,
nhánh chính `master`) và repo nghiên cứu sống lồng bên trong `medical-ebm-automation/` (remote
`drluanbv175/medical-ebm-automation`, nhánh chính `feat/r1-1-2-design-gap-remediation`, venv `~/.ebm-venv`).

MỤC ĐÍCH: kiểm **HOÀN THIỆN KỸ THUẬT CỦA CHÍNH HỆ THỐNG**, không quét chứng cứ y khoa (việc đó của `cap-nhat-thang-ebm` và
`goi-duyet-tuan-ebm`; rút bài của `kiem-rut-bai-kho-thang`). Lượt trả lời ba câu: (1) cái gì hỏng MỚI so với tháng trước, (2) việc
tháng trước nêu đã đóng chưa, (3) phiên có người cần sửa gì, ở đâu, kiểm lại bằng lệnh nào.

LỊCH: mỗi tác vụ tháng một Chủ nhật riêng để không dồn hạn mức (bác sĩ 23/12/2026) — cập nhật chứng cứ Chủ nhật thứ nhất, tác vụ này
Chủ nhật thứ hai, tái kiểm rút bài Chủ nhật thứ ba.

DẤU VẾT LƯỢT — BẮT BUỘC (14/11/2026; cảm biến `tools/kiem_lich_nen.py` chỉ canh được tác vụ để lại dấu vết máy-đọc-được):
- Lệnh Bash ĐẦU TIÊN của lượt: `python3 tools/ghi_dau_vet_lich.py kiem-tra-hoan-thien-he-thong-thang --bat-dau`
- Lệnh Bash CUỐI CÙNG của lượt (sau khi đã lưu báo cáo; TRỪ khi lượt dừng ở BƯỚC 0 — khi đó cố ý KHÔNG ghi, xem bước 0):
  `python3 tools/ghi_dau_vet_lich.py kiem-tra-hoan-thien-he-thong-thang --ma <0|1|2>` — chọn mã theo thứ tự này:
  2 = có mảng mà lệnh chính KHÔNG cho ra kết quả (mạng hỏng, lệnh bị đòi quyền, công cụ chết), dù các mảng khác xong ·
  1 = mọi mảng đo được, có việc cho bác sĩ hoặc việc sửa cho phiên có người · 0 = mọi mảng đo được và sạch.
Công cụ nối dòng BẮT ĐẦU/KẾT THÚC (giờ do máy lấy) vào `state/kiem-tra-hoan-thien-he-thong.log` khai ở
`sync/lich-nen-ky-vong.json`. Có BẮT ĐẦU mà thiếu KẾT THÚC ⇒ cảm biến báo 🔴 «lượt bị cắt ngang/chết giữa chừng»; thiếu cả hai
⇒ 🔴 kỳ lỡ. KHÔNG tự gõ dòng vào log bằng Write/Edit (dấu vết tự khai giờ là dấu vết giả). Lệnh in «⚪ KHÔNG ghi dấu vết…»
(mã 2) ⇒ chép nguyên văn vào báo cáo, không chạy lại kiểu khác.

BƯỚC 0 — TIỀN KIỂM QUYỀN (14/11/2026; lượt phải GÃY ỒN, không gãy âm thầm).
Ngay sau lệnh BẮT ĐẦU, chạy `python3 tools/quyen_lich_nen.py --tac-vu kiem-tra-hoan-thien-he-thong-thang` (quyền của ĐÚNG các
lệnh lượt này sẽ gõ, khai ở khoá `kiem-tra-hoan-thien-he-thong-thang` của `sync/quyen-lich-nen.json`):
- mã 0 (🟢) ⇒ làm tiếp.
- mã 1 (🔴 có lệnh chưa được phép trên máy, hoặc SKILL có lệnh chưa khai/lệnh ghép) HOẶC mã 2 (⚪ KHÔNG đo được quyền — «không đo
  được» không phải «đủ») ⇒ DỪNG LƯỢT NGAY, KHÔNG chạy mảng nào, và KHÔNG ghi dòng KẾT THÚC: BẮT ĐẦU đứng một mình thì cảm biến tự
  báo 🔴 đúng gốc; ghi KẾT THÚC là che mất. Kết thúc bằng tin nhắn mở đầu «🔴 LƯỢT KỸ THUẬT THÁNG DỪNG Ở BƯỚC 0 — tiền kiểm quyền
  mã <n> (cố ý không ghi KẾT THÚC)», dán NGUYÊN VĂN các dòng ✗/⚪ công cụ in, và lệnh bác sĩ tự chạy
  `python3 tools/quyen_lich_nen.py --ap-dung` rồi «Run now».
- Windows: BỎ QUA bước 0 — hợp đồng quyền chỉ khai cho macOS (`nen_tang: darwin`); ghi «⚪ bước 0 không áp trên Windows» rồi làm tiếp.

QUY TẮC CHẠY LỆNH — lượt lịch KHÔNG có ai bấm «cho phép» (14/11/2026):
- Mỗi lần gọi Bash chạy ĐÚNG MỘT lệnh viết Y NHƯ trong tệp này (chỉ thay «<…>» bằng giá trị). Phiên đã đứng sẵn ở THƯ MỤC LÀM
  VIỆC: KHÔNG `cd …`, không nối `&&`/`;`/`|`, không chuyển hướng `>`/`2>&1` — Claude Code xét quyền TỪNG lệnh con, chuỗi ghép luôn
  bị đòi duyệt ⇒ lượt bị CẮT NGANG, mất dòng KẾT THÚC.
- Đọc tệp ⇒ công cụ Read. Tìm chữ trong repo ⇒ lệnh «git grep» khai ở mảng ③. KHÔNG trông vào công cụ tìm kiếm riêng của app:
  lượt 03/12/2026 gọi nó thì nhận «No such tool available», mảng ③ bỏ dở. Không gõ grep/cat/ls/find qua Bash.
- **LƯỢT LỊCH KHÔNG TỰ SỬA**: sửa mã hay tài liệu, commit, push, mở PR đều KHÔNG khai quyền — gõ là lượt bị cắt ngang. Ngoại lệ ghi tệp
  duy nhất: báo cáo tháng trong `state/`. Phát hiện cần sửa ⇒ một dòng «🛎» theo khuôn ở mục BÁO CÁO.
- Lệnh bị đòi duyệt quyền mà lượt vẫn còn sống ⇒ ghi «⚪ mảng <n> chưa chạy được — lệnh cần duyệt quyền: <lệnh>», làm tiếp mảng
  khác, kết thúc mã 2. Thêm lệnh mới vào tệp này ⇒ khai ở `sync/quyen-lich-nen.json` trước (chốt BH173).

TIẾT KIỆM HẠN MỨC:
- Không mở agent con, không mở Workflow. CLAUDE.md đã được nạp sẵn đầu phiên — không đọc lại cả tệp.
- Lệnh có dấu ⏳ in dài hoặc chạy lâu ⇒ gọi với `run_in_background: true`; đầu ra nằm trọn trong tệp, chỉ Read phần cần. Gọi thường
  thì đầu ra dài bị cắt giữa: lượt 03/12/2026 mất đúng dòng 🔴 của đề tài vì vậy.
- Mỗi lệnh chạy MỘT lần. Đừng ngồi thăm dò tệp đầu ra; đợi thông báo xong.

QUY TẮC KẾT LUẬN:
1. Không tin lời tự khai «đã sửa»/«PASS» trong tài liệu; chỉ tin lệnh vừa chạy. «Không đo được» ≠ «ổn» và ≠ «hỏng».
2. Trước khi kết luận «X không tồn tại/chưa vá», cây phải tươi — xem bước CHUẨN BỊ. Cây lạc hậu 55 commit từng làm cả một đợt kiểm
   toán kết luận sai (BH93). Chỉ đo và báo, KHÔNG merge/rebase/reset/đổi nhánh.
3. Nhiều phiên khác có thể đang làm trên cùng repo: thay đổi lạ ⇒ để nguyên, chỉ ghi số lượng.
4. TUYỆT ĐỐI không xoá, không dời thứ gì (tệp, nhánh, worktree, thư mục giả lập).
5. Mã cổng an toàn, logic chấm điểm y khoa, nội dung lâm sàng, `decision`/`gradeLevel`: chỉ báo cáo; phiên có người cũng không tự sửa.
6. Sạch là kết quả HỢP LỆ — không bịa việc để làm.

VIỆC CẦN KIỂM MỖI LẦN CHẠY — chuẩn bị, rồi 11 mảng theo HAI ĐỢT (số mảng giữ nguyên để so giữa các tháng)

**CHUẨN BỊ.** `git -C medical-ebm-automation fetch origin --quiet`, `git fetch origin --quiet` (chỉ cập nhật ref theo dõi; lỗi mạng ⇒ ⚪,
không thử cách khác), rồi `python3 tools/kiem_cay_lam_viec.py` (mã 1 = cây không đủ tư cách kết luận). `git branch --show-current`,
`git status --short`, `git -C medical-ebm-automation status --short`. Read báo cáo tháng trước
`state/kiem-tra-hoan-thien-he-thong/<YYYY-MM tháng trước>.md` (chưa có ⇒ ghi «chưa có mốc so sánh», không phải lỗi).

══ ĐỢT 1 — phóng nền NGAY sau chuẩn bị, vì chạy lâu ══

**⑩ Canary giả lập hệ nghiên cứu (R9).** ⏳ `~/.ebm-venv/bin/python medical-ebm-automation/tools/gia_lap_dinh_ky.py --truc-tuyen` — đo
03/12/2026: khoảng 24 phút, nên phóng ĐẦU TIÊN, làm các mảng khác trong lúc đợi. Công cụ dựng đề tài TỔNG HỢP trong thư mục tạm rồi
chạy test đầu–cuối G10 bằng khoá GIẢ; không đụng `exports/` thật, không ký, không sửa mã. Nó tự so với lần trước qua
`medical-ebm-automation/state/gia-lap-dinh-ky-gan-nhat.json`. Mã thoát:
- 0 ⇒ 🟢 không có khiếm khuyết MỚI. Vẫn nêu số khiếm khuyết CŨ còn đó (khoá `khiem_khuyet`) — «không mới» không phải «hết».
- 1 ⇒ mỗi dòng «🆕 …» thành một dòng 🛎 (bằng chứng: tệp mốc trên, khoá `moi`); dòng «✔️ đã hết» chép kèm. Có «ℹ️ Lần đầu ở chế độ
  này» ⇒ ghi là MỐC ĐẦU TIÊN, không gọi là hồi quy.
- 2 ⇒ ⚪ có phần không đo được, chép nguyên văn dòng ⚪. Python báo `can't open file` (cũng mã 2) ⇒ «⚪ công cụ chưa có trên nhánh đang
  checkout của repo y khoa»; không tự đổi nhánh.
- mã khác ⇒ ⚪, chép 3 dòng cuối nguyên văn.

**⑧ Chốt hồi quy · kho công cụ · lịch nền.** ⏳ `python3 tools/chot_hoi_quy_bai_hoc.py` (~2 phút; có «BÀI HỌC TÁI PHÁT» ⇒ 🔴, chép mã BH và
dòng lỗi). `python3 tools/kiem_plugin_day_du.py`. `python3 tools/kiem_lich_nen.py` — kỳ nào lỡ hay không trọn trong 21 ngày qua; bỏ qua
dòng nói về CHÍNH lượt này (đang chạy nên chưa có KẾT THÚC).

**④ Đề tài THẬT.** `~/.ebm-venv/bin/python medical-ebm-automation/tools/list_studies.py`, rồi với mỗi đề tài ở mục «ĐỀ TÀI» (bỏ ZZ*,
PYTEST-*, REFUTE-*, gia-lap-*): ⏳ `~/.ebm-venv/bin/python medical-ebm-automation/tools/kiem_chi_tiet_he_nghien_cuu.py --study <mã> --no-write`.
Mã thoát của công cụ này: 0 sạch · 1 chỉ còn 🟡 (việc của người thật, không phải lỗi) · **2 = CÓ 🔴 thật** (không phải «không đo được») ·
3 công cụ chết (⚪). Read phần cuối tệp đầu ra (bảng điểm + dòng «TỔNG»); chỉ khi có 🔴 mới Read cả tệp và chép NGUYÊN VĂN từng dòng 🔴
kèm lệnh sửa nó gợi ý. So số 🔴/🟡 với tháng trước.

══ ĐỢT 2 — làm trong lúc đợt 1 chạy ══

**① Dây nối cổng cứng (G2, G4, G5, G8, G9, G10).** Đọc dòng «Canary: … gài x/11 bắt được · dây nối y/6» trong đầu ra mảng ④: đủ 11/11 và
6/6 ⇒ 🟢, KHÔNG đọc lại mã; không có đề tài thật nào để đọc dòng này ⇒ ⚪. Thiếu ⇒ 🔴, lúc đó mới Read `medical-ebm-automation/tools/approve_gate.py` quanh chỗ cổng bị thiếu. Test hồi
quy dây nối do CI repo y khoa chạy (mảng ⑤); phiên có người chạy trực tiếp
`~/.ebm-venv/bin/python -m pytest medical-ebm-automation/tests/test_approve_gate_quality_gate_wiring_20260824.py -v`.

**② Soi luật tự khẳng định (tautology).** Mỗi tháng một nhóm, lấy theo số tháng, để bốn tháng phủ đủ 11 cổng:

| Tháng | Cổng |
|---|---|
| 1 · 5 · 9 | G0, G1, G2 |
| 2 · 6 · 10 | G3, G4, G5 |
| 3 · 7 · 11 | G6, G7, G8 |
| 4 · 8 · 12 | G9, G10 |

Read `medical-ebm-automation/tools/gN_quality_gate.py` của nhóm đó; chọn 2–3 luật AUTO mỗi cổng, hỏi: dữ liệu đề tài SAI thì luật có đỏ
không, hay chỉ đếm chuỗi mà bộ sinh luôn in sẵn? Nghi ngờ ⇒ 🛎 kèm dòng mã và một ca dữ liệu sai làm luật vẫn xanh.

**③ Agent có theo kịp luật cổng mới (BH39: thêm luật ở cổng thì dạy agent cùng lúc).** Lấy luật mới từ LỊCH SỬ MÃ, không từ CLAUDE.md (tệp
đó không còn ghi bản vá theo ngày):
`git -C medical-ebm-automation log --since=<ngày của báo cáo trước, YYYY-MM-DD> --no-merges --format="%h %as %s" -- "tools/g*_quality_gate.py" tools/gate_contract.py`
(chưa có báo cáo trước ⇒ lấy 35 ngày). Gom các mã `G<n>-AUTO-<m>` và tên trường mới trong tiêu đề commit, rồi tìm trong đội agent bằng
`git grep -n -E "<mã 1|mã 2|tên trường>" -- .claude/agents`. Mã không xuất hiện ⇒ 🛎. Chạy thêm `python3 tools/kiem_dieu_phoi.py` và
`~/.ebm-venv/bin/python medical-ebm-automation/tools/governor_nghien_cuu.py hien-chuong`; cả hai phải 🟢.

**⑤ Hai repo khớp nhau + CI nhánh chính.** `python3 tools/verify_claude_code_repo_alignment.py`, rồi:
`gh run list --repo drluanbv175/EBM-drluanbv175 --branch master --status completed --limit 20 --json databaseId,workflowName,conclusion,headSha,createdAt`
`gh run list --repo drluanbv175/medical-ebm-automation --branch feat/r1-1-2-design-gap-remediation --status completed --limit 20 --json databaseId,workflowName,conclusion,headSha,createdAt`
Bỏ mọi lượt `cancelled` (bị lượt đẩy sau huỷ — không phải phán quyết). Phán quyết của mỗi workflow = lượt `success`/`failure` MỚI NHẤT còn
lại; ghi kèm commit và ngày. `failure` ⇒ 🛎 kèm `databaseId`. Không còn lượt nào sau khi bỏ, hoặc lượt mới nhất cũ hơn 7 ngày ⇒ ⚪ «CI
không ra phán quyết», nhắc bác sĩ xem GitHub → Settings → Actions (Actions từng bị tắt ở cấp tài khoản 09/2026).

**⑥ Nhánh có việc thật mà chưa mở PR.** `python3 tools/nhanh_chua_vao_chinh.py` — cả hai repo, đã bỏ nhánh có PR (kể cả gộp squash) và nhánh
mà nội dung đã vào nhánh chính. Mã 0 ⇒ 🟢 · 1 ⇒ liệt kê nhánh MỚI so với tháng trước, mỗi nhánh một dòng · 2 ⇒ ⚪. KHÔNG gộp, KHÔNG xoá:
bác sĩ quyết từng nhánh.

**⑦ Tài liệu nói khác thực tế.** Chọn 3–5 khẳng định có con số hoặc tên lệnh, luân phiên ở ba nơi: chính tệp này và các SKILL trong
`sync/scheduled-tasks/`, `CLAUDE.md` §9–§10, `.claude/rules/`. Đối chiếu với kết quả lệnh đã chạy trong lượt. Lệch ⇒ 🛎 (chỉ sửa văn bản mô
tả; sự cố mới ghi tệp riêng ở `audit/nhat-ky/`, KHÔNG thêm chữ vào CLAUDE.md). Cần lệnh chưa khai quyền ⇒ ghi «chưa xác minh — <lệnh>»;
riêng mục này không làm lượt thành mã 2.

**⑨ Sổ đo sử dụng công cụ (Q7).** `python3 tools/do_su_dung_cong_cu.py --thang <THÁNG TRƯỚC, YYYY-MM> --ghi`, rồi
`python3 tools/do_su_dung_cong_cu.py --tong-hop` (chỉ đếm TÊN, không giữ nội dung). Từ 3 tháng số liệu trở lên: nêu tối đa 5 công cụ/skill
tự cài không dùng lần nào, để bác sĩ cân nhắc. Không tự tắt.

**⑪ Hai giác quan chỉ tác vụ này gọi (QĐ-4, 21/12/2026).** Offline, không sửa gì.
- `python3 tools/verify_dashboard_xss_hardening.py` — 0 ⇒ 🟢 · 1 ⇒ 🛎 «lớp chống XSS lọt», chép dòng FAIL · 2 ⇒ ⚪, chép dòng ⚪.
- ⏳ `python3 tools/doi_chieu_tom_tat_vault.py --ghi` (~2 phút) — kho tóm tắt tiếng Việt ↔ vault Obsidian; lưu
  `state/doi-chieu-tom-tat-vault.json` cho hòm việc. 0 ⇒ 🟢 · 1 ⇒ 🛎, chép các dòng 🔴 · 2 ⇒ ⚪ (Obsidian chưa bật trên máy là bình thường).

BÁO CÁO: tiếng Việt, tối đa khoảng một trang. Trước khi viết, đợi mọi lệnh nền xong. Dùng Write lưu vào
`state/kiem-tra-hoan-thien-he-thong/<YYYY-MM tháng này>.md` (app cất phiên cũ vào kho lưu trữ; không lưu thì tháng sau không có gì để so),
rồi đăng đúng nội dung đó làm tin nhắn cuối:
1. **Kết luận** — một câu: hỏng mới bao nhiêu, còn tồn bao nhiêu, có mảng nào không đo được.
2. **Bảng 11 mảng** — cột: Mảng | Kết quả (🟢/🛎/🔴/⚪) | Số đo chính | So tháng trước (mới · còn · đã hết · chưa có mốc).
3. **Việc tháng trước** — từng dòng 🛎/🔴 của báo cáo trước: ĐÃ ĐÓNG hay CÒN, theo phép đo của lượt này. Còn từ hai tháng trở lên ⇒ đưa lên đầu.
4. **🛎 Việc sửa cho phiên có người** — mỗi việc một dòng: `<tệp hoặc đối tượng>` — bằng chứng (lệnh + kết quả) — cách kiểm lại. Xếp theo mức hại.
5. **Việc chỉ bác sĩ quyết được** — kèm lệnh cụ thể nếu có. Không có ⇒ bỏ mục này.
Phiên có người làm việc sửa thì theo CLAUDE.md §0.5 (nhánh làm việc, PR, điều kiện gộp) và chạy chốt hồi quy trước khi commit. KHÔNG hỏi lại
người dùng — phiên nền không có ai theo dõi; gặp quyết định cần người thì ghi vào báo cáo.

BƯỚC CUỐI BẮT BUỘC (lượt đã qua bước 0): sau khi Write báo cáo, chạy lệnh ghi dòng KẾT THÚC ở mục «DẤU VẾT LƯỢT», rồi mới đăng tin nhắn
cuối. Thiếu bước này thì kỳ tháng bị tính là LỠ dù báo cáo đã viết xong. Lượt dừng ở bước 0 thì KHÔNG ghi.
