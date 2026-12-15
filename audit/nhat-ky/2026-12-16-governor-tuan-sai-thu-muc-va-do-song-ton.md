# 16/12/2026 — Governor tuần dừng ở 🔴 git vì thư mục tác vụ sai; dữ liệu đo sống tồn từ 29/11

**Triệu chứng.** Cảm biến lịch nền báo «ebm-governor-nghien-cuu-tuan» kỳ 13/12/2026 18:30 KHÔNG TRỌN (mã 2).
`sync_safety_check` thường xuyên 🟡 vì tệp chưa commit (gương Cloud, sổ nguồn, cảnh báo, hồ sơ audit).

## Nguyên nhân gốc 1 — thư mục làm việc của tác vụ lịch

- Trong cấu hình tác vụ của app (`scheduled-tasks.json`), Governor tuần là tác vụ DUY NHẤT có thư mục làm việc
  `…/Claude AI/medical-ebm-automation`; SKILL giả định gốc «Claude AI». Mọi tác vụ khác đặt ở gốc.
- Hệ quả đo trên bản ghi phiên: lệnh `tools/…` báo «No such file»; lệnh đổi thư mục bị khôi phục về thư mục phiên.
  Lượt 06/12 tự chế `../tools/…` và chạy được (mã 1). Lượt 13/12 tự chế đường dẫn tuyệt đối; git trong
  `sync_safety_check` báo «fatal: Unable to read current working directory: Operation not permitted» cho cả hai repo
  ⇒ 🔴 ⇒ dừng ở bước 1 (mã 2). Danh sách quyền ở `.claude/settings.local.json` của GỐC không áp cho phiên mở ở
  thư mục con, nên lệnh tự chế nằm ngoài hợp đồng quyền. Cơ chế EPERM chính xác (sandbox/TCC) CHƯA chứng minh —
  chỉ chứng minh nó gắn với lệnh tự chế khi thư mục sai.
- Công cụ MCP `update_scheduled_task` KHÔNG đổi được thư mục; chỉ trang tác vụ trong app → Edit → Folder.

## Nguyên nhân gốc 2 — đẩy dữ liệu đo sống bị cắt bởi giới hạn giờ của hook

- `day_do_song_cloud.py` (bác sĩ 14/11: «Một chiều + tự động») được `tu_sua_chua.py --ap-dung` gọi trong hook
  SessionStart có `timeout: 60`. Số đo 16/12: `xuat_trang_thai_cloud.py` 73,8 s; `sync_safety_check` 3,74 s;
  pre-commit gốc 1–2,5 s. Lượt đẩy bị cắt âm thầm ⇒ commit đo sống cuối là fb373c2c (29/11).
- Chạy tay `day_do_song_cloud.py --ap-dung` 16/12 ⇒ commit 9e24bdab (4 tệp) — đúng hành động thiết kế.
  Gương đổi mỗi lần sinh (dấu giờ), nên cần lượt đẩy tự động chạy được, không phải dọn tay một lần.

## Cách vá

1. `tools/day_do_song_cloud.py --phong-nen`: có việc ⇒ khoá O_EXCL ở `~/.claude/ebm-khoa/` rồi phóng
   `--ap-dung --trong-nen` tách khỏi hook (theo khuôn `doi_chieu_ba_noi.py`); lượt nền LUÔN ghi
   `state/day-do-song-cloud.json` và LUÔN nhả khoá; chế độ kiểm in lỗi lượt nền gần nhất. `tu_sua_chua.py` gọi `--phong-nen`.
2. `tools/kiem_lich_nen.py`: đọc thư mục làm việc của từng tác vụ trong cấu hình app, so với thư mục SKILL giả định
   (`thu_muc_lam_viec`, mặc định gốc cây chính `ebm.cayChinh`) ⇒ 🟠 «sai_thu_muc» TRƯỚC kỳ kế, không đợi lượt hỏng.
3. `tools/sync_safety_check.py`: HEAD không giải được do lỗi QUYỀN vẫn 🔴 (không nới cổng) nhưng kèm gợi ý
   «lỗi quyền của tiến trình gọi git, chưa phải .git hỏng — kiểm thư mục làm việc».
4. SKILL Governor tuần: gặp «No such file» với `tools/…` ⇒ DỪNG lượt, không tự chế đường dẫn, tin nhắn cuối
   «🔴 LƯỢT GOVERNOR TUẦN KHÔNG CHẠY — THƯ MỤC LÀM VIỆC SAI…» kèm cách sửa (không thêm lệnh mới ngoài khai quyền).
5. Lượt đẩy đo sống commit THEO ĐƯỜNG DẪN (`git commit … -- <tệp>`), không commit cả chỉ mục: chạy nền song song
   phiên khác nên tệp người khác đã `git add` (vd `tu_keo_repo` nhận tệp giống từng byte trước khi tua nhanh) không lọt
   vào commit tự động lên master. Test `test_khong_cuon_tep_phien_khac_da_stage` đỏ trước khi vá, xanh sau.
6. Tệp chưa commit: hồ sơ `audit/*.md` + phụ lục + `tools/eval/agent_outputs/cafes_api_20261201-1118/` theo lệ
   được theo dõi ⇒ commit; `audit/**/*.docx` (bản xuất Word, 0 tệp trong lịch sử git của audit/) ⇒ `.gitignore`.

## Kiểm hồi quy

- Test: `tools/test_kiem_lich_nen_thu_muc_20261216.py` (7), thêm 4 test ở `test_day_do_song_cloud_20261114.py`,
  1 test ở `test_sync_safety_check.py`, khoá ngoài OneDrive ở `test_khoa_nen_ngoai_onedrive_20261129.py`.
  47 tệp test liên quan: 1149 passed (16/12).
- Đột biến 10/10 bị bắt rồi phục hồi xanh (cộng test commit theo đường dẫn đỏ trước khi vá): so sánh thư mục luôn bằng · bỏ đổi sang cây chính · đọc sổ app khi
  test truyền sổ khai · lượt nền/lỗi phóng không nhả khoá · phóng khi không có việc · bỏ khoá · hook gọi lại
  `--ap-dung` đồng bộ · bỏ/gắn sai gợi ý lỗi quyền.
- Việc của bác sĩ trong app: trang tác vụ «Research Governor» → Edit → Folder = gốc «Claude AI». Đến khi đổi,
  `kiem_lich_nen.py` báo «sai_thu_muc» mỗi phiên.
