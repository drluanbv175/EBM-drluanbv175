# 15/12/2026 — Ba vai rà độc lập: thống kê viên phản biện, phản biện độc lập, cố vấn tác giả

**Lời bác sĩ (nguyên văn):**
- «Xây dựng cho tôi 3 Agent cho hệ thống nghiên cứu y khoa đang hoàn thiện,việc xây dựng hoàn thiện hãy cập nhật vào hệ
  thống giúp tôi ;Xây dựng 3 Agent : Agent 1: Statistical Reviewer (Thống kê viên);Agent 2: Independent Reviewer (Phản
  biện độc lập);Agent 3: Author Advisor (Tác giả khoa học) đạt tất cả các tiêu chuẩn quốc tế tốt nhất cho tôi»
- (giữa lượt) «Hãy kiểm tra lại toàn hệ thống để xây dựng cho phù hợp vì đang Chuyển tiêu chí người sang máy để hệ
  thống đạt trạng thái tự động tốt nhất»

**Đo trước khi dựng (15/12/2026):**
- Bản đo `audit/DO-LAI-HOAN-THIEN-TU-DONG-TUNG-CONG_20261213.md`: tiêu chí `HUMAN` còn lại là chữ ký hoặc quyết định theo
  chuẩn quốc tế (ICH E9, COPE, ICMJE). Phần dữ kiện của chúng máy đã kiểm được; chữ ký thì không chuyển được.
- Đường chuyển rõ nhất: G8-HUMAN-01 nay nhận bản nhận xét của lượt Claude API có tệp nguồn gốc (bác sĩ 13/12: «phản
  biện độc lập sẽ dùng API Claude»; NTC-G8-1 sửa theo «TQ-11 G8 duyệt A» 14/12). Chữ ký G8 vẫn là của người.
- Thống kê viên ký SAP vẫn là người (bác sĩ 13/12: «PI và thống kê viên ký SAP (ICH E9)»).
- `PHAN_CONG` của `hoi_dong_cong.py` đã gán mỗi tiêu chí HUMAN cho «VAI@nhiệm vụ»: nhiệm vụ sau «@» phải chuẩn bị đủ hồ
  sơ và lệnh cho người ký. Chưa có vai nào RÀ phần chuẩn bị đó trước khi tới tay người ký.

**Đã dựng:**
- Ba agent nghiên cứu mới (64 → 67; 42 → 45 nghiên cứu): `thong-ke-vien-phan-bien`, `phan-bien-doc-lap`,
  `co-van-tac-gia`. Mỗi agent có mục §3A «Phần MÁY của tiêu chí người»: bảng mã HUMAN → việc máy kiểm trước → phần còn
  lại cho người, kèm lệnh chỉ đọc (`gN_quality_gate.py`, `kiem_cheo_g6.py trang-thai`, `dung_goi_ky.py` chạy khô).
- `phan-bien-doc-lap` vận hành đường máy của G8-HUMAN-01: chạy khô `phan_bien_doc_lap_api.py` ước chi phí; chỉ gọi
  `--goi-api` khi điều phối chuyển kèm NGUYÊN VĂN lời bác sĩ duyệt chi; rồi kiểm tệp nguồn gốc và G8-HUMAN-01/04/05/06.
- Chấm chéo trong hội đồng cổng (nối CUỐI `cham_chuyen_mon`, nên biên bản và lô API cũ không đổi):
  G1-T3 · G9-T1 ← `co-van-tac-gia`; G3-T1 · G4-T1 · G6-T1 · G8-T1 ← `thong-ke-vien-phan-bien`;
  G7-T1 · G8-T1 ← `phan-bien-doc-lap`.
- Chữ nhiệm vụ G8-T1 còn ghi «bản nhận xét do người phản biện THẬT viết», lệch NTC-G8-1 đã duyệt ⇒ sửa ở `hoi_dong_cong.py`
  và `dieu-phoi-g8.md` (mục tiêu + bảng §3); khối trách nhiệm `binh-duyet.md` sinh lại.
- Định tuyến `intent.py`: ba luật đứng TRƯỚC vai làm và vào `VIEC_LE_MANH`. Cố ý KHÔNG dùng «thống kê viên» trần
  («PI và thống kê viên ký SAP» là chữ ký người) và «quyền tác giả» trần (tiếng Việt còn nghĩa bản quyền).
- Giám sát `giam_sat_agent.py` GS-02/GS-03 phủ thêm ba agent: bản sao y khoa phải trùng byte; rào «không ký» phải có.

**Không làm:** không ký, không đổi `PHAN_CONG` (mỗi tiêu chí vẫn ĐÚNG MỘT bên chịu trách nhiệm), không giành chủ G4/G8/G9,
không đổi sổ plugin (`independent_review` vẫn của `binh-duyet`), không sửa `dieu-phoi-nghien-cuu.md` và
`config/phan_cong_cong_cu.json` (đang có PR #667/#785 của phiên khác).

**Kiểm:** `tieu_chuan_hoan_thien.py`: agent 67/67 · điều phối 13/13 · công cụ 6/6. `kiem_suc_khoe_agent.py` PASS 67.
`verify_agent_routing.py` không tham chiếu treo, tiêu đề khớp 67. Test định tuyến mới + ba đột biến (bỏ luật, thêm
«thống kê viên» trần, bỏ khỏi `VIEC_LE_MANH`) đều đỏ đúng chỗ rồi xanh lại. Chuẩn trích dẫn trong ba agent: 25 PMID kiểm
rút bài bằng `check_citation_retraction.py`, không bài nào bị rút.

**Sửa sau rà lại (cùng ngày):** đối chiếu §3A với `hoi_dong_cong.PHAN_CONG` (đo: 166 AUTO / 64 HUMAN = 72,2%) thấy bản đầu
bỏ sót 5 tiêu chí người trong phạm vi vai — `thong-ke-vien-phan-bien` thiếu G3-HUMAN-04 · G3-HUMAN-06 · G4-HUMAN-02;
`co-van-tac-gia` thiếu G7-HUMAN-03 · G9-HUMAN-05A. Nguyên nhân gốc: bảng chép tay từ trí nhớ về cổng, không sinh từ
nguồn sự thật. Đã thêm 5 dòng; phòng tái diễn bằng chốt ở repo y khoa
`tests/test_ba_vai_ra_doc_lap_phu_tieu_chi_nguoi_20261215.py` đọc mã HUMAN từ `PHAN_CONG` (cổng thêm tiêu chí người mà
agent chưa có dòng ⇒ đỏ) + 9 đột biến `BVR-*` (`config/dot_bien/ba-vai-ra-doc-lap-20261215.json`), cả 9 bị bắt.
Phân loại nháp 64 tiêu chí HUMAN thành giữ người / máy soạn người xác nhận / chuyển AUTO (phiên đám mây chuyển sang,
chưa có lời bác sĩ duyệt) KHÔNG được áp: đổi loại tiêu chí của cổng là quyết định thẩm quyền — §3A chỉ làm phần máy,
loại tiêu chí giữ nguyên.
