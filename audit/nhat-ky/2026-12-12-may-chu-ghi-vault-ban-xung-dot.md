# 12/12/2026 — Máy chủ ghi vault Obsidian + nhận diện bản xung đột OneDrive (nhóm A)

**Lời bác sĩ (nguyên văn):** «Làm cả A đến F» (12/12/2026 08:46). Nguồn đề xuất: phiên cloud rà cổng kết nối 12/12
(EBM-drluanbv175 `667a6c1`, medical-ebm-automation `9aa439c`).

## Vấn đề (đo 12/12/2026, chỉ đọc)
- Vault Obsidian nằm TRONG OneDrive (`~/.ebm-obsidian-vault.json`, khai 02/12/2026, `cho_phep_onedrive: true`).
- Khoá chống chạy song song của `tools/xuat_obsidian.py` (`~/.claude/ebm-khoa/obsidian-ban-sao.khoa`) là khoá CỤC BỘ từng
  máy ⇒ hai máy cùng đồng bộ OneDrive có thể cùng ghi vault, sinh bản xung đột hoặc bật hộp «Remove».
- Chưa có mã nhận diện tệp xung đột OneDrive. Đo thật: vault 3166 tệp, 1 bản xung đột
  `.obsidian/workspace-Dr Luân BV175.json` (cạnh `.obsidian/workspace.json`).
- Nhóm B (bật nhịp nền KN-07) phụ thuộc nhóm này: nhịp nền chỉ được chạy trên MỘT máy chủ ghi.

## Cách vá
- Mô-đun mới `tools/obsidian_may_chu.py`:
  - tệp đánh dấu `.ebm-vault-may-chu.json` ở gốc vault (schema `ebm.vault_may_chu/1`): tên máy · mã máy (BĂM SHA-256 của
    IOPlatformUUID/MachineGuid/machine-id, không chép mã gốc) · ngày · lời bác sĩ nguyên văn. Chỉ tạo bằng
    `python3 tools/obsidian_may_chu.py khai --loi "<lời bác sĩ>" --ap-dung` (chạy khô mặc định; vault đã có máy chủ khác ⇒ từ chối).
  - `xet()`: tat · khong_can (vault cục bộ) · chua_khai · may_chu · may_la · hong. Có mã máy cả hai phía ⇒ so mã; thiếu ⇒ so tên.
  - `quet_xung_dot()`: `<tên>-<Tên máy>.<đuôi>`, `<tên> 2.md`, `<tên> (1).md` — CHỈ khi tệp gốc cùng thư mục tồn tại; bỏ qua
    tệp thuộc manifest, `_ban-sua-tay/`, `.trash/`; tên chuẩn NFC (OneDrive trả NFD). Chỉ đọc TÊN tệp.
- `tools/xuat_obsidian.py`: máy lạ/tệp đánh dấu hỏng ⇒ `--ap-dung` hạ xuống CHẠY KHÔ (không ghi một byte), `--phong-nen` không
  phóng lượt nền, `--kiem` không báo «cũ», `--khoi-tao` không tạo gì; bản xung đột liệt kê ở «01 Chỉ mục/Không xuất».
- `tools/tu_de_xuat_viec.py::giac_quan_obsidian`: 👤 tệp đánh dấu hỏng (ưu tiên 1) · 👤 bản xung đột (ưu tiên 2) · 👤 máy lạ /
  chưa khai máy chủ ở vault OneDrive (ưu tiên 3, TQ-09); máy lạ không xếp 🛎 làm mới vault.

## Cờ — mặc định chế độ BÁO
`EBM_VAULT_MAY_CHU` = `bao` (mặc định: máy lạ chạy khô, mã 0; chưa khai ⇒ ghi như cũ + cảnh báo) · `chan` (CHỈ khi bác sĩ
duyệt: máy lạ mã 3; vault OneDrive chưa khai ⇒ không ghi) · `tat` (bỏ phép xét). Giá trị lạ ⇒ `bao` + báo cờ hỏng.

## Kiểm hồi quy
- `tools/test_vault_may_chu_xung_dot_20261212.py` — 16 test: giả lập 2 máy (máy lạ không ghi một byte, chặn ⇒ mã 3, máy chủ ghi),
  không tệp đánh dấu ⇒ hành vi cũ + cảnh báo, tệp đánh dấu hỏng ⇒ không ghi, khai chạy khô/đòi lời/không đè máy chủ khác,
  bản xung đột liệt kê đúng + không bị đụng + chạy 2 lượt 0 tệp đổi (KN-11), tên NFD, hòm việc.
- Kiểm đột biến: 20/20 đột biến bị bắt (hạ chạy khô, chặn phong-nen/kiem/khoi-tao, mã 3, tệp gốc tồn tại, NFC, manifest,
  `_ban-sua-tay`, tệp đánh dấu thiếu lời, so mã trước tên, khai đè, khai khi chạy khô, cảnh báo chưa khai, «Không xuất», ba
  dòng hòm việc, cờ hỏng); nền và phục hồi XANH.
- Bộ test Obsidian cũ: 219 passed, 2 skipped (không đổi).
- Chốt: 7 test thêm vào ô KN-04 · obsidian của `sync/nguyen-tac-ket-noi.json` (chỉ THÊM). `nguyen_tac_ket_noi.py kiem --chay`:
  24/24 ✅ · 0 🔴 · 147 chốt pytest · 164 passed.
- Chạy khô trên vault thật (không ghi): «CHƯA khai máy chủ» · 1 bản xung đột · «mới 0 · đổi 1 (trang Không xuất) · xoá 0».

## Hoàn tác
`EBM_VAULT_MAY_CHU=tat` hoặc xoá `.ebm-vault-may-chu.json` ở gốc vault. Không đổi dữ liệu vault nào. Gỡ hẳn: revert PR.

## Còn lại (thẩm quyền bác sĩ)
- Khai máy chủ ghi vault = lời bác sĩ (TQ-09): `python3 tools/obsidian_may_chu.py khai --loi "<lời bác sĩ>" --ap-dung`.
- Bật chế độ `chan` chỉ khi bác sĩ duyệt.
