# 16/12/2026 — CI repo y khoa đỏ vì lỗi cơ học sau 40–90 phút; hook git repo y khoa trên Mac đang tắt (`core.hooksPath=/dev/null`)

**Bối cảnh.** Bác sĩ đánh giá hệ nghiên cứu ngày 16/12/2026 và giao: «Giải quyết từng vấn đề theo từng phiên riêng một cách
hoàn chỉnh cho tôi để không bị quên làm quá trình hoàn thiện bị nhầm lẫn». Vấn đề của phiên này: mỗi PR repo y khoa chờ CI
40–90 phút, rồi đỏ vì loại lỗi máy bắt được trong vài giây nếu chạy trên máy trước khi đẩy.

**Số đo 16/12, 60 lượt CI đỏ gần nhất của repo y khoa:**
- write_text thiếu `newline` (NEWLINE): 8 lượt.
- Sổ đột biến lệch `cu` (SỔ LỆCH): 5 lượt.
- ruff: 4 lượt.
- Manifest agent chưa sinh lại: 3 lượt.
- Thiếu mục kiểm soát thay đổi (TD): 1 lượt.
- «NỀN ĐỎ» của các test «sổ thật» khoảng 17 lượt, như `test_phan_cong_cong_cu` (công cụ mới chưa vào sổ) và lớp quy chuẩn chưa
  khép kín.
- Còn lại là lỗi logic (đột biến sống sót, test G5/G10) và hạ tầng (`gia-lap` apt 403, hết giờ).

Repo gốc, 100 lượt CI: 7 lượt đỏ. Trong đó có 4 lượt «tham chiếu treo thật trong nhạc trưởng» (`verify_agent_routing --strict`
bắt được) và 1 lượt đa nền.

**Nguyên nhân gốc.**
1. Không có bước nào chạy phần cơ học của CI trước khi đẩy. Pre-commit y khoa có ruff + newline nhưng chỉ soi phần stage. Nó
   không đếm sổ đột biến, không kiểm TD, không chạy test sổ thật.
2. **Mọi hook git của repo y khoa trên Mac đang tắt**: `~/.ebm-git/medical-ebm-automation.git/config` có
   `core.hooksPath = /dev/null` (đo 16/12; memory ghi nhận từ 10/12). Đã tái hiện lý do người ta phải tắt:
   - `.githooks/pre-commit` y khoa tìm hook đồng bộ workspace ở `$REPO_ROOT/..`.
   - Worktree đặt ngoài OneDrive (`~/.ebm-worktrees/*`, theo luật §0.7) không có hook gốc ở thư mục cha. Vì vậy MỌI commit bị
     chặn với dòng «CHAN COMMIT: khong tim thay hook dong bo workspace».
   - `tools/bat_git_hook.py` coi giá trị khác `.githooks` là quyết định của người dùng nên không tự sửa.

**Cách vá.**
- `tools/kiem_nhanh_truoc_day.py` có ở cả hai repo và GIỐNG TỪNG BYTE. Lệnh dựng worktree tạm cho ĐÚNG commit sẽ đẩy, nên thay
  đổi chưa commit không lẫn vào kết quả, rồi chạy lại phần cơ học của CI:
  - Repo y khoa: biên dịch + ruff các tệp .py đổi · chốt newline · sổ đột biến (mỗi `cu` khớp đúng một chỗ) · manifest agent ·
    quản trị agent · kiểm soát thay đổi · 21 test «sổ thật của repo».
  - Repo gốc: biên dịch · đa nền (đỏ khi mã ≥ 2 như CI) · `verify_agent_routing --strict` · sức khoẻ agent · 🟡 khi hai bản công
    cụ lệch nhau.
  - Fail-closed: công cụ con chết, hết giờ, hoặc in dấu lỗi mà vẫn trả mã 0 ⇒ 🔴. Mã 1 = có lỗi; mã 2 = chưa đo được. Thay đổi
    chỉ gồm dữ liệu (`exports/`, `reports/`, `audit/`, `cloud-mirror/`…) ⇒ bỏ qua.
- `.githooks/pre-push` có ở hai repo: mã 1 CHẶN đẩy; ⚪ không chặn.
- Pre-commit y khoa: khi thư mục cha không có hook gốc thì tìm qua `git config ebm.cayChinh`, rồi lấy thư mục cha của cây chính.
  Từ đó worktree ngoài cây commit được mà vẫn chạy đủ chốt (đo: 9,9 s, không có dòng CHẶN). Hết lý do phải đặt
  `core.hooksPath=/dev/null`. Lệnh bật lại:
  `git -C "<cây chính repo y khoa>" config core.hooksPath .githooks`.
- Pre-commit y khoa gọi hook gốc với cwd = cây chính repo gốc. Hook gốc chấm TRẠNG THÁI cây đó (agent chưa stage, lệch agent do
  PR cặp đang mở, cổng giám sát…), không chấm cây đang commit. Một lệch ở cây chính gốc vì thế từng chặn mọi commit y khoa không
  liên quan. Nay kết quả hook gốc CHỈ THAM KHẢO: in 8 dòng cuối + 🟡, không chặn. Không tìm thấy hook gốc thì vẫn CHẶN, vì chốt bí
  mật/PII của repo y khoa nằm ở repo gốc. Các chốt của chính repo y khoa (manifest, quản trị agent, liêm chính `exports/`, sổ khoá,
  Scopus, `ruff check .`, newline, bí mật) vẫn chặn như cũ.
