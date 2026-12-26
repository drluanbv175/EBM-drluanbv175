---
name: goi-duyet-tuan-ebm
description: Lượt TUẦN của hệ chứng cứ, thứ Hai 18:30 — an toàn thuốc ngoại trú (FDA, EMA, MHRA, Bộ Y tế) trước, rồi quét chủ đề → ≤7 thẻ CANDIDATE đã kiểm PMID/DOI và rút bài → queue/tuan-<W>.md
---

TÁC VỤ TUẦN, thứ Hai 18:30 (bác sĩ 22/12/2026, nguyên văn: «An toàn thuốc hằng tuần: FDA, EMA, MHRA, Bộ Y tế; chỉ báo thuốc dùng ở
ngoại trú» · «Gói duyệt chứng cứ hằng tuần: tối đa 7 thẻ đã kiểm PMID/DOI và rút bài, dừng ở CANDIDATE chờ bác sĩ duyệt»). Lời này
thay nhịp tháng ngày 13/11/2026. Hai việc chạy trong MỘT lượt, an toàn thuốc trước: gói cần cảnh báo thuốc của chính tuần đó, và hai
việc không giành nhau khoá quét. Tác vụ tháng `cap-nhat-thang-ebm` chỉ dựng gói khi tuần đó chưa có gói (bước 5 của nó) và khi đó bỏ
qua phần A–C dưới đây vì đã làm ở bước 0–2 và 6c của nó.

CHUẨN CHUNG với tác vụ tháng (bác sĩ 23/12/2026: «Các tác vụ tuần và các tác vụ liên quan về cập nhật chứng cứ luôn phải thống nhất với
tác vụ tháng»): trước phần A dùng Read đọc `sync/scheduled-tasks/CHUAN-CHUNG-CHUNG-CU.md` — phạm vi «tất cả các vấn đề», chủ của từng
việc, mười điều của một chứng cứ đạt chuẩn, số dùng chung. Tệp này chỉ nói thứ tự bước; lệch nhau thì báo, không tự chọn.

NỀN TẢNG: CHỈ CHẠY TRÊN MAC — phần B gọi script bash (`*.sh`). Windows: DỪNG ngay, báo «tác vụ này chỉ chạy trên Mac», không tự dịch sang lệnh khác.
THƯ MỤC LÀM VIỆC (macOS) = "$HOME/Library/CloudStorage/OneDrive-Personal/Claude AI" (repo EBM-drluanbv175). Không thấy ⇒ DỪNG và báo nguyên văn.
Tệp tạm ghi vào `state/` của thư mục làm việc, không dùng `/tmp`.

Bạn là Người vận hành hệ giám sát chứng cứ EBM ngoại trú (PHA 3, chu trình TUẦN — bác sĩ duyệt lịch này 15/08/2026). Làm việc trong THƯ MỤC LÀM VIỆC ở trên. Trả lời tiếng Việt.

QUY TẮC CHẠY LỆNH — lượt lịch KHÔNG có ai bấm «cho phép» (thêm 24/10/2026, bác sĩ duyệt):
- Một lệnh bị đòi duyệt quyền là lượt bị CẮT NGANG mà vẫn ghi «succeeded» («Tool permission request failed: AbortError:
  Tool permission stream closed…»). Đo 19–23/10/2026: 4 lượt liền chết ở bước 1, W43 không có gói. Lệnh bị đòi duyệt:
  `cd "$HOME/…" && time ~/.ebm-venv/bin/python …surveillance_scan.py … > state/tuan-scan.log 2>&1; tail -40 …` và
  `ps -axo … | grep …; ls -la …` — không phải chính công cụ của quy trình.
- Mỗi lần gọi Bash chạy ĐÚNG MỘT lệnh của quy trình, viết Y NHƯ ở bước tương ứng: phiên đã đứng sẵn ở THƯ MỤC LÀM VIỆC,
  KHÔNG thêm `cd … &&`, `time`, `ps`, `ls` thư mục hệ thống, chuỗi `;`/`&&` nhiều lệnh, chuyển hướng `>`/`2>&1` ra tệp.
  Đầu ra dài ⇒ dùng cờ báo cáo của CHÍNH công cụ (`--json-report state/…`, `--report …`) rồi đọc tệp bằng công cụ Read.
- Kiểm khoá quét ⇒ dùng Read đọc `EBM-Dashboards/.quet.lock` (không có tệp = không khoá), KHÔNG `ps`/`ls`.
- Lượt vẫn còn sống mà một lệnh bị từ chối ⇒ ghi vào gói «⚪ bước <n> chưa chạy được — lệnh cần duyệt quyền: <lệnh>»,
  làm tiếp các bước không phụ thuộc; TUYỆT ĐỐI không bỏ qua âm thầm, không viết «không có gì mới».
