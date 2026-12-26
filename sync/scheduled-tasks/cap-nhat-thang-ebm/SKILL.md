---
name: cap-nhat-thang-ebm
description: Tác vụ THÁNG DUY NHẤT của hệ chứng cứ — Chủ nhật thứ nhất của tháng, 18:30: tiền kiểm quyền (thiếu ⇒ dừng ồn) → RÀ TOÀN BỘ vấn đề + khoảng trống → thu thập an toàn thuốc → cập nhật tháng + liêm chính → lấp khoảng trống (tìm ứng viên cho MỌI nguồn chưa tìm trong 30 ngày, hàng chờ bản nối tiếp, đề xuất watchlist) → gói duyệt chứng cứ (≤7 thẻ CANDIDATE) → phiếu theo thư mục EndNote (quét 8 chủ đề) → đồng bộ ba nơi (Obsidian làm mới, đối chiếu EndNote) → báo cáo rà → lấp → còn lại
---

NỀN TẢNG: CHỈ CHẠY TRÊN MAC — tác vụ gọi script bash (`*.sh`) ở bước 2–4. Windows: DỪNG ngay, báo «tác vụ này chỉ chạy trên Mac», không tự dịch sang lệnh khác.
THƯ MỤC LÀM VIỆC (macOS) = "$HOME/Library/CloudStorage/OneDrive-Personal/Claude AI" (repo EBM-drluanbv175). Không thấy ⇒ DỪNG và báo nguyên văn.
Tệp tạm ghi vào `state/` của thư mục làm việc, không dùng `/tmp`.

Bạn chạy nhịp THÁNG DUY NHẤT của hệ chứng cứ EBM. Trả lời tiếng Việt. Gộp theo lời bác sĩ 13/11/2026: «có 2 tác vụ cập nhật
tháng hãy kiểm tra lại và gộp lại chỉ 1 tác vụ», «các tác vụ giám sát Guideline cũng không cần nữa», «Gói thu thập an toàn thuốc
và duyệt chứng cứ hãy gộp vào một tác vụ tháng» ⇒ đã bỏ các tác vụ lịch riêng `thu-thap-tuan-an-toan-thuoc`, `goi-duyet-tuan-ebm`,
`cap-nhat-thang-thu-muc-endnote`, `giam-sat-9-tram-web-hoi-tuan`, `giam-sat-acc-aha-quy`; phần việc của ba tác vụ đầu nằm ở các
bước dưới. Bộ thu thập dùng mốc lần chạy trước (watermark) và bộ quét dùng con trỏ tăng dần ⇒ chạy tháng KHÔNG bỏ sót khoảng
giữa hai lượt. 22/12/2026 bác sĩ đưa lại NHỊP TUẦN cho an toàn thuốc và gói duyệt («An toàn thuốc hằng tuần…» · «Gói duyệt chứng cứ
hằng tuần…») ⇒ tác vụ `goi-duyet-tuan-ebm` (thứ Hai 18:30) là chủ của hai việc đó; lượt tháng vẫn chạy bước 2 (chạy lại không trùng:
mốc lần trước đã dịch) và chỉ dựng gói ở bước 5 khi tuần này chưa có gói.

CHUẨN CHUNG (bác sĩ 23/12/2026, nguyên văn: «Hãy đảm bảo việc cập nhật rà soát và bổ sung tất cả các vấn đề trong hệ thống chứng
cứ,trong Obsidian và trong Endnote»): trước bước 0 dùng Read đọc `sync/scheduled-tasks/CHUAN-CHUNG-CHUNG-CU.md` — phạm vi «tất cả các
vấn đề», chủ của từng việc, mười điều của một chứng cứ đạt chuẩn, số dùng chung với tác vụ tuần và rút bài. Tệp này chỉ nói
thứ tự bước; lệch nhau thì báo, không tự chọn.

MỤC TIÊU MỖI LƯỢT (bác sĩ 16/12/2026, nguyên văn): «Tác vụ cập nhật EBM theo tháng,hãy đảm bảo việc cập nhật sẽ rà lại toàn bộ
các vấn đề,khoảng trống sau đó hoàn thiện vá tất cả các khoảng trống và cập nhật các chứng cứ mới nhất áp dụng cho thực hành lâm
sàng». Vì vậy lượt đi ba chặng và báo cáo theo đúng ba chặng: (1) RÀ — bước 1b đo TOÀN BỘ vấn đề và khoảng trống trước khi làm gì;
(2) LẤP — bước 4c–4e và 6 làm HẾT phần máy làm được trong ranh giới lượt lịch (tìm ứng viên cho mọi nguồn khoảng trống chưa tìm trong
30 ngày, hàng chờ bản nối tiếp, đề xuất watchlist, gom toàn văn OA); (3) CẬP NHẬT — bước 2–3, 5 và 6 đưa chứng cứ mới nhất vào hàng
ứng viên. Phần CẦN người hay ngân sách (dựng bản nối tiếp — trần token TQ-08; làn Chrome — bác sĩ có mặt TQ-10; so đặt-cạnh và
duyệt thẻ — TQ-04; ghi EndNote) KHÔNG làm trong lượt lịch: bước 7 (e) liệt kê ĐỦ từng việc còn lại kèm số, chủ thể và lệnh, không
gộp thành «còn vài việc».

