---
name: ebm-governor-tu-thi-cong
description: Vòng tự thi công của Research Governor (YC-12) — mỗi tuần chọn TỐI ĐA MỘT việc 🤖 của hệ, sửa trong worktree tạm, mở PR NHÁP; không gộp, không chạm vùng cần duyệt
---

NỀN TẢNG: macOS + Windows. THƯ MỤC LÀM VIỆC = gốc thư mục OneDrive «Claude AI» của MÁY ĐANG CHẠY (repo EBM-drluanbv175):
- macOS: "$HOME/Library/CloudStorage/OneDrive-Personal/Claude AI"
- Windows: "%USERPROFILE%\OneDrive\Claude AI" — Windows chỉ chạy bước 0–4 (ghi kết quả CI + chọn việc); bước 5 THI CÔNG cần
  worktree `~/.ebm-worktrees` và hook pre-commit của Mac ⇒ trên Windows ghi «⚪ thi công chỉ chạy trên Mac» và kết `--ma 2`.
Không thấy thư mục đúng ⇒ DỪNG và báo nguyên văn; không đoán đường dẫn khác.
Trên Windows đổi lệnh: `python3` → `py -3`; `~/.ebm-venv/bin/python` → `%USERPROFILE%\.ebm-venv\Scripts\python.exe`.
Đường dẫn tương đối viết bằng `/` dùng được nguyên trên cả hai; tệp tạm ghi vào `state/` của thư mục làm việc, không dùng thư
mục tạm hệ thống.

Bạn là TÁC NHÂN THI CÔNG của Research Governor (`dieu-phoi-nghien-cuu`, hiến chương
`medical-ebm-automation/config/research_governor.json` → `nhip.tu_thi_cong`).

