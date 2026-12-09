# 09/12/2026 — Cây chính y khoa lạc hậu 14 commit vì tệp «đang sửa» thực ra GIỐNG TỪNG BYTE bản origin

**Số đo (09/12/2026, 17:30–17:50):** hook mở phiên báo «⚠ CÂY CHÍNH CHẬM — y khoa thiếu 14 lượt gộp (cũ nhất 18 giờ):
hook, hòm việc, Governor đang chạy MÃ CŨ». `python3 tools/tu_keo_repo.py --ap-dung` lần lượt vướng hai rào:

1. `sync_safety_check.py` 🔴 mục 1 — do DUY NHẤT một liên kết tắt « 2» (symlink, sinh 09/06/2026) cạnh tệp cấu hình bí
   mật trong repo y khoa. Agent không được đụng tệp bí mật ⇒ trình TQ-10; bác sĩ tự dời ra ngoài OneDrive (có sao lưu).
2. Sau đó `git merge --ff-only` từ chối: 7 tệp `exports/hai-long-benh-nhan-C1a-BVQY175/` (`study_meta.json`,
   `G0/G1_QUALITY_REPORT.{json,md}`, `G0/G1_checkpoint.json`) có sửa đổi chưa commit trên cây chính — nhưng so
   `git hash-object` với `git rev-parse origin/<nhánh>:<tệp>` thì cả 7 **giống từng byte** bản origin (đợt khoá C1a
   G0/G1 v2 lúc 19:47 ngày 08/12: một phiên chạy công cụ trên cây chính rồi cùng nội dung vào origin qua PR).

**Nguyên nhân gốc:** `keo()` coi MỌI sửa đổi trùng tệp sắp đổi là «việc dở của phiên khác» và dừng. Với tệp đã giống
hệt bản đích thì không có việc dở nào để bảo vệ — từ chối chỉ làm cây chính lạc hậu vô hạn (mỗi PR gộp từ cây chính
lại tái tạo đúng dáng này). Gỡ tay hôm đó: `git update-index` đúng 7 tệp (KHÔNG `git add` — `exports/` bị `.gitignore`
nên git từ chối dù tệp được theo dõi) rồi `merge --ff-only` adf4b33a→ccb40bc0; sha256 của cả 16 mục đang sửa trước/sau
y nguyên.

**Vá (`tools/tu_keo_repo.py`):** git từ chối ⇒ `tep_trung()` lấy (sửa đổi cây làm việc ∪ chỉ mục ∪ tệp chưa theo dõi)
∩ (tệp đổi giữa HEAD và origin, `--no-renames`); chia giống/khác bằng `_giong_ban_dich()` — chỉ tệp thường
100644/100755 ở đích, cùng bit thực thi (khi `core.filemode`), liên kết tắt ở cây luôn «khác» (`git hash-object` đi
theo liên kết nên sẽ khớp nhầm), đích xoá ⇒ giống khi cây cũng không còn. Mọi tệp giống ⇒ chụp chỉ mục (mục đang xung
đột ⇒ không đụng) → `update-index --add --remove` → tua nhanh lại; lần hai hỏng ⇒ `_tra_chi_muc()` trả về đúng bản chụp.
Một tệp khác ⇒ từ chối như cũ, nêu tên tệp khác. Không một lệnh nào ghi nội dung cây làm việc. Tầng 2
`dong-bo-may-cloud.md` cập nhật cùng PR.

**Kiểm hồi quy:** `tools/test_tu_keo_repo_trung_byte_20261209.py` 16 test (origin trần + clone trong tmp, ngoại tuyến;
mọi ca «không kéo» kiểm HEAD + nội dung + chỉ mục y nguyên) + 22 test cũ xanh. Kiểm đột biến 17/17 bị bắt (tắt tính
năng · bỏ so băm · bỏ `--no-renames` · bỏ `--cached` · bỏ tệp chưa theo dõi · bỏ `--add`/`--remove` · bỏ rào liên kết
tắt · bỏ so bit thực thi · bỏ trả chỉ mục · trả thiếu/sai · bỏ rào xung đột · bỏ nhánh tệp khác · đích xoá · đụng chỉ mục
khi không có tệp trùng · bỏ rào chế độ ở đích), phục hồi xanh 38/38.
