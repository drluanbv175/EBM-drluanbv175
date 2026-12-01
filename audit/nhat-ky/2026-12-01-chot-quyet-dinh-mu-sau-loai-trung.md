# 01/12/2026 — Chốt «quyết định đã duyệt» mù 179/284 mục sau lượt loại trùng 30/11: nay lần theo bản thay

Bổ sung cho `2026-11-30-sync-all-gom-ban-cu-de-ban-noi-tiep.md`.

## Triệu chứng (đo 01/12/2026)
- `python3 tools/kiem_quyet_dinh_da_duyet.py` ⇒ `✓ 105 · 🔴 0 · ⚪ 179`. Ảnh chụp gương Cloud 29/11 còn
  `✓ 278 · ⚪ 0`; ngày 29/11 sổ có thêm 6 mục ⇒ 284.
- Cả 179 mục ⚪ đều báo «FILE không còn (đổi tên? xoá?)», rơi vào 18 dashboard, phần lớn mang ngày 06–08/11.
- Chốt có mã thoát 1 (⚪) chứ không phải 2 (🔴), nên không chốt nào kêu: phần lớn sổ quyết định của bác sĩ không còn
  được canh chống tái phạm.

## Nguyên nhân
- Lượt sync_all 30/11 chạy `EBM_MASTER/tools/dedupe.py`. Bước này dời 66 bản dashboard CŨ có cùng «danh tính»
  (bộ PMID) với một bản nối tiếp mới hơn vào `EBM_MASTER/BACKUPS/duplicates_20261130/`. Đây là việc đúng, không xoá gì.
- Sổ `EBM-Dashboards/quyet-dinh-da-duyet.json` ghi tên tệp tại thời điểm duyệt. `kiem()` chỉ tìm đúng tên đó trong
  `EBM-Dashboards/`.
- Bản vá 30/11 sửa luật «giữ bản nào» của dedupe nhưng không đo lại chốt quyết định sau lượt dời.

## Cách vá (`tools/kiem_quyet_dinh_da_duyet.py`)
Khi tệp nêu trong sổ không còn:
1. Tìm bản sao loại trùng `BACKUPS/duplicates_*/EBM-Dashboards__<tên>`, đợt mới nhất trước.
2. Tìm BẢN THAY trong `EBM-Dashboards/` cùng danh tính. Dùng CHÍNH `identity`/`ngay_phien_ban`/`is_default_skin`
   của dedupe.py (một nguồn sự thật) và đúng luật giữ bản: bản EW → ngày phiên bản mới nhất.
3. Lấy mục gốc trong bản sao, neo theo (pmid, doi, url); rỗng cả ba thì theo tiêu đề. Nhiều ứng viên ⇒ cùng ITEM id
   ⇒ cùng tiêu đề.
4. So kỳ vọng trên bản thay. Bất kỳ khâu nào không xác định DUY NHẤT ⇒ ⚪ kèm lý do, không bao giờ ✓ đoán.
- Tệp còn nguyên tên ⇒ đi đúng đường cũ.
- Sổ KHÔNG bị sửa: tên tệp lúc duyệt là hồ sơ gốc.

## Kiểm hồi quy
- Dữ liệu thật 01/12: `✓ 284 · 🔴 0 · ⚪ 0`.
  - 119 mục có PMID đều giữ đúng ITEM id ở bản thay.
  - 60 mục không PMID (cảnh báo FDA, guideline) được neo theo URL/DOI.
- `tools/test_kiem_quyet_dinh_ban_thay_20261201.py`: 14 test.
  - Có test hợp đồng với `sync/ebm-master-tools/dedupe.py` thật.
  - Kiểm đột biến 10/10 bị bắt: bỏ tìm bản sao · chọn bản cũ nhất · bỏ ưu tiên da mặc định · neo bỏ url · nhiều ứng
    viên lấy đầu · bỏ ưu tiên cùng id · dd None vẫn chạy tiếp · so trên bản sao thay vì bản thay · không bản thay ⇒ khớp ·
    đợt cũ trước.

## Bài học
Sau mỗi thao tác DỜI/ĐỔI TÊN tệp dữ liệu, phải đo lại mọi chốt neo theo TÊN tệp. Mã thoát ⚪ không đỏ nên dễ bị bỏ qua
dù phủ tụt từ 100% xuống 37%.
