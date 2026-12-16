# Kế hoạch B — đưa phần git ra khỏi OneDrive (22/11/2026)

Bác sĩ duyệt «A + B» ngày 22/11/2026. Phần A (gỡ vòng lặp hiện tại) đã làm. Tài liệu này là KẾ HOẠCH cho B; chưa thi công.

## 1. Vì sao cần B

- OneDrive có cơ chế chống xoá hàng loạt. Khi thấy hàng nghìn tệp biến mất, nó giữ lệnh xoá lại, hỏi «Remove files from OneDrive?», rồi **tự khôi phục ngược** tệp về máy. Log 22/11 ghi rõ `RestoreLocalPendingDeletes`.
- Git sinh ra chính kiểu thay đổi đó, và sinh liên tục:
  - `git gc` dồn gói xoá hàng nghìn tệp đối tượng lẻ (06:43: 1.144 tệp);
  - mỗi worktree có thư mục ghi chú riêng trong `.git/worktrees`, gỡ worktree là xoá chúng;
  - `.git/index` đổi sau mỗi lệnh git.
- Hậu quả đo được ngày 22/11:
  - hộp «Remove» không bao giờ tắt; bấm xong là có đợt mới;
  - OneDrive ghi log 70–170 MB/phút trong lúc quét lại;
  - tệp WAL của OneDrive phình lên 1,7 GB.
- Microsoft cũng nói git đặt trong OneDrive xưa nay không được hỗ trợ tốt ([Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/5693495/onedrive-asks-to-delete-these-13888-items)).

## 2. Hiện trạng (đo 22/11/2026)

| Mục | Số đo |
|---|---|
| Repo gốc `Claude AI` | 34 mục cấp đầu thuộc git / 180 mục (phần còn lại là dữ liệu, cố ý ngoài git) |
| Repo y khoa `medical-ebm-automation` | lồng trong repo gốc; dữ liệu ngoài git: `data/` (~5.000 mục), một phần `exports/` |
| Remote | `drluanbv175/EBM-drluanbv175`, `drluanbv175/medical-ebm-automation` |
| Tệp `.py` tìm thư mục dữ liệu bằng `Path(__file__)` | 375 |
| Cấu hình máy ghi cứng đường dẫn OneDrive (launchd, lịch nền, settings) | 27 |
| Công cụ nhắc tới `.git` (không tính test) | 20; ít nhất 1 cái giả định `.git` là THƯ MỤC (`tools/cai_plugin_phien_cloud.py:199`) |
| Worktree phiên mới | đã đặt ở `~/claude-worktrees` (ngoài OneDrive/iCloud) |
| Git tự dồn gói | đã TẮT ở cả 2 repo (`gc.auto=0`, `maintenance.auto=false`) |

## 3. Hai phương án

### B1 — Tách riêng thư mục `.git` ra ngoài OneDrive, cây làm việc giữ nguyên (KHUYẾN NGHỊ)

**Ý tưởng:** chỉ dời phần ruột git (`.git/`) của mỗi repo ra `~/.ebm-git/<repo>.git` trên Mac. Trong OneDrive, `.git` được thay bằng một **tệp** một dòng `gitdir: /Users/nguyenluan/.ebm-git/<repo>.git`, đúng cơ chế git dùng cho worktree và submodule.

**Giữ nguyên:**
- mọi đường dẫn `Claude AI/...`;
- 375 công cụ dùng `Path(__file__)`;
- 27 cấu hình máy;
- bộ nhớ Claude (`~/.claude/projects/<mã đường dẫn>`), dashboard, EndNote.

**Thay đổi:**
- OneDrive không còn thấy đối tượng, ref, ghi chú worktree hay index của git ⇒ hết nguồn xoá hàng loạt từ git;
- `git gc` bật lại được, vì giờ chạy ngoài OneDrive.

**Cái giá:**
- Máy **Windows** sẽ thấy tệp `.git` trỏ tới đường dẫn Mac, nên git trong thư mục OneDrive trên Windows không chạy được.
  - Mã nguồn vẫn đồng bộ sang Windows qua OneDrive như cũ, vì các tệp làm việc vẫn nằm trong OneDrive.
  - Khi cần commit/PR trên Windows: dùng một bản clone riêng từ GitHub (ví dụ `C:\Code\...`).
  - MacBook là máy chính nên ảnh hưởng nhỏ, nhưng là quyết định của bác sĩ.
- Phải rà 20 công cụ nhắc tới `.git`: chốt an toàn đồng bộ (mục 5 «bản sao xung đột trong .git»), `tools/don_ban_sao_git.py`, `tools/cai_plugin_phien_cloud.py` và các chỗ giả định `.git` là thư mục.

