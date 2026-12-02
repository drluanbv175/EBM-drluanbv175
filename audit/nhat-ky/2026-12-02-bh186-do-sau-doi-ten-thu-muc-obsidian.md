# 02/12/2026 — Chốt hồi quy BH186 ĐỎ trên master sau #570: chốt còn nối đường dẫn vault bằng tên thư mục CŨ («Chủ đề»)

**Phát hiện.** Hook đầu phiên báo «🔴 CHỐT HỒI QUY: BH186 … FileNotFoundError … vault/Chủ đề/A_20260901.md» (đo lúc 02/12 17:44). #570 đổi tên thư mục vault thành `01 Chỉ mục · 02 Nghiên cứu · 03 Chủ đề · 04 Bằng chứng` nhưng `tools/chot_hoi_quy_bai_hoc.py::bh186_…` còn viết `vault / "Chủ đề"` — CI của #570 xanh, chỉ lượt chốt nền bắt được.

**Nguyên nhân gốc.** Hằng số `THU_MUC_CHU_DE` đổi giá trị nhưng một chuỗi cứng cùng giá trị cũ nằm ở TỆP KHÁC (chốt hồi quy) mà lượt rà #570 không quét; chốt hồi quy chạy ở nền nên lỗi lộ muộn.

**Đã sửa.** Chốt dùng `m.THU_MUC_CHU_DE`; thêm test quét `tools/*.py` (không tính `test_*`) tìm `/ "Chủ đề|Bằng chứng|Chỉ mục|Nghiên cứu"` và `startswith("…/")` — lần đổi tên sau sẽ đỏ NGAY ở CI (`test_obsidian_bases_20261202.py::test_khong_cong_cu_hay_chot_nao_con_noi_duong_dan_vault_bang_ten_thu_muc_cu`; đột biến «trả chốt về dạng cũ» bị bắt). BH186 đạt sau sửa (chạy riêng, kể cả khi vault thử có `.base`).

**Bẫy.** Đổi giá trị một hằng số chuỗi ⇒ grep GIÁ TRỊ CŨ trên TOÀN `tools/` (cả chốt hồi quy), không chỉ nơi hằng số được dùng.
