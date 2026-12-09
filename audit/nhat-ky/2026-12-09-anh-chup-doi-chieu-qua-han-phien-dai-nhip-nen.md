# 09/12/2026 — Ảnh chụp đối chiếu ba nơi quá hạn 6 giờ trong phiên dài (lần 2) ⇒ nhịp nền theo thời gian

**Lời bác sĩ, nguyên văn:** «Kết nối Obsidian và Endnote với hệ thống đã hoàn thiện,đạt sự tự động tốt nhất và đã khoá cổng».

## Đo (09/12/2026 ~17:30)

- `nguyen_tac_ket_noi.py kiem`: ✅ 24 · 🔴 0 · 🔒 KHOÁ ĐẠT CHUẨN phiên bản 1 — hoàn thiện và khoá: ĐÚNG.
- `xuat_obsidian.py --kiem`: mã 0 (vault tươi).
- `doi_chieu_ba_noi.py --kiem`: mã 1 — «ảnh chụp 7 giờ tuổi (hạn 6)». Lần ghi trước ~10:20 (hòm việc làm mới lúc mở phiên);
  từ đó tới 17:26 không có sự kiện nào kích hoạt.
- Làm mới tay: `--ghi` 12 giây, vẫn 312/312 đồng bộ, BTM 62/62, C1a 56/56 ⇒ `--kiem` mã 0.

## Nguyên nhân gốc

Cùng họ sự cố 05/12 (11 giờ). Bản vá 05/12 thêm điểm kích hoạt ở lượt làm mới hòm việc — vẫn là SỰ KIỆN. Mọi đường làm mới
(mở phiên · nhả khoá ghi EndNote · ghi sổ rút bài · hòm việc · bước ⑩) đều cần có việc xảy ra; phiên dài yên lặng thì không gì chạy.
KN-07 đòi đường làm mới KHÔNG gắn với «phiên mới mở». Hệ quả phụ: sửa TAY trong EndNote/dashboard chỉ được bắt ở lần kích hoạt kế
tiếp (đã khai «CÒN HỞ NÓI THẬT» ở ô KN-07).

## Cách vá

- Nhịp tim rẻ nhất SẴN CÓ: agent launchd `vn.drluan.ebm-canh-dia` chạy `tools/canh_dia_onedrive.py` mỗi 5 phút (0 token, không cần
  phiên Claude). Thêm `nhip_ket_noi`: mỗi `chu_ky_phut` (30), chỉ khi đĩa 🟢 ⇒ `doi_chieu_ba_noi.can_phong_lai` (0,01 giây) ⇒
  `phong_nen()` + `xuat_obsidian.py --phong-nen --im`. Chỉ đọc EndNote; Python của launchd (3.14) chạy được cả hai công cụ (đo).
- Thẩm quyền: thêm nhịp nền = cài đặt lịch nền (TQ-09) ⇒ TẮT mặc định trong `sync/nhip-nen-ket-noi.json`; bật cần lời bác sĩ
  nguyên văn ở `duyet.loi` (chốt test đỏ khi bật mà thiếu). Không đổi plist launchd.
- 5 chốt mới gắn vào cả hai ô KN-07 (khoá bánh cóc cho phép thêm chốt); ghi chú ô nói rõ khi còn tắt thì khe «CÒN HỞ» vẫn đúng.

## Kiểm

- `tools/test_nhip_nen_ket_noi_20261209.py`: 32 test (tắt mặc định · cấu hình hỏng báo «hỏng» · đĩa chưa xanh nhường · chu kỳ ·
  đồng hồ lùi · công tắc khẩn · lỗi không ném · dưới pytest không chạy thật · nhịp thật chỉ phóng đối chiếu khi cần, luôn kiểm vault
  đúng đối số · `main()` gọi nhịp và giữ bản ghi cũ · nhịp lỗi không đổi mã thoát · tệp cấu hình repo đúng khuôn).
- Kiểm đột biến 15/15 bị bắt (một đột biến tương đương — phép kiểm `bool` thừa vì khoảng [15, 360] đã loại — đã bỏ khỏi mã).
