# 08/12/2026 — Khoá trạng thái ĐẠT CHUẨN của kết nối EndNote · Obsidian (KNT-08)

**Lời bác sĩ, nguyên văn:** «Cổng kết nối Obsidian và Endnote của tôi đã đạt chuẩn cho hệ thống cập nhất chứng cứ y khoa và
nghiên cứu y khoa chưa;Nếu đạt hãy khoá lại,nếu chưa đạt hoàn thiện cho đạt và sau đó khoa lại cho tôi».

## Đo trước khi khoá (08/12/2026, ảnh chụp)

- `python3 tools/nguyen_tac_ket_noi.py kiem --chay`: 24/24 ô (KN-01…KN-12 × EndNote, Obsidian) ✅, 🔴 0. 135 chốt pytest
  chạy thật: 148 passed.
- Chữ nguyên tắc §6.6 đã khoá bằng KNT-07 (bác sĩ duyệt 02/12).
- Đồng bộ ba nơi 312/312. Hai đề tài BTM và C1a đủ toàn văn. Vault Obsidian và bảng đối chiếu đều tươi (mã 0).

**Kết luận đo:** ĐẠT.

## Khoảng hở tìm thấy

Trước 08/12, «đạt» chỉ là kết quả của lượt đo gần nhất, chưa có gì khoá lại.

- Muốn chuẩn tụt mà vẫn xanh, chỉ cần gỡ một chốt khỏi sổ `sync/nguyen-tac-ket-noi.json` (ô có ít chốt hơn vẫn ✅) hoặc hạ
  một ô xuống ⚪/➖. Không chốt nào báo.
- KNT-07 chỉ khoá CHỮ nguyên tắc, không khoá trạng thái đạt.

**Khoảng hở thứ hai, tìm thấy khi tự thử bản khoá mới:** xoá hẳn tệp khoá thì
`nguyen_tac_ket_noi.py kiem` coi là «chưa khoá» và trả mã 0. `khoa_nguyen_tac.py kiem` cũng trả mã 0, chỉ hiện ⚪
KHONG_DO_DUOC. Tức là xoá tệp là gỡ khoá âm thầm.

## Cách vá

1. **`tools/nguyen_tac_ket_noi.py khoa --loi "<lời bác sĩ nguyên văn>" [--ap-dung]`** ghi `sync/khoa-dat-chuan-ket-noi.json`.
   - Đây là bánh cóc một chiều đi lên: mỗi ô đã khoá phải còn ✅ và giữ đủ chốt đã khoá. Thêm chốt thì được.
   - Bớt chốt, hạ ô, ô biến mất, hoặc sửa tay (băm `bam_o` lệch) ⇒ 🔴 «PHÁ KHOÁ ĐẠT CHUẨN».
   - Lệnh chỉ khoá khi đủ cả bốn điều kiện: mọi ô ✅, 0 🔴, `--chay` thật xanh, và lời duyệt là lời nguyên văn tiếng Việt
     (chặn `<…>`, `[CẦN…`, lời không dấu).
   - Khoá lại ⇒ phiên bản mới; bản cũ giữ trong `ban_cu` (P-13).
2. **Tệp khoá đã đăng ký mà mất ⇒ 🔴.** `tep_khoa_bat_buoc()` đọc sổ `sync/khoa-nguyen-tac.json`.
3. **Bộ KNT-08** (loại `khoi`, cả tệp khoá) có trong `sync/khoa-nguyen-tac.json`. Bản ghi duyệt số 5, vai BAC_SI, lời nguyên văn ở
   trên. Sửa bản khoá mà không có lời bác sĩ mới ⇒ KNT-08 đỏ.
4. Thêm `khoa-dat-chuan-ket-noi.json` vào `_VUNG_Y_KHOA_CAN_DUYET` (`tools/tu_de_xuat_viec.py`). PR chạm tệp này được xếp
   là PR cần bác sĩ duyệt.
5. Lỗi khoá chảy vào `danh_gia()["loi"]`. Từ đó nó tới lệnh `kiem` (mã ≠ 0) và tới `verify_claude_code_repo_alignment.py`
   (`check_nguyen_tac_ket_noi`, chạy ở pre-commit/CI).

**Kết quả khoá:** phiên bản 1 · 24 ô · 157 chốt · «135 chốt pytest: 148 passed».

## Kiểm hồi quy

- `tools/test_khoa_dat_chuan_ket_noi_20261208.py`: 27 test, gồm:
  - bánh cóc;
  - tụt hạng ở cả 4 trạng thái;
  - bớt chốt, ô biến mất, sửa tay băm;
  - tệp khoá hỏng hoặc sai khuôn không bao giờ bị coi là «chưa khoá»;
  - từ chối khoá khi chưa đạt hoặc khi lời là chữ giữ chỗ;
  - P-13;
  - CLI chạy khô, `--ap-dung`, và từ chối khi chạy thật đỏ;
  - lỗi khoá tới được lệnh `kiem`;
  - xoá tệp khoá đã đăng ký ⇒ đỏ;
  - repo đã khoá 24 ô bằng lời bác sĩ;
  - KNT-08 🔒.
- Kiểm đột biến: 16/16 bị bắt (M1–M16: băm, ô mất, tụt hạng, bớt chốt, tệp hỏng, schema, khoá khi đỏ hoặc chưa đạt, chữ giữ
  chỗ, lời không dấu, P-13, lỗi không tới cổng, xoá tệp, sổ KNT, chạy thật đỏ, chạy khô vẫn ghi). Gỡ đột biến thì nền xanh lại.
- Thử thật: xoá tệp khoá ⇒ `kiem` mã 1, có dòng «PHÁ KHOÁ ĐẠT CHUẨN … không còn». Trả tệp ⇒ mã 0.