**Các bước (mỗi bước có điểm dừng):**
1. **Bước 0 — rà soát (chỉ đọc, ~30 phút):** liệt kê 20 công cụ nhắc `.git`, các hook pre-commit, các tác vụ lịch nền trên Windows có gọi git, và chỗ phải sửa. Xuất danh sách cho bác sĩ duyệt.
2. **Bước 1 — chuẩn bị:**
   - đợi OneDrive xanh; đóng mọi phiên Claude đang chạy trong 2 repo; tạm dừng OneDrive;
   - `git bundle create … --all` cho cả 2 repo vào `~/ebm-git-backups/`;
   - kiểm `git fsck`.
3. **Bước 2 — dời:**
   - `mv .git ~/.ebm-git/<repo>.git`, rồi ghi tệp `.git` (`gitdir: …`) và `git config core.worktree` nếu cần;
   - `git worktree repair` cho mọi worktree;
   - làm repo y khoa trước (nhỏ hơn, kiểm dễ hơn), rồi tới repo gốc.
4. **Bước 3 — kiểm:**
   - `git status`, `git log`, `git fetch`, hook pre-commit;
   - `python3 tools/sync_safety_check.py`, `tools/kiem_cay_lam_viec.py`, `tools/chot_hoi_quy_bai_hoc.py`;
   - pytest repo y khoa;
   - một lượt commit thử trên nhánh nháp rồi xoá nhánh.
5. **Bước 4 — gỡ bản `.git` cũ trên mây:** xoá **phía OneDrive web** thư mục `.git` cũ (không xoá trên máy), để OneDrive không bật hộp xoá hàng loạt. Đây là bài học ngày 22/11: xoá từ phía mây thì OneDrive áp xuống máy mà không hỏi, xoá từ phía máy thì nó giữ lại và khôi phục ngược.
6. **Bước 5 — Windows:** ghi hướng dẫn clone riêng khi cần git; tắt mọi tác vụ Windows chạy git trong thư mục OneDrive.
7. **Bước 6 — bật lại `git gc`** (`gc.auto` mặc định) và cập nhật CLAUDE.md/doctrine: `.git` ở `~/.ebm-git`, OneDrive chỉ giữ cây làm việc.

**Hoàn tác:**
- dời `~/.ebm-git/<repo>.git` về lại `.git` rồi `git worktree repair`;
- hoặc khôi phục từ bundle ở Bước 1.

**Ước lượng:** 1 phiên (khoảng 1–2 giờ). Chỉ tốn token cho Bước 0 và Bước 3, không cần nhiều agent.

### B2 — Toàn bộ mã nguồn ra ngoài OneDrive, mỗi máy một bản clone, dữ liệu ở lại OneDrive

**Ý tưởng:** đúng nguyên tắc CLAUDE.md «code → GitHub, dữ liệu → OneDrive».
- Mỗi máy clone riêng (Mac `~/Code/EBM`, Windows `C:\Code\EBM`).
- Dữ liệu (`EBM-Dashboards/`, `EBM_MASTER/`, `state/`, `data/`, phần `exports/` ngoài git, EndNote…) ở OneDrive.
- Clone liên kết vào dữ liệu bằng symlink (Mac) hoặc junction (Windows), đặt ngoài OneDrive; hoặc dùng một biến môi trường gốc dữ liệu.

**Cái giá:**
- phải sửa hoặc kiểm 375 công cụ `Path(__file__)` và 27 cấu hình;
- `exports/` đang trộn tệp thuộc git với tệp ngoài git trong cùng thư mục, cần tách;
- bộ nhớ Claude đổi mã đường dẫn ⇒ phải chuyển bộ nhớ;
- các nút `.command` và lịch nền phải trỏ lại.

**Ước lượng:** nhiều phiên. Rủi ro gãy dây chuyền chứng cứ và hệ nghiên cứu cao hơn B1.

**Khuyến nghị:** chỉ làm sau B1, nếu B1 còn chưa đủ.

## 4. Đề xuất

- Làm **B1**, bắt đầu bằng **Bước 0 (chỉ đọc)** để có danh sách sửa cụ thể cho bác sĩ duyệt.
- Không làm B2 lúc này.
- Trong lúc chờ B1:
  - giữ `gc.auto=0`;
  - mọi phiên mới đặt worktree ở `~/claude-worktrees`;
  - khi OneDrive hỏi «Remove files…» do các phiên cũ còn worktree trong OneDrive được lưu trữ thì bấm **Remove**; nếu hộp không tắt, xử lý phía OneDrive web như đã làm ngày 22/11.

Cần bác sĩ quyết: (1) đồng ý B1? (2) chấp nhận Windows không chạy git trong thư mục OneDrive (dùng clone riêng khi cần)?

## 5. Quyết định

