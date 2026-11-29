---
paths:
  - "sync/**"
  - ".claude/hooks/**"
  - ".claude/settings.json"
  - ".githooks/**"
  - "tools/dong_bo_*.py"
  - "tools/kiem_plugin*.py"
  - "tools/kiem_cau_hinh*.py"
  - "tools/kiem_co_tat*.py"
  - "tools/sync_memory.py"
  - "tools/canh_*.py"
  - "tools/vietnamize/**"
  - "tools/*cloud*.py"
  - "tools/tu_sua_chua.py"
  - "tools/doc_settings.py"
  - "cloud-mirror/**"
---
# Tầng 2 — Đồng bộ Mac · Windows · Cloud, tra công cụ & Việt hoá (CLAUDE.md §2–§3)

> Dời NGUYÊN VĂN khỏi CLAUDE.md ngày 29/11/2026 (bác sĩ: «Làm tất cả vấn đề đảm bảo sử dụng token hiệu quả, đảm bảo hệ thống hoạt động tốt nhất và không bị quên giữa các phiên»). Luật ở đây có hiệu lực NGANG CLAUDE.md; CLAUDE.md chỉ giữ bất biến + con trỏ. Sửa luật chi tiết: sửa tại đây. Số mục (§) giữ nguyên để các tham chiếu «CLAUDE.md §x» cũ vẫn tra được.

