# 16/12/2026 — Khoá cổng mở lại liên tục: 60% do lỗi nội dung G0 lọt khoá

**Hiện tượng (ảnh chụp 16/12/2026):** C1a 20 lần KHOA / 13 lần MO_KHOA (nay G0 v6 · G1 v5 · G3 v2); BTM 18 KHOA / 12
MO_KHOA (nay G0 v4 · G1 v4 · G3 v2). Bác sĩ: «Giải quyết từng vấn đề theo từng phiên riêng một cách hoàn chỉnh cho tôi để
không bị quên làm quá trình hoàn thiện bị nhầm lẫn».

**Đo nguyên nhân gốc** — `python3 medical-ebm-automation/tools/so_khoa.py tan-suat` (lệnh mới, đọc `qms/SO_KHOA.json` +
CAPA + bảng nhóm `config/nhom_nguyen_nhan_mo_khoa.json`): 25 lần mở cổng trong 11 đợt (đề tài × CAPA) —
`loi_noi_dung` 15 (60%, trung vị khoá→mở 25,9 giờ) · `chuan_doi` 6 (24%) · `khac` 3 · `sua_sau_khoa` 1; 24/25 lần mở
xảy ra ≤ 168 giờ sau lần khoá trước. Bốn CAPA (03-01 · 09-01 · 14-01 · 14-02) cùng nhóm ở cả hai đề tài.

**Nguyên nhân gốc:** `chuan_khoa` đo HÌNH THỨC trích dẫn (có toàn văn, chưa rút bài, ba trục) nhưng không đo NỘI DUNG
bảng tổng hợp G0: nhãn mức liên quan, cách đo, cỡ mẫu, cặp «k nghiên cứu … N người». Các lỗi này (CAPA-20261214-01/-02)
chỉ lộ khi người đọc lại sau khoá ⇒ khoá–mở lặp.

**Cách vá (PR cặp `claude/khoa-cong-on-dinh-20261216`, chưa gộp — luật cổng, chờ bác sĩ):**
- `tools/doi_chieu_nguon_g0.py` so bảng G0 với bản ghi nguồn lập MÙ có câu neo nguyên văn (`exports/<mã>/nguon_g0/`);
  máy suy nhãn theo thang 18/11 + nguyên tắc 21/11. Lệch 🔴 / chưa đo ⚪ đều chặn `so_khoa chup` (gộp vào trục trích dẫn).
- Tái hiện trên bản lưu bất biến `qms/luu_tru/G0/`: C1a v3 bắt đúng 4 nguồn lệch của CAPA-14-01, BTM v2 → v3 bắt đúng
  tập CAPA-14-02; bản hiện hành sau sửa ĐẠT. 31 đột biến, bắt đủ.
- `tools/dot_chuan.py` + `config/dot_chuan_cong.json`: chuẩn đổi là một ĐỢT có ngày hiệu lực và phép đo; `tac-dong`
  liệt kê khoá đạt/không đạt TRƯỚC khi mở để mở một lần có chủ đích.
- Luật hiệu lực tiến cứu tổng quát (chấm khoá cũ theo chuẩn lúc khoá) KHÔNG áp — gói TQ-11
  `audit/GOI-QUYET-DINH-DOT-CHUAN-HIEU-LUC-TIEN-CUU_20261216.md`.

**Kiểm hồi quy:** `tests/test_doi_chieu_nguon_g0_20261216.py` · `tests/test_dot_chuan_20261216.py` ·
`tests/test_so_khoa_tan_suat_20261216.py`; đột biến `config/dot_bien/khoa-on-dinh-noi-dung-g0-20261216.json`.

**Liên quan:** yk #675 (phiên khoá đề tài C1a) thêm mốc LH-01 cho lần mở 14/12 23:10Z — phạm vi hẹp (lý do vị trí);
PR này là chốt nội dung rộng, không thêm mốc LH-01 để khỏi trùng.
