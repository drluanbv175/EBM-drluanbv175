# 13/12/2026 — Sổ khoảng trống hợp nhất (I0) + bản xung đột OneDrive đuôi tên máy lạ (I4)

**Yêu cầu:** việc «Kiểm Obsidian và EndNote» (12/12/2026) — bác sĩ đã duyệt gửi, chọn «Mac ghi vault», yêu cầu bản đồ vấn đề,
khoảng trống, vòng khoảng trống và mọi vấn đề phải đồng bộ cùng nhau. Giới hạn của bác sĩ: nhánh riêng, PR NHÁP, cờ mới mặc định
TẮT, chỉ thêm chốt/test, không ghi vault hay EndNote, luôn chạy khô trước, không khoá khi chưa có lời bác sĩ.

## Vấn đề (số đo từ cloud 12/12/2026; đo lại trên Mac 13/12/2026, chỉ đọc)
- «Bản đồ vấn đề và khoảng trống» và «Khoảng trống và đề xuất nghiên cứu» ghi `so_khoang_trong: 831`, còn «Vòng khoảng trống» ghi
  857. Nguyên nhân gốc: HAI sổ, HAI đơn vị đếm dưới CÙNG một tên trường — 831 là số NHÓM khoảng trống (gộp theo vấn đề con,
  `obsidian_khoang_trong.gom_khoang_trong`), 857 là số MỤC «chuỗi chủ đề|ITEM|nguồn» của `state/vong-khoang-trong.json` (đếm cả mục
  đã đóng). Manifest giữ hai vân tay riêng (`khoang_trong` · `vong_khoang_trong`). Không trang nào chứng minh các trang của họ
  khoảng trống cùng một lượt dựng.
- Bộ nhận diện bản xung đột OneDrive bỏ sót `.obsidian/workspace-C010000PK16BSL.json`: `obsidian_may_chu._goc_cua` chỉ khớp đuôi
  `-<tên máy đã biết>` (máy này · máy chủ · `EBM_VAULT_TEN_MAY_KHAC`), C010000PK16BSL là tên máy Windows chưa ai khai.

## Cách vá
- I0 — `tools/so_khoang_trong.py` (hàm thuần, cờ `EBM_SO_KHOANG_TRONG_HOP_NHAT` TẮT mặc định; vắng ⇒ khoá
  `so_khoang_trong_hop_nhat` của `~/.ebm-obsidian-vault.json`): MỘT ảnh chụp mỗi lượt sinh vault — mã mục ổn định `KT-<10 hex>`
  theo khoá vòng (luật khoá DUY NHẤT `vong_khoang_trong.phan_muc`, tách từ `dung_so`), mã nhóm `KTN-…`, hai đơn vị đếm đặt tên riêng
  (`so_nhom_khoang_trong` · `so_muc_khoang_trong`), dấu ảnh chụp `ebm_anh_khoang_trong` đóng vào mọi trang của họ (Bản đồ · Đề xuất ·
  Vòng · Việc đang chờ · 00 Bắt đầu · 00 Vấn đề lâm sàng/*), bất biến nội tại (nhóm rỗng, mục ở hai nhóm, mục mở của sổ vòng không
  thuộc nhóm và ngược lại, trùng mã). `xuat_obsidian._chay_chinh` đối chiếu trên văn bản CUỐI (sau quét PII): lệch ⇒ không ghi một
  byte (vault, manifest, state), 🔴, mã 3 — không bỏ riêng trang chỉ mục vì bộ ghi xoá tệp sinh mồ côi. Cờ bật kéo theo sổ vòng;
  «Vòng khoảng trống» khi cờ bật ghi `so_khoang_trong` = số NHÓM (cùng đơn vị với Bản đồ), `so_muc_lich_su` = mọi mục của sổ vòng;
  «Việc đang chờ» có mục «Khoảng trống chứng cứ — sổ hợp nhất» đọc từ cùng ảnh chụp; manifest thêm `so_khoang_trong.van_tay` (MỘT
  vân tay đầu vào cho cả họ) + `anh`; `state/so-khoang-trong.json` chỉ ghi ở lượt GHI thật của máy chủ vault.
- I4 — `obsidian_may_chu.R_DUOI_MAY_LA`: đuôi tên máy Windows/NetBIOS (chữ HOA + số, 5–15 ký tự, có cả chữ lẫn số, cho phép `-N`)
  sau mọi điểm cắt gạch nối, kiểu `may_la` («đuôi tên máy lạ»); khuôn cũ đi trước; vẫn đòi tệp gốc cùng thư mục tồn tại.

## Kiểm hồi quy
- `tools/test_so_khoang_trong_hop_nhat_20261213.py` — 14 test (cờ, mã ổn định qua bản nối tiếp, hai đơn vị đếm, bất biến nội
  tại, đối chiếu từng trang, đóng dấu không ghi đè số trang tự đếm, cờ tắt ⇒ vault y hệt, cờ bật ⇒ mọi trang cùng ảnh chụp + chạy
  lại 0 tệp đổi, lệch ⇒ 0 byte + mã 3, trang của ảnh chụp khác, chạy khô, một vân tay, nối dây). Đột biến 11/11 bị bắt.
- `tools/test_xung_dot_may_la_20261213.py` — 13 test (ca thật, tên có gạch nối, `-N`, tên gốc có gạch nối, tên thường/ngày tháng
  không khớp, thiếu tệp gốc, manifest/thư mục bỏ qua, khuôn cũ đi trước, NFD). Đột biến 6/6 bị bắt.
- Chạy khô trên dữ liệu thật (không ghi): cờ bật ⇒ ảnh `ba8ed3a3fb4be49c`, 831 nhóm mở · 857 mục mở · sổ vòng 857 mục, họ trang
  cùng ảnh chụp ✓, mã 0, 126 trang đổi thêm (đóng dấu); cờ tắt ⇒ đổi 2 như trước. `obsidian_may_chu.py kiem` trên vault thật:
  bản xung đột 1 → 2 (thêm `workspace-C010000PK16BSL.json [đuôi tên máy lạ]`).
- Chốt: 8 test thêm vào cột obsidian của KN-03/04/05/07/09/11 (`sync/nguyen-tac-ket-noi.json`, chỉ THÊM);
  `nguyen_tac_ket_noi.py kiem --chay`: 24/24 ✅ · 0 🔴 · 213 chốt pytest · 238 passed. Bản khoá v2 không đổi.
