# 03/12/2026 — Việc của người ở khâu chưa tới lượt bị trình trước khâu trước; cổng chỉ chặn vì cổng trước bị báo «hệ làm tiếp»

**Bối cảnh.** Bác sĩ giao các việc đang chờ mình quyết cho Research Governor. Sau khi gộp #488/#590, bác sĩ nhắn tiếp:
> «Gộp;Tiếp tục nâng cấp hệ thống nghiên cứu y khoa»

Lượt governor sau gộp cho «việc hệ 0». Hòm việc (`tu_de_xuat_viec.py`) vẫn còn ba tín hiệu mâu thuẫn quanh G5 của C1a, trong khi gói ký G2 (IRB) → G4 (SAP) chưa ký.

**Sự cố.** Đo trên cây chính:
- `buoc_dang_mo` ghi đúng: khâu đang mở G2, khâu cần hoàn thiện G5 ở `CHO_CONG_TRUOC` (chờ G2, G4 khoá).
- Governor vẫn ghi 👤 «chờ người [DATA_MANAGER]» cho 4 mục G5: G5-AUTO-04 hồ sơ vận hành, G5-AUTO-04b SDV, G5-AUTO-14 sai số nhập liệu, G5-HUMAN-01 phê duyệt G5. Nghĩa là trình người quản trị dữ liệu khi chưa có phê duyệt đạo đức. Bộ nguyên tắc duyệt (NTD-01) lại đổi dòng đó thành 🤖 «hệ làm», trong khi máy không có việc gì để làm.
- Trục nhất quán «SAP ↔ đặc tả phân tích G6» (cổng chịu trách nhiệm G4, G6, G10) ở mức «cần xem» bị trình 👤 «thống kê viên/PI duyệt đặc tả». Đặc tả G6 được dựng từ SAP G4 CHƯA KÝ, và thống kê viên còn có thể yêu cầu sửa SAP khi ký.
- `nguyen_tac_cong.py thong-bao` báo «G5 ĐANG CHẶN», với mọi lý do đều là «cổng tiền đề chưa đạt». Hòm việc in thành «🤖 phần của hệ chưa xong; hệ làm tiếp». Lệnh này cũng quét đề tài giả lập `gia-lap-C1a` (`study_kind: synthetic_test`), sinh dòng «🤖 G0 · gia-lap-C1a ĐANG CHẶN — hệ làm tiếp», mời hệ chạy lại G0 trên một bài diễn tập nhập liệu.

**Nguyên nhân gốc.**
1. Ở bước ② governor, việc ⏳ «chờ cổng tiền đề» chỉ áp cho việc HỆ (`cho_cong_truoc`). Việc NGƯỜI của cùng khâu vẫn vào 👤, dù bảng trách nhiệm đã khai `ket_luan: CHO_CONG_TRUOC` kèm danh sách cổng tiền đề.
2. Ở bước ⑤ governor, trục «cần xem» luôn vào 👤, không xét cổng chịu trách nhiệm có tới lượt hay chưa. Trường `cong_trach_nhiem` đã có sẵn trong JSON NQ nhưng không được dùng.
3. `nguyen_tac_cong.thong_bao` ghi luật «cổng chưa tới lượt (chặn vì cổng trước) KHÔNG báo», nhưng chỉ lọc theo `vi_tri`. Một khâu `KHAU_CAN_HOAN_THIEN` bị chặn chỉ vì cổng tiền đề vẫn lọt qua. Phép quét mặc định không loại `synthetic_test`, trong khi Research Governor đã loại.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation — nhánh `fix/governor-viec-nguoi-khau-sau-20261203`):
- `governor_nghien_cuu.cong_tien_de_chua_khoa`: khâu cần hoàn thiện còn chờ cổng tiền đề chưa khoá thì việc người của khâu đó vào ⏳, giữ vai và ghi rõ điều kiện tới lượt («G5 chờ G2, G4 khoá trước»). Cổng tiền đề đã khoá hết (dữ liệu mâu thuẫn) thì không hoãn.
- `governor_nghien_cuu.cong_xem_chua_toi_luot`: trục «cần xem» mà MỌI cổng chịu trách nhiệm đều chưa khoá, không phải khâu hiện hành và nằm sau khâu đang mở thì vào ⏳. Có cổng đã khoá (kể cả khoá ngoài thứ tự) hoặc cổng hiện hành thì trình ngay. Lệch kết cục chính (`vai_giai_quyet`) KHÔNG bao giờ hoãn.
- `nguyen_tac_cong.chi_chan_vi_cong_truoc`: cổng chưa khoá mà mọi lý do chặn đều là «cổng tiền đề chưa đạt» thì không báo. Cổng ĐÃ khoá thì luôn báo.
- `nguyen_tac_cong.la_de_tai_gia_lap`: phép quét mặc định bỏ `synthetic_test`. Gọi `--study` đích danh vẫn báo. Không đọc được `study_meta` thì vẫn báo (fail-closed).
- Dạy agent `dieu-phoi-nghien-cuu` cùng lúc (PR này).

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_governor_viec_nguoi_khau_sau_20261203.py`: 18 ca. Đột biến 18/18 bị bắt; tệp phục hồi đúng byte.
- 407 test liên quan đạt (`governor_nghien_cuu` · `nguyen_tac_cong` · `buoc_dang_mo`). Ruff sạch.
- Đo thật (bản vá chạy trong tiến trình trên exports cây chính, chỉ đọc, không ghi lượt):
  - BTM: CHO_NGUOI, 👤 3 (G2: PI ×1, IRB ×2 — đúng khâu đang mở).
  - C1a: CHO_NGUOI, 👤 0, gói ký G2 → G4, ⏳ 11 (4 việc G5 kèm vai DATA_MANAGER và đặc tả G6).
  - Tổng: vỡ khoá 0 · việc hệ 0 · ⏳ 13 · 👤 3 · gói ký 2 · cổng chặn 0 · ⚪ 0.

**Bài học.**
- Thứ tự khâu áp cho cả việc NGƯỜI, không chỉ việc hệ. Trình người ký/xác nhận một khâu khi khâu trước chưa khoá vừa làm phí công người, vừa trái nguyên tắc đạo đức: chưa có IRB thì chưa có dữ liệu để quản trị.
- Một luật đã ghi trong chú thích («chặn vì cổng trước thì không báo») mà mã không kiểm được thì không phải là luật. Mỗi luật phải có test chạm đúng dòng thi hành.
- Phạm vi «đề tài thật» phải là MỘT định nghĩa dùng chung giữa governor, cổng và hòm việc. Lệch phạm vi sinh việc ma.

Cần bác sĩ kiểm chứng.
