# 12/12/2026 — Test kết nối EndNote · Obsidian chạy KÍN MẠNG (fixture chặn socket + chốt KN-11)

- **Nguyên tắc:** KN-11 (§6.6 — chốt mới qua kiểm đột biến). Không thêm mã BH; không đổi chữ §6.6, không đổi bản khoá
  `sync/khoa-dat-chuan-ket-noi.json` (bánh cóc chỉ đi lên: ô KN-11 × EndNote THÊM 4 chốt).

## Số đo trước (đo lại 12/12/2026 trên origin/master b114c7d5 — không trích số của phiên rà cổng)

Plugin pytest đếm socket (không chặn: `socket.socket.connect`, `socket.create_connection`, `socket.getaddrinfo`):

| Test | getaddrinfo | create_connection | connect (TCP) |
|---|---|---|---|
| `test_bien_nhan_toan_van_tltk_20261118.py::test_dong_bien_nhan_tach_tltk_va_luan_cu` | 1 (`eutils.ncbi.nlm.nih.gov`) | 1 (`:443`) | 1 |
| `test_bien_nhan_toan_van_tltk_20261118.py::test_dong_luan_cu_mo_dun_cu_khong_doan_lan` | 1 | 1 | 1 |

Tổng 6 lời gọi mạng = 2 kết nối TCP thật tới PubMed eutils; cả hai test PASS. Quét 41 tệp (25 tệp có chốt trong
`sync/nguyen-tac-ket-noi.json` ∪ họ `test_endnote*`/`test_obsidian*`/`test_xuat_obsidian*`/`test_doi_chieu*` ∪ tệp biên
nhận): CHỈ hai test này mở mạng (1437 passed, 6 skipped — python hệ thống, thiếu `yaml`).

## Nguyên nhân gốc

`_chay_bien_nhan` (`tools/nap_endnote_de_tai.py`) dùng `phan_giai=phan_giai_luan_cu` mặc định ⇒ `tim_pmid_theo_doi` ⇒
`NE._tai` (urllib) tra eutils THẬT cho DOI giả `10.3000/lc5` của fixture `_tvt_luan_cu`. `phan_giai_pmid` bắt mọi
`Exception` thành «không đo được» và `_tai` thử lại 3 lần — nên test xanh bất kể mạng, VPN, IP thoát hay NCBI chặn. Không
chốt nào canh «test kết nối không được ra mạng».

## Cách vá

1. `tools/conftest.py` — fixture autouse `kin_mang_ket_noi` (lớp `BoChanMang`): với test thuộc PHẠM VI KÍN MẠNG, vá
   `socket.socket.connect/connect_ex`, `socket.create_connection`, `socket.getaddrinfo`; đích ngoài máy ⇒ ném
   `KetNoiMangBiChan` (lớp con `OSError`, thông điệp nêu test và đích) và GHI LẠI; loopback (127/8, ::1, «localhost»,
   `*.localhost`, ::ffff:127.x — xét bằng `ipaddress`, không so tiền tố chuỗi) và AF_UNIX vẫn được. Móc
   `pytest_runtest_makereport` (`_danh_do_khi_mo_mang`) làm test ĐỎ khi có lần mở mạng dù mã đã nuốt lỗi. Trong lúc kín
   mạng ép `NO_PROXY`/`no_proxy="*"` (proxy loopback của VPN không thành đường vòng ra ngoài); gỡ trả nguyên mọi thứ.
   Phạm vi (`bo_chan_cho` → `tep_kin_mang`): mọi tệp có chốt trong sổ (đọc SỐNG mỗi phiên — chốt mới vào sổ là tự kín
   mạng) ∪ `HO_TEP_KIN_MANG` ∪ `TEP_KIN_MANG_TUONG_MINH` (tệp biên nhận + tệp chốt). Sổ đọc hỏng/vắng ⇒ kín mạng TOÀN
   BỘ tools/ (fail-closed, không bao giờ tập rỗng). Tệp ngoài phạm vi: fixture trả None, không đổi gì.
2. `tools/test_bien_nhan_toan_van_tltk_20261118.py` — hai test tiêm `phan_giai=_phan_giai_kin_mang(goi)`: giữ NGUYÊN luật
   `phan_giai_luan_cu` thật, chỉ thay lớp tra PubMed (0 PMID cho DOI giả — đúng kết quả tra thật của DOI không tồn tại).
   Assertion cũ giữ nguyên; THÊM khẳng định `goi == {"tim": ["10.3000/lc5"], "meta": []}` (đường tra đi qua bản giả —
   lỗi trong bản giả bị `_chay_bien_nhan` nuốt nên không trông vào ngoại lệ).
3. Chốt mới `tools/test_kin_mang_chot_ket_noi_20261212.py` (6 test; 4 vào sổ ô `ma_tran.KN-11.endnote.chot`):
   (a) danh sách KỲ VỌNG giữ ĐỘC LẬP (sổ đọc qua `nguyen_tac_ket_noi.nap_so`, glob + tường minh viết riêng) — mọi tệp
   kỳ vọng được fixture kín mạng, tệp ngoài danh sách không bị đụng, bộ chặn tự bật ở test không xin fixture; kết nối thử
   tới 192.0.2.1 (TEST-NET-1) qua 4 đường + urllib bị chặn, loopback vẫn được; mở mạng bị mã nuốt vẫn làm test đỏ;
   (b) hai test biên nhận chạy XANH trong tiến trình pytest con `--noconftest` với bộ chặn ĐỘC LẬP, 0 lần định mở mạng.
   Chốt kiểm bộ chặn ĐÃ CÀI trước khi thử — đột biến conftest không bao giờ khiến chốt chạm mạng thật.

