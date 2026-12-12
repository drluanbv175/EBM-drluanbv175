# 12/12/2026 — Hoàn thiện sau khi gộp nhóm A–G: kín mạng tiến trình con + lúc nhập module (E) · một trình tự nạp kho (G2)

**Lời bác sĩ (nguyên văn, 12/12/2026):** «Gộp» (9 PR #717–#725 đã gộp, khoá đúng SHA đã CI xanh) rồi «Sau đó hoàn thiện các vấn
đè còn lại».

## Vấn đề — rủi ro còn lại các agent đã báo khi giao PR
- **E (#720):** bộ chặn mạng của test kết nối chỉ vá socket trong tiến trình pytest. (1) Test chạy công cụ bằng
  `subprocess.run([sys.executable, …])` ⇒ tiến trình con mở mạng thật mà không ai thấy. (2) Mã chạy LÚC NHẬP module test (trước
  mọi fixture) không bị chặn. (3) `_socket` là lớp C — không vá được.
- **G2 (#724):** `chon_ung_vien_khoang_trong.doc_kho` chép lại trình tự nạp kho của
  `tim_chung_cu_khoang_trong.khoang_trong_hien_hanh` — sửa một bên quên bên kia ⇒ gói duyệt và lượt tìm phân loại khác nhau.

## Thay đổi
- `tools/_kin_mang_site/_ebm_kin_mang_chung.py` (MỚI): phép xét «đích có rời máy không» MỘT nguồn; `tools/conftest.py` uỷ quyền
  `_ten_may_noi_bo`/`_dich_noi_bo` cho nó (hành vi không đổi — 6 chốt kín mạng cũ vẫn xanh).
- `tools/_kin_mang_site/sitecustomize.py` (MỚI): chỉ hoạt động khi có biến `EBM_KIN_MANG_TIEN_TRINH_CON`; vá socket y như conftest,
  GHI mỗi lần định mở mạng vào sổ rồi ném OSError. Có `sitecustomize` khác trên đường dẫn ⇒ vẫn chạy nó sau.
- `tools/conftest.py`: `BoChanMang.cai()` đặt `PYTHONPATH` (thêm thư mục site) + biến sổ (tệp tạm) cho tiến trình con, trả nguyên ở
  `go()`; `thu_ban_ghi_con()` đọc sổ vào `lan_bi_chan` ở mỗi pha báo cáo và khi test tự nhận (`nhan_lan_bi_chan`) — tiến trình con
  nuốt lỗi vẫn ĐỎ. Hook `pytest_make_collect_report` cài bộ chặn quanh việc thu thập module thuộc phạm vi; mở mạng lúc nhập ⇒
  báo cáo thu thập ĐỎ (`_danh_do_thu_thap`).
- `tools/tim_chung_cu_khoang_trong.py`: `nap_kho_khoang_trong()` — một trình tự dùng chung, trả (kts, định danh, số dashboard qua
  cổng, lỗi); `khoang_trong_hien_hanh` gọi nó. Lý do ⚪ chỉ nêu TÊN thư mục gốc, không lộ đường dẫn đầy đủ của máy.
- `tools/chon_ung_vien_khoang_trong.py`: `doc_kho` gọi `nap_kho_khoang_trong`, bỏ bản chép.
- Test: `tools/test_kin_mang_mo_rong_20261212.py` (7) · `tools/test_hoan_thien_sau_gop_20261212.py` (1). Thêm 6 chốt vào sổ (chỉ
  THÊM): KN-11·endnote +5 · KN-02·obsidian +1.

## Giới hạn còn lại (khai rõ, không tính là đạt)
Tiến trình con chạy `python -I`/`-E` (bỏ `PYTHONPATH`), tiến trình không phải Python (curl…), hoặc test tự truyền `env=` không chép từ
`os.environ` thì không được phủ. `_socket` không vá được ⇒ thay bằng chốt tĩnh: không tệp nào ở `tools/` nhập `_socket`.

## Máy đã quyết (không thuộc 15 loại TQ hoặc có lý do ghi ở đây)
- **G7 → governor:** KHÔNG nối hàng chờ khung PICO [DỰ THẢO] vào `governor_nghien_cuu.py`. Governor không có đầu vào kiểu hàng
  chờ; nối vào phải sửa hiến chương `config/research_governor.json` (nguyên tắc → yêu cầu → chức năng) = TQ-11. Kênh giao: dòng 👤
  của hòm việc (`giac_quan_vong_khoang_trong`) đã nêu khung PICO cho bác sĩ; chốt đề tài vẫn là TQ-01. Đo thật 12/12: 0 khung PICO.
- **C (quét PII) sang chặn:** GIỮ `bao`. Tài liệu của chính bộ quét dành `chan` cho bác sĩ sau khi xem tỷ lệ báo nhầm (đo 12/12:
  0 báo nhầm trên 3108 ghi chú thật). Đổi chỉ một dòng `CHE_DO_MAC_DINH` khi bác sĩ nói.
- **A (máy chủ vault) sang chặn:** GIỮ `bao` — chỉ một máy (MacBook); sau khi khai máy chủ, `chan` chỉ thêm mã thoát 3 ở máy lạ.

## Kiểm
- Test mới 8/8; 6 chốt kín mạng cũ (#720) vẫn xanh.
- TOÀN BỘ 52 tệp test thuộc phạm vi kín mạng (tiến trình con nay nhận `PYTHONPATH` + biến sổ): **1609 passed · 4 skipped** —
  việc tiêm biến môi trường không làm vỡ test nào.
- Đo thật G2 sau khi gom hàm (chỉ đọc cây chính): y hệt trước — VÀO 40 · đã có trong kho 9 · 🔴5 ⛔29 ◻6.
- Đột biến **12/12** bị bắt rồi phục hồi xanh: sitecustomize không cài · không ghi sổ · lệch tên biến · conftest không đặt biến ·
  cha không đọc sổ · không chặn lúc nhập · mở mạng lúc nhập không đỏ · localhost bị coi rời máy · nhập `_socket` · G2 tự chép
  trình tự · lỗi kho lộ đường dẫn · `khoang_trong_hien_hanh` bỏ trình tự chung.
- `nguyen_tac_ket_noi.py kiem --chay`: ✅ 24/24 · 🔴 0 · khoá v1 · **193 chốt · 218 passed**; `ruff` sạch.

## Hoàn tác
Revert PR. Xoá `tools/_kin_mang_site/` mà không revert conftest ⇒ conftest nạp mô-đun chung lỗi ngay lúc khởi động (lộ ra, không
im lặng). Bớt chốt khỏi sổ ⇒ khoá đạt chuẩn báo 🔴 — muốn bỏ phải qua phiên bản khoá mới.

Cần bác sĩ kiểm chứng.