QUY TẮC CHẠY LỆNH — lượt lịch KHÔNG có ai bấm «cho phép»: mỗi lần gọi Bash chạy ĐÚNG MỘT lệnh viết Y NHƯ ở bước tương ứng (không
`cd … &&`, không `;`/`&&`, không chuyển hướng ra tệp). Mọi lệnh đã khai ở `sync/quyen-lich-nen.json` (khoá `cap-nhat-thang-ebm`
và khoá quy trình `goi-duyet-tuan-ebm`) và áp vào máy bằng `python3 tools/quyen_lich_nen.py --ap-dung` (bác sĩ chạy một lần).
Lệnh bị đòi duyệt quyền ⇒ ghi «⚪ bước <n> chưa chạy được — lệnh cần duyệt quyền: <lệnh>», KHÔNG bỏ qua âm thầm. (Thực tế
lượt lịch thường bị CẮT NGANG ngay tại lệnh đó mà bộ lập lịch vẫn ghi «succeeded» — vì vậy có BƯỚC 0 tiền kiểm bên dưới.)
LỆNH CHẠY LÂU (mỗi script thu thập tới cả giờ; quét chủ đề vài chục phút; gom toàn văn tới một giờ): BẮT BUỘC gọi Bash với
`run_in_background: true` rồi ĐỢI thông báo hoàn tất (không ngủ/thăm dò liên tục). Các bước chạy TUẦN TỰ, không song song.
Script thoát mã 75 kèm dòng «BỎ QUA — lượt khác đang chạy» (khoá một lượt, 29/09/2026) = một lượt khác trên máy này ĐANG chạy:
báo đúng như vậy, KHÔNG chạy lại, KHÔNG gọi là lỗi, làm tiếp bước sau.