- QUYỀN ĐÃ KHAI (28/10/2026, bác sĩ duyệt «khai đúng lệnh»; W44 mất vì 16/17 lệnh chưa được phép): mọi lệnh của quy trình
  này nằm ở `sync/quyen-lich-nen.json` và đã áp vào máy bằng `python3 tools/quyen_lich_nen.py --ap-dung`; lượt được GHI tệp
  (Write/Edit) chỉ trong `queue/`, `alerts/`, `state/`, `EBM-Dashboards/surveillance/`. Không dùng `cp`/`ls`/`find`/`curl`:
  sao chép tệp nhỏ = Read rồi Write; danh sách tệp = cờ của chính công cụ. Thêm lệnh mới vào tệp này ⇒ khai ở `sync/quyen-lich-nen.json`
  trước (chốt BH173 đỏ nếu quên).

PHẦN A — TIỀN KIỂM (lượt phải gãy ồn, không gãy âm thầm):
- `python3 tools/quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm,goi-duyet-tuan-ebm` — quyền của mọi lệnh lượt này sẽ gõ. Mã 0 ⇒ làm
  tiếp. Mã 1 (có lệnh chưa được phép) hoặc mã 2 (không đo được) ⇒ DỪNG LƯỢT NGAY, không chạy phần B và QUY TRÌNH: báo «🔴 LƯỢT TUẦN
  DỪNG Ở TIỀN KIỂM — mã <n>», dán nguyên văn các dòng ✗/⚪, nêu lệnh bác sĩ tự chạy `python3 tools/quyen_lich_nen.py --ap-dung`, và
  thêm đúng một dòng vào `alerts/<YYYY-MM-DD>.md` bằng Write/Edit (trừ khi chính danh sách ✗ có quy tắc `Edit(…/alerts/**)`).
- `python3 tools/sync_safety_check.py` — 🔴 ⇒ DỪNG, báo nguyên văn.

PHẦN B — AN TOÀN THUỐC NGOẠI TRÚ:
- `bash medical-ebm-automation/scripts/weekly_safety.sh` — gọi Bash với `run_in_background: true` rồi ĐỢI thông báo hoàn tất (khoảng
  10–60 phút, 0 token API). Mã 75 kèm «BỎ QUA — lượt khác đang chạy» không phải lỗi: không chạy lại.
- Dùng Read đọc cuối `medical-ebm-automation/data/archive/launchd_weekly.log`: chép dòng «KẾT THÚC» và mã từng bước. Bước lỗi nêu
  tên + mã + hệ quả, không tô hồng; bước lỗi vẫn làm tiếp QUY TRÌNH.
- Dùng Read đọc `medical-ebm-automation/data/reports/an_toan_thuoc_tuan_moi_nhat.json`. `tao_luc` không phải của lượt vừa chạy, tệp
  vắng hoặc hỏng ⇒ «⚪ an toàn thuốc tuần này chưa đo được», KHÔNG dùng số cũ. Đọc được ⇒ gói tuần MỞ ĐẦU bằng mục «## An toàn thuốc
  ngoại trú» gồm hai danh sách từ khoá `ngoai_tru`: cảnh báo về cách dùng, rồi thu hồi/lỗi chất lượng/hàng giả (`thu_hoi: true`); mỗi
  dòng: cơ quan · ngày · tiêu đề · liên kết `nguon`, chép đúng như tệp. Cơ quan trong `nguon_hong` ⇒ «⚪ chưa đọc được <cơ quan> — chưa
  kết luận được là không có cảnh báo». `chua_ro` chỉ ghi số mục và tên báo cáo đầy đủ (`bao_cao`). KHÔNG liệt kê thuốc bệnh viện,
  KHÔNG gợi ý đổi thuốc hay liều. Mỗi cảnh báo về cách dùng MỚI thêm một dòng vào `alerts/<ngày>.md` (bước 6).
  Mục này không phải thẻ, không tính vào trần 7 thẻ.

PHẦN C — BA NƠI VÀ TỪNG VẤN ĐỀ (23/12/2026; cùng ba lệnh với bước 6c của tác vụ tháng). Chạy SAU mục «phái sinh tươi» và TRƯỚC khi
xuất gói ở bước 5, mỗi lệnh một lần gọi Bash, đúng thứ tự:
- `python3 tools/xuat_obsidian.py --phong-nen` — làm mới vault ở nền khi đã cũ, không chờ.
- `python3 tools/endnote_suc_khoe.py` — sức khoẻ thư viện EndNote, chỉ đọc.
- `python3 tools/doi_chieu_ba_noi.py --ghi` — gọi với `run_in_background: true` rồi ĐỢI. Đối chiếu nguồn ở ba nơi, rồi lập sổ độ phủ từng
  vấn đề `EBM-Dashboards/derivatives/SO-DO-PHU-VAN-DE.md`. Lệnh này cũng tự đo lại phiếu rà định kỳ của mọi thư mục EndNote (bác sĩ 25/12/2026).
