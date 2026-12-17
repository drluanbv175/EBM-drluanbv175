# 17/12/2026 — Mục kiểm soát thay đổi TD-61 bị sửa tại chỗ sau khi ghi vết ⇒ khoá hệ thống 🔴 sau khi gộp chuỗi

**Bối cảnh.** Đang gộp lần lượt chuỗi PR xếp chồng của repo y khoa (bác sĩ 17/12/2026: «Gộp tất cả các PR lần lượt»). Sau mỗi lần gộp, chạy `khoa_he_thong.py kiem` ở cây chính, vì CI y khoa không chạy lệnh này.

**Số đo (ảnh chụp 17/12/2026 19:40).** Gộp yk #693 → commit gộp `a0373cda`. Cây chính tua nhanh xong thì `khoa_he_thong.py kiem` cho 🔴 CHUA_DAT với dòng: «mục thay đổi TD-20261216-v1-61 khác vết kiểm toán — bị sửa sau khi ghi (phiên bản/mẫu tệp/lý do)». Lần kiểm trước đó, sau #690 (`ea2a819a`), mục 1–7 đều 🟢.

**Nguyên nhân gốc.** Thứ tự trên nhánh #693:
- 16/12 20:41: commit `eabf7ade` ghi mục TD-61 (37 tệp). Cùng lúc `them-thay-doi` ghi sự kiện `THAY_DOI_HE_THONG` vào `qms/VET_KIEM_TOAN.jsonl` của cây chính.
- 16/12 21:15: commit `4d9496ab` («sửa 6 test toàn bộ đỏ») sửa thẳng mục TD-61 trong `config/khoa_he_thong.json`, thêm `config/phan_cong_cong_cu.json` (sổ thành 38 tệp, vết vẫn 37).

Chốt so từng mục TD với đúng một sự kiện vết theo `phien_ban`, danh sách `tep` (kể cả thứ tự) và `ly_do`, nên nó bắt được lệch. Nhưng chốt chỉ chạy được ở cây chính (vết nằm ngoài git). Vì vậy CI của #693 xanh, và lỗi chỉ lộ ra khi nhánh đã vào nền.

Soát cả 78 mục TD ở đầu chuỗi (`claude/bien-the-giai-thua-20261217`) so với vết: chỉ TD-61 lệch thật. TD-33, TD-35, TD-39 có hai sự kiện vết, nhưng sự kiện thừa đã đính chính (#71→#73, #76→#77, #81→#83) nên chốt không tính.

**Cách vá.** yk #707 (nhánh `claude/dinh-chinh-td61-20261217`, commit `69626b52`):
- Trả `tep` của TD-61 về đúng `chi_tiet.tep` của sự kiện vết: 37 tệp, đúng thứ tự.
- Không cấp TD mới, vì `config/phan_cong_cong_cu.json` đã có 16 mục TD khác phủ (ví dụ TD-20261217-v1-68).
- Đo trên worktree, dùng bản sao vết: `kiem-thay-doi` 🟢 CO_KIEM_SOAT (312 tệp, 64 mục); `kiem` không còn dòng 🔴.
- Tiến trình gộp chuỗi gộp #707 trước, rồi mới gộp tiếp #694→#706. Các nhánh sau nhận bản sửa qua update-branch.

**Phòng tái diễn (chưa làm — đề xuất).** Mục TD là bản ghi kiểm toán. Đã ghi vết thì KHÔNG sửa tại chỗ. Thay đổi phát sinh sau đó ghi bằng một mục TD MỚI, hoặc bằng `dinh-chinh-vet` nếu chính vết ghi nhầm. Cần một chốt chạy được trong CI và pre-commit (không cần vết), kiểu «mục TD bất biến sau commit đầu tiên»: so mỗi mục TD ở HEAD với nội dung của nó tại commit đầu tiên đưa mục đó vào (cả mảng `thay_doi` lẫn tệp `config/khoa_he_thong/thay_doi/TD-*.json`), lệch thì đỏ, kèm kiểm đột biến. Có chốt đó thì lỗi kiểu `4d9496ab` bị chặn ngay ở PR, không đợi tới lúc kiểm ở cây chính.

**Bài học.** Chốt chỉ chạy ở cây chính thì không chặn được PR. Mọi bất biến kiểm được bằng git mà không cần vết phải có bản chạy trong CI. Sau mỗi lần gộp vẫn phải tự chạy `khoa_he_thong.py kiem` ở cây chính.
