# 30/11/2026 — Lời dặn của bác sĩ chỉ vào bộ nhớ khi agent nhớ ghi: thêm bộ TỰ GHI NHỚ (bắt nguyên văn + chặn cuối lượt)

## Triệu chứng (đo 30/11/2026)
- Bác sĩ yêu cầu: «Hãy thực hiện những ghi nhớ một cách tự động giúp tôi để mọi phiên đều thấy và thực hiện các vấn đề
  tốt nhất cho tôi».
- Đo hiện trạng:
  - Cả hai hook (`.claude/settings.json` của repo gốc và `~/.claude/settings.json`) không có hook nào ghi bộ nhớ.
  - Bộ nhớ chỉ được ghi khi agent tự nhớ luật §0.12 («xong MỖI việc ghi bàn giao»).
  - Một lời dặn nói giữa lượt dài sống hay chết tuỳ agent có ghi trước khi ngữ cảnh bị nén hay không.
- Transcript phiên này nặng 448 MB. Riêng lượt hiện tại có 36 lần gọi công cụ, tức là sau một lần nén, phần lượt gõ gốc
  chỉ còn trong bản tóm tắt.

## Nguyên nhân
Ghi nhớ là việc của agent và chỉ được ép bằng chữ trong CLAUDE.md. Không có mắt xích máy nào:
- (a) chép lời bác sĩ ngay lúc gõ;
- (b) chặn agent kết thúc lượt khi lời dặn chưa thành tệp memory, hoặc khi đã giao việc (PR/push) mà chưa ghi bàn giao;
- (c) cho phiên SAU thấy lời dặn mà phiên trước chưa kịp chuẩn hoá.

## Cách vá (ba mắt xích)
1. **`tools/bat_loi_dan_bac_si.py`** — gọi trong CÙNG tiến trình hook UserPromptSubmit `tools/nhac_dinh_tuyen.py`.
   - Vì sao gộp chung: chỉ một hook khai trong settings, nên chốt BH41 «đúng một lệnh» vẫn giữ. Phiên mở ở repo y khoa
     đi qua cầu nối `nhac_dinh_tuyen_cau_noi.py`, nên cũng được bắt.
   - Bắt theo CÂU:
     - lời dặn đứng: «ghi nhớ», «từ nay», «lần sau», «mọi phiên», «không bao giờ», «đừng … nữa», «mặc định là»…;
     - quyết định: «tôi đồng ý / chọn / duyệt…».
   - Bỏ qua:
     - câu hỏi, kể cả kiểu «…chưa.» của bác sĩ;
     - tin hệ thống, mở đầu bằng `<` hoặc `/`;
     - khối dán, khối mã;
     - lượt gõ trên 1.500 ký tự (lời nhắc của tác vụ lịch hoặc skill).
   - Ca cụ thể («65 tuổi», «bệnh nhân nam») hoặc mẫu PII của `kiem_bi_mat_truoc_commit.py`: KHÔNG chép nguyên văn, chỉ
     nhắc agent ghi luật khái quát.
   - Câu khớp được nối thành một mục `[ ]` vào `<bộ nhớ>/so-loi-dan-tu-bat.md`. Sổ này nằm ngoài OneDrive và ngoài git
     (repo gốc PUBLIC), `sync_memory.py` đồng bộ sang Windows. Hook đồng thời in lời nhắc chuẩn hoá ngay trong lượt.
   - CLI: `--liet-ke` · `--xong <mã> --tep <tệp>` (đòi tệp memory có thật) · `--bo <mã> --ly-do`.
2. **`tools/nhac_ban_giao_cuoi_luot.py`** — hook Stop mới, khai trong `.claude/settings.json`.
   - Chặn dừng MỘT lần (`stop_hook_active` ⇒ không bao giờ lặp) khi:
     - còn mục `[ ]` của CHÍNH phiên này; hoặc
     - lượt này có `gh pr create/merge` hoặc `git push` mà sau lần giao cuối không có lần ghi nào vào thư mục bộ nhớ.
   - Đọc transcript NGƯỢC từng khối 1 MB, trần 64 MB, dừng ở lượt gõ thật gần nhất (bỏ qua bản tóm tắt nén).
     Đo trên tệp thật 448 MB: 0,14 giây.
   - Tắt trên Cloud: bộ nhớ ở đó không bền.
3. **Hòm việc lúc mở phiên** — `chi_muc_bo_nho.dong_hom_viec` thêm «📝 N lời dặn tự bắt CHƯA chuẩn hoá (mới nhất: «…»)».
   Mục này đếm mọi phiên, để phiên sau thấy cả lời dặn mà phiên trước bỏ dở.

## Kiểm
- `tools/test_tu_ghi_nho_loi_dan_20261130.py`.
  - Câu mẫu là lượt gõ thật của bác sĩ ngày 30/11. Mọi test chạy trên thư mục bộ nhớ tạm.
  - Có rào chống ghi sổ thật: dưới pytest mà không đặt `EBM_MEMORY_DIR` thì không ghi.
  - Hai test chạy ĐÚNG lệnh khai trong settings (UserPromptSubmit, Stop) qua bash.
- Đột biến 16/16 bị bắt:
  - bỏ luật câu hỏi · bỏ chặn PII · bỏ chống trùng · bỏ rào pytest · không bỏ khối dán · bỏ trần lượt gõ dài;
  - `--xong` không đòi tệp · lặp vô hạn · ghi TRƯỚC lần giao vẫn tính · `git stash push` là giao việc;
  - tóm tắt nén là ranh giới lượt · chặn cả trên Cloud · chặn vì mục của phiên khác · đọc ngược sai khối;
  - hòm việc không báo · hook không gọi ghi nhớ.

## Bẫy đã gặp khi làm
- Chạy thử hook bằng tay mà KHÔNG đặt `EBM_MEMORY_DIR` là ghi thẳng vào sổ THẬT. Đó đúng là hành vi của bản chạy thật.
- 30/11 một câu thử đã lọt vào sổ thật và được gỡ ngay, trước khi đồng bộ. Chạy thử luôn kèm `EBM_MEMORY_DIR=<thư mục tạm>`.