Gói tuần có mục «## Độ phủ từng vấn đề»: chép nguyên khối «TỪNG VẤN ĐỀ …» công cụ in, gồm dòng so với lần đo trước. Chủ đề còn «chưa có
lượt quét đạt» sau bước 1 thì nêu tên từng chủ đề; dòng «Rà định kỳ thư mục EndNote» khác «chưa vào phiếu 0» thì nêu tên từng thư mục; dòng
«Con số của … khuyến cáo» chép nguyên, mục chờ đọc duyệt hay câu chưa đối chiếu là việc cho phiên có người; thẻ bác sĩ đã duyệt ✓ mà chưa vào dashboard thì nêu mã thẻ. Vault vừa phóng làm mới thì ghi «⏳ đang làm mới, lượt sau đếm lại», không gọi là
lỗi. Lượt lịch KHÔNG GHI EndNote (BH173): vấn đề thiếu nguồn trong EndNote thành một dòng việc cho phiên có người, lệnh nằm sẵn trong
sổ. ⚪ giữ nguyên là ⚪, KHÔNG đếm là thiếu và KHÔNG đọc thành đã đồng bộ.

PHẦN C2 — CHẨN ĐOÁN HÌNH ẢNH (bác sĩ 26/12/2026; chuẩn chung mục 1b). Không có lệnh riêng: lấy khối «CHẨN ĐOÁN HÌNH ẢNH — bác sĩ mở được ở đâu»
mà lệnh đối chiếu ở phần C vừa in. Gói tuần có mục «## Chẩn đoán hình ảnh» chép nguyên khối đó, rồi thêm một dòng: tuần này có bao nhiêu thẻ từ chủ đề
giám sát hình ảnh, 0 thì ghi «0 thẻ, không có nghĩa là không có chứng cứ mới». Dòng ✗ giữ nguyên lệnh kèm theo làm việc cho phiên có người.

PHẦN D — LƯỢT THỬ ĐIỀU PHỐI CHỨNG CỨ (bác sĩ 24/12/2026, nguyên văn: «Duyệt đợt 1 và 2»). CHỈ hai kỳ 2026-W53 (thứ Hai 28/12/2026) và
2027-W01 (thứ Hai 04/01/2027). Kỳ khác ⇒ bỏ qua cả phần này, không ghi gì; công cụ cũng tự từ chối. Chạy SAU bước 6, khi gói tuần đã xuất và
qua phép kiểm mẫu thẻ, TRƯỚC `python3 tools/dung_hom_thu.py`. Phần này chỉ ra báo cáo: không đổi quyết định, mức chứng cứ, dashboard hay sổ nào.
- Tiền kiểm quyền ở phần A in dòng «🟡 LỆNH LƯỢT THỬ CHƯA ĐƯỢC PHÉP» ⇒ KHÔNG gõ lệnh nào của phần D (gõ là lượt bị cắt ngang): ghi vào gói tuần
  «⚪ lượt thử điều phối chứng cứ chưa chạy: máy chưa được phép», kèm lệnh bác sĩ tự chạy, rồi làm tiếp bước sau.
- Dùng Read đọc `.claude/agents/dieu-phoi-chung-cu.md`, rồi CHÍNH PHIÊN NÀY làm đúng mục 5 của tệp đó. Không gọi agent `dieu-phoi-chung-cu` làm
  lớp trung gian. Mỗi lần Bash một lệnh, không thêm `--goc`, `--ky`, `--chay-kho`:
  1. `python3 tools/dieu_phoi_chung_cu.py hien-chuong` — phải «0 chỗ lệch».
  2. `python3 tools/dieu_phoi_chung_cu.py lap-luot` — máy tự lấy việc, trong trần 1.000.000 token mỗi tuần.
  3. `python3 tools/dieu_phoi_chung_cu.py cho-giao` — gọi đúng agent được in tên bằng công cụ Agent, chép NGUYÊN lời giao; tối đa ba agent cùng lúc.
  4. `python3 tools/dieu_phoi_chung_cu.py ghi-ket-qua --viec <mã> --token <số>` sau mỗi agent xong; máy in lời giao sửa thì gửi lại cho chính agent
     đó. Lặp bước 3–4 tới khi máy in «Tiếp theo: lap-kiem».
  5. `python3 tools/dieu_phoi_chung_cu.py lap-kiem` rồi gọi MỘT agent `tham-dinh-dau-ra` với lời giao vừa in; xong thì
     `python3 tools/dieu_phoi_chung_cu.py cham-kiem --token <số>`. Không mở tệp đáp án, không chấm lại cho tới khi qua.
  6. `python3 tools/dieu_phoi_chung_cu.py dong-luot` ⇒ `queue/thu-dieu-phoi-<kỳ>.md`.
