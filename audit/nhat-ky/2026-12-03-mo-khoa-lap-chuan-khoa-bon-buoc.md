# 03/12/2026 — Mở khoá lặp ở C1a và BTM: khoá khi chuẩn của khâu chưa đạt; bốn bước chuẩn khoá có đo

**Ngày:** 03/12/2026 · **Phạm vi:** hệ nghiên cứu G0–G10 (`medical-ebm-automation/`), hai đề tài thật
`hai-long-benh-nhan-C1a-BVQY175` và `btm-dtd2-ngoai-tru-BVQY175`.

## Sự cố

Bác sĩ hỏi (nguyên văn): «khi một vấn đề được chốt đã xây dựng nguyên tắc chốt, khoá vấn đề nhưng sao vẫn cứ để tình
trạng sửa đi sửa lại … ai phải chịu trách nhiệm lỗ hổng này». Đo vết kiểm toán hai đề tài (03/12/2026, cây chính):
8 lần mở khoá trong hai ngày, qua 4 CAPA:

| Đề tài | CAPA | Khâu mở lại | Nguyên nhân gốc (theo CAPA) | Cơ chế hỏng |
|---|---|---|---|---|
| C1a | CAPA-20261202-01 | G1 | công cụ sinh lại ghi đè nội dung khâu đã khoá | LH-02 |
| C1a | CAPA-20261203-01 | G0 · G1 · G3 | khoá khi trích dẫn chưa đạt (toàn văn, nguồn bị bỏ khỏi TLTK) | LH-01 |
| BTM | CAPA-20261202-01 | G0 · G1 · G3 | quyết định mới của bác sĩ (tên hội đồng, chọn phương án) | quyết định bác sĩ |
| BTM | CAPA-20261203-01 | G1 | khoá khi ô ma trận TN-QC-10 còn ⚪ (sổ rủi ro thiếu khâu) | LH-01 |

**Nguyên nhân gốc:** `so_khoa.py chup` CHÉP trạng thái «chấm sống đang khoá» vào sổ. Một khâu được coi là khoá ngay
khi chữ ký/xác nhận khớp dấu vân tay, dù ma trận 8 nguyên tắc còn ô ⚪ hay chuẩn trích dẫn chỉ áp ở khâu cuối. Lỗi
cùng cơ chế (LH-01) lặp ở HAI đề tài, với hai loại vấn đề VD khác nhau (VD-09 trích dẫn, VD-03 sổ rủi ro). Nếu xếp
«cùng loại» theo VD thì lần lặp này không hiện ra.

## Cách vá (bác sĩ duyệt «làm theo thứ tự 1 → 2 → 3 → 4»)

1. **Kiểm toán mọi khoá hiện có** — `chuan_khoa.py kiem-toan --tat-ca` (bốn trục: ba trục · ma trận · nhất quán ·
   trích dẫn); chạy khô: C1a G0 bị từ chối (toàn văn 13/25, rút bài trong luận cứ), G1/G3 theo thứ tự khâu; BTM G1
   (TN-QC-10).
2. **Chỉ khoá khi chuẩn DAT** — `so_khoa chup` từ chối khoá (TU_CHOI_KHOA) khi còn 🔴/⚪; bỏ cách chụp lại trạng
   thái; gói ký chỉ trình khi `chuan_khoa kiem --truoc-ky` DAT (governor ⑧b); governor ⑭ kiểm toán mỗi lượt.
3. **Quyết định chạm khâu đã khoá kèm đủ khâu bị ảnh hưởng** — `capa.py tac-dong` (khoá lấy từ SỔ KHOÁ qua
   `phan_tich_tac_dong.py`; trước đây lấy tiến độ `buoc_dang_mo` ⇒ C1a «không đo được», 10,7 s) chặn
   `capa chuyen`/`cap-nhat`/`so_khoa mo`; gói trình TQ-01/04/12 thiếu danh sách ⇒ chưa sẵn sàng.
4. **Đo hiệu lực** — `so_khoa mo` bắt buộc nguyên nhân (quyết định bác sĩ + nguyên văn | lỗi hệ thống + cơ chế
   LH-01…04); `so_khoa hieu-luc`: sau mốc 2026-12-03T13:00:00Z, mở do lỗi hệ thống / không ghi nguyên nhân ⇒ 🔴
   (governor ⑮, hòm việc «BIỆN PHÁP KHOÁ CHƯA HIỆU LỰC»); trước mốc ⇒ phân loại hồi cứu một lần (`phan-loai-mo`).

Hiến chương: R-26 · R-27 · R-28 · F-21 (R-22…R-24/F-18…F-20 thuộc PR song song #498; R-25 là phiên bản khoá bất biến P-13 của #597 — hai PR đó gộp trước nên đổi số 04/12/2026).

## Kiểm hồi quy

- Repo y khoa: đột biến bước 2 23/23 · bước 3 28/28 + 8/8 · bước 4 23/23 + governor 9/9; 721 test liên quan đạt
  (03/12/2026).
- Repo gốc: đột biến bước 3 21/21; hòm việc ⑮ 3/3.
- Đo thật sau vá (03/12/2026, trước khi gộp): `hieu-luc` 🟢 0 lần mở sau mốc; đường nền 8 lần chưa phân loại
  (C1a 4, BTM 4) — phân loại hồi cứu sau khi gộp.

## Bẫy

- Lấy «cùng loại» theo VD của CAPA thì bỏ lọt đúng kiểu lặp đã xảy ra (C1a VD-09 và BTM VD-03 cùng LH-01).
- Một CAPA mở nhiều khâu là MỘT lần lỗi; tái diễn tính trên CAPA khác, kể cả ở đề tài khác.
- Khai «quyết định bác sĩ» cho một lần mở khoá mà nguồn gốc là hệ để lọt lỗi thì chỉ tiêu xanh giả. Bác sĩ duyệt bản
  sửa không biến lỗi hệ thống thành quyết định mới.
