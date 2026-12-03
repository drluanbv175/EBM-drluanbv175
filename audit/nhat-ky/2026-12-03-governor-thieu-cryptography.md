# 03/12/2026 — Lượt Research Governor chạy bằng python3 hệ thống (thiếu cryptography) đo lệch rồi ghi đè lượt đúng

Bác sĩ (nguyên văn, 03/12/2026): «Làm A,B mở CAPA cho P1;Tiếp tục nâng cấp».

## Sự cố

- Sau khi gộp #599, hòm việc báo ⚪ «Research Governor · <đề tài>: lượt … cũ hơn thay đổi CAPA — chạy:
  `python3 medical-ebm-automation/tools/governor_nghien_cuu.py luot --ghi`». Làm đúng theo lệnh gợi ý thì lượt chạy bằng
  Python hệ thống (3.14), không có thư viện `cryptography`.
- Mọi công cụ con của lượt cũng chạy bằng `sys.executable` đó, nên chữ ký sổ cái không kiểm được: 11 chữ ký ở G2, 33 ở G4,
  44 ở G5. Số đo cổng lệch theo:

  | Số đo | python3 hệ thống | venv chuẩn `~/.ebm-venv` |
  |---|---|---|
  | C1a bảng điểm | 74,7 | 83,3 |
  | C1a ô ⚪ ma trận 8 nguyên tắc | 28 | 17 |
  | Cổng chặn (tổng) | 2 | 0 |
  | Dòng tổng «chưa đo được» | 0 (dù chữ ký không kiểm được) | 0 |

- Dòng tổng vẫn ghi «chưa đo được 0», và `--ghi` đã đè `state/governor/luot-gan-nhat.json` bằng lượt lệch. Đã ghi lại ngay
  bằng venv.
- SKILL tác vụ lịch `ebm-governor-nghien-cuu-tuan` vốn đã dùng `~/.ebm-venv/bin/python`. Lỗi chỉ nằm ở lệnh gợi ý.

## Nguyên nhân gốc

- `tools/tu_de_xuat_viec.py::giac_quan_governor_nghien_cuu` gợi ý `python3 …` ở hai dòng: lượt tổng `--ghi` và lượt theo
  đề tài `--study`. Agent `dieu-phoi-nghien-cuu` cũng dạy `python3 …`, và ghi sai rằng tác vụ lịch chạy `python3`.
- `governor_nghien_cuu.luot` không kiểm trình thông dịch. Từng công cụ con có báo ⚪ «không kiểm được chữ ký», nhưng lượt
  vẫn tổng hợp, xếp loại và ghi như một lượt hợp lệ. «Không đo được» không được phép trở thành số đo.
- Phép thử thư viện `gate_contract.thu_vien_ed25519_san_co` đã có từ 25/10/2026 (cùng lớp lỗi: agent hội đồng gọi `python3`,
  đọc sai «G4 chưa khoá»). Lượt governor ra đời sau đó nhưng chưa dùng phép thử này.

## Cách vá

- **Repo y khoa** (`tools/governor_nghien_cuu.py`):
  - Hàm `co_cryptography()` dùng cùng phép thử Ed25519 với `gate_contract` (không import engine). Thiếu thư viện hoặc thư
    viện hỏng, kể cả pyo3 `PanicException` vốn là BaseException, đều là «không kiểm được». KeyboardInterrupt và SystemExit
    luôn được ném lại.
  - Thiếu thư viện thì `luot` KHÔNG gọi công cụ con nào. Lượt trả ⚪ «không đo được» mã 2, nêu nguyên nhân và lệnh venv,
    kèm cờ `thieu_cryptography`.
  - Có cờ `thieu_cryptography` thì `luot --ghi` không ghi: giữ nguyên lượt đã lưu và báo «KHÔNG ghi lượt».
  - Mọi gợi ý chạy lượt (docstring, nhánh `bao-cao`) đổi sang `~/.ebm-venv/bin/python`.
- **Repo gốc:**
  - `tu_de_xuat_viec.py`: hằng `PY_VENV_GOVERNOR = "~/.ebm-venv/bin/python"` dùng cho cả hai lệnh gợi ý. Chốt test giữ lệnh
    gợi ý trùng nguyên văn với SKILL tác vụ lịch.
  - Agent `dieu-phoi-nghien-cuu.md` dạy chạy bằng venv, nêu hành vi ⚪ khi thiếu thư viện, và sửa câu sai về tác vụ lịch.
    Bản sao y khoa được đồng bộ trong PR cặp.

## Kiểm

- Repo y khoa:
  - `tests/test_governor_thieu_cryptography_20261203.py`: 12 test.
  - Đột biến 10/10 bị bắt:
    - bỏ rào sớm; bỏ cờ;
    - luôn ghi;
    - chỉ bắt ImportError; nuốt KeyboardInterrupt;
    - mã thoát 1; khong_do 0;
    - bỏ đường venv khỏi lý do;
    - đóng băng phép thử mặc định;
    - gợi ý `python3`.
  - Bộ test governor: 169 đạt.
  - Chạy thật bằng `python3` hệ thống: mã 2 sau 0 giây, không gọi công cụ con, không ghi tệp lượt.
- Repo gốc:
  - `tools/test_giac_quan_governor_lenh_venv_20261203.py`: 4 test; đột biến 3/3.
  - Bộ test giác quan governor và hòm việc: 140 đạt, 1 bỏ qua.
  - Sức khoẻ agent: PASS.
