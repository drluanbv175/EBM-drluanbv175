# 20/12/2026 — Bộ năm không thi hành cổng provenance gói mới: 9 bản tin gộp nối tiếp 17/12 lọt xuất

**Hiện tượng.** `so_mien_tru.py` (20/12) báo cổng provenance gói mới ĐANG CHẶN 9 bản hiện hành: CapNhatTuan_NgoaiTru, Uptodate,
Uptodate_W25_NICE_NG28, W26_DTD_Beophi, W28–W32 (đều `_20261217`). `verify_dashboard.py --strict-sources` trên W28_20261217:
«✗ PROVENANCE GÓI MỚI … — chặn». Nhưng bộ năm của chính các bản đó ngày 18/12 kết thúc mã 0, «Cổng liêm chính: PASS».

**Nguyên nhân gốc.** (1) Lượt hoàn thiện bằng API 17/12 (`hoan_thien_api.py ap-dung`) sinh bản nối tiếp `_20261217` chỉ thêm
thẩm định có cấu trúc, KHÔNG có lượt tìm, chép nguyên cờ provenanceUnknown của bản gốc tháng 6–8 (trước mốc 15/08 nên gốc được
miễn) ⇒ ngày dựng mới ≥ mốc ⇒ thành «gói mới chỉ có cờ». (2) `xuat_goi_cap_nhat._chay_cong` chỉ CHẶN XUẤT khi lượt nghiêm ngặt
có dòng `decision='apply'`; mọi «✗» khác — kể cả «✗ PROVENANCE GÓI MỚI» mà bác sĩ quyết «chặn có sổ nợ» ngày 21/11 — rơi vào
nhánh «FAIL (lý do khác)» chỉ cảnh báo rồi vẫn xuất. Luật cổng thêm 21/11 nhưng dây chuyền hằng ngày không thi hành.

**Hiệu chỉnh.** Bác sĩ 20/12 «Chạy bản nối tiếp» ⇒ 9 bản nối tiếp `_20261220`: mỗi mục một truy vấn PubMed dựng từ chính mục
(27 truy vấn, cửa sổ từ ngày dựng bản tin gốc tới 20/12, sàng tiêu đề), ứng viên đặt cạnh đã kiểm rút bài (34 ok; loại 41074562
đã rút), items/summary/EtD trùng khít bản 17/12; 9/9 `--strict-sources --online` PASS. Bộ năm: `--online --khong-api`.

**Phòng tái diễn.** `xuat_goi_cap_nhat.py`: dòng «✗ PROVENANCE GÓI MỚI» ⇒ CHẶN XUẤT mã 3 (`CHẶN BỞI CỔNG PROVENANCE`; orchestrator
đọc B4 rc=3 là chặn). Test sống gọi verify_dashboard thật + đối chứng đã ghi lượt tìm + đơn vị; đột biến 3/3. Skill
`cap-nhat-chung-cu-y-khoa` dạy cùng lúc: bản nối tiếp chỉ thêm thẩm định của gói mang cờ vẫn phải kèm lượt tìm thật.

**Bẫy.** Câu «13 tệp nợ hết hạn 21/12 sẽ bị chặn» đọc sai phạm vi: cả 13 là bản ĐÃ BỊ THAY (`hien_hanh: False`) — không xuất
lại nên không cần trả nợ (chính `so_mien_tru.py` ghi «Bản đã bị thay không cần trả nợ»). Đo «hiện hành» trước khi trình.