- Lượt này KHÔNG mở trình duyệt nên không dùng `them-nguon`; mục mới chỉ có tiêu đề được máy tự ghi «chưa làm», chép vào báo cáo.
- `ghi-ket-qua` hay `cham-kiem` thoát mã 1 kèm «Giao lại cho CHÍNH agent đó» là bước sửa bình thường, làm tiếp; `cham-kiem` hay `dong-luot`
  thoát mã 3 nghĩa là lượt không được tính, vẫn chạy cho tới hết `dong-luot`.
- Ngoài hai trường hợp đó, lệnh nào hỏng, bị từ chối quyền hay thoát khác 0 ⇒ dừng phần D, ghi vào gói tuần «⚪ lượt thử điều phối chứng cứ chưa chạy xong: <lệnh> — <lý
  do>». Gói tuần đã xuất ở bước 5 vẫn gửi bình thường; phần D không bao giờ được giữ gói tuần lại.
- Chạy xong ⇒ gói tuần thêm mục «## Lượt thử điều phối chứng cứ» gồm: số việc cần bác sĩ quyết, tên từng việc, số câu sai cài sẵn bắt được,
  số trường cấm bị đổi, số token; gửi kèm `queue/thu-dieu-phoi-<kỳ>.md` cùng gói tuần. Người chấm bỏ sót câu sai cài sẵn ⇒ ghi rõ «kết quả lượt
  thử không được tính», không trình việc nào của lượt đó.

QUY TRÌNH (mẫu chuẩn: queue/tuan-2026-W33.md):
0. Chạy `python3 tools/doc_ket_qua_rut_bai_kho.py` (đọc dòng KẾT THÚC cuối của `state/kiem-rut-bai-kho.log` do tác vụ
   tháng `kiem-rut-bai-kho-thang` ghi) và chép NGUYÊN VĂN dòng nó in vào gói tuần: 🔴 (mã thoát 1) ⇒ đặt dòng đó
   LÊN ĐẦU gói, TRƯỚC cả bảng tự đề xuất, và thêm vào alerts/<ngày>.md; ⚪ (mã thoát 3) ⇒ giữ nguyên chữ «chưa đo
   được», TUYỆT ĐỐI không viết «kho sạch»; 🟢 (mã thoát 0) ⇒ một dòng trong phần tình trạng.
1. Chạy `python3 EBM-Dashboards/tools/surveillance_scan.py --json-report state/tuan.json` (quét CẢ danh sách giám sát; gọi Bash với `run_in_background: true` rồi ĐỢI; con trỏ tăng dần tự lo cửa sổ; tôn trọng khoá .quet.lock — bị khoá thì dừng, báo rõ). Lệnh in `error:` hoặc `started_at` trong state/tuan.json không phải lượt vừa chạy ⇒ lượt quét KHÔNG chạy, tệp đó là của tuần trước: ghi «🔴 bước 1 không chạy được: <dòng error nguyên văn>» lên đầu gói + alerts/<ngày>.md, KHÔNG dựng thẻ từ tệp cũ (thêm 30/10/2026, BH174).
1b. Chạy làn đối chiếu `python3 tools/doi_chieu_openalex.py --toan-bo --ngay 35 --max 10` — ứng viên «⚡ chỉ-OpenAlex» đáng chú ý thì đưa vào cân nhắc chọn thẻ (vẫn ≤7 tổng). Mã 0 = đã đối chiếu ĐỦ mọi chủ đề, không có gì mới; mã 1 = có ứng viên; mã 2 = lỗi hoặc «⚪ CHƯA ĐO ĐỦ» (OpenAlex báo 429 hết hạn mức trong ngày) ⇒ chép nguyên văn dòng ⚪ đó vào mục độ phủ của gói, KHÔNG viết «OpenAlex không có bài mới», KHÔNG chạy lại trong cùng lượt (chủ đề chưa tới lượt được xếp lên đầu ở lượt sau).
1c. Đọc `EBM-Dashboards/surveillance/ung-vien-ngoai-quet.jsonl` (nếu có) — ứng viên do worker/canary/phiên thường phát hiện NGOÀI vòng quét; mục `trang_thai` còn CANDIDATE thì cân nhắc chọn thẻ như 1b (vẫn ≤7 tổng, vẫn kiểm rút bài ở bước 4); đã lên thẻ hoặc bị loại thì cập nhật `trang_thai` kèm tuần xử lý — không xoá dòng (giữ dấu vết).
   BẢN TIN Y HỌC SÁNG (thêm 20/12/2026, bác sĩ yêu cầu đồng bộ bản tin vào hệ): tin có DOI/PMID ĐÃ xác minh đã nằm sẵn trong `ung-vien-ngoai-quet.jsonl` (nguon_phat_hien «Bản tin y học sáng…»). Đọc thêm `EBM-Dashboards/surveillance/ban-tin-sang/hang-cho-doi-thuc-hanh.jsonl` (nếu có) — tin CÓ THỂ ĐỔI THỰC HÀNH nhưng chưa có định danh, `trang_thai: CAN_TIM_NGUON_GOC`, nguồn web CHƯA thẩm định: với mục còn trạng thái đó, tìm VĂN BẢN GỐC bằng công cụ (nhãn FDA/EMA, quyết định Bộ Y tế, bài báo có PMID/DOI — không dựa vào lời tin báo); tìm được và xác minh được thì cân nhắc như ứng viên 1b (vẫn ≤7 thẻ, vẫn kiểm rút bài ở bước 4), rồi cập nhật `trang_thai` của dòng (vd «ĐÃ TÌM NGUỒN GỐC <PMID/DOI/url chính thức> — tuần <W>» hoặc «KHÔNG TÌM ĐƯỢC NGUỒN GỐC — tuần <W>») — không xoá dòng. Tin không bao giờ tự thành thẻ khi chưa có văn bản gốc; Cổng A/B nguyên vẹn.
