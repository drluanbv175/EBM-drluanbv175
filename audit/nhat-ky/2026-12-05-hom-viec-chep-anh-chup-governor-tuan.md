# 05/12/2026 — Hòm việc chép số «ba lớp hệ thống» từ ảnh chụp Governor tuần thay vì đo sống (việc N1)

**Nguồn phát hiện:** đánh giá trạng thái hệ nghiên cứu chiều 05/12/2026, sau khi gộp M1–M10.

## Hiện trạng đo được

Hòm việc báo: «Research Governor: Kiểm chứng hệ thống: 16 mục chưa đo được (R-01, …)».

| Nguồn | Lúc | Kết quả |
|---|---|---|
| Lượt Governor tuần đã lưu (`state/governor/luot-gan-nhat.json`) | 04/12 08:54 | 16 mục chưa đo được |
| `kiem_chung_he_thong.py kiem --json` sống, cây chính | 05/12 | 24 đạt, 4 chờ đo lại (R-02, R-07, R-13, R-17) |

Lượt nền `kiem_chung_he_thong.py lam-moi-nen` (M5) đã làm tươi bản ghi kiểm chứng. Ảnh chụp tuần không biết điều đó, nên
bác sĩ thấy một con số cũ một ngày như số hiện hành.

## Nguyên nhân gốc

- `tu_de_xuat_viec.giac_quan_governor_nghien_cuu` chép NGUYÊN `khong_do_chung`/`viec_he_chung` của lượt tuần.
- Trong đó có mục của ba lớp hệ thống: kiểm chứng · giám sát agent · quy chuẩn (`nguon` = tên công cụ).
- Ba lớp này là phép đo CẢ HỆ, không theo đề tài, đổi theo lượt nền chứ không theo nhịp tuần.
- Rào tuổi của giác quan (`toi_da_ngay`) chỉ chặn lượt quá hạn. Lượt 1 ngày tuổi vẫn «còn hạn» nên số cũ đi thẳng vào hòm.
- Trang Obsidian «Việc đang chờ» (`tools/obsidian_viec_cho.py`) đọc cùng ảnh chụp, lại cộng thêm `chua_do` của hòm việc.
  Hệ quả: cùng một lớp hiện hai lần, ô ⚪ bị đếm đôi.

## Cách vá

**Repo y khoa** (`tools/governor_nghien_cuu.py`, PR drluanbv175/medical-ebm-automation#525):
- Thêm `lop_he_song()` và lệnh con `lop-he [--json]`, schema `ebm.governor_lop_he/1`.
- Gọi ĐÚNG `do_lop_he` của lượt tuần ⇒ phân loại nằm một chỗ.
- Chỉ ba lệnh `kiem --json`, không đo đề tài, không ghi, không đòi `cryptography`. Mất khoảng 7 giây.

**Repo gốc — hòm việc** (`tools/tu_de_xuat_viec.py`):
- `lop_he_governor_song(goc_mea)` gọi `lop-he --json` mỗi lần làm mới, kiểm khuôn rồi:
  - mục ba lớp đo sống ⇒ ⚪ / 🤖 nhãn «Research Governor (đo sống HH:MM UTC)»;
  - mục cùng nguồn của lượt tuần ⇒ bỏ.
- Fail-closed:
  - chạy lỗi, quá giờ, JSON sai khuôn, hoặc mã thoát lệch danh sách mục ⇒ giác quan CHẾT;
  - khi đó dùng mục của lượt tuần, KÈM NHÃN «ảnh chụp lượt tuần … — chưa đo sống được»;
  - repo y khoa chưa có `lop-he` (mã 3, đầu ra rỗng) cũng rơi vào nhánh này.
- Ba lớp đo độc lập với lượt tuần ⇒ vẫn báo khi lượt tuần vắng, cũ hay hỏng.

**Repo gốc — trang Obsidian** (`tools/obsidian_viec_cho.py`):
- Hòm việc đọc được ⇒ bỏ mục ba lớp của lượt tuần, vì hòm việc đã mang chúng.
- Hòm việc không đọc được ⇒ giữ mục của lượt tuần (nguồn duy nhất còn lại).

## Kiểm hồi quy

- Repo y khoa: `tests/test_governor_lop_he_song_20261205.py`, 7 ca. 3 đột biến `N1-GOV-*` ghi vào sổ định kỳ, đều bị bắt.
- Repo gốc: `tools/test_hom_viec_lop_he_song_20261205.py`, 16 ca. Công cụ governor là tệp Python giả trong thư mục tạm,
  thoát đúng mã và ghi lại lệnh con. Phủ:
  - số sống thay số tuần;
  - năm dạng kết quả không tin được ⇒ chết + nhãn ảnh chụp;
  - vắng công cụ;
  - lượt tuần vắng/cũ;
  - hợp đồng hai repo (schema + tập nguồn, đọc bằng `ast`; bỏ qua khi máy không có repo y khoa);
  - trang Obsidian không đếm đôi.
- 13 đột biến tại chỗ (thay số, nhãn, mâu thuẫn, schema, trả sớm, lệnh, lọc Obsidian, đếm) — 13/13 bị bắt.
- Chạy đầu–cuối với `lop-he` THẬT của worktree y khoa: dòng «đo sống» sinh đúng; schema và tập nguồn khớp.
- 44 tệp test hòm việc / đề xuất việc / Obsidian / giác quan: 935 đạt, 2 bỏ qua (cần repo y khoa cạnh repo gốc).

## Phòng tái diễn

Một số đo CẢ HỆ, đổi nhanh hơn nhịp lượt tuần, không được chuyển tiếp từ ảnh chụp tuần như số hiện hành:
- đo sống bằng lệnh của chủ sở hữu;
- hoặc ghi rõ tuổi ảnh chụp ngay trên dòng.

Nơi nào đọc lại cùng ảnh chụp (trang Obsidian) phải lấy theo cùng luật, để một lớp không hiện hai con số khác ngày.