## Số đo sau (12/12/2026)

- Hai test, `--noconftest` + plugin đếm: 0 lời gọi mạng. 42 tệp phạm vi (thêm tệp chốt) có conftest: 0 lời gọi mạng ra
  ngoài (3 lời gọi loopback của chính chốt), 1446 passed, 3 skipped (venv `~/.ebm-venv`).
- `python3 tools/nguyen_tac_ket_noi.py kiem --chay` (worktree): ✅ 24/24, 🟠 0, ⚪ 0, 🔴 0; khoá đạt chuẩn v1 giữ;
  `--chay`: 144 chốt pytest — 158 passed.
- Bộ `tools/` đầy đủ (venv, `-p no:cacheprovider`): trước 7904 passed · 56 skipped · 61 subtests; sau 7910 passed · 56 skipped · 61 subtests (+6 = đúng 6 test của tệp chốt mới;
  0 fail, 0 skip mới). Cảnh báo «BỘ TEST LÀM BẨN REPO» ở lượt sau là chính tệp nhật ký này (viết trong lúc bộ test chạy),
  không phải test ghi ra repo.

## Kiểm đột biến (`python -B`, `PYTHONPYCACHEPREFIX` ngoài OneDrive; mỗi đột biến sao lưu → sửa → chạy → phục hồi → so băm)

| # | Đột biến | Kết quả |
|---|---|---|
| M1 (i) | Bỏ mock — trả tệp test biên nhận về bản origin/master | 🔴 hai test biên nhận ĐỎ «KÍN MẠNG … 3 lần … xanh giả» + chốt (b) ĐỎ |
| M2 (ii) | Fixture luôn trả None (tắt kín mạng) | 🔴 chốt phạm vi + chốt kết nối thử |
| M3 (ii) | Bỏ `autouse` | 🔴 chốt phạm vi (bộ chặn không tự bật) |
| M4 (ii) | Không vá `create_connection` | 🔴 chốt phạm vi + chốt kết nối thử |
| M5 (ii) | Móc báo cáo không đánh đỏ khi mã nuốt lỗi | 🔴 `test_mo_mang_bi_ma_nuot_van_lam_test_do` |
| M6 (iii) | Thu hẹp họ glob: bỏ `test_doi_chieu*` | 🔴 chốt phạm vi |
| M7 (iii) | Thu hẹp tường minh: bỏ tệp biên nhận | 🔴 chốt phạm vi |
| M8 (iii) | Bỏ đọc sổ chốt (phạm vi sổ rỗng) | 🔴 chốt phạm vi + chốt hàm thuần |
| M9 | Sổ hỏng ⇒ mở mạng (fail-open) | 🔴 chốt hàm thuần |
| M10 | Coi mọi đích là nội bộ | 🔴 3 chốt (dừng TRƯỚC khi thử mạng) |
| M11 | Loopback so tiền tố «127.» (lọt `127.0.0.1.nip.io`) | 🔴 chốt đích nội bộ |
| M12 | Bỏ ép bỏ qua proxy | 🔴 chốt kết nối thử |

12/12 đột biến bị bắt; phục hồi: 46 passed, 1 skipped (chốt + tệp biên nhận).

## Cờ

KHÔNG có biến môi trường tắt fixture. Mặc định BẬT, chỉ trong tiến trình pytest, chỉ cho tệp thuộc phạm vi; ngoài pytest
không có tác dụng gì.

## Rủi ro còn lại

- Tiến trình con (test gọi `subprocess` chạy công cụ Python) không được phủ — bản vá socket chỉ sống trong tiến trình
  pytest.
- Mã chạy lúc import/thu thập mô-đun test (ngoài fixture) không được phủ; socket tạo thẳng từ `_socket` hay thư viện C tự
  phân giải DNS không đi qua bản vá.
- Phạm vi chỉ là tệp kết nối EndNote/Obsidian; phần còn lại của `tools/` chưa kín mạng (đã đo: không tệp nào khác trong
  phạm vi mở mạng).

## Hoàn tác

`git revert <mã commit của PR này>` (một commit: `tools/conftest.py`, `tools/test_bien_nhan_toan_van_tltk_20261118.py`,
`tools/test_kin_mang_chot_ket_noi_20261212.py`, `sync/nguyen-tac-ket-noi.json` — 4 dòng chốt ô KN-11 × EndNote, tệp
nhật ký này). Không có dữ liệu/trạng thái ngoài git cần dọn. Bỏ riêng 4 dòng chốt khỏi sổ vẫn được (ô KN-11 × EndNote đã
khoá với 7 chốt cũ — bớt chốt MỚI không phá khoá), nhưng khi đó tệp chốt vẫn kín mạng nhờ `TEP_KIN_MANG_TUONG_MINH`.

Cần bác sĩ kiểm chứng.
