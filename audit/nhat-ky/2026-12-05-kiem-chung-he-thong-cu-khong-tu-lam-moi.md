# 05/12/2026 — Kiểm chứng hệ thống cũ âm thầm vì không ai chạy lại (kiểm toán hệ nghiên cứu, việc M5)

**Nguồn:** báo cáo kiểm toán toàn hệ nghiên cứu 05/12/2026, mục M5. Bác sĩ yêu cầu «Làm tiếp tục các bước đề xuất
nâng cấp».

## Triệu chứng đo được

Lượt Research Governor 04/12/2026 báo lớp kiểm chứng hệ thống 16/28 yêu cầu ⚪ «chưa kiểm» (dấu vân tay tệp đổi sau lần
`chay --ghi` cuối). Chạy lại `medical-ebm-automation/tools/kiem_chung_he_thong.py chay --ghi` ngày 05/12 ⇒ 28/28 đạt.
Không có lỗi mã nào — chỉ là không có ai, không có lịch nào, chạy lại phép đo sau khi tệp đổi. ⚪ đúng luật (không
bao giờ xanh) nhưng nằm lâu thành tiếng ồn: hòm việc mời «chạy lại kiểm chứng» mỗi ngày, che mất ⚪ thật.

## Nguyên nhân gốc

Phép đo nặng (≈ 6 phút, worktree tạm của HEAD) chỉ có lệnh chạy tay; Governor có rào lệnh chỉ cho `kiem --json` (đúng —
lượt Governor không được chạy việc nặng). Không có khâu nào nối «tệp đổi» với «đo lại» ⇒ độ tươi phụ thuộc trí nhớ người.

## Đã sửa (tại nguồn, hai repo)

- **Y khoa** (`tools/kiem_chung_he_thong.py`): lệnh `lam-moi-nen` — đánh giá, chọn ĐÚNG yêu cầu cần đo (`lam_moi`: chưa
  kiểm · đổi tệp · quá hạn · thử lại khi lượt trước «không đo được», nghỉ 60 phút), giữ khoá O_EXCL ngoài OneDrive
  (`~/.claude/ebm-khoa/kiem-chung-he-thong.khoa`, hạn 45 phút, chỉ gỡ khoá mồ côi), ghi gộp. `kiem --json` báo
  `dang_lam_moi_nen`; Governor ghi «đang đo lại ở nền từ HH:MM UTC» thay vì chỉ «chưa đo được». Governor vẫn KHÔNG gọi
  `lam-moi-nen` (rào lệnh giữ nguyên, có test).
- **Gốc** (`tools/chot_hoi_quy_nen.py`): mỗi lượt hook SessionStart, `phong_kiem_chung_y_khoa` phóng TÁCH RỜI
  `kiem_chung_he_thong.py lam-moi-nen` bằng Python của venv `~/.ebm-venv` (Python hệ thống thiếu pytest ⇒ mọi test «không
  đo được»), `EBM_WORKSPACE_ROOT` = gốc của hook, `EBM_KHOA_DIR` = thư mục khoá chung. Bỏ qua khi vắng repo y khoa / bản y
  khoa chưa có lệnh / vắng venv / khoá lượt con còn hạn / vừa phóng < 30 phút. Hook không in thêm, không đổi mã thoát,
  bọc mọi lỗi. Không thêm hook, không thêm tác vụ lịch (đổi cài đặt máy ngoài thẩm quyền agent — CLAUDE.md §0.5).

## Kiểm

- Y khoa: 20 test (`tests/test_kiem_chung_lam_moi_nen_20261205.py`); 10 đột biến định kỳ `M5-*` đều bị bắt; hai đột biến
  cũ (KC-R22-CHUA-KIEM-XANH, KC-LOP-HE-GOV-KHONG-DO) cập nhật `cu/moi` theo mã mới, vẫn bị bắt.
- Gốc: 14 test (`tools/test_chot_nen_phong_kiem_chung_20261205.py`, gồm đối chiếu tên/hạn khoá với công cụ y khoa) +
  fixture `tools/test_chot_hoi_quy_nen.py` trỏ công cụ y khoa sang chỗ vắng (test cũ chỉ đếm lượt `--chay`). 13/13 đột
  biến thủ công đỏ rồi phục hồi xanh; một đột biến sống sót lần đầu (bỏ `EBM_WORKSPACE_ROOT`) vì môi trường test tình cờ
  đã có đúng giá trị — sửa test đặt giá trị sai trước, không nới assertion. Bộ chốt bài học trọn bộ 🟢 (BH147 xanh).

## Bài học

⚪ «chưa đo được» đúng luật nhưng phải có đường TỰ đo lại; phép đo chỉ có lệnh chạy tay thì độ tươi bằng trí nhớ người.
Nối phép đo nặng vào khâu đã chạy sẵn mỗi phiên (hook nền tách rời), không nới rào lệnh của lượt chỉ-đọc.