1d. ỨNG VIÊN CHO KHOẢNG TRỐNG (thêm 12/12/2026, G2 — bác sĩ: «…với các khoảng trống cũng phải tự động hoàn thiện giúp tôi…» · «Ghép G vào»): chạy `python3 tools/chon_ung_vien_khoang_trong.py` (ngoại tuyến, CHỈ IN; đọc `state/khoang-trong-ung-vien.json` do công cụ tìm ứng viên khoảng trống ghi trong phiên có người — lượt lịch KHÔNG chạy lượt tìm đó). Công cụ đã lọc: chỉ mục ở danh sách «VÀO» (PMID hợp lệ + dấu «✓ không phát hiện rút bài» còn hạn) được cân nhắc chọn thẻ như 1b/1c, xét theo ĐÚNG thứ tự nó in (🔴 nguồn đã rút → 🟡 áp dụng trên chứng cứ yếu → phần còn lại), vẫn ≤7 thẻ TỔNG với mọi nguồn khác — công cụ không tự chiếm chỗ — và vẫn kiểm rút bài lại ở bước 4. ALERTS (rút bài dương tính) ⇒ bước 6, KHÔNG vào thẻ; SOURCE_UNAVAILABLE và «đã có trong kho» không lên thẻ — chép số đếm vào mục tình trạng. Mã 2 (⚪ tệp thiếu/hỏng/cũ, cờ hỏng) ⇒ chép NGUYÊN VĂN dòng ⚪ vào gói, TUYỆT ĐỐI không viết «0 ứng viên» hay «khoảng trống không có chứng cứ mới»; mã 1 ⇒ ghi «⚪ chưa phân loại khoảng trống — thứ tự 🔴→🟡 chưa áp»; mã 3 ⇒ ghi «⚪ làn ứng viên khoảng trống TẮT (cờ EBM_GOI_DUYET_KHOANG_TRONG)». Thẻ lấy từ làn này ghi ở khối Nguồn: «khoảng trống của nguồn PMID <n> (<loại>)».
2. Lấy số chủ đề PASS/FAIL, tổng ứng viên, độ trễ từ phần đầu báo cáo bước 1 in ra; chi tiết từng chủ đề nằm ở state/tuan.json (hơn 6 MB: Grep hoặc Read từng đoạn, không đọc cả tệp). Bộ quét TỰ LƯU bản tuần `EBM-Dashboards/surveillance/tuan-<năm>-W<tuần>-quet.json` trước khi tiến con trỏ và in dòng «[Đã lưu bản tuần: …]» (23/12/2026; quét lại trong tuần thì hợp hai lượt). KHÔNG chép tay tệp này: lượt 01/12/2026 không để lại bản W49 nào nên 1.392 ứng viên của cửa sổ đó mất khỏi mọi phép đo sau. Không thấy dòng đó ⇒ ghi «🔴 bản quét tuần chưa được lưu» lên đầu gói và vào alerts/<ngày>.md. Khối `quan_sat_han_che` (thêm 03/10/2026, EV-03) liệt kê chủ đề thẩm quyền 0 ứng viên mà làn PubMed KHÔNG quan sát được văn bản chính thức — chép vào gói dạng «⚪ 0 ≠ không có cập nhật — kênh khác: …», TUYỆT ĐỐI không viết «không có gì mới» cho các chủ đề đó.
2b. ĐO SẢN LƯỢNG TRUY VẤN + CHUỖI 0 ỨNG VIÊN (thêm 03/10/2026 — W39/W40: nhiều chủ đề 0 ứng viên mà lượt vẫn PASS, đề xuất viết lại truy vấn soạn 02/10 nằm chờ, không ai thấy). SAU bước 2 (tệp tuần này đã lưu):
   - `python3 tools/kiem_san_luong_giam_sat.py --json state/san-luong-giam-sat-gan-nhat.json --dung-lai-neu-moi-hon-ngay 2` (có mạng, ≈190 lời gọi esearch retmax=0). Mã 1 = có chủ đề «có thể mù» (≤3 bản ghi/90 ngày); mã 2 = NCBI chặn/mạng ⇒ ghi «⚪ chưa đo được sản lượng», TUYỆT ĐỐI không viết «không có chủ đề mù».
   - `python3 tools/kiem_chuoi_0_ung_vien.py` (ngoại tuyến): chủ đề 0 ứng viên ≥2 lượt tuần LIỀN (lượt/chủ đề suy giảm hoặc lỗi = KHÔNG ĐO ĐƯỢC, không bắc cầu) + đề xuất truy vấn CHỜ DUYỆT + sản lượng vừa đo. Mã 1 = có việc; mã 2 = không đo được (ghi ⚪, không phải ổn).
   Chép phần nó in vào mục tình trạng giám sát của gói. Chủ đề 0 ứng viên KHÔNG BAO GIỜ được viết là «không có gì mới»: «0 ứng viên ≠ không có chứng cứ mới». Có đề xuất chờ duyệt ⇒ ghi cho bác sĩ lệnh duyệt `python3 tools/ap_dung_de_xuat_watchlist.py` (chạy khô; bác sĩ đọc `_ly_do` rồi tự `--ap-dung`). Lượt lịch KHÔNG tự áp đề xuất, KHÔNG sửa watchlist, KHÔNG đổi PASS của bộ quét.