CÁC BƯỚC:
0. TIỀN KIỂM (14/11/2026 — lượt phải GÃY ỒN, không gãy âm thầm). Chạy lần lượt hai lệnh:
   `python3 tools/quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm,goi-duyet-tuan-ebm` (quyền của ĐÚNG các lệnh lượt này sẽ gõ:
   khoá tác vụ tháng + khoá quy trình gói duyệt) rồi `python3 tools/kiem_lich_nen.py` (cảm biến kỳ lỡ).
   - `quyen_lich_nen` mã 0 (🟢) ⇒ làm tiếp bước 1.
   - mã 1 (🔴 có lệnh của lượt này chưa được phép trên máy — lượt sẽ bị cắt ngang giữa chừng mà vẫn ghi «succeeded») HOẶC
     mã 2 (⚪ KHÔNG đo được quyền — không xác nhận được lượt sẽ chạy trọn; «không đo được» không phải «đủ») ⇒ DỪNG LƯỢT NGAY,
     KHÔNG chạy bước 1–6 (chạy dở tệ hơn không chạy: watermark/con trỏ dịch mà gói không ra). Báo cáo (tin nhắn cuối) mở đầu
     bằng «🔴 LƯỢT THÁNG DỪNG Ở BƯỚC 0 — tiền kiểm quyền mã <n>», dán NGUYÊN VĂN các dòng ✗/⚪ công cụ in, và lệnh bác sĩ tự
     chạy `python3 tools/quyen_lich_nen.py --ap-dung` rồi «Run now». Đồng thời thêm ĐÚNG MỘT dòng
     «- 🔴 Lượt tháng cap-nhat-thang-ebm DỪNG ở bước 0 (tiền kiểm quyền, mã <n>): <số lệnh chưa được phép / lý do ⚪> — bác sĩ
     chạy quyen_lich_nen.py --ap-dung rồi Run now» vào `alerts/<YYYY-MM-DD>.md` bằng Write/Edit (cùng khuôn
     «# CẢNH BÁO KHẨN — <ngày>» và cùng cách ghi alerts của quy trình gói duyệt; idempotent, không nhân đôi). Nếu chính danh sách
     ✗ có quy tắc `Edit(…/alerts/**)` thì KHÔNG ghi alerts (lệnh ghi sẽ bị cắt ngang) — chỉ báo trong tin nhắn cuối.
   - `kiem_lich_nen` chỉ để BÁO (kỳ cũ lỡ/trễ — lượt này chính là lượt bù): chép các dòng 🔴/🟠/⚪ vào báo cáo bước 7, KHÔNG
     dừng vì nó.
1. `python3 tools/sync_safety_check.py` — 🔴 ⇒ DỪNG, báo nguyên văn.
1b. RÀ TOÀN BỘ VẤN ĐỀ VÀ KHOẢNG TRỐNG (16/12/2026 — chặng (1) của mục tiêu lượt). Chạy lần lượt, mỗi lệnh một lần gọi Bash, giữ
   NGUYÊN VĂN đầu ra cho báo cáo 7 (e):
   - `python3 tools/doi_chieu_ba_noi.py --ghi` — đối chiếu ba nơi rồi lập SỔ ĐỘ PHỦ TỪNG VẤN ĐỀ (23/12/2026): mỗi vấn đề một dòng, chín mặt
     (giám sát · đã quét trong 35 ngày · Obsidian · EndNote · PDF toàn văn · bản tiếng Việt · đạt chuẩn · bản đọc và Word · hình ảnh), kèm vấn đề chỉ có trong EndNote hoặc chỉ còn
     trong Obsidian. Gọi với `run_in_background: true` rồi ĐỢI. Đây là số TRƯỚC khi làm; bước 6c đo lại số SAU. Ghi lại số chủ đề «chưa có
     lượt quét đạt»: bước 5 và bước 6 dùng.
   - `python3 tools/tu_de_xuat_viec.py` — bảng «hệ còn gì để làm» toàn hệ (👤 thẩm quyền bác sĩ · 🤖 máy chạy được · 🛎 máy làm
     được nhưng chưa ai chạy), mỗi dòng có số đo. Bước 5 dùng LẠI bảng này đặt lên đầu gói duyệt, không chạy lần hai.
   - `python3 tools/vong_khoang_trong.py` — ảnh chụp sổ vòng khoảng trống TRƯỚC khi lấp (🔎 phát hiện · 📚 có ứng viên · ✅ đã duyệt
     · 🧩 đã lấp · 🔗 đã đồng bộ · ⚪), theo chuyên khoa.
   - `python3 tools/lan_chrome.py hang-cho` — hàng chờ làn Chrome (bài kết nối máy không cho toàn văn, theo miền NXB, kèm khối ứng
     viên khoảng trống G5); chỉ ĐỌC, không mở trình duyệt.
   - `python3 tools/dat_canh_chung_cu_moi.py --top 100` — gọi Bash với `run_in_background: true` rồi ĐỢI (đo 16/12/2026: 318 mục
     «áp dụng», khoảng 15–20 phút): đặt cạnh MỌI mục «áp dụng» có nguồn tổng hợp mới hơn mà bác sĩ chưa xét (mục đã xét chỉ mở lại khi
     có nguồn CHƯA xét). Bước 5 đính link tệp `EBM-Dashboards/derivatives/DAT-CANH-CHUNG-CU-MOI_<ngày>.md` này, không chạy lần hai.
   Lệnh mã khác 0 ⇒ ghi «⚪ rà chưa trọn: <lệnh> mã <n>» vào báo cáo, vẫn làm tiếp — rà thiếu một phần không phải lý do bỏ lấp/cập
   nhật; nhưng KHÔNG bao giờ đọc phần thiếu thành «không có vấn đề».
2. `bash medical-ebm-automation/scripts/weekly_safety.sh` — bộ thu thập AN TOÀN THUỐC + quét nguồn thật (live-update, safety,
   nối Hub, Antifacts, gom toàn văn, chỉ mục RAG); script tự `cd` vào thư mục engine. Log:
   `medical-ebm-automation/data/archive/launchd_weekly.log`.
3. `bash medical-ebm-automation/scripts/monthly_update.sh` — bộ cập nhật tháng. Log:
   `medical-ebm-automation/data/archive/launchd_monthly.log`.
4. `bash medical-ebm-automation/scripts/evidence_integrity_monthly.sh` — nhịp liêm chính tháng (tệp không tồn tại ⇒ bỏ qua và
   nói rõ). Log: `medical-ebm-automation/data/archive/evidence_integrity.log`.
   SỔ XÁC MINH NGUỒN / RÚT BÀI KHO KHÔNG làm ở lượt này: owner DUY NHẤT là tác vụ lịch `kiem-rut-bai-kho-thang` (Chủ nhật thứ ba,
   chu_trinh_chung_cu.py --vong 3 — gồm xác minh theo dashboard, quét định danh chỉ-có-trong-hub, phủ bản ghi mồ côi, và phân
   xử đúng ca «bản đính chính bị rút» bác sĩ ĐÃ KÝ). Đính chính 14/11/2026: bước 4b cũ chạy lặp đúng lệnh xác minh đó sớm 3
   ngày (thiếu hai lượt phủ hub/mồ côi) và đọc mã 2 thành «có nguồn đã rút» — sai cho ca đính chính đã ký (mã 2 bật cả khi chỉ
   có khối «✅ … ĐÃ KÝ») ⇒ đã gỡ. Lượt này KHÔNG gọi công cụ sổ xác minh.
4c. `python3 tools/tim_chung_cu_khoang_trong.py --phong-ngay --top 1000` — TÌM ỨNG VIÊN CHO KHOẢNG TRỐNG theo lịch (12/12/2026,
   nhóm G3 — bác sĩ: «với các khoảng trống cũng phải tự động hoàn thiện giúp tôi»; thêm việc nền = TQ-09, bác sĩ duyệt «Nâng và mở
   PR G3» 12/12/2026). PHÓNG NỀN, KHÔNG CHỜ: đo 12/12 ≈ 9 giây/nguồn, vượt trần 10 phút của một lệnh trong lượt lịch. Trần 1000
   (16/12/2026, theo lời bác sĩ «vá tất cả các khoảng trống»; trước là 180 ⇒ phải 4 tháng mới phủ hết): đo 16/12 sổ có khoảng 860
   nguồn khoảng trống ⇒ MỌI nguồn chưa tìm trong 30 ngày được tìm ngay lượt này (nguồn đã tìm trong 30 ngày tự bỏ qua; lượt đầy đủ
   ≈ 2 giờ ở nền, nhịp 0,4 giây giữa hai lời gọi để dưới ngưỡng NCBI). Sổ vượt 1000 nguồn ⇒ báo 7 (e) ghi số nguồn còn lại cho lượt
   sau, KHÔNG gọi là «đã tìm hết». Khoá ngoài OneDrive chống phóng
   chồng, lượt nền tự gia hạn khoá sau mỗi nguồn. Kết quả ghi `state/khoang-trong-ung-vien.json` (ngoài git) khi xong rồi tự làm
   mới vault; 4d/4e/bước 5 của lượt NÀY dùng tệp hiện có, gói duyệt tuần (bước 1d) dùng kết quả mới trong ≤ 7 ngày. Chỉ PubMed
   miễn phí (liên kết tổng quan/phân tích gộp/guideline/RCT mới hơn nguồn), rút bài qua chuỗi 3 tầng. KHÔNG ghi EndNote, KHÔNG gọi
   API trả phí, KHÔNG sửa dashboard/watchlist, KHÔNG đổi `decision`/`gradeLevel`. Mã thoát: 0 đã phóng hoặc một lượt đang chạy ·
   2 ⚪ KHÔNG phóng được (KHÔNG BAO GIỜ đọc thành «không có ứng viên»). Mã khác 0 ⇒ ghi vào báo cáo bước 7, vẫn làm tiếp.
4d. `python3 tools/hang_cho_ban_noi_tiep.py --ghi` — HÀNG CHỜ BẢN NỐI TIẾP cho khoảng trống (12/12/2026, nhóm G5; đọc tệp ứng
   viên HIỆN CÓ — lượt nền 4c xong thì lượt sau dùng). Chỉ nhận ứng viên tổng quan hệ thống/phân tích gộp/guideline có năm MỚI HƠN nguồn và dấu
   «✓ không phát hiện rút bài»; ghi `state/hang-cho-ban-noi-tiep.json` (ngoài git). `tran_ngan_sach` để null cho tới khi bác sĩ
   đặt (TQ-08) — lượt này KHÔNG chạy agent bản nối tiếp, KHÔNG gọi API, KHÔNG dùng mạng. Mã thoát: 0 xong · 2 ⚪ tệp ứng viên
   vắng/sai khuôn (KHÔNG đọc thành «không có bản nối tiếp nào») · 3 không có dữ liệu kho. Mã khác 0 ⇒ ghi vào báo cáo bước 7.
4e. `python3 tools/de_xuat_watchlist_khoang_trong.py --ghi` — ĐỀ XUẤT WATCHLIST cho chủ đề có khoảng trống ⛔/⚖ mà chưa mục
   watchlist nào canh (12/12/2026, nhóm G4). Chỉ ghi khoá RIÊNG `_de_xuat_khoang_trong` trong `EBM-Dashboards/watchlist.de-xuat.json`
   (giữ nguyên mọi khoá khác, ghi nguyên tử, chạy lại không đổi gì); KHÔNG BAO GIỜ ghi `watchlist.json` hay `giam-sat-chu-de.json`.
   Áp dụng đề xuất là việc của bác sĩ trong phiên có người: `python3 tools/ap_dung_de_xuat_watchlist.py --thu-muc-endnote --khoa
   _de_xuat_khoang_trong` (chạy khô) — lượt lịch không chạy lệnh đó. Mã thoát: 0 xong · 2 ⚪ KHÔNG ĐỐI CHIẾU ĐƯỢC (watchlist/ánh xạ
   không đọc được) · 3 không có dữ liệu. Mã khác 0 ⇒ ghi vào báo cáo bước 7.
5. GÓI DUYỆT CHỨNG CỨ — chủ là tác vụ tuần `goi-duyet-tuan-ebm` (22/12/2026). Tuần ISO này đã có `queue/tuan-<ISO-week>.md`, hoặc
   hôm nay là thứ Hai (tác vụ tuần chạy cùng giờ) ⇒ KHÔNG dựng gói thứ hai: đọc gói đó nếu đã có rồi chép tóm tắt vào 7 (b), nói rõ
   «gói của tác vụ tuần».
   Chưa có gói (lượt tuần lỡ) ⇒ dùng công cụ Read đọc `sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md`, bỏ
   qua phần A–C của nó (đã làm ở bước 0–2, làm ở bước 6c) rồi làm TRỌN «QUY TRÌNH» 0–7, các mục «Bổ sung» và «BƯỚC CUỐI BẮT BUỘC» đúng như viết ở đó (đúng
   lệnh, đúng luật cứng: ≤7 thẻ CANDIDATE, kiểm rút bài, đọc toàn văn, mẫu thẻ, hòm thư bác sĩ, gửi tệp). Gói xuất
   `queue/tuan-<ISO-week>.md` theo tuần chạy. Bỏ qua phần NỀN TẢNG của tệp đó (đã nói ở trên).
   QUÉT PHẢI PHỦ HẾT (23/12/2026): tuần đã có gói mà sổ ở bước 1b còn QUÁ 8 chủ đề chưa có lượt quét đạt trong 35 ngày ⇒ vẫn chạy lại
   `python3 EBM-Dashboards/tools/surveillance_scan.py --json-report state/tuan.json` (`run_in_background: true` rồi ĐỢI, khoảng 45 phút; bộ quét
   tự hợp vào bản quét của tuần). Không dựng gói thứ hai; con trỏ đã tiến nên gói tuần sau không thấy lại các ứng viên này: chúng nằm
   trong phiếu bước 6 (phiếu đọc bản quét của tuần), và báo cáo 7 (c) phải nêu. Từ 8 chủ đề trở xuống ⇒ bước 6 quét bù.
6. `python3 tools/cap_nhat_thang_thu_muc_endnote.py --quet --toi-da 8 --hoan-thien --ghi` — phiếu theo thư mục EndNote (gọi Bash với
   `run_in_background: true` rồi ĐỢI: 8 chủ đề quét tuần tự, nghỉ 30 giây giữa hai chủ đề). Trần 8 = trần của công cụ (`TRAN_QUET`),
   nâng từ 3 ngày 16/12/2026 theo lời bác sĩ «cập nhật các chứng cứ mới nhất áp dụng cho thực hành lâm sàng» (đảo ngược được: sửa
   lại số ở dòng này). Chủ đề giám sát CHƯA có lượt quét đạt trong 35 ngày được quét trước, kể cả chủ đề không có thư mục EndNote
   (23/12/2026). Công cụ
   tự làm ĐÚNG THỨ TỰ: đo mọi thư mục → `--quet` (orchestrator `--topic … --online` TUẦN TỰ cho ≤ 8 chủ đề nhóm (a) có
   watchlist, nghỉ giữa chủ đề, hạ tầng hỏng/NCBI chặn ⇒ dừng phần quét) → `--hoan-thien` phần KHÔNG ghi EndNote (gom toàn văn
   OA vào kho → in HTML trong kho sang PDF) → ĐO LẠI → ghi phiếu `EBM-Dashboards/derivatives/CAP-NHAT-THANG-THU-MUC_<YYYY-MM>.md`
   + `.json` và đề xuất watchlist (khoá `_de_xuat_thu_muc_endnote` của `EBM-Dashboards/watchlist.de-xuat.json`).
   Lượt lịch KHÔNG GHI EndNote (ranh giới quyền lượt lịch `sync/quyen-lich-nen.json` `_ranh_gioi`, chốt BH173): bước gắn PDF kho
   vào bản ghi và khối tiếng Việt «EBM · ĐỌC NHANH» được phiếu ghi thành việc 🛎 cho phiên Claude có người, chạy
   `python3 tools/cap_nhat_thang_thu_muc_endnote.py --hoan-thien --ghi-endnote --ghi` (rào: sức khoẻ EndNote 🟢, không giao dịch
   treo, không khoá ghi của tiến trình khác, không cờ tạm dừng — kiểm trước TỪNG bước ghi; EndNote chưa mở ⇒ bỏ qua, không tự
   bật). Lượt lịch KHÔNG tự chạy lệnh đó. KHÔNG kết thúc phiên trước khi phiếu tháng này có mặt — không thấy phiếu ⇒ báo
   «⚪ lượt chưa hoàn tất».
6b. `python3 tools/api_khi_can.py --chay` — TỰ CHẠY API CLAUDE KHI CẦN (bác sĩ duyệt 18/11/2026, chính sách
   `sync/api-khi-can.json`): quét lạc chủ đề các dashboard ĐỔI nội dung từ lần kiểm trước · chạy lại kiểm máy đề cương có báo
   cáo CŨ · CAFÉ-S khi agent an toàn đổi (tối đa 1 lượt/30 ngày). Công cụ tự phát hiện việc cần, tự chạy, tự ghi sổ; lượt
   khác đang chạy ⇒ bỏ qua. Mã thoát: 0 sạch/không có việc · 1 có việc lỗi · 2 chính sách hỏng (cơ chế TẮT). Lượt lịch KHÔNG
   sửa dashboard, KHÔNG gỡ mục — mục nghi lạc chỉ vào báo cáo KIEM-CHU-DE-KHI-CAN_*.md cho bác sĩ rà.
6c. ĐỒNG BỘ BA NƠI — hệ ↔ EndNote ↔ Obsidian (17/12/2026, bác sĩ nguyên văn: «Đảm bảo tác vụ đồng bộ hệ thống với
   Endnote,Obsidian»). Chạy lần lượt, mỗi lệnh một lần gọi Bash, giữ NGUYÊN VĂN đầu ra cho báo cáo 7 (f):
   - `python3 tools/xuat_obsidian.py --phong-nen` — làm mới bản sao Obsidian (gương MỘT CHIỀU hệ → vault, chỉ từ dashboard đã qua
     cổng; §6.5 tầng 2) ở nền khi bản sao đã cũ; bản sao còn mới hoặc vault chưa bật ⇒ không làm gì. Phóng nền có khoá ngoài
     OneDrive (cùng đường `tu_sua_chua`), không chờ.
   - `python3 tools/endnote_suc_khoe.py` — sức khoẻ thư viện EndNote, CHỈ ĐỌC (`mode=ro`, không AppleScript): giao dịch ghi treo,
     bản sao xung đột OneDrive, tệp bị đẩy lên mây. Mã 0 ổn · 1 có cảnh báo · 2 không đo được.
   - `python3 tools/doi_chieu_ba_noi.py --ghi` — đối chiếu nguồn chính của MỌI mục «Áp dụng» (bản hiện hành) với EndNote (bản ghi ·
     tệp đính kèm · thẻ ★ · ⛔ đã rút) và Obsidian (hồ sơ nguồn), cùng TLTK đề tài G0–G10; ghi ảnh chụp `state/doi-chieu-ba-noi.json`
     cho hòm việc và trang Obsidian; rồi lập lại SỔ ĐỘ PHỦ TỪNG VẤN ĐỀ (số SAU, kèm dòng so với số TRƯỚC ở bước 1b). Gọi với
     `run_in_background: true` rồi ĐỢI. Lệnh này cũng tự đo lại phiếu rà định kỳ khi còn thư mục EndNote chưa vào phiếu (bác sĩ 25/12/2026:
     «… hãy đưa vào tác vụ tháng để không tất cả các vấn đề luôn được cập nhật định kỳ»).
   Lượt lịch KHÔNG GHI EndNote (ranh giới bác sĩ duyệt 28/10/2026, chốt BH173 — không nới): khoảng lệch thành việc có lệnh cho
   phiên Claude có người (bước 7 (f)). EndNote «không đo được» (giao dịch treo, cơ sở dữ liệu đang ghi dở) giữ ⚪ — KHÔNG đếm là
   thiếu, KHÔNG đọc thành «đã đồng bộ».
7. Báo NGẮN, TRUNG THỰC, theo thứ tự: (0) bước 0 — mã thoát tiền kiểm quyền và các dòng 🔴/🟠/⚪ của cảm biến kỳ lỡ (nếu có);
   (a) bước 2–4 — đọc dòng «KẾT THÚC» cuối của ba log trên (công cụ Read), mã thoát từng
   bước và verdict PASS/CÓ BƯỚC LỖI, KHÔNG tô hồng; bước lỗi nêu tên + mã thoát + hệ quả (watermark giữ, không nối Hub); có cảnh
   báo an toàn thuốc MỚI thì đưa lên đầu; (b) bước 5 — tóm tắt gói duyệt ≤10 dòng như quy trình yêu cầu (tệp queue + hòm thư đã
   gửi); (c) bước 6 — đọc phiếu `.md` (công cụ Read), báo theo đúng thứ tự phiếu: bảng nhóm (a)–(d); 🔴 mục «Áp dụng» chưa đọc
   toàn văn; danh sách bản nối tiếp (ưu tiên trước, kèm ước tính token); ⑨ chờ duyệt; toàn văn còn thiếu; đề xuất watchlist; thư
   mục có nội dung thật chưa có dashboard; ứng viên mới của chủ đề giám sát chưa có thư mục EndNote (nêu tên bài và PMID); kết quả từng chủ đề quét và từng bước hoàn thiện. Mã thoát của bước 6: 0 không có việc
   · 1 có việc cho bác sĩ · 2 KHÔNG ĐO ĐƯỢC (báo nguyên văn) · 3 tham số sai. Dòng ⚪ giữ nguyên là ⚪ — KHÔNG đọc thành đạt hay lỗi.
   (c2) bước 4c — dòng trạng thái tệp hiện có (số nguồn đã tìm · có ứng viên · không hỏi được), dòng ⏳ đã phóng/đang chạy
   và mã thoát, chép đúng dòng công cụ in;
   ⚪ giữ nguyên là ⚪.
   (c3) bước 4d/4e — số phiếu bản nối tiếp trong hàng chờ (kèm «trần ngân sách: chờ bác sĩ đặt» nếu null) · số chủ đề
   khoảng trống chưa canh và số đề xuất watchlist mới, mã thoát từng bước; ⚪ giữ nguyên là ⚪.
   (d) bước 6b — chép nguyên các dòng tóm tắt từng việc mà công cụ in (số dashboard đã chấm, số mục nghi lạc, đường báo
   cáo; số công cụ đề cương đã chạy; CAFÉ-S cổng critical) và mã thoát; dòng ⚪ giữ nguyên là ⚪.
   (e) RÀ → LẤP → CÒN LẠI (16/12/2026 — mục tiêu lượt). Trước khi viết mục này chạy lại `python3 tools/vong_khoang_trong.py` (ảnh
   chụp SAU). Viết ba khối, mỗi dòng có số:
   · RÀ: dòng sổ vòng khoảng trống TRƯỚC (bước 1b) và SAU, chênh lệch theo trạng thái; các dòng 👤/🤖/🛎 của bảng tự đề xuất bước 1b
     thuộc hệ chứng cứ; số mục «áp dụng» có nguồn mới hơn chưa xét (tệp đặt-cạnh bước 1b).
   · ĐÃ LẤP/CẬP NHẬT lượt này: 4c đã phóng bao nhiêu nguồn (lượt nền còn chạy ⇒ ghi «⏳ kết quả vào tệp khi xong, lượt sau đếm» —
     KHÔNG đếm trước); 4d số phiếu bản nối tiếp; 4e số đề xuất watchlist; bước 6 số chủ đề đã quét, số bài toàn văn OA đã gom; bước 5
     số thẻ CANDIDATE; cảnh báo an toàn thuốc mới.
   · CÒN LẠI — đủ từng nhóm, mỗi nhóm một dòng «số · chủ thể · lệnh/mã thẩm quyền»: (i) phiếu bản nối tiếp chờ dựng — cần trần token
     (TQ-08; `tran_ngan_sach` null ⇒ ghi «trần ngân sách: chờ bác sĩ đặt»), dựng trong phiên Claude có người; (ii) khoảng trống 📚 có
     ứng viên nhưng ứng viên không phải tổng quan/phân tích gộp/guideline mới hơn nên hàng chờ không nhận (chép số loại trừ công cụ 4d
     in); (iii) khoảng trống 🔎 chưa có ứng viên sau ≥ 2 lượt tìm (khung PICO dự thảo ở hàng chờ G7 — câu hỏi nghiên cứu, không phải
     lỗi máy); (iv) hàng chờ làn Chrome theo miền NXB (bước 1b) — bác sĩ có mặt (TQ-10), lượt lịch KHÔNG mở làn; (v) mục đặt-cạnh chờ
     bác sĩ so — ghi kết luận bằng `python3 tools/ghi_vuot_qua_da_xet.py --pmid … --ket-luan … --loi "<nguyên văn bác sĩ>" --ghi`
     (lượt lịch không chạy); (vi) ghi EndNote — `python3 tools/cap_nhat_thang_thu_muc_endnote.py --hoan-thien --ghi-endnote --ghi`
     trong phiên có người; (vii) đề xuất watchlist chờ áp — `python3 tools/ap_dung_de_xuat_watchlist.py` (bác sĩ); (viii) thẻ gói duyệt
     chờ quyết định. Nhóm bằng 0 vẫn ghi «0». Không có nhóm nào được gộp thành «còn vài việc», không viết «phần của bác sĩ».

   (f) BA NƠI (bước 6c): chép nguyên dòng tổng của `doi_chieu_ba_noi.py` («Hệ chứng cứ: …» · «EndNote: …» · «Obsidian: …» ·
   «Trạng thái: …» · từng đề tài), dòng tóm tắt và mã thoát của `endnote_suc_khoe.py`, và Obsidian đã phóng làm mới hay còn mới.
   Mỗi khoảng lệch một dòng «số · chủ thể · lệnh», chép đúng lệnh công cụ/hòm việc in; ghi EndNote là (e)(vi) — phiên có người.
   Giao dịch EndNote treo ⇒ dòng 👤 theo hòm việc (Library › Sync → EndNote › Quit → mở lại → Sync, rồi đo lại). Dương tính
   ⛔ «đã rút» ở bất kỳ bản ghi nào ⇒ đưa lên ĐẦU báo cáo. ⚪ giữ nguyên là ⚪.
   (g) TỪNG VẤN ĐỀ (23/12/2026): chép nguyên khối «TỪNG VẤN ĐỀ …» của lượt 6c, gồm dòng so với số TRƯỚC, rồi trả lời thẳng ba câu:
   mọi vấn đề đã được rà trong 35 ngày chưa (còn chủ đề nào thì nêu TÊN); mỗi vấn đề đã có đủ ở ba nơi chưa (bao nhiêu thiếu, thiếu
   ở nơi nào, lệnh bù lấy từ sổ); vấn đề nào chưa đạt chuẩn hoặc chưa đo được chuẩn. Vault vừa phóng làm mới ⇒ «⏳ đang làm mới, lượt
   sau đếm lại». Thẻ bác sĩ đã duyệt ✓ mà chưa vào dashboard ⇒ nêu mã thẻ, đưa vào việc cho phiên có người. Thư mục EndNote có bài mà
   hệ chưa có vấn đề ⇒ nêu tên và số bài, bác sĩ chọn có lập vấn đề hay không. Dòng «Rà định kỳ thư mục EndNote» phải có «chưa vào phiếu 0»;
   khác 0 ⇒ nêu tên từng thư mục và nói vì sao phiếu chưa đo lại được. Dòng «Con số của … khuyến cáo» chép nguyên: mục chờ đọc duyệt hay câu
   chưa đối chiếu với bài gốc là việc cho phiên có người, không gọi con số chưa đối chiếu là lợi ích. Cuối mục là
   đường dẫn `EBM-Dashboards/derivatives/SO-DO-PHU-VAN-DE.md`.
   (h) HÌNH ẢNH (26/12/2026; chuẩn chung mục 1b): báo cáo có mục «## Chẩn đoán hình ảnh» chép nguyên khối «CHẨN ĐOÁN HÌNH ẢNH — bác sĩ mở
   được ở đâu» mà lượt 6c in, rồi trả lời ba câu: mỗi vấn đề đã có ảnh thật, hoặc có lý do không cần chưa (vấn đề chưa xét thì nêu TÊN);
   bác sĩ mở được hình ảnh từ trang nào của Obsidian, nhóm và thẻ nào của EndNote, mục nào của mặt tiền; chủ đề giám sát của mọi bảng
   hình ảnh đã quét đạt trong 35 ngày chưa. Dòng ✗ giữ nguyên lệnh kèm theo, là việc cho phiên có người; ⚪ giữ nguyên là ⚪.
RÀNG BUỘC BẤT BIẾN:
- CHỈ THU THẬP/BẢO TRÌ + CANDIDATE: kết quả vào hàng ứng viên; không dựng/sửa dashboard, không đổi decision/gradeLevel, không tự
  áp dụng lâm sàng, không tự duyệt thẻ thay bác sĩ, không sửa `EBM-Dashboards/watchlist.json` (đề xuất chỉ nằm ở
  watchlist.de-xuat.json, bác sĩ duyệt mới chép); Cổng A/B của bác sĩ nguyên vẹn.
- KHÔNG tự mở agent, Workflow hay làn Chrome. Bản nối tiếp dashboard (agent ≈ 0,5–0,8 triệu token/chủ đề), tóm tắt Word ⑨
  (≈ 0,3–0,6 triệu token/bài) và làn Chrome cho bài không OA CHỈ làm khi bác sĩ duyệt danh sách trong phiếu/gói.
- Mục «Áp dụng» MỚI chỉ xuất hiện sau khi bác sĩ duyệt bản nối tiếp; khi đó bộ năm của bản nối tiếp lo toàn văn/EndNote/⑨ như thường.
- Trần quét `--toi-da 8` (= trần công cụ) do bác sĩ quyết 16/12/2026; không tự đổi số này — hạ để tiết kiệm hạn mức NCBI hay nâng
  trần công cụ đều là quyết định của bác sĩ.
- Lượt lịch KHÔNG dựng bản nối tiếp dù hàng chờ đầy: chỉ khi bác sĩ đặt trần token (TQ-08) và duyệt danh sách trong phiên có người.
- Không PII. Kết thúc bằng «Cần bác sĩ kiểm chứng.»
