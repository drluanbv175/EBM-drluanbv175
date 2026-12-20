# 20/12/2026 — Hòm việc quá giờ (YC-21) chặn khoá hệ thống: quét kho toàn văn lặp và ngữ cảnh dashboard tính hai lần

**Hiện tượng.** `khoa_he_thong.py kiem` (yk HEAD ba7b762f) 🔴 CHUA_DAT chỉ vì điều kiện (1): YC-21 «hòm việc không quá giờ» —
`state/hom-viec.json → giay_chay` 122,9 s rồi 131,3 s > ngưỡng 120 s (dao động 121–165 s từ 10/12). Đo lại 20/12 lúc máy tải ~7:
`tu_de_xuat_viec.py` 160,9 s.

**Nguyên nhân gốc (đo bằng cProfile, không đoán).**
1. `doc_toan_van_co_nguoi.tep_toan_van` gọi `Path(kho).glob("PMID-<n>_*")` cho TỪNG PMID — 3 349 lần/lượt liệt kê lại cả thư mục
   kho (~8,9 nghìn tệp): ~20 s.
2. `la_html_toan_van` chạy lại cổng nội dung HTML (BH160/TT-04) trên ~1,3 nghìn trang mỗi lượt: ~15 s. Hai mục này làm
   `so_toan_van.quet_muc` mất 33–36 s riêng lẻ, ~156 s khi chạy chung — giác quan «nợ toàn văn» là đường găng.
3. Sau khi vá 1–2, đường găng chuyển sang hai giác quan tóm tắt Word (~58 s) và gắn tag EndNote (~65 s): cả hai nạp HAI bản mô-đun
   `tom_tat_chung_cu_word` rồi cùng tính lại `ngu_canh_dashboard()` trên ~590 dashboard song song (giành nhau GIL); mỗi dashboard lại
   nạp lại bộ đọc DATA (`kiem_cheo_ngu_nghia._nap_extract_data`, 587 lần/lượt).

**Vá (tại nguồn, không nới ngưỡng).**
- Chỉ mục thư mục kho liệt kê MỘT lần, khoá theo (đường dẫn, mtime_ns thư mục) — kết quả y hệt `sorted(glob(...))`.
- Bộ đệm kết luận cổng HTML khoá theo (đường dẫn tuyệt đối, cỡ, mtime_ns) + vân tay sha256 của `gom_toan_van_dashboard.py`; tệp
  đệm `~/.ebm-cache/cong_noi_dung_html.json` NGOÀI OneDrive (đổi bằng `EBM_CACHE_DIR`); test thay cổng ⇒ không dùng đệm; dưới pytest
  không ghi thư mục nhà. Đệm chỉ tăng tốc — hỏng/không đọc/không ghi ⇒ chấm như cũ.
- `ngu_canh_dashboard` đệm chung cả tiến trình qua `sys.modules` (khoá giữ trong lúc tính; mỗi bên nhận bản sao sâu); bộ đọc DATA
  nạp một lần/mô-đun.

**Số đo sau vá (20/12, dữ liệu thật).** `quet_muc` 33,0 s → 13,3 s (lạnh) → 0,6 s (ấm), kết quả TRÙNG TỪNG BYTE bản cũ;
`ngu_canh_dashboard` trùng từng byte (4 006 khoá), lần gọi thứ hai 21 s → 0,1 s; trọn `tu_de_xuat_viec.py` 160,9 s → 48,5 s (lạnh)
/ 35,6 s (ấm), bảng việc không đổi.

**Bẫy gặp khi vá.** Bản đầu tính lại đường dẫn tệp đệm TRONG hàm `atexit` — lúc đó pytest đã gỡ `PYTEST_CURRENT_TEST` ⇒ lượt test
ghi vào `~/.ebm-cache`. Sửa: chốt đường dẫn lúc NẠP đệm; có test riêng cho ca này.

**Kiểm hồi quy.** `tools/test_toan_van_chi_muc_kho_20261220.py` (9 test) + `tools/test_ngu_canh_dashboard_dem_chung_20261220.py`
(6 test). 11 đột biến (chỉ mục bỏ mtime · khoá đệm bỏ cỡ/mtime · bỏ vân tay · bỏ rào cổng bị thay · bỏ rào pytest · tính lại đường
dẫn lúc ghi · khoá ngữ cảnh bỏ stat · bỏ bản sao · đệm riêng từng bản mô-đun · bỏ khoá khi tính · nạp bộ đọc mỗi lần) đều đỏ đúng chỗ,
phục hồi xanh; 413 test của các công cụ dùng chung xanh.