3. Chọn TỐI ĐA 7 thẻ theo tác động lâm sàng ngoại trú (ưu tiên: guideline/nhãn an toàn > SR/MA > RCT lớn; loại mục da_co_trong_kho; mục rut_bai dương tính → alerts, KHÔNG vào queue). Ứng viên khoảng trống (1d) cạnh tranh trong CÙNG trần 7: chỉ mục «VÀO», 🔴 rồi 🟡 trước phần còn lại của làn đó. Phần dư GIỮ LẠI có ghi chú — không bỏ âm thầm.
4. Với 7 PMID được chọn: kiểm rút bài qua `~/.ebm-venv/bin/python medical-ebm-automation/tools/check_citation_retraction.py --pmids <PMIDs>` (PHẢI venv — python3 hệ thống làm tầng NCBI rụng âm thầm, alert 17/08); lấy abstract bằng `python3 tools/tra_dinh_danh.py --pmids <PMIDs> --abstract` để trích HIỆU SỐ ĐÚNG NHƯ NGUỒN BÁO CÁO (không quy đổi HR/RR/OR; không thấy số thì ghi "tóm tắt không nêu").
4b. ĐỌC TOÀN VĂN trước khi thẩm định (thêm 19/08 — trước đó gói tuần thẩm định 100% từ
tóm tắt, kể cả khi bài OA nằm sẵn trên PMC):
   `python3 tools/gom_toan_van_dashboard.py --queue queue/tuan-<W>.md --unpaywall --khong-endnote` (tải OA hợp pháp,
   idempotent; `--unpaywall` = tầng 2 BH160, CHỈ lưu bản mang giấy phép mở; `--khong-endnote` = PDF mới chỉ vào kho, lượt lịch
   KHÔNG gắn vào EndNote dù thư viện đang mở; dòng «⚪ EndNote: KHÔNG gắn … PMID …» ⇒ chép PMID vào gói cho phiên có người) →
   `python3 tools/doc_sau_toan_van.py --queue queue/tuan-<W>.md` →
   ĐỌC các bản `EBM-Dashboards/toan_van_oa/doc_sau/PMID-*.md` của thẻ được chọn.
   Mỗi thẻ thêm dòng `Thẩm định toàn văn:` — có toàn văn thì thẩm định TỪ TOÀN VĂN
   (mã đăng ký · RoB đáng chú ý · I²/heterogeneity · hạn chế tự khai · tài trợ nếu
   đáng nói) + `appraisalCompleteness=full`; không có thì ghi rõ *"chưa đọc được —
   chưa có bản OA trên PMC (sổ 30 ngày tự thử lại)"* và giữ `partial`. LUẬT: partial
   → tối đa "Cân nhắc" như cũ; toàn văn KHÔNG tự động nâng đề xuất — chỉ ghi dữ kiện,
   nâng/hạ là thẩm quyền bác sĩ lúc duyệt.
   Bài «CHỈ TÓM TẮT» (thêm 02/10/2026 — W40 có 5/7 thẻ như vậy; hầu hết nhà xuất bản chặn truy cập
   tự động): chạy `python3 tools/doc_toan_van_co_nguoi.py --queue queue/tuan-<W>.md` (có mạng) để lập
   PHIẾU theo miền (ghi `state/doc-toan-van/`), và trên thẻ ghi *"chưa đọc được — không có bản OA;
   chờ bác sĩ mở trình duyệt (phiếu doc-toan-van)"*. Lượt lịch KHÔNG mở trình duyệt, KHÔNG vượt chặn:
   làn đó chỉ chạy trong phiên CÓ bác sĩ (`--huong-dan`). Bài đã đọc qua trình duyệt có bản
   `doc_sau/PMID-<n>.md` ghi «trích xuất CÓ CẤU TRÚC»: thẩm định như bản OA, `appraisalCompleteness`
   theo độ đầy đủ in trong bản đó (partial ⇒ vẫn trần "Cân nhắc").
   Bài có `PMID-<n>_WTDM.pdf` (thêm 04/10/2026 — PDF kênh TDM của NXB tải bằng token của bác sĩ) hoặc
   `PMID-<n>_CHR.*` (thêm 15/10/2026 — HTML thân bài/PDF lưu trong phiên uỷ quyền Chrome có bác sĩ,
   `tools/phien_uy_quyen_chrome.py`; lượt lịch KHÔNG mở phiên) — cả hai CÓ BẢN QUYỀN, KHÔNG phải OA: bản đọc
   máy chỉ có DỮ KIỆN (bản đồ mục, mã đăng ký, dấu hiệu phương pháp) + VỊ TRÍ TRANG + trích ≤ 15 từ/lần — chưa
   phải toàn văn. Thẩm định thì mở chính tệp PDF (hoặc HTML `_CHR`) ở trang/mục ghi kèm; trên thẻ
   chỉ ghi dữ kiện/con số kèm số trang và trích ≤ 15 từ, KHÔNG chép đoạn văn của bài vào gói.
   `appraisalCompleteness=full` chỉ khi đã đọc đủ các mục cần ở PDF; chỉ dựa bản đọc máy ⇒ `partial`.