- 22/11/2026 ~20:30: bác sĩ chọn **«Chưa làm B1»**. Giữ `gc.auto=0`; worktree phiên mới ở `~/claude-worktrees`.

## 6. Tình trạng 24/11/2026 (chuẩn bị xong, chờ bác sĩ chạy)

- Đã gộp: gốc #503 (02:09 UTC) và y khoa #431 (03:10 UTC) — các công cụ suy «cây chính» đọc `git config ebm.cayChinh` khi `.git` nằm ngoài cây. Cây gốc đã cập nhật (HEAD = origin/master).
- Cây y khoa CHƯA kéo: còn 191 commit, 17 tệp trùng với thay đổi chưa commit của đề tài C1a (`exports/hai-long-benh-nhan-C1a-BVQY175/…`) ⇒ không `git pull` để khỏi ghi đè. B1 không cần bản cập nhật này.
- Tệp chạy B1: `~/ebm-git-backups/Chuyen-git-ra-ngoai-OneDrive.command` (đã chmod +x; chạy thử trên repo giả: chuyển được, tự dừng khi cây chính thiếu bản sửa, chạy lại thì bỏ qua). Bác sĩ tự chạy vì bộ phân loại auto mode chặn `mv .git`.
- Sao lưu: `~/ebm-git-backups/medical-dotgit-*.tgz`, `medical-*.bundle`; script sao lưu thêm trước MỖI repo.
- **Hoàn tác:** `rm <repo>/.git && mv <repo>/.git-cu-20261124 <repo>/.git && git -C <repo> config --unset ebm.cayChinh && git -C <repo> worktree repair`.
- **Cửa sổ ~60 giây** mỗi repo không có `.git` (đợi OneDrive ghi nhận đổi tên): phiên Claude khác chạy git lúc đó, ở repo y khoa, sẽ chạy nhầm lên repo gốc ở thư mục cha ⇒ đóng mọi phiên trước khi chạy.
- Sau khi chạy: kiểm 2 repo → xoá `.git-cu-20261124` trên OneDrive web (Thùng rác OneDrive 30 ngày) → dọn `~/.ebm-worktrees` (~20 GB) → cập nhật Đài.

## 7. KẾT QUẢ B1 (24/11/2026 17:03 → dọn xong 29/11/2026 10:20)

- **Đã dời `.git` của CẢ 2 repo ra `~/.ebm-git/<tên>.git`** (bác sĩ tự chạy `Chuyen-git-ra-ngoai-OneDrive.command`; lần đầu repo gốc dừng an toàn vì rsync macOS không chép được ổ cắm `fsmonitor--daemon.ipc` ⇒ đã thêm `--exclude`). Kiểm sau dời: HEAD/nhánh/ref/worktree đúng, 0 worktree hỏng; 3 công cụ đồng bộ skill/plugin và chốt `verify_plugin_orchestration` đạt.
- **Hàng chờ xoá của OneDrive:** từ 17:00 24/11 tới 29/11 KHÔNG có mục mới nào do git (trước đó 2.164–6.171 mục/ngày). Tổng 20.002 (có 6.197 mục ghi lúc OneDrive tự gỡ `.git-cu`); không mục nào ở trạng thái hiện cho người dùng.
- **`.git-cu-20261124`:** xoá trên OneDrive web HAI lần mỗi repo (lần 1 OneDrive giữ lại tệp git sửa SAU lần đồng bộ cuối rồi tải lên lại thành thư mục `.git-cu` mới; lần 2 sạch). Còn sót cục bộ 13+2 tệp + tệp ổ cắm (OneDrive không gỡ/đồng bộ được) ⇒ `rm -rf` trên máy (cloud đã xoá, không có dữ liệu riêng).
- **Dọn dung lượng:** gỡ 114 worktree sạch nguội (`don_worktree_tam.don()` + chặn «commit phải nằm trong một nhánh»; 0 lỗi); dời 85 thư mục `gia-lap-*` (9,1 GB; chỉ chứa bản sao mã + đề tài giả `ZZCANARY-*`) vào `~/.Trash/ebm-gia-lap-don-20261129`; giữ `gia-lap-tron-vong` + 3 worktree giả lập mà ghi chú cũ dặn giữ.
- **Còn lại (chưa đụng):** 83 thư mục `_…` (3,7 GB: `_dot_bien*`, `_dien_tap_*`, `_giao-viec-c2`…) chưa rõ chức năng; 29 worktree còn việc dở; cây y khoa còn lạc hậu 191 commit + 17 tệp C1a sửa dở (không kéo).
- **Windows:** git KHÔNG chạy trong thư mục OneDrive (tệp `.git` trỏ đường dẫn Mac); cần commit trên Windows thì clone riêng từ GitHub.
