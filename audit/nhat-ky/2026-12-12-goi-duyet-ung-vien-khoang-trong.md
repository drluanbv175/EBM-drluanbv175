# 12/12/2026 — G2: nối ứng viên chứng cứ cho khoảng trống vào gói duyệt tháng

**Lời bác sĩ (nguyên văn, 12/12/2026):** «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ giữa
hệ thống với Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải
tự động hoàn thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» và «Ghép G vào».

## Vấn đề

`tools/tim_chung_cu_khoang_trong.py` (05/12) tìm trên PubMed bài MỚI HƠN cho các khoảng trống ưu tiên và ghi
`state/khoang-trong-ung-vien.json`. Tệp đó chỉ có MỘT người đọc: vault Obsidian (trang «Khoảng trống và đề xuất nghiên cứu»).
Gói duyệt tháng — quy trình `goi-duyet-tuan-ebm`, bước 5 của tác vụ `cap-nhat-thang-ebm` — không đọc nó. Ứng viên có sẵn,
đã kiểm rút bài, nhưng không bao giờ tới bàn duyệt của bác sĩ: một công cụ không ai gọi là công cụ không tồn tại (KN-05).

## Cách vá

- `tools/chon_ung_vien_khoang_trong.py` — tất định, KHÔNG mạng, CHỈ IN (không ghi tệp nào). Luật:
  - tệp thiếu / JSON hỏng / sai khuôn / ngày lượt tìm hỏng, ở tương lai hay cũ hơn 30 ngày ⇒ ⚪ KHÔNG ĐO ĐƯỢC (mã 2), không bao
    giờ «0 ứng viên»;
  - nguồn `do_duoc:false` hoặc khoá không phải «PMID:<số>» ⇒ SOURCE_UNAVAILABLE;
  - rút bài bất đối xứng, xét TRƯỚC: nhãn dương tính ở bất kỳ lần xuất hiện nào ⇒ ALERTS, không vào thẻ;
  - chỉ nhận PMID hợp lệ + nhãn «✓ không phát hiện rút bài (tra …)» còn hạn 30 ngày (cùng `so_xac_minh_nguon.HAN_RUT_BAI_NGAY`);
    «⚠️ chưa kiểm», dấu quá hạn / ngày tương lai, thiếu định danh ⇒ SOURCE_UNAVAILABLE;
  - ứng viên đã là nguồn của dashboard trong kho ⇒ «đã có trong kho»;
  - xếp theo loại khoảng trống của NGUỒN: 🔴 `rut` → 🟡 `ap_dung_yeu` → phần còn lại (⛔, ⚖, ◻). Loại lấy từ chính
    `obsidian_khoang_trong.gom_khoang_trong` trên dashboard đã qua cổng (một nguồn sự thật); không đọc được kho ⇒ mã 1, ⚪
    «chưa phân loại», nói rõ thứ tự 🔴→🟡 chưa áp.
  - Ghi rõ trên đầu ra: trần ≤ 7 thẻ là TỔNG với mọi nguồn khác — công cụ không tự chiếm chỗ.
- `sync/scheduled-tasks/goi-duyet-tuan-ebm/SKILL.md`: thêm bước 1d (gọi công cụ, xử lý từng mã thoát) và một câu ở bước 3
  (cạnh tranh trong CÙNG trần 7). Lượt lịch KHÔNG chạy lượt tìm có mạng.
- `sync/quyen-lich-nen.json`: khai `python3 tools/chon_ung_vien_khoang_trong.py` cho `goi-duyet-tuan-ebm` trong CÙNG commit.
  KHÔNG chạy `--ap-dung` — áp vào máy là việc của bác sĩ (lệnh in trong PR).
- `sync/nguyen-tac-ket-noi.json`: chỉ THÊM hai chốt vào ô `KN-08/endnote` (lệnh lượt lịch đã khai; công cụ không mạng, không ghi
  tệp). Không đụng ô khác, bản khoá đạt chuẩn, hay chữ §6.6.