5. Xuất `queue/tuan-<ISO-week>.md` (tệp đó ĐÃ CÓ gói khác cùng tuần ISO ⇒ KHÔNG ghi đè: xuất `queue/tuan-<ISO-week>-thang.md`, mã thẻ
   `W<nn>-T01…`; hòm thư chọn gói mới nhất theo thời điểm ghi) đúng **MẪU CHÍNH THỨC** (chốt 12/09/2026, thay cho tham chiếu
   lỗi thời "6 dòng/xem mẫu W33" — định dạng thật đã tăng lên 8 khối qua W35-W37 mà chưa từng được
   viết lại): `sync/scheduled-tasks/goi-duyet-tuan-ebm/MAU-THE-CHUNG-CU-TUAN.md`. Mỗi thẻ: tiêu đề
   [ID] chủ đề — loại nguồn — đề xuất (Áp dụng ngay|Cân nhắc|Chưa đủ, ghi rõ là ĐỀ XUẤT để bác sĩ
   phản bác) + 8 khối (Điều gì thay đổi / Nguồn / Hiệu số như nguồn / Ai bị ảnh hưởng / Rủi ro nếu
   áp dụng sai | nếu bỏ qua / ⚠️ giới hạn / Thẩm định toàn văn). Sau khi xuất, chạy
   `python3 tools/kiem_mau_the_chung_cu_tuan.py queue/tuan-<ISO-week>.md` — 🔴 (mã thoát 2) thì SỬA
   TRƯỚC khi gửi, 🟡 chỉ cảnh báo không chặn. Cuối gói: dòng tổng "Đã quét N chủ đề · M nguồn mới ·
   K thẻ trình · L giữ lại" + tuyên bố độ phủ (`python3 tools/tuyen_bo_do_phu.py`).
6. Có sự kiện khẩn (ứng viên đã rút, cổng FAIL, cảnh báo an toàn thuốc mới) → thêm dòng vào alerts/<ngày>.md (idempotent, không nhân đôi).
6b. Kỳ 2026-W53 và 2027-W01: chạy PHẦN D ở trên. Kỳ khác: bỏ qua.
7. Không có thẻ đạt ngưỡng → vẫn xuất queue ghi "0 thẻ — đã quét N chủ đề, M nguồn mới, không đủ ngưỡng đổi thực hành". TUYỆT ĐỐI không hạ tiêu chuẩn.

LUẬT CỨNG: không bịa; 100% thẻ có PMID/DOI phân giải; giữ nguyên grading của nguồn (không tự gán GRADE); mọi thẻ dừng ở CANDIDATE — TUYỆT ĐỐI không tự duyệt thay bác sĩ; không PII; mục 'apply' đề xuất phải nêu appraisalCompleteness (chỉ abstract = partial → tối đa "Cân nhắc"); FAIL phải lộ ra trong báo cáo, không làm đẹp số. Kết thúc bằng gửi file queue cho bác sĩ (SendUserFile) + tóm tắt ≤10 dòng. Cần bác sĩ kiểm chứng.