## 2. Đồng bộ nhiều nơi chạy (Mac · Windows · Cloud)
- **Một lệnh cho tất cả:** `python3 tools/dong_bo_tat_ca.py [--ap-dung]` (9 làn theo thứ tự phụ thuộc; làn ① an toàn là CỔNG CHẶN; công cụ vắng mặt thì không dừng; KHÔNG tự commit/push).
- **Đội agent:** `.claude/agents/*.md` là nguồn DUY NHẤT — Codex đã GỠ 19/11/2026 (không dựng lại bản sao/trọng tài Codex). Sau khi sửa/thêm agent: `python3 tools/enforce_agent_guardrails.py` → `python3 tools/kiem_suc_khoe_agent.py`; kiểm tổng `python3 tools/audit_ebm_system.py`. Thêm luật cho toàn đội = thêm một cặp vào `THAY_THE` của `enforce_agent_guardrails.py` rồi `--refresh`.
- **Pre-commit fail-closed** (`.githooks/pre-commit`, hai repo): chặn khi mirror drift, guardrail chưa đạt, hợp đồng repo lệch, đếm cổng cứng lệch, orchestration plugin hỏng, nhiễm artifact (máy thiếu dữ liệu thật ghi đè artifact — `retracted→unknown` CHẶN, `unknown→retracted` CHO QUA, đừng đảo) và liêm chính `exports/`. Kích hoạt 1 lần/máy: `git config core.hooksPath .githooks && chmod +x .githooks/pre-commit`. **Chốt bí mật/PII** (gốc): `tools/kiem_bi_mat_truoc_commit.py` quét dòng THÊM của phần stage — khối PRIVATE KEY, token nhà cung cấp, URL kèm mật khẩu tới máy thật, tệp khoá ⇒ CHẶN; PII ⇒ cảnh báo; khoá giả trong test ghi `bimat-mien: <lý do>` trên đúng dòng; `--tat-ca` đo mọi tệp đã track.
- **Skill nguồn chung:** `sync/skills/` là nguồn DUY NHẤT; `python3 tools/dong_bo_skill_claude_codex.py --ap-dung --dong-bo-plugin` nối symlink sang `~/.claude/skills`, dựng catalog/ZIP router, đối chiếu kho plugin (hook `SessionStart` tự chạy). Cowork chỉ nạp Custom Skills của TÀI KHOẢN claude.ai — tệp chép tay vào thư mục Cowork bị app dọn (trần kiến trúc). Bộ skill tài khoản (Cowork · claude.ai · Routine) chỉ đổi khi BÁC SĨ tự tải lên: `python3 tools/dong_goi_skill_tai_khoan.py` so CẢ thư mục skill, đóng ZIP đúng luật tải lên vào `CLAUDE_AI_SKILLS/` (ngoài git) + `DANH-SACH-TAI-LEN.md`; hòm việc nhắc khi tài khoản cũ (BH163). Chiều đồng bộ quyết theo NỘI DUNG, không theo mtime. Trước khi dời gì khỏi `~/.claude/skills/`, loại trừ mọi tên có trong `sync/skills/` TRƯỚC.
- **Plugin:** `sync/plugin-manifest.json` khai Ý ĐỊNH (plugin nào cần ở máy nào, đi qua git); `tools/moc_chuan_plugin.json` là ảnh chụp TRẠNG THÁI riêng từng máy (`--ghi-moc` riêng mỗi máy, chỉ sau thay đổi có chủ ý). Công cụ KHÔNG tự cài/gỡ plugin qua mạng. Trong `enabledPlugins`: **vắng mặt = BẬT**; muốn tắt phải ghi rõ `false`. App định kỳ xoá các cờ `false` của bộ medsci trùng → `python3 tools/kiem_co_tat_plugin_trung.py --ap-dung` (khôi phục cờ TRƯỚC, ghi mốc SAU). Kiểm kho: `python3 tools/kiem_plugin_day_du.py` (đếm tệp trên đĩa, không phải số skill model thấy). Plugin kiểu `git-thu-cong` chỉ được có `marketplace.json` (thêm `plugin.json` cùng khai component với `strict:false` ⇒ cả plugin không nạp). Claude Code phục vụ skill plugin từ cache `installPath`, không từ bản clone marketplace.
- **Ngân sách danh sách skill:** khai ở `sync/cau-hinh-nguoi-dung.json` (`skillListingBudgetFraction` 0.08 + `skillListingMaxDescChars` 80); app hay xoá → `python3 tools/kiem_cau_hinh_nguoi_dung.py --ap-dung` (chỉ ghi đúng khoá đã khai, sao lưu trước). Đọc settings qua `tools/doc_settings.py` (gộp `settings.json` + `settings.local.json`, bản `.local` đè). `skillOverrides` KHÔNG tác dụng với skill plugin; muốn ẩn skill plugin chỉ có cách tắt hẳn plugin.
- **Hook `SessionStart`:** chốt của máy thật nằm ở `.claude/settings.local.json` (không track); `.claude/settings.json` (track) chỉ chứa hook cloud + UserPromptSubmit nhắc định tuyến. Chép hook giữa máy: `tools/dong_bo_hook_sessionstart.py`.
- **Bộ nhớ:** `~/.claude/projects/<mã>/memory/` nằm NGOÀI OneDrive → `python3 tools/sync_memory.py [--dry-run]` trên mỗi máy (tệp mới hơn thắng, không xoá); MỖI dự án một mirror riêng — gốc ↔ `memory-sync/`, repo y khoa ↔ `memory-sync/medical-ebm-automation/` (không gộp hai `MEMORY.md`). Venv `~/.ebm-venv`, secrets `~/.ebm-secrets`, quyền MCP connector phải làm lại mỗi máy.
- **Git hỏng do OneDrive**: máy đủ dữ liệu `git bundle create <ten>.bundle --all`; đợi OneDrive xanh; máy thiếu `git fetch <bundle> 'refs/*:refs/rescue/*'` + `git fsck --full`. `.git` ngoài cây (B1 `~/.ebm-git`): cây chính = `git config ebm.cayChinh`, KHÔNG cha common-dir.

- **Canh đĩa + log OneDrive** (BH149): `python3 tools/canh_dia_onedrive.py [--im-khi-on]` đo đĩa trống + thư mục log + tốc độ giữa hai mẫu (🔴 đĩa <10 GiB · log >8 GiB · +30 tệp/phút · cạn <2 giờ); KHÔNG đo được ⇒ ⚪/🟡, không bao giờ xanh. Chạy ở hook SessionStart; chạy nền mỗi 5 phút bằng `--cai-launchd` (chạy khô mặc định, `--ap-dung` cài, macOS). CHỈ ĐO và BÁO, không xoá gì; chữa gốc: menu OneDrive → Sync Issues (KHÔNG Reset).
- **Canh mạng/VPN** (BH171): `tools/canh_mang_vpn.py` — launchd mỗi phút: mất mạng ⇒ báo + tự nối lại VPN; `--bao-cao`.

