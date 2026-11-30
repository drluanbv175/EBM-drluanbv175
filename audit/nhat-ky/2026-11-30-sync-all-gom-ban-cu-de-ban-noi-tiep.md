# 30/11/2026 — sync_all GOM lại bản dashboard CŨ, bước loại trùng giữ bản cũ và dời bản nối tiếp đã duyệt

## Triệu chứng (đo 30/11/2026)
- Bác sĩ duyệt «Chạy sync_all + audit». Sau lượt sync, `EBM-Dashboards/` không còn
  `WebDashboard_EBM_AnToanThuoc_Orlistat_AKI_FDA_20261020.html` (77.027 B). Bản này mang quyết định bác sĩ đã duyệt:
  cảnh báo FDA, `normativeBasis` drug-label.
- Thay vào đó là `…Orlistat_AKI_FDA_20260612.html` 32.134 B, tức bản ngày 12/06. Hub `EBM_MASTER/WEB_DASHBOARDS/` cũng
  nhận một bản 32.134 B như vậy.
- Bản 20261020 nằm trong `EBM_MASTER/BACKUPS/duplicates_20261130/`.

## Nguyên nhân (hai mắt xích, đều ở công cụ hub chưa có trong git)
1. **GOM chỉ so TÊN.** `harvest()` của `EBM_MASTER/tools/sync_all.py` gom dashboard từ phiên Cowork, Downloads và hub cũ
   `~/Cập nhật hướng dẫn điều trị/EBM_MASTER/WEB_DASHBOARDS/`. Nó chỉ hỏi «tên này đã có trong staging chưa».
   - Bước loại trùng đã dời `…_20260612` khỏi staging. Lý do đúng: cùng bộ nguồn với bản 20261020, đã cách ly trong
     `duplicates_20261130/`, gồm bản 73.945 B và bản 65.261 B.
   - Tên đó vắng ⇒ GOM chép bản 32.134 B tháng 6 từ hub cũ về.
   - `shutil.copy` không giữ mtime ⇒ bản cũ mang mtime = lúc chép.
2. **Loại trùng chọn theo mtime.** `dedupe.py` giữ bản có mtime mới nhất trong mỗi nhóm cùng danh tính (bộ PMID/chủ đề).
   - Bản cũ vừa chép thắng ⇒ bản 20261020 bị dời vào BACKUPS.
   - mtime đổi mỗi lần chép/sửa/sinh lại nên không nói gì về phiên bản; ngày trong tên tệp thì có.
   - Ngoài ra `dedupe` dời tệp bằng `shutil.move` tới đích cố định: lượt thứ hai cùng ngày cùng tên sẽ ĐÈ bản cách ly
     trước đó.

## Khôi phục (30/11/2026, ngoài git)
- Đưa bản 20261020 (77.027 B) từ `duplicates_20261130/` về `EBM-Dashboards/`.
- Dời hai bản 32.134 B sang `EBM_MASTER/BACKUPS/cach-ly-gom-sai-20261130/`, tiền tố `EBM-Dashboards__` và
  `WEB_DASHBOARDS__`. Không xoá gì.
- Sổ cái không bị ảnh hưởng: thẻ `EVID-2026-0164` (orlistat) không có dòng lịch sử nào ngày 30/11, vì ingest không
  ghi lại thẻ đã có.

## Cách vá tận gốc
- Đưa `dedupe.py` và `sync_all.py` vào nguồn git `sync/ebm-master-tools/`. Thêm cả hai vào `DANH_SACH` của
  `tools/dong_bo_cong_cu_hub.py` (đồng bộ một chiều, chỉ từ master sạch). SHA bản đang chạy trước vá được ghi vào
  `PHIEN-BAN-DA-BIET.json`, nên bản cũ được nhận là «tụt hậu», không phải «sửa riêng».
- `dedupe.py`:
  - Khoá chọn bản giữ: bản EW → NGÀY PHIÊN BẢN trong tên (`ngay_phien_ban`, cụm `_YYYYMMDD` cuối) → mtime (chỉ phân xử khi
    cùng ngày) → tên ngắn.
  - `_dich_khong_de` thêm `.lan2`, `.lan3`… thay vì đè bản cách ly cùng tên.
- `sync_all.py`: `ly_do_khong_gom()` chặn GOM khi:
  - (a) tên đó từng bị loại trùng khỏi CHÍNH staging (có trong `BACKUPS/duplicates_*`);
  - (b) staging đã có dashboard cùng danh tính với ngày phiên bản không cũ hơn;
  - (c) không nạp được `dedupe.py` để so danh tính (fail-closed: file để nguyên tại chỗ).
  Danh tính và ngày phiên bản lấy CHUNG từ `dedupe.py`. Chỉ mục được cập nhật ngay trong lượt, nên ứng viên cũ đến sau
  một bản vừa gom cũng bị chặn.
- Ứng viên MỚI hơn bản trong staging vẫn được gom. Bộ nguồn khác vẫn được gom như cũ.

## Kiểm hồi quy
- `tools/test_sync_all_gom_khu_trung_20261130.py`, 21 ca. Có ca tái hiện đúng chuỗi Orlistat ở cả `dedupe_folder` lẫn
  `harvest`, chạy với HOME, staging và hub giả.
- 8 phép đột biến đều đỏ đúng chỗ:
  - bỏ ngày khỏi khoá chọn;
  - `_dich_khong_de` đè;
  - bỏ nhánh BACKUPS;
  - bỏ so danh tính;
  - `>=` thành `>`;
  - bỏ cập nhật chỉ mục trong lượt;
  - bỏ fail-closed;
  - lấy cụm ngày đầu thay vì cuối.
- Fixture `tools/test_dong_bo_cong_cu_hub_20261018.py` bổ sung hai tệp nguồn mới. Fixture được sửa cho hợp lệ, không nới
  khẳng định.

## Hệ quả phụ đã xử lý cùng ngày
Gộp #527/#528 đổi `verify_dashboard.py` ở nguồn skill. Bản skill chạy trong Cowork
(`local-agent-mode-sessions/skills-plugin/…`) vẫn là bản `fe9d1eac`, trùng byte với lịch sử git, nên BH09 báo «phân kỳ».
- Đẩy bằng `tools/dong_bo_skill.py --nguon-la-chuan --ap-dung`, có sao lưu `skills-backup/*.bak-20261130-144749`.
- Sau đó khớp 49/49. Bộ chốt bài học mã 0.
