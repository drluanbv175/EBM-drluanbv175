# 14/12/2026 — Lời dặn thùng rác gọi tên lệnh không có trong EndNote 2025

**Hiện tượng.** Nhóm «_Cho thung rac 20261214 ban trung sau Sync» (5 bản trùng 9845–9849 do Sync 06:58 kéo về) được trình
TQ-10 ba lần với lời dặn «References › Move References to Trash». Máy đo lại lúc 11:37 và 12:55, rồi bác sĩ tự báo lần ba
«Không thấy, vẫn là 2»: Trash 2, nhóm vẫn 5, `trash_state` không đổi, `record_last_updated` không đổi.

**Nguyên nhân gốc.** Đo menu thật bằng `app_menu` (14/12/2026): menu References của EndNote 2025 có «Delete References…» và
«Restore to Library», KHÔNG có «Move References to Trash» (tên của bản EndNote cũ). Menu Groups có «Remove References From
Group» — chỉ gỡ khỏi nhóm. Lời dặn sai tên nằm ở hai nguồn: `tools/chuyen_nhom_vao_thung_rac.py` (docstring + lời in) và
`tools/mcp/endnote_ebm_mcp.py` (`endnote_chuan_bi_thung_rac`: `viec_cua_bac_si` + mô tả công cụ). Máy chép lời dặn đó vào
báo cáo mà không đối chiếu menu thật.

**Cách vá.** Một nguồn `LENH_THUNG_RAC` trong `chuyen_nhom_vao_thung_rac.py` («References → Delete References…», ghi kèm tên
cũ, dặn đọc hộp xác nhận: chuyển vào Trash thì đồng ý, xoá vĩnh viễn thì Cancel); máy chủ MCP nạp lại chuỗi đó thay vì tự
viết.

**Phòng tái diễn.** Trước khi trình một thao tác menu cho bác sĩ, đọc tên mục bằng `app_menu {list: …}` trên app đang chạy;
tên lấy từ tài liệu hay từ phiên bản cũ là ẢNH CHỤP. Hai lần đo «không ăn» liên tiếp ⇒ nghi lời dặn trước, không nghi thao
tác của người.
