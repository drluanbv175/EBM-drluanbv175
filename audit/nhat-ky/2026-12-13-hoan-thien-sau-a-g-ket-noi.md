# 13/12/2026 — Hoàn thiện sau A–G cổng kết nối: bản xung đột tên máy Windows · chế độ bền A/C · lịch sử nhịp nền

Bác sĩ, nguyên văn: «Hoàn thiện các vấn đề còn lại để đạt chuẩn» (13/12/2026), sau khi đo sống A–G đã gộp (#717–#731).

## Ba khoảng hở đo được trên máy thật (13/12/2026)

1. **Nhóm A bỏ sót bản xung đột tên máy Windows.** Vault (3209 ghi chú) có HAI bản xung đột `.obsidian/workspace-*.json`; lượt quét
   12/12 chỉ thấy `workspace-Dr Luân BV175.json`. Bản `workspace-C010000PK16BSL.json` (máy Windows, 08/12) lọt vì khuôn `-<Tên máy>`
   chỉ nhận tên máy ĐÃ BIẾT (máy này · máy chủ đã khai · `EBM_VAULT_TEN_MAY_KHAC`). Nguyên nhân gốc: OneDrive trên Windows đặt bản
   xung đột theo COMPUTERNAME mà máy Mac không biết.
2. **Chế độ A (`EBM_VAULT_MAY_CHU`) và C (`EBM_VAULT_QUET_PII`) chỉ đọc biến môi trường.** Lượt nền launchd (nhịp B, 30 phút) không
   thấy biến môi trường của shell ⇒ dù bác sĩ duyệt «chặn», lượt nền vẫn chạy «báo». Đúng bài học cờ F/G 12/12.
3. **Nhịp nền B chỉ giữ lượt CUỐI** trong `state/canh-dia-onedrive.json` ⇒ «nhịp có đều trong 24 giờ không» là ⚪ không đo được
   (đo 13/12 07:23: chỉ thấy lượt 06:55).

Phát hiện phụ: `tools/test_obsidian_chuyen_khoa_20261205.py::test_main_ghi_giu_anh_chup_tot_khi_lan_sau_khong_doc_duoc` đỏ trên
master từ 13/12 — fixture ghim ngày 05/12 trong khi `main()` đo tuổi theo đồng hồ thật (hạn 7 ngày) ⇒ «quả bom thời gian».

## Cách vá

- `tools/obsidian_may_chu.py`: kiểu mới `may_doan` — đuôi `-<TÊN-MÁY-WINDOWS>[-n]` theo khuôn NetBIOS (chữ HOA, 5–15 ký tự, có cả chữ
  lẫn số, thử mọi vị trí gạch nối), chỉ nhận khi tệp gốc cùng thư mục tồn tại. Vẫn CHỈ LIỆT KÊ — không xoá, không đổi tên.
- Chế độ BỀN cho A và C: biến môi trường → khoá `may_chu_che_do` / `quet_pii_che_do` trong lời khai vault
  `~/.ebm-obsidian-vault.json` → `bao`. Giá trị lạ ⇒ `bao` + lời báo hỏng (KN-09). Lệnh ghi khoá (CHỈ bác sĩ chạy, chạy khô mặc
  định, sao lưu trước khi ghi, không tự tạo lời khai): `python3 tools/obsidian_may_chu.py dat-che-do --nhom may_chu|quet_pii
  --gia-tri chan --loi "<lời bác sĩ>" --ap-dung`. `kiem` in nguồn của chế độ. Conftest ghim `EBM_VAULT_CHE_DO_TU_KHAI=tat` để test
  không đọc lời khai của máy đang chạy.
- `tools/canh_dia_onedrive.py`: hàng `lich_su_nhip` (≤ 200 lượt thực chạy `da_chay`/`loi`) + `--do-nhip` (chỉ đọc) đo cửa sổ 24 giờ:
  số lượt, lỗi, khoảng hở lớn nhất (tính cả từ lượt cuối tới hiện tại); ngưỡng = hạn ảnh chụp đối chiếu ba nơi 6 giờ; lịch sử chưa
  phủ 24 giờ ⇒ ⚪ «chưa đo được».
- Fixture test cây chuyên khoa dùng ngày thật (không nới assertion).

## Kiểm hồi quy

- `tools/test_hoan_thien_sau_ag_20261213.py`: 21 test; kiểm đột biến 11/11 bắt (bỏ đòi có số · bỏ nhận tên máy Windows · A/C không
  đọc lời khai · lịch sử nhận mọi trạng thái · bỏ khoảng tới hiện tại · main không ghi lịch sử · conftest bỏ ghim · không sao lưu ·
  bỏ đuôi -n · lời khai hỏng im lặng), phục hồi xanh.
- `sync/nguyen-tac-ket-noi.json`: thêm 22 chốt (KN-02/04/07/09; khoá v2 cho phép thêm). `nguyen_tac_ket_noi.py kiem --chay`:
  24/24 ✅, 251 passed; `khoa_nguyen_tac.py kiem`: 8 khoá, 0 đỏ. 42 tệp test Obsidian/vault/nhịp/PII/kết nối: 1182 passed.

Cần bác sĩ kiểm chứng.