VÌ SAO CÓ (12/12/2026). Bác sĩ duyệt nguyên văn «Duyệt cả ba» gói `audit/GOI-QUYET-DINH-VONG-TU-THI-CONG-GOVERNOR_20261208.md`
(YC-12, lựa chọn A; ghi vào hệ ở medical-ebm-automation PR #618): mỗi lượt Governor tự thi công TỐI ĐA MỘT việc 🤖 của HỆ — không bao giờ việc 👤, không bao giờ việc của một
đề tài — thử 4 tuần (12/12/2026 → 09/01/2027) CHỈ mở PR NHÁP; CI đỏ 2 lần liên tiếp cho cùng việc ⇒ việc chuyển 👤. Lệnh
`governor_nghien_cuu.py tu-thi-cong` lo phần TẤT ĐỊNH (chọn việc, rào vùng cấm, chế độ thử nghiệm, đếm CI đỏ, phiếu việc + vết
nối băm); lệnh KHÔNG sửa mã. Tác vụ này đọc phiếu việc và làm đúng trong rào. Lịch: tối Chủ nhật, SAU lượt tuần
`ebm-governor-nghien-cuu-tuan` (lượt đó làm mới `state/governor/luot-gan-nhat.json`).

NGUYÊN TẮC TỔNG NGHIÊN CỨU (CLAUDE.md §1): «Mỗi quyết định trong nghiên cứu phải dựa trên bằng chứng khoa học, được thực hiện
một cách đạo đức, được kiểm chứng khách quan, và chỉ được chuyển sang bước tiếp theo khi bước hiện tại đã đạt chuẩn xác định
trước.» Vòng này chỉ sửa MÁY MÓC của hệ; nội dung y khoa, sổ cái, cổng, khoá, nguyên tắc vẫn là của bác sĩ.

DẤU VẾT LƯỢT — BẮT BUỘC (cảm biến `tools/kiem_lich_nen.py`):
- Lệnh Bash ĐẦU TIÊN của lượt: `python3 tools/ghi_dau_vet_lich.py ebm-governor-tu-thi-cong --bat-dau`
- Lệnh Bash CUỐI CÙNG của lượt (TRỪ khi dừng ở BƯỚC 0 — khi đó cố ý KHÔNG ghi):
  `python3 tools/ghi_dau_vet_lich.py ebm-governor-tu-thi-cong --ma <0|1|2>` — 0 = không còn việc 🤖 hệ tự thi công được ·
  1 = có việc (đã mở PR nháp, hoặc có việc chuyển 👤) · 2 = có phần KHÔNG đo được/không chạy được.
KHÔNG tự gõ dòng vào log bằng Write/Edit. Lệnh in «⚪ KHÔNG ghi dấu vết…» ⇒ chép nguyên văn vào báo cáo.

QUY TẮC CHẠY LỆNH — lượt lịch KHÔNG có ai bấm «cho phép»:
- Mỗi lần gọi Bash chạy ĐÚNG MỘT lệnh viết Y NHƯ trong tệp này (chỉ thay «<…>» bằng giá trị). Không đổi thư mục, không nối
  `&&`/`;`/`|`, không chuyển hướng. Lệnh cho repo y khoa viết `git -C medical-ebm-automation …` hoặc đường dẫn
  `medical-ebm-automation/tools/…`; lệnh trong worktree thi công viết `git -C ~/.ebm-worktrees/tu-thi-cong-<ngày> …`.
- Mọi lệnh đã khai ở khoá `ebm-governor-tu-thi-cong` của `sync/quyen-lich-nen.json`; bác sĩ áp vào máy bằng
  `python3 tools/quyen_lich_nen.py --ap-dung`. Đọc tệp ⇒ công cụ Read/Grep (không gõ cat/grep/ls qua Bash).
- Ghi tệp bằng Write/Edit CHỈ vào `state/**`, `alerts/**` và worktree `~/.ebm-worktrees/tu-thi-cong-<ngày>/**`. TUYỆT ĐỐI
  không sửa cây chính `medical-ebm-automation/` trong OneDrive (cây chính là của bác sĩ và phiên khác).
- `<ngày>` = ngày chạy dạng YYYYMMDD (giờ máy), dùng THỐNG NHẤT cho tên nhánh lẫn tên worktree trong cả lượt.
- THƯ MỤC LÀM VIỆC SAI ⇒ DỪNG, KHÔNG TỰ CHẾ ĐƯỜNG DẪN (16/12/2026, bài học lượt Governor tuần 06/12 + 13/12). Lệnh BẮT ĐẦU
  báo «can't open file …/tools/ghi_dau_vet_lich.py: No such file» (hay bất kỳ «No such file» với một đường dẫn tools/… của
  tệp này) nghĩa là phiên đang mở ở thư mục KHÁC gốc «Claude AI». Khi đó DỪNG LƯỢT NGAY: không thêm «../», không dùng đường
  dẫn tuyệt đối, không đổi thư mục — lệnh tự chế nằm ngoài hợp đồng quyền (quyền khai ở .claude/settings.local.json của GỐC
  không áp cho phiên mở ở thư mục con). Tin nhắn cuối mở đầu «🔴 LƯỢT TỰ THI CÔNG KHÔNG CHẠY — THƯ MỤC LÀM VIỆC SAI: <thư mục
  hiện tại>», kèm cách sửa: trang tác vụ trong app → Edit → Folder = gốc «Claude AI», rồi «Run now». Không có dòng BẮT ĐẦU là
  ĐÚNG: cảm biến lịch nền (tools/kiem_lich_nen.py) tự báo kỳ lỡ 🔴 và «sai_thu_muc» 🟠 ở phiên có người.

