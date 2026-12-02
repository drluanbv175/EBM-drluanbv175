# 02/12/2026 — 30/67 chốt của hai kết nối («Obsidian» cả cột) KHÔNG chạy trên CI mà vẫn «xanh»: `importorskip("yaml")` ở đầu tệp

**Triệu chứng.** Sau khi PR #555 gộp (CI 4/4 xanh), đọc log ba môi trường CI (ubuntu 3.11 · ubuntu 3.14 · windows 3.12) để đo xem chốt của ma trận KN-01…KN-12 có CHẠY thật không. Cả ba cùng một dòng: `SKIPPED [1] tools/test_xuat_obsidian_20261201.py:23: could not import 'yaml'`. Đối chiếu danh sách skip với 67 chốt pytest của sổ `sync/nguyen-tac-ket-noi.json`: **30/67 chốt (toàn bộ phần Obsidian nằm trong tệp đó) không chạy trên CI.** CI vẫn xanh vì `skipped` không làm pytest đỏ.

**Nguyên nhân gốc (hai lớp).**
1. Tệp test mở bằng `yaml = pytest.importorskip("yaml")` ở MỨC MÔ-ĐUN; CI bản sao trần chỉ cài `pytest pypdf` ⇒ thiếu PyYAML ⇒ cả tệp bị bỏ. PyYAML chỉ dùng để ĐỌC frontmatter mà chính công cụ sinh ra (mỗi dòng `khoá: <giá trị JSON>`) — không cần thiết cho các chốt.
2. Chốt kiểm của sổ (`kiem_chot`) chỉ bắt kiểu bỏ TĨNH (`@skip/@xfail`, `pytestmark = skip`), không bắt kiểu bỏ ĐỘNG (`importorskip` lúc nạp tệp). Và `--chay` coi pytest thoát 0 là xanh dù có `skipped`. Ngoài ra không có phép đo nào chạy chốt trong môi trường CI.

**Vì sao không bắt được lúc xây (nối tiếp §0.2 «đo đúng chỗ»).** Mọi phép đo của tôi (72 đạt, đột biến 9/9 + 18/18) chạy ở máy bác sĩ với `~/.ebm-venv` CÓ PyYAML. Ma trận «✅ 21» đúng ở máy đó, nhưng tuyên bố «chốt gác ô» phải đúng ở nơi gác thật là CI. Đây là kiểu trôi «xanh giả vì không chạy» đã gặp ở 26/09 (test tổng bị conftest skip).

**Đã làm (sửa tại nguồn, không nới).**
- `tools/test_xuat_obsidian_20261201.py`: bỏ `importorskip` cấp mô-đun; `doc_fm` đọc frontmatter bằng thư viện chuẩn (`json.loads` từng dòng); PyYAML chỉ còn ở HAI bài kiểm riêng về tính hợp lệ YAML (gọi `_yaml()` trong bài) + một bài MỚI buộc bộ đọc chuẩn GIỐNG HỆT `yaml.safe_load` trên mọi ghi chú sinh ra (nơi có PyYAML) để bộ đọc đơn giản không trôi. Môi trường không PyYAML: 83 đạt · 2 ⚪ (trước: 0/85 chạy). Có PyYAML: 85 đạt.
- `tools/nguyen_tac_ket_noi.py`: (a) chốt đỏ khi tệp có `importorskip`/`skip(allow_module_level=True)` ở mức mô-đun; (b) đỏ khi hàm chốt phụ thuộc `importorskip` qua hàm trợ giúp/fixture cấp mô-đun (bắc cầu); (c) `--chay` thêm `-rs`, chốt bị BỎ QUA ⇒ mã 1 (không đo được ≠ đạt); (d) tham số `py` ép thông dịch viên.
- `tools/test_nguyen_tac_ket_noi_20261202.py`: 12 test mới + bài trông chừng MÔI TRƯỜNG ĐANG CHẠY (`test_chot_that_cua_he_khong_bi_bo_qua_tren_moi_truong_dang_chay`): chạy thật mọi chốt bằng chính thông dịch viên của CI, chốt nào skip thì đỏ — đây là phép đo ở NƠI GÁC THẬT. Bài này KHÔNG được khai vào sổ chốt (sẽ tự gọi lại chính nó).

**Phòng tái diễn.** Một chốt chỉ «gác» khi chạy được ở nơi gác (CI bản sao trần là sàn). Tệp test chứa chốt không được `importorskip` ở mức mô-đun; gói tuỳ chọn chỉ được gọi bên trong đúng bài cần nó. Phép đo mới nằm trong bộ test chính nên CI tự canh.

**Bẫy.** (a) «CI xanh» ≠ «chốt đã chạy»: đọc `-rs`. (b) Chạy bằng `~/.ebm-venv` luôn có nhiều gói hơn CI — muốn mô phỏng CI dùng `python3` hệ thống (không PyYAML). (c) Tuyên bố ⚪ KN-10 «chưa chạy thật trên Windows» cần đọc lại sau lượt CI kế tiếp: nay các chốt Obsidian mới thật sự chạy trên windows-latest (dữ liệu giả) — vẫn chưa phải máy Windows của bác sĩ với kho thật.
