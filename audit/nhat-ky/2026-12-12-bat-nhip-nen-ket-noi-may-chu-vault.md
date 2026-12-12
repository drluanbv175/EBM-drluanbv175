# 12/12/2026 — Bật nhịp nền KN-07, chỉ trên máy chủ ghi vault (nhóm B)

**Lời bác sĩ (nguyên văn, TQ-09):** «Làm cả A đến F» (12/12/2026 08:46, Claude Duet). Bác sĩ dán nguyên văn yêu cầu A–F, trong
đó mục B ghi rõ: đặt `"bat": true`, `chu_ky_phut` 30, `duyet.loi` = «Làm cả A đến F», vai BAC_SI, chỉ hiệu lực trên máy chủ vault.

## Vấn đề
Nhịp nền KN-07 (gốc #692, 09/12/2026) tắt mặc định chờ lời TQ-09. Vault Obsidian nằm trong OneDrive ⇒ nếu bật trên MỌI máy
thì nhiều máy cùng làm mới vault (đúng nguy cơ nhóm A xử lý).

## Cách làm
- `sync/nhip-nen-ket-noi.json`: `"bat": true`, `chu_ky_phut` 30, `duyet` = {loi nguyên văn, vai BAC_SI, ngày/giờ, kênh, phạm vi,
  TQ-09, cách hoàn tác}.
- `tools/canh_dia_onedrive.py::nhip_ket_noi`: thêm rào MÁY CHỦ sau rào chu kỳ — dùng `xuat_obsidian.xet_may_chu` (cơ chế nhóm A).
  Chạy khi `may_chu` · `khong_can` (vault cục bộ/chưa bật Obsidian) · `tat` (cờ `EBM_VAULT_MAY_CHU=tat`); còn lại (máy lạ, vault
  OneDrive CHƯA khai máy chủ, tệp đánh dấu hỏng, không nạp được) ⇒ `nhuong_khong_phai_may_chu` kèm `ly_do`, không đè mốc `luc`.
- Sửa lỗi tìm ra khi viết chốt: `_nap_cong_cu` không đăng ký `sys.modules` ⇒ nạp `xuat_obsidian.py` (có `@dataclass`) ném
  `AttributeError` ⇒ phép xét luôn «nhường». Nay đăng ký trước khi chạy.

## Kiểm hồi quy
- `tools/test_nhip_nen_may_chu_20261212.py` — 15 test (máy lạ/chưa khai ⇒ nhường, máy chủ ⇒ chạy, lỗi xét ⇒ nhường không ném,
  rào cũ đứng trước, dưới pytest không xét thật, nạp `xuat_obsidian.py` THẬT, cấu hình mang lời nguyên văn + phạm vi).
- Chốt sẵn có `tools/test_nhip_nen_ket_noi_20261209.py` xanh (32 test); `test_canh_dia_onedrive.py` + sức khoẻ bộ canh xanh.
- Đột biến 10/10 bị bắt (bỏ rào, lỗi ⇒ cho chạy, chưa khai/máy lạ vẫn chạy, bỏ đăng ký sys.modules, xét trước rào đĩa, xét thật
  dưới pytest, tắt cấu hình, lời duyệt bị diễn giải).
- Chốt: 5 test thêm vào ô KN-08 · obsidian (chỉ thêm).

## Hiệu lực thực tế
Trên máy này vault ở OneDrive và CHƯA khai máy chủ ⇒ sau khi gộp, nhịp sẽ NHƯỜNG (`nhuong_khong_phai_may_chu`, lý do
«chua_khai») cho tới khi bác sĩ khai máy chủ (nhóm A): `python3 tools/obsidian_may_chu.py khai --loi "<lời bác sĩ>" --ap-dung`.
Đo sau 24 giờ: `state/canh-dia-onedrive.json → nhip_ket_noi`.

## Hoàn tác
`"bat": false` trong `sync/nhip-nen-ket-noi.json` hoặc `EBM_KHONG_NHIP_KET_NOI=1`.
