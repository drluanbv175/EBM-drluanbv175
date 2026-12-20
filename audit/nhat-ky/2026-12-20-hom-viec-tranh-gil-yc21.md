# 20/12/2026 — Hòm việc vượt YC-21 vì giác quan Python thuần tranh GIL và làm trùng việc

**Hiện tượng.** Khoá hệ thống nghiên cứu (`medical-ebm-automation/tools/khoa_he_thong.py kiem`) 🔴 CHUA_DAT chỉ vì YC-21
(«công cụ một cửa `tools/tu_de_xuat_viec.py` chạy ≤ 120 giây»): `state/hom-viec.json` ghi `giay_chay` 122,9 (lượt nền 20/12
06:53); các lượt trước 121–133,5 giây. Đo lại 20/12 trên máy thật: 83–107 giây (bản cũ, không hồ sơ), 183,9 giây khi bật
cProfile — dao động theo tải máy, sát ngưỡng.

**Nguyên nhân gốc (đo hồ sơ từng luồng, 20/12).** Đợt vá YC-21 trước (08/12, 12/12) đưa giác quan chỉ đọc chậm sang luồng
chạy trước — đúng với giác quan chờ tiến trình con, nhưng ba giác quan nặng nhất lại là Python THUẦN, nên trong luồng chúng
tranh nhau GIL và kéo dài lẫn nhau (một giác quan 38 giây chạy đơn thành 176 giây chạy chung):

1. Giác quan toàn văn — `doc_toan_van_co_nguoi.bao_phu_cuc_bo` gọi `tep_toan_van` cho từng PMID, mỗi lần `glob` quét lại cả
   kho: 3 349 PMID × kho 8 872 tệp = 29,7 triệu phép so tên, 20 giây.
2. Giác quan tóm tắt Word VÀ giác quan gắn tag EndNote — cả hai gọi `tom_tat_chung_cu_word.ngu_canh_dashboard` → đọc khối
   DATA của 587 dashboard (132 MB) bằng bộ tách TỪNG KÝ TỰ (`build_ban_doc_chung_cu.extract_data`): ~40 giây mỗi giác quan,
   cùng một việc làm HAI lần mỗi lượt, lượt nào cũng làm lại dù dashboard cũ không đổi.

**Cách vá (tại nguồn, kết quả y nguyên).**
- `doc_toan_van_co_nguoi.chi_muc_kho`: liệt kê kho MỘT lần cho cả lượt `bao_phu_cuc_bo`; `tep_toan_van` nhận chỉ mục (không
  truyền ⇒ glob như cũ cho người gọi khác).
- `kiem_cheo_ngu_nghia.doc_data`: bộ đệm DATA ở `~/.ebm-cache/doc-data/` (ngoài OneDrive), khoá = sha256 chuỗi đưa vào bộ
  tách + sha256 mã nguồn bộ tách; một tệp đệm mỗi dashboard (ghi đè, nguyên tử); tệp hỏng/lệch khoá ⇒ tách lại; lỗi tách không
  nhớ; dưới pytest mặc định tắt; `EBM_CACHE_DOC_DATA` đổi chỗ (rỗng = tắt); trần 4 000 tệp.
- KHÔNG nới ngưỡng 120 giây, KHÔNG bỏ giác quan nào, «không đo được» giữ nguyên (1 giác quan chết + 2 mục ⚪ như bản cũ).

**Kiểm.** So cũ/mới trên dữ liệu thật: `bao_phu_cuc_bo` 4 968 PMID giống hệt; `doc_data` 587/587 giống cả thứ tự khoá (lạnh và
ấm); `ngu_canh` 4 006 khoá giống; ba giác quan giống; bảng in ra giống (chỉ khác hai dòng vốn dao động giữa hai lượt cũ: số giác
quan 289–293, phút đo sống). Thời gian trọn lượt bản mới: 33,1 · 33,8 · 35,8 giây (bộ đệm ấm), 70,8 giây (lạnh — lượt đầu sau
gộp hoặc sau khi bộ tách đổi). 13 test mới (`tools/test_tang_toc_hom_viec_yc21_20261220.py`); đột biến thủ công 16/16 bị bắt.

**Bài học.** Luồng chỉ rút ngắn giác quan CHỜ (tiến trình con, mạng, đĩa); giác quan tính bằng Python thuần chạy song song trong
luồng không nhanh hơn chạy tuần tự, còn khuếch đại độ trễ của nhau. Trước khi «song song thêm», đo hồ sơ THEO LUỒNG (giây
Python vs giây chờ tiến trình con) và tìm việc làm TRÙNG giữa các giác quan.