### 2.1 Phiên Cloud (claude.ai/code)
- `.claude/hooks/session-start.sh` (khai trong `.claude/settings.json`, đi qua git) chỉ chạy khi `CLAUDE_CODE_REMOTE=true`: nối skill, khôi phục ngân sách skill từ `sync/cau-hinh-nguoi-dung.json`, cài thư viện thiếu, tự sửa `--pham-vi-cloud`, cài plugin ở NỀN (`tools/cai_plugin_phien_cloud.py --ap-dung`, từ chối chạy trên máy thật), nạp nền Retraction Watch.
- **NGUYÊN NHÂN GỐC vì sao hook cloud KHÔNG tự bắn khi phiên có ≥2 REPO:** hook cấp DỰ ÁN của từng repo không được quét (hành vi nền tảng, không sửa được trong repo). **Chỉ thị đứng:** nếu phiên là CLOUD (`CLAUDE_CODE_REMOTE=true`) VÀ có ≥2 repo trong phiên, tự chạy `bash <gốc-repo-EBM-drluanbv175>/.claude/hooks/session-start.sh` NGAY ĐẦU PHIÊN, trừ khi đã có bằng chứng nó vừa chạy (vd `~/.claude/ebm-cai-plugin-cloud.log` mới). Chắc hơn: phiên chỉ-một-repo (đã kiểm: hook tự chạy).
- **Phiên một-repo KHÔNG có engine:** dòng «⚠ DỮ LIỆU GIẢ» của hook lúc mở phiên là do VẮNG engine, không phải nguồn giả (BH88/108/109 ⚪ vì cùng lý do). Việc cần engine (đo nguồn, test-live, quét) ⇒ clone `drluanbv175/medical-ebm-automation` (công khai, chỉ đọc) cạnh repo gốc — CHỈ phiên Cloud; máy thật đã có engine, KHÔNG clone lồng vào `medical-ebm-automation/` (làm vỡ pytest) → `python3 tools/dung_venv_engine_cloud.py --ap-dung` → `python3 tools/nap_nen_rut_bai_cloud.py --ap-dung`.
- Engine Python trên Cloud chỉ chạy thật khi môi trường Cloud có `USE_MOCK_SOURCES=false` + `NCBI_EMAIL`. Đo bằng `tools/kiem_nguon_that.py` / `run.py test-live`, KHÔNG bằng `curl` (hook runtime chặn egress của Bash, không phải mạng chặn). Không dán khoá vào khung chat.
- `cloud-mirror/trang-thai-chung-cu.json`: tóm tắt trạng thái chứng cứ cho Cloud, sinh bằng `python3 tools/xuat_trang_thai_cloud.py` trên máy có `EBM-Dashboards/`. Bản xung đột OneDrive của nó chuyển vào `cloud-mirror/_quarantine-conflict-copy/`.
- Tên công cụ connector đổi theo nơi chạy — doctrine `_CONNECTOR-CHUNG-CU.md`; máy chủ connector lỗi ⇒ PARTIAL, không đọc thành «không có kết quả».

## 3. Tra công cụ & Việt hoá
- Tra: mở `TRA-CUU-CONG-CU.html` (gõ có/không dấu) → lệnh `/cong-cu-gi <việc>` (đọc `tools/vietnamize/INDEX-CONG-CU.md`; chưa đủ thì grep `tools/vietnamize/DANH-MUC-CONG-CU.md`, KHÔNG đọc cả tệp).
- Sinh lại sau MỖI lần cài/gỡ/cập nhật plugin, trên CẢ HAI máy: `python3 tools/vietnamize/extract_catalog.py` → `python3 tools/vietnamize/build_danh_muc.py` → `python3 tools/vietnamize/build_trang_tra_cuu.py`. Tệp sửa tay duy nhất: `tools/vietnamize/viec-hay-lam.json`.
- Việt hoá: nguồn bền `tools/vietnamize/vi_descriptions.json` (lớp phủ lúc dựng danh mục/trang tra). Menu `/` đọc thẳng cache plugin (cập nhật plugin ⇒ mô tả về tiếng Anh); `tu_sua_chua.py` chạy `apply_vi.py --tu-quet` mỗi phiên (chạy tay: `~/.ebm-venv/bin/python tools/vietnamize/apply_vi.py --tu-quet`, có hiệu lực ngay). `apply_vi` từ chối ghi khi thiếu PyYAML và từ chối ghi vào tệp nằm trong repo git. Từ điển KHÔNG chứa bản dịch cho skill bác sĩ tự viết (`sync/skills/`). Cloud đè Cowork định kỳ — chỉ phục hồi được, không đẩy ngược được; skill dựng sẵn của app không Việt hoá được.