## Cờ

`EBM_GOI_DUYET_KHOANG_TRONG`: vắng / `bao` / `1` ⇒ CHỈ BÁO (mặc định) · `0` / `tat` / `off` / `khong` ⇒ TẮT (mã 3, không
liệt kê) · giá trị khác ⇒ cờ HỎNG (mã 2, không liệt kê — KN-09: hỏng không thành «chưa cấu hình»). Tắt làn này: đặt
`EBM_GOI_DUYET_KHOANG_TRONG=tat` cho tiến trình chạy tác vụ (đổi môi trường lịch là TQ-09), hoặc hoàn tác PR.

## Số đo (12/12/2026, dữ liệu thật ở cây chính, chỉ đọc)

Tệp ứng viên lượt tìm 05/12: 20 nguồn (20 hỏi được), 49 lần xuất hiện, 49 PMID khác nhau. Kết quả: **VÀO 40** · SOURCE_UNAVAILABLE
0 · ALERTS 0 · đã có trong kho 9. Theo loại khoảng trống của nguồn: 🔴 5 · 🟡 0 · ⛔ 29 · ⚖ 0 · ◻ 6. Phân loại đọc 797 khoảng
trống hiện hành, mất ~20 giây (cổng liêm chính ngoại tuyến, dùng cache manifest vault). Mã thoát 0.

## Kiểm + đột biến

- `tools/test_goi_duyet_ung_vien_khoang_trong_20261212.py`: 53 test (dữ liệu giả, socket bị chặn ở các ca chạy `main`).
- Đột biến 24/24 bị bắt rồi phục hồi xanh (`python -B`, `PYTHONPYCACHEPREFIX=~/.ebm-pycache`): bỏ luật dương tính · nhận «chưa
  kiểm» · `do_duoc:false` không thành SU · bỏ kiểm khoá nguồn · đảo 🔴/🟡 · sắp không theo nhóm · tệp thiếu thành «0 ứng viên» ·
  bỏ hạn tệp · bỏ hạn dấu rút bài · nhận PMID bất kỳ · bỏ bất đối xứng nhiều nguồn · bỏ «đã có trong kho» · cờ hỏng thành chỉ báo ·
  cờ tắt vẫn liệt kê · loại nhẹ nhất thay nặng nhất · chưa phân loại vẫn mã 0 · bỏ ghi chú trần chung · tin ngày tra tương lai ·
  SKILL bỏ bước 1d · SKILL đổi lệnh chưa khai · bỏ khai ở quyen-lich-nen · bước 3 bỏ trần chung · hạn tệp lệch công cụ nguồn ·
  bỏ sắp theo điểm trong nhóm.
- BH173 và BH56 của `tools/chot_hoi_quy_bai_hoc.py` chạy riêng trên worktree: ✅.
- `tools/quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm,goi-duyet-tuan-ebm`: không thiếu lệnh khai; máy (cây chính) còn thiếu đúng
  một quy tắc `Bash(python3 tools/chon_ung_vien_khoang_trong.py)` — ĐÚNG, chờ bác sĩ chạy `python3 tools/quyen_lich_nen.py --ap-dung`.
  Chưa áp thì BH173 điểm (9) giữ runtime ở SKILL cũ, lượt tháng không bị cắt ngang.

## Hoàn tác

Revert commit của PR: xoá công cụ + test, gỡ bước 1d và câu ở bước 3, gỡ mục khai ở `sync/quyen-lich-nen.json`, gỡ hai chốt ở
`KN-08/endnote`. Nếu đã `--ap-dung`, quy tắc thừa trong `.claude/settings.local.json` vô hại (lệnh không còn trong SKILL). Tắt
nhanh không cần revert: `EBM_GOI_DUYET_KHOANG_TRONG=tat`. Cần bác sĩ kiểm chứng.