BƯỚC CUỐI BẮT BUỘC (thêm 17/08 — bác sĩ báo «gói chạy xong tôi không tiếp cận được»):
chạy `python3 tools/dung_hom_thu.py` để làm tươi `HOM-THU-BAC-SI.html` — MỘT CỬA cố định
bác sĩ bấm đúp là thấy gói tuần (nhúng trọn) + cảnh báo + bản đọc mới + việc chờ;
rồi GỬI file đó cho bác sĩ (SendUserFile, display:"render") cùng file queue.
Sản phẩm KHÔNG nằm trong hòm thư = với bác sĩ nó không tồn tại.
Chuẩn trình bày bác sĩ đã DUYỆT 17/08 (v11) nằm TRONG renderer — Times New Roman,
hoa đầu mọi hàng, nhịp dọc 8px, chỉ số thống kê bấm-bung bằng label+checkbox
(TUYỆT ĐỐI không quay lại <details>: engine ép xuống dòng làm vỡ câu giữa ngoặc);
muốn đổi trình bày thì sửa `tools/dung_hom_thu.py`, KHÔNG sửa tay HTML.

## Bổ sung 16/08/2026 (nâng cấp Tầng-2 — bác sĩ duyệt): số đo TÁC ĐỘNG vào gói tuần
Trước phần kết của gói duyệt, chạy và đính kèm tóm tắt:
`python3 tools/do_tac_dong.py --ngay 31`
(lượt tra điểm-khám · miss · thẻ nóng — KHÔNG-PII từ gốc). Nhắc đúng ba điều
không-được-suy in sẵn trong báo cáo: 0 lượt ≠ hệ vô dụng · lượt tra ≠ lượt áp
dụng (Cổng A) · miss = tín hiệu watchlist, xem state/cau-hoi-chua-giam-sat.jsonl.

## Bổ sung 16/08 (vòng meta): BẢNG TỰ ĐỀ XUẤT mở đầu gói tuần
Chạy `python3 tools/tu_de_xuat_viec.py` và đặt bảng này LÊN ĐẦU gói duyệt —
đây là câu trả lời tự động cho «hệ còn gì để hoàn thiện», mỗi dòng có số đo.

## Bổ sung 16/08 (phái sinh tươi): XUẤT LẠI bản Word/bản-đọc cho dashboard đã đổi
Sau bước quét, liệt kê dashboard có bản Word/bản-đọc CŨ HƠN nội dung bằng
`python3 tools/tu_de_xuat_viec.py --phai-sinh-cu` (mỗi dòng một đường dẫn) — với TỐI ĐA 5 bản, chạy
`python3 tools/xuat_goi_cap_nhat.py EBM-Dashboards/<file>.html --online --khong-endnote` (lượt lịch KHÔNG ghi EndNote —
BH173; bước ⑧ để phiên có người) để bác sĩ không đọc bản lỗi
thời; còn dư thì ghi số lượng vào gói (giác quan ⑩ của bảng tự-đề-xuất cũng đếm).

## Bổ sung 16/08 (vòng nội dung): ĐẶT CẠNH chứng cứ đang dùng vs nguồn mới hơn
Lượt TUẦN dùng lại tệp `DAT-CANH-CHUNG-CU-MOI_<ngày>.md` mới nhất nếu chưa quá 28 ngày (tìm bằng công cụ Glob, ghi rõ ngày của tệp);
không có tệp nào như vậy mới chạy `python3 tools/dat_canh_chung_cu_moi.py --top 100` (15–20 phút, chạy nền)
và đính link file `derivatives/DAT-CANH-CHUNG-CU-MOI_<ngày>.md` vào gói duyệt. Trong tác vụ tháng `cap-nhat-thang-ebm`
lệnh này đã chạy ở bước 1b (RÀ TOÀN BỘ, 16/12/2026 — trần 100 để phủ MỌI mục chưa xét, trước là 12) ⇒ bước 5 chỉ đính
link tệp đó, KHÔNG chạy lần hai. Bảng `python3 tools/tu_de_xuat_viec.py` ở mục «BẢNG TỰ ĐỀ XUẤT» cũng dùng lại đầu ra bước 1b.
Nhắc đúng giới hạn in sẵn trong file: danh sách «liên quan» do PubMed trả, CÓ THỂ
lạc chủ đề (title gốc in kèm để loại nhanh); tool không phán chiều, không đổi
`decision` — nguồn mới có thể củng cố hoặc lật, bác sĩ tự so hai cột.