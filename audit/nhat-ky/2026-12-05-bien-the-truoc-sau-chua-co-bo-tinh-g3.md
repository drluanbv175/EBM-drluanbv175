# 05/12/2026 — Biến thể trước–sau chưa có bộ tính cỡ mẫu G3 (M7, bước 1)

**Nguồn phát hiện:** kiểm toán hệ nghiên cứu 05/12/2026, việc M7 («8/11 biến thể chưa có kịch bản trọn
vòng»). Theo NGUYÊN TẮC TỔNG (a) — sửa đúng khâu rồi khoá, mới sinh lại khâu sau — làm KHÂU G3 trước.

## Nguyên nhân

`before_after` nằm trong `co_mau_bien_the.BIEN_THE_CHUA_CO_BO_TINH` ⇒ đề tài trước–sau khai `co_mau`
mà máy không tính lại được (⚪): G1-AUTO-02f chỉ kiểm «có khai», G3 tính bằng công thức của mã chuỗi
(`cohort`, hai nhóm độc lập) — không đại diện cho so sánh TRONG người. Agent `co-mau-nghien-cuu` cũng
dạy «trước–sau CHƯA có bộ tính» ở 3 chỗ.

## Cách vá

- Bộ tính (repo y khoa, `tools/co_mau_bien_the.py`): ghép cặp, kết cục liên tục — phép thử t ghép cặp,
  lực chính xác theo t không trung tâm bậc tự do n − 1 (Dupont & Plummer 1990, PMID 2161310; σ_d khai
  thẳng hoặc σ·√(2(1 − ρ))); kết cục nhị phân — McNemar theo phương trình (3) của Connor 1987 (PMID
  3567305). PMID tra PubMed 05/12/2026, tiêu đề khớp. Hai mẫu khác nhau trước/sau ⇒ ⚪ (không ghép cặp).
- Sổ biến thể: `nguon_co_mau` của `before_after` = (Dupont 1990, Connor 1987) ⇒ SAP §18 in phương pháp
  tham chiếu, A12 kiểm rút bài hai PMID khi bản thảo dẫn.
- Agent `co-mau-nghien-cuu` (gốc + bản cặp y khoa): dạy bộ tính, khoá `tham_so`, câu ⚪ chỉ còn cho
  trước–sau KHÔNG ghép cặp.

## Kiểm hồi quy

- `tests/test_co_mau_truoc_sau_20261205.py` (y khoa): n nhỏ nhất đạt lực; Connor khớp công thức tay VÀ
  dạng tham số hoá theo tỷ số ô bất tương hợp; mô phỏng (hạt cố định) — t ghép cặp lệch < 0,5 điểm %
  so với lực chính xác, McNemar tiệm cận cho lực thực ≥ 80 % (Connor bảo thủ); không ghép cặp ⇒ ⚪;
  khai sai ⇒ lỗi rõ; G1-AUTO-02f và `co_mau_cho_g3` đọc đúng bộ tính.
- Đột biến ghi vào sổ định kỳ `config/dot_bien_dinh_ky.json` (mã `M7-TS-*`).

## Còn lại của M7 (khâu sau, chưa mở)

G6 chưa có phân tích trước–sau ghép cặp (t ghép cặp / McNemar + kiểm chéo R/SPSS); chưa có kịch bản
trọn vòng `truoc_sau` trong `gia_lap_tron_vong`/CI `gia-lap-16`. Làm sau khi khâu G3 này đã gộp.