- `tools/bat_git_hook.py` (gốc, `tu_sua_chua` gọi mỗi phiên): `/dev/null` nay in dòng 🔴 «TẮT MỌI HOOK» kèm lệnh bật/lùi, vẫn
  không tự ghi đè. Kiểm thêm bit thực thi của mọi hook git track 100755 (pre-push trước đây không được xét; git bỏ qua âm thầm
  hook mất bit +x). Nhãn mục máy trong `tu_sua_chua` nêu rõ trường hợp TẮT.
- `dieu-phoi-nghien-cuu` (vòng R-30 tự thi công) được dạy chạy kiểm nhanh trước mỗi lần đẩy.
- CI giữ nguyên. Lệnh này không thay CI: lỗi logic, đột biến sống sót, làn Windows và giả lập vẫn chỉ CI bắt được.

**Kiểm hồi quy.**
- Repo y khoa:
  - `tests/test_kiem_nhanh_truoc_day_20261216.py`: 23 test, dựng repo git giả với chốt newline và sổ đột biến THẬT, gồm hook
    pre-push, pre-commit qua `ebm.cayChinh`, hook gốc đỏ ⇒ chỉ tham khảo, thiếu hook gốc ⇒ chặn.
  - Mảnh `config/dot_bien/kiem-nhanh-truoc-day-20261216.json`: 17/17 đột biến bị bắt. Lần đầu KN-NEWLINE-MA-2-XANH sống sót vì
    lớp dò dấu 🔴 che đường mã thoát 2, nên đã thêm test chốt giả trả mã 2 mà không in dấu lỗi.
  - TD-20261215-v1-40.
- Repo gốc: `tools/test_kiem_nhanh_truoc_day_20261216.py` có 13 test; đột biến ad-hoc 5/5 bị bắt.
  `tools/test_bat_git_hook_20260926.py` có 10 test (thêm 5); đột biến ad-hoc 8/8 bị bắt. Lần đầu «bat() luôn trả True» sống sót
  ⇒ thêm test bat() phải đo lại sau khi sửa.

**Đo hiệu quả trên lịch sử (16/12/2026).** Lệnh được chạy lại trên 69 commit repo y khoa: 53 commit từng làm CI đỏ, 12 commit
CI xanh, 4 commit trước/sau sửa.
- Commit chưa gộp: nền = merge-base với `origin/feat`.
- Commit đã gộp vào nhánh chính:
  - nằm trên chuỗi cha-đầu ⇒ nền = `sha^1`;
  - thuộc nhánh đã gộp bằng merge ⇒ nền = `merge-base(sha, M^1)`, với M là commit merge đã đưa nó vào.
- Nếu dùng merge-base với `origin/feat` hiện tại cho commit đã gộp thì ra 0 tệp đổi, mọi bước bỏ qua. Đây là bẫy, phải đo lại.

| Nhóm lượt CI đỏ | Số commit | Lệnh chặn (mã 1) | Ghi chú |
|---|---|---|---|
| Cơ học: test sổ thật (`test_phan_cong_cong_cu` 12 · lớp quy chuẩn/chuỗi chuẩn 10 · tiêu chuẩn hoàn thiện 2 · nguyên tắc/biến thể 2 · khoá hệ · sổ đột biến · chia mảnh · kiểm chứng hệ · NIST AI) | 37 | **37** | khớp: newline 8 · sổ lệch 5 · ruff 4 · manifest 3 · TD 1 |
| Logic: đột biến sống sót 5 · test G5/G7/G10/sổ khoá/tổng quan 7 | 12 | 0 | đúng thiết kế, CI bắt (mã 0, hoặc mã 2 ⚪ ở commit chưa có `khoa_he_thong.py`) |
| Hạ tầng: giả lập 16 kịch bản | 3 | 0 | ngoài phạm vi |
| Chỉ sinh khi CI gộp với nền (a2601cbd: test của nền chưa có ở nhánh) | 1 | 0 | giới hạn: lệnh kiểm commit của nhánh; gộp nền rồi chạy lại |
| CI xanh | 12 | **0** (12/12 mã 0, không đỏ giả) | |

Ba ví dụ được giao:
- **#599**:
  - b0701b9e (trước sửa): 🔴 newline, khớp CI.
  - b38c59b9 (sau sửa): không chặn. Mã 2 chỉ vì TD ⚪, do commit đó chưa có `khoa_he_thong.py`.
- **#605**:
  - 3f3d4fbe (trước sửa): 🔴 newline ở `tests/test_khoa_he_thong_nam_truc_20261211.py:146/196`.
  - 9b988c26 (sau sửa): 🟢 mã 0.
- **#669**:
  - 32563b3f (trước sửa): 🔴 newline · sổ đột biến · TD · test hệ thật.
  - 66c123d9 (sau sửa newline + sổ): vẫn 🔴 TD, 30 tệp vùng khoá chưa có mục. Đúng: TD-33 chỉ được thêm sau đó. Lượt offline của
    commit này bị huỷ nên không có kết quả CI để đối chiếu.
- 0a2a1946 (thiếu kiểm kê hằng mô hình AI) chỉ bị bắt sau khi thêm node `test_anh_xa_nist_ai::test_so_that_cua_repo`, cùng 5 node
  họ «sổ thật». Vì vậy `NUT_HE_THAT_Y_KHOA` có 21 node.

**Thời gian.**
- Chạy đơn trên HEAD nhánh vá: 40–49 s (bước `he_that` 29–36 s), so với 40–90 phút chờ CI.
- 65 lượt lịch sử chạy 2 song song: trung vị 37 s, tối đa 82 s.
- Thay đổi chỉ gồm dữ liệu: ~1 s.
- Pre-commit y khoa từ worktree: 7,5–9,9 s; pre-commit gốc: ~2–3 s.