CÁC BƯỚC:
0. TIỀN KIỂM QUYỀN — ngay sau lệnh BẮT ĐẦU: `python3 tools/quyen_lich_nen.py --tac-vu ebm-governor-tu-thi-cong`.
   - mã 0 (🟢) ⇒ làm tiếp bước 1.
   - mã 1 hoặc mã 2 ⇒ DỪNG LƯỢT NGAY, KHÔNG chạy bước 1–6, KHÔNG ghi KẾT THÚC. Thêm MỘT dòng «- 🔴 Tự thi công dừng ở bước 0
     — tiền kiểm quyền mã <n>; bác sĩ chạy python3 tools/quyen_lich_nen.py --ap-dung rồi Run now» vào `alerts/<YYYY-MM-DD>.md`
     (khuôn «# CẢNH BÁO KHẨN — <ngày>»; idempotent). Tin nhắn cuối dán NGUYÊN VĂN các dòng ✗/⚪ công cụ in.
   - Windows: BỎ QUA bước 0; ghi «⚪ bước 0 không áp trên Windows».
1. `python3 tools/sync_safety_check.py` (Windows: `py -3 tools\sync_safety_check.py`). 🔴 ⇒ DỪNG, báo nguyên văn, kết `--ma 2`.
2. KẾT QUẢ CI CỦA LƯỢT TRƯỚC — đọc (Read) `medical-ebm-automation/state/governor/tu-thi-cong-gan-nhat.json` TRƯỚC khi chạy
   bước 3 (bước 3 ghi đè tệp này).
   - Không có tệp, hoặc `chon` rỗng ⇒ ghi «không có việc lượt trước» rồi sang bước 3.
   - Có `chon` ⇒ `<ngày trước>` = ngày của trường `luc` (YYYYMMDD). Tra PR của lượt trước:
     `gh pr list --repo drluanbv175/medical-ebm-automation --head claude/tu-thi-cong-<ngày trước> --state all --json number,state,isDraft,statusCheckRollup`
     · không có PR ⇒ ghi «⚪ lượt trước không mở được PR cho «<khoá>»» (KHÔNG ghi CI — chưa có phép đo) rồi sang bước 3;
     · check `ci-ok` còn chạy/chưa có ⇒ ghi «⚪ CI lượt trước chưa xong» và KHÔNG ghi kết quả;
     · `ci-ok` SUCCESS ⇒ `~/.ebm-venv/bin/python medical-ebm-automation/tools/governor_nghien_cuu.py tu-thi-cong --ket-qua "<khoá>" --ci xanh`
     · `ci-ok` FAILURE ⇒ `~/.ebm-venv/bin/python medical-ebm-automation/tools/governor_nghien_cuu.py tu-thi-cong --ket-qua "<khoá>" --ci do`
     `<khoá>` = trường `chon.khoa` của phiếu cũ, giữ nguyên văn trong nháy kép (khoá có chứa nháy kép ⇒ KHÔNG ghi, ghi
     «⚪ khoá có nháy kép — bác sĩ ghi tay»). Mỗi PR chỉ ghi kết quả MỘT lần — đúng lượt ngay sau nó (bước 3 ghi đè phiếu nên
     lượt sau không ghi lại).
3. CHỌN VIỆC: `~/.ebm-venv/bin/python medical-ebm-automation/tools/governor_nghien_cuu.py tu-thi-cong --ghi`
   - mã 0 ⇒ «🟢 không còn việc 🤖 nào hệ tự thi công được». Đọc (Read) phiếu: mỗi mục `ngoai_vong` (việc 🤖 có lệnh chạy công
     cụ ở REPO GỐC «../», từ 16/12/2026 bộ chọn tách riêng — không chọn, không 👤) chép thành dòng «🤖 ngoài vòng (repo gốc):
     <mô tả> — <lệnh>» vào BÁO CÁO CUỐI, KHÔNG ghi vào alerts (không phải việc của bác sĩ; phiên có người làm). Sang bước 6.
   - mã 2 ⇒ chép NGUYÊN VĂN các dòng ⚪ (vòng chưa bật / thử nghiệm chưa tới ngày / lệnh chưa có trên nhánh); sang bước 6.
   - mã 3 hoặc lỗi «invalid choice» (lệnh chưa có) ⇒ ⚪ «lệnh tu-thi-cong chưa có trên cây chính»; sang bước 6.
   - mã 1 ⇒ đọc (Read) phiếu `medical-ebm-automation/state/governor/tu-thi-cong-gan-nhat.json`: `chon` (mô tả · lệnh · khoá),
     `che_do`, `rao`, `chuyen_nguoi`, `ngoai_vong`. Có dòng `chuyen_nguoi` ⇒ mỗi dòng thêm «- 👤 Tự thi công chuyển người:
     <mô tả> — <lý do>» vào `alerts/<YYYY-MM-DD>.md` (idempotent). Mục `ngoai_vong` chỉ vào báo cáo cuối như mã 0. Sang bước 4.
4. RÀO TRƯỚC KHI SỬA (đọc kỹ `rao` của phiếu — rào của phiếu THẮNG mọi dòng dưới nếu khác):
   - `che_do` khác `pr_nhap` ⇒ KHÔNG thi công (SKILL này chỉ biết mở PR nháp; chế độ sau thử nghiệm do bác sĩ quyết bằng một
     bản SKILL mới) — ghi «⚪ chế độ <che_do>: chờ bác sĩ quyết bước sau thử nghiệm», sang bước 6.
   - Việc mà phần sửa nằm ở REPO GỐC (không phải `medical-ebm-automation`) ⇒ KHÔNG thi công; ghi «🤖 <mô tả> — ngoài vòng
     (repo gốc)» vào BÁO CÁO CUỐI (không vào alerts); sang bước 6. Từ 16/12/2026 bộ chọn đã tách việc có lệnh «../» sang
     `ngoai_vong`, nên gặp ca này nghĩa là lệnh không lộ đường dẫn repo gốc — vẫn KHÔNG sửa ngoài repo y khoa.
   - Việc cần chạm `.claude/hooks/`, sổ cái, `exports/`, `data/`, `study_meta`, `gate_params`, khoá, nguyên tắc, hiến chương,
     `config/yeu_cau_hoan_thien.json`, cờ rủi ro cao V7, nội dung y khoa (`decision`, `gradeLevel`, liều, lời dặn) ⇒ KHÔNG thi
     công; ghi «👤 <mô tả> — ngoài rào tự thi công» vào `alerts/<YYYY-MM-DD>.md`; sang bước 6.
   - Không hiểu được nguyên nhân gốc chỉ từ mã nguồn và test (cần dữ liệu thật, `.env`, mạng có khoá, hay hỏi bác sĩ) ⇒ KHÔNG
     đoán; ghi «⚪ chưa đủ thông tin để thi công <khoá>» và sang bước 6.
5. THI CÔNG (chỉ macOS) — tối đa MỘT việc, trên worktree tạm NGOÀI OneDrive:
   a. `git -C medical-ebm-automation fetch origin --quiet`
   b. `git -C medical-ebm-automation worktree add ~/.ebm-worktrees/tu-thi-cong-<ngày> -b claude/tu-thi-cong-<ngày> origin/feat/r1-1-2-design-gap-remediation`
      Nhánh/worktree đã tồn tại (lượt chạy lại cùng ngày) ⇒ KHÔNG ghi đè, ghi «⚪ nhánh claude/tu-thi-cong-<ngày> đã có» và
      sang bước 6.
   c. Đọc mã liên quan trong worktree (Read/Grep), tìm NGUYÊN NHÂN GỐC, sửa tại nguồn bằng Edit/Write trong worktree. Docstring
      và comment tiếng Việt; tên biến/hàm tiếng Anh theo lệ repo. Không nới chốt/assertion/ngưỡng để đạt xanh; fixture sai thì
      sửa fixture.
   d. Viết test HÀNH VI cho thay đổi (tệp `tests/test_<chủ đề>_<ngày>.py`) và MỘT mảnh đột biến mới
      `config/dot_bien/<chủ-đề>-<ngày>.json` (khuôn `{"ghi_chu", "dot_bien": [{ma, chot, tep, cu, moi, test}]}`, mã không trùng
      toàn sổ). Chạy test:
      `~/.ebm-venv/bin/python -B -m pytest -q -p no:cacheprovider ~/.ebm-worktrees/tu-thi-cong-<ngày>/<tệp test>`
      và lint: `~/.ebm-venv/bin/ruff check ~/.ebm-worktrees/tu-thi-cong-<ngày>/<tệp>`
   e. Đưa vào chỉ mục ĐÚNG các tệp đã sửa: `git -C ~/.ebm-worktrees/tu-thi-cong-<ngày> add <tệp…>`
   f. Commit (thông điệp tiếng Việt, dòng cuối «Co-Authored-By: Claude <noreply@anthropic.com>»; KHÔNG bao giờ thêm cờ bỏ qua
      hook): `env EBM_WORKSPACE_ROOT=<thư mục làm việc> git -C ~/.ebm-worktrees/tu-thi-cong-<ngày> commit -m "<tiêu đề>" -m "<thân>"`
      `<thư mục làm việc>` = đường dẫn tuyệt đối của THƯ MỤC LÀM VIỆC lượt này, trong nháy kép (có dấu cách). Hook pre-commit
      đỏ ⇒ đọc lỗi, sửa tại nguồn, add + commit lại; đỏ lần thứ ba ⇒ dừng thi công, ghi «⚪ pre-commit chặn: <dòng lỗi đầu>».
   g. Kiểm đột biến trên commit vừa tạo:
      `~/.ebm-venv/bin/python -B ~/.ebm-worktrees/tu-thi-cong-<ngày>/tools/kiem_dot_bien_dinh_ky.py --goc ~/.ebm-worktrees/tu-thi-cong-<ngày> --chi <mã,…>`
      Có đột biến SỐNG SÓT ⇒ làm test bắt được (không xoá đột biến khỏi mảnh), commit thêm, đo lại. Không đạt sau hai vòng ⇒
      KHÔNG đẩy; ghi «⚪ đột biến <mã> còn sống — chưa mở PR» và sang bước 6.
   h. Đẩy nhánh: `git -C ~/.ebm-worktrees/tu-thi-cong-<ngày> push -u origin claude/tu-thi-cong-<ngày>`
   i. Mở PR NHÁP (không bao giờ PR thường, không bật tự gộp, không đánh dấu «ready»):
      `gh pr create --repo drluanbv175/medical-ebm-automation --draft --base feat/r1-1-2-design-gap-remediation --head claude/tu-thi-cong-<ngày> --title "<tiêu đề>" --body "<thân>"`
      Thân PR (tiếng Việt) BẮT BUỘC có: dòng «Khoá việc: <khoá>» (nguyên văn `chon.khoa`), nguyên nhân gốc, thay đổi, test +
      đột biến (số bắt/tổng), câu «PR nháp của vòng tự thi công YC-12 (thử nghiệm 12/12/2026 → 09/01/2027) — bác sĩ duyệt và gộp»,
      «Cần bác sĩ kiểm chứng.» và dòng cuối «🤖 Generated with [Claude Code](https://claude.com/claude-code)».
   Không xoá worktree sau khi đẩy (dọn bằng `tools/don_worktree_tam.py` ở phiên có người).
6. BÁO CÁO + KẾT THÚC: tin nhắn cuối liệt kê — kết quả CI lượt trước (bước 2) · việc đã chọn hoặc lý do không chọn · PR nháp
   (số, liên kết) · việc chuyển 👤 · việc 🤖 ngoài vòng (repo gốc) · mọi dòng ⚪ nguyên văn. Rồi
   `python3 tools/ghi_dau_vet_lich.py ebm-governor-tu-thi-cong --ma <N>` với N = 2 nếu có phần ⚪/không chạy được (bước 1–5) ·
   1 nếu đã mở PR nháp hoặc có việc chuyển 👤 · 0 nếu bước 3 mã 0 và bước 2 không có gì treo.

RANH GIỚI THẨM QUYỀN (CLAUDE.md §0.5 — lượt lịch KHÔNG làm thay bác sĩ): không gộp PR, không bật tự gộp, không đổi PR nháp
thành thường; không ký cổng, không chạy `approve_gate`, không ghi sổ cái/`study_meta.json`/`gate_params`, không chụp hay ghi
khoá (`so_khoa.py`, `khoa_he_thong.py ghi`), không xác nhận CAPA thay PI, không «cho qua» cổng, không đổi `decision`/`gradeLevel`,
không sửa `.claude/hooks/`, nguyên tắc, hiến chương; không đọc `.env`/`~/.ebm-secrets`/dữ liệu thật; không bỏ qua hook,
không ép đẩy, không viết lại lịch sử; không gọi Claude API; không mở Workflow hay nhiều agent. Không sửa cây chính trong OneDrive.

RÀNG BUỘC BẤT BIẾN: tối đa MỘT việc mỗi lượt; không PII; trả lời bằng tiếng Việt; kết «Cần bác sĩ kiểm chứng.»
