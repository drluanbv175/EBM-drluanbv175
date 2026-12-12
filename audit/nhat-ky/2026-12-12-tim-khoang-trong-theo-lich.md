# 12/12/2026 — Tìm ứng viên khoảng trống theo lịch trong tác vụ tháng (nhóm G3 — SOẠN SẴN, chờ lời bác sĩ TQ-09)

**Lời bác sĩ (nguyên văn):** «Với các chứng cứ được cập nhật theo từng vấn đề,từng chuyên khoa đã được đồng bộ giữa hệ thống với
Endnote và Obsidian;Nhưng với những chứng cứ được cập nhật hãy xây dựng tính tự động,với các khoảng trống cũng phải tự động hoàn
thiện giúp tôi.Hãy cho đề xuất thực hiện vấn đề trên một cách tốt nhất» (12/12/2026 08:50) · «Ghép G vào» (08:55).

## Vấn đề (đo 12/12/2026, chỉ đọc)
- `tools/tim_chung_cu_khoang_trong.py --ghi` (PubMed miễn phí, rút bài chuỗi 3 tầng) chỉ chạy khi một phiên mở ra mà tệp ứng viên đã
  cũ (`tu_sua_chua` → `--phong-nen`). Không phiên ⇒ không tìm: lượt gần nhất 2026-12-05 (20 nguồn, 14 có ứng viên). Trái KN-07
  (đường làm mới phải phủ cả khoảng giữa các phiên).
- Gói duyệt tháng (bước 5, `goi-duyet-tuan-ebm`) đọc tệp ứng viên (nhóm G2); nếu tìm SAU bước 5 thì ứng viên mới trễ một tháng.

## Cách soạn (KHÔNG có hiệu lực khi chưa có lời bác sĩ)
- `sync/scheduled-tasks/cap-nhat-thang-ebm/SKILL.md`: bước **4c** `python3 tools/tim_chung_cu_khoang_trong.py --ghi`, chạy TRƯỚC gói
  duyệt; mã 2 (không hỏi được PubMed) là ⚪, KHÔNG BAO GIỜ «không có ứng viên»; mã khác 0 vẫn làm tiếp bước 5. Báo cáo bước 7 thêm
  mục (c2). Không ghi EndNote, không gọi API trả phí, không sửa dashboard/watchlist, không đổi `decision`/`gradeLevel`.
- `sync/quyen-lich-nen.json`: thêm ĐÚNG MỘT lệnh vào `tac_vu.cap-nhat-thang-ebm.lenh` trong CÙNG commit (BH173). Tiến trình con
  làm mới vault do chính công cụ phóng — cùng luật «không khai từng lệnh con» đã ghi ở `_ghi_chu` của tác vụ.

## Thẩm quyền — vì sao chỉ soạn nhánh, KHÔNG mở PR
Thêm một việc vào lượt lịch không người trông = đổi cấu hình lịch nền (TQ-09, KN-08). Nhánh `claude/tim-khoang-trong-theo-lich-20261212`
chỉ được mở PR khi bác sĩ duyệt nguyên văn; sau khi gộp, quyền máy (`.claude/settings.local.json`) vẫn do bác sĩ áp bằng
`python3 tools/quyen_lich_nen.py --ap-dung` rồi chép `SKILL.md` từ nguồn git sang runtime như quy trình §9 — máy KHÔNG tự chạy hai việc đó.

## Kiểm
- Bộ chốt sẵn có về lịch nền (10 tệp test chứa `quyen-lich-nen`/`cap-nhat-thang-ebm`): 371 passed.
- Đột biến: bỏ dòng khai ở `sync/quyen-lich-nen.json` ⇒ ĐỎ đúng hai chốt (`test_lich_nen_tien_kiem_20261114::test_moi_lenh_bash_cua_skill_da_khai_quyen[cap-nhat-thang-ebm]`
  · `test_quyen_lich_nen_20261028::test_moi_lenh_cua_tac_vu_lich_da_khai_tren_repo`); phục hồi ⇒ xanh.
- `quyen_lich_nen.py --tac-vu cap-nhat-thang-ebm` trong worktree: ⚪ (worktree không có `settings.local.json`) — đo thật chỉ có nghĩa
  trên cây chính SAU khi gộp.

## Hoàn tác
`git revert <commit>` trên nhánh (hai tệp `sync/…` + tệp nhật ký này). Nếu đã gộp và đã áp quyền: revert rồi chạy lại
`python3 tools/quyen_lich_nen.py --ap-dung` (gỡ quyền thừa) và chép lại `SKILL.md` sang runtime.

Cần bác sĩ kiểm chứng.
