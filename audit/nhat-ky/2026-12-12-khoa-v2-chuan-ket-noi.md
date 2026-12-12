# 12/12/2026 — Khoá phiên bản 2 chuẩn kết nối EndNote · Obsidian + test không đọc cờ vault của máy

**Lời bác sĩ (nguyên văn):**
- «Khoá phiên bản 2 chuẩn kết nối (TQ-11)» (12/12/2026)
- «Khai máy chủ vault (TQ-09) và Bật cờ F/G giúp tôi» (12/12/2026)

## Bối cảnh
- Khoá v1 (08/12/2026) giữ sàn 24 ô · 157 chốt.
- Nhóm A–G cùng các PR #727 và #730 (12/12) thêm chốt; tới lúc khoá v2, master có 203 chốt pytest. Các chốt thêm sau v1 chưa nằm trong sàn khoá, nên có thể bớt đi mà không đỏ.
- Chạy khô khoá v2 trên master `eba1f451`: 24 ô · 230 chốt · 228 passed.

## Sự cố phát hiện lúc khoá
- Sau khi máy bật cờ F/G trong `~/.ebm-obsidian-vault.json` theo lời bác sĩ, lệnh `khoa --ap-dung` tự dừng vì 5 chốt đỏ. Công cụ không ghi gì: đúng hành vi fail-closed.
- 5 test đỏ:
  - `test_xuat_obsidian_20261201.py::test_khong_ghi_ngoai_vault_va_khong_dong_toi_nguon`
  - `test_xuat_obsidian_20261201.py::test_dong_bo_ba_noi_luot_ghi_mang_van_tay_va_phong_nguoc_chi_khi_ap_dung`
  - `test_obsidian_giac_quan_hom_viec_20261201.py::test_ban_sao_cu_qua_han_la_viec_may_lam_duoc_chua_ai_chay`
  - `test_dong_bo_ba_noi_vault_20261202.py::test_da_cu_theo_van_tay_doi_chieu_va_trang_dong_bo`
  - `test_obsidian_viec_cho_20261203.py::test_da_cu_thieu_trang_hoac_van_tay_lech_la_cu`
- **Nguyên nhân gốc:** hai cờ đọc lời khai vault THẬT khi biến môi trường vắng. Vì vậy lượt xuất trong test ghi thêm sổ vòng khoảng trống (`state/vong-khoang-trong.json`, `state/hang-cho-governor-khoang-trong.json`) đúng như thiết kế của G. Kết quả test phụ thuộc cấu hình máy. CI không lộ lỗi này vì CI không có tệp khai.
- **Sửa tại nguồn — fixture, không nới assertion:**
  - `tools/conftest.py` thêm autouse `ghim_co_vault_tat`, ghim `EBM_VONG_KHOANG_TRONG` và `EBM_TLTK_KHONG_DINH_DANH` về «tat» cho mọi test.
  - Test cần bật cờ thì tự `setenv(..., "bat")` hoặc `delenv` + HOME giả; cả hai chạy sau fixture nên vẫn thắng.
  - Các test sẵn có của F/G vẫn xanh.
- Thêm `tools/test_co_vault_ghim_tat_20261212.py` (2 test) và 2 chốt KN-11·obsidian, chỉ THÊM vào sổ.
- Đột biến 4/4 bị bắt rồi phục hồi xanh: fixture không ghim · bỏ cờ F · bỏ cờ G · ghim thành bật.

## Khoá v2
- `python3 tools/nguyen_tac_ket_noi.py khoa --loi "Khoá phiên bản 2 chuẩn kết nối (TQ-11)" --ap-dung`
  ⇒ 🔒 phiên bản 2 · 24 ô · 232 chốt · 205 chốt pytest: 230 passed.
  - `sync/khoa-dat-chuan-ket-noi.json` giữ v1 ở `ban_cu` (P-13).
- `python3 tools/khoa_nguyen_tac.py ghi-duyet --bo KNT-08 --loi "Khoá phiên bản 2 chuẩn kết nối (TQ-11)" --ap-dung`
  ⇒ bản ghi duyệt 6 (vai BAC_SI).
  - Bộ khoá nguyên tắc: 🔒 8 khoá · 0 đỏ.
- **Kiểm sống:** bớt một chốt thêm sau v1 (`test_phong_ngay_hong_la_trang_ma_2`) ⇒ `nguyen_tac_ket_noi.py kiem` trả mã 1; phục hồi ⇒ mã 0.

## CI đỏ sau khi đẩy (Auto-fix) — test ghim cứng lời khoá v1
- CI `kiem-tinh (ubuntu-latest, 3.11)` tại 39ade244: 1 failed / 8059 passed —
  `tools/test_khoa_dat_chuan_ket_noi_20261208.py::test_repo_da_khoa_dat_chuan_24_o_bang_loi_bac_si` đòi bản HIỆN HÀNH mang lời
  khoá v1. Máy chỉ chạy bộ chốt của sổ (205) nên không thấy; bộ test đầy đủ của CI bắt được.
- Sửa test theo trạng thái hợp lệ mới, KHÔNG nới: bản hiện hành = phiên bản 2 · lời v2 · vai BAC_SI; v1 PHẢI còn nguyên trong
  `ban_cu` với đúng lời 08/12; bản ghi duyệt KNT-08 đầu tiên = lời v1, mới nhất = lời v2. Đột biến 2/2 bị bắt.
- Bẫy cho lần khoá v3: cập nhật `LOI_V2`/`phien_ban` của hai test này cùng PR khoá.
- CI `kiem-tinh (windows-latest, 3.12)` tại 4e9ead01: `test_test_can_bat_co_van_tu_bat_duoc` chỉ đặt HOME giả — Windows
  `Path.home()` đọc USERPROFILE ⇒ không thấy tệp khai giả. Thêm `USERPROFILE` giả (test đầu đã có) — KN-10 Mac lẫn Windows.

## Kích hoạt vận hành cùng ngày (ngoài git)
- `python3 tools/obsidian_may_chu.py khai --loi "Khai máy chủ vault (TQ-09) và Bật cờ F/G giúp tôi" --ap-dung`
  ⇒ máy chủ ghi vault: Dr Luân BV175 (`.ebm-vault-may-chu.json` ở gốc vault).
  - Chế độ `EBM_VAULT_MAY_CHU` giữ mặc định `bao`.
- `~/.ebm-obsidian-vault.json`: thêm `"vong_khoang_trong": true` và `"tltk_khong_dinh_danh": true`.
  - Sao lưu `.ebm-obsidian-vault.json.bak-20261212-120024-co-fg`.
  - Hàm đọc cờ thật trả về bật cho cả F lẫn G.

## Thẩm quyền
- Khoá chuẩn và ghi duyệt bộ nguyên tắc theo lời bác sĩ (TQ-11).
- Máy không sửa tay tệp khoá: chỉ ghi bằng công cụ.
- Gộp PR theo tiền lệ #686: lời «khoá» của bác sĩ là lệnh gộp.

## Hoàn tác
- Revert PR. Tệp khoá về v1, bản ghi duyệt 6 rời sổ, fixture rời conftest.
- Gỡ cờ F/G: chép bản `.bak-…-co-fg` đè lại, hoặc xoá hai khoá.
- Gỡ máy chủ: xoá `.ebm-vault-may-chu.json` ở gốc vault, hoặc đặt `EBM_VAULT_MAY_CHU=tat`.

Cần bác sĩ kiểm chứng.
