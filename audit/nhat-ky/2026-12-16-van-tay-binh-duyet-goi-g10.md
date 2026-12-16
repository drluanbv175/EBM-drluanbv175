# 16/12/2026 — Giác quan «bình duyệt độc lập ↔ gói G10» chết với C1a: phán theo NGÀY thay vì VÂN TAY gói

**Bối cảnh.** Bác sĩ 16/12/2026 yêu cầu đánh giá trung thực hệ nghiên cứu; hòm việc (`tools/tu_de_xuat_viec.py`) có mục
⚪ `chet` cho `hai-long-benh-nhan-C1a-BVQY175`: «DE_CUONG_NOP_HOI_DONG… lệch manifest G10 (sửa sau 03/12/2026, không có
mốc để so với bình duyệt 04/12/2026); không ràng buộc được G10_QUALITY_REPORT.json với release_manifest». Mục ⚪ đứng
nhiều ngày, không ai biết bình duyệt 04/12 còn hiệu lực hay không.

**Nguyên nhân gốc (đo 16/12/2026 trên cây chính, chỉ đọc).**
1. Bản bình duyệt `PHAN_BIEN_DE_CUONG_NOP_20261204_hai-long-benh-nhan-C1a-BVQY175.md` CÓ ghi vân tay
   (`sha256 8b4867de…  DE_CUONG_NOP_HOI_DONG_…md`, `sha256 be63ecbf…  DE_CUONG_THONG_NHAT_…md`), nhưng cảm biến chỉ nhận
   «phủ» khi bản chứa ĐỦ mọi băm HIỆN HÀNH; thiếu một băm là rơi về luật NGÀY.
2. Luật ngày cần biết manifest G10 viết lúc nào: `G10_checkpoint.json` chỉ có `generated_at` = mốc LẮP (03/12, giờ máy
   không múi, giữ nguyên khi chấm lại); muốn ràng buộc phải đọc `G10_QUALITY_REPORT.json` — tệp này git bỏ qua, ở cây
   chính vẫn là bản 22/11 (package b67add…) khác manifest đã commit (adb100c3…) ⇒ «không ràng buộc được» ⇒ ⚪ vĩnh viễn.
3. Đề cương nộp đã đổi 14/12 (CAPA-20261214-01, yk #652): băm nay 92800286…, khác băm bình duyệt đã đọc. Sự thật là
   «bình duyệt đã CŨ» — đo được bằng vân tay, nhưng cảm biến không nói ra.

**Cách vá (tại nguồn).**
- yk `tools/g10_quality_gate.py`: lượt chấm có ghi lưu `release_manifest_written_at` (UTC có múi, cùng mốc báo cáo) NGOÀI
  khối `release_manifest` — không vào `package_sha256`, G10-AUTO-10 và mọi tiêu chí G8/G10 KHÔNG đổi.
- gốc `tools/tu_de_xuat_viec.py::_xet_goi_g10`: phán CHỈ theo vân tay sha256 gắn tên tệp gói (dòng có đúng một tên tệp
  gói + hex; hoặc hex trần bằng băm hiện hành / băm trong manifest G10; nguồn gốc G8 `ban_thao{tep,sha256}`). Trạng thái:
  `ok` · `viec` 🟠 (chưa có bình duyệt / bình duyệt đã đọc bản khác — nêu băm đã đọc ↔ băm nay, gói đã đọc = gói G10 nào)
  · `chua_rang_buoc` 🟡 (bản bình duyệt không ghi vân tay: không biết ứng với gói nào; ngày không thay được vân tay). Không
  bao giờ xanh khi thiếu vân tay. `--van-tay-goi` in kèm package_sha256 của manifest và «khớp/LỆCH manifest».
- Dạy agent (PR cặp, bản sao byte): `binh-duyet` · `phan-bien-doc-lap` ghi dòng vân tay gói đã đọc; `dieu-phoi-g8` ·
  `dieu-phoi-g10` so vân tay, không so ngày.
- Kết quả thật (16/12): C1a hết ⚪, thành 🟠 «bình duyệt độc lập ĐÃ CŨ — DE_CUONG_NOP_HOI_DONG: bản 04/12/2026 đã đọc
  8b4867de7e0a…, nay 9280028665ec…; gói đã đọc = gói G10 adb100c3f0e1… (lắp 03/12/2026); gói hiện hành cũng lệch
  manifest G10». BTM chưa lắp G10 ⇒ bỏ qua.

**Kiểm hồi quy.** Gốc: `tools/test_cam_bien_binh_duyet_20261114.py` viết lại (55 qua + 1 bỏ qua ở worktree); 11 đột biến
M1–M11 trên cảm biến đều bị bắt. yk: `tests/test_g10_luc_viet_manifest_20261216.py` 6 ca + sổ
`config/dot_bien/luc-viet-manifest-g10-20261216.json` 3/3 bắt; 635 test G10 qua.

**Sự cố phụ do chính phiên này (bẫy số TD).** Lấy số TD bằng `them-thay-doi --goc <cây chính>` với sổ tạm chép từ nhánh
PR yk #670 — bản đó THIẾU TD-20261215-v1-33 (nằm ở PR #669) ⇒ ra lại `TD-20261215-v1-35`, sự kiện vết #71 trùng #70 (mục
thật của #670). Vết là chuỗi băm chỉ nối nên không xoá được. Vá kiểu ALCOA+: yk `tools/khoa_he_thong.py` thêm lệnh
`dinh-chinh-vet` — GHI_CHU khớp stt + bam loại sự kiện ghi nhầm khỏi đối chiếu, từ chối khi đó là bản ghi duy nhất của
mã, ghi tay sai băm không áp; test 11 ca + 6 đột biến `KC-KHT-DINH-CHINH-*` (một đột biến sống lần đầu do phép thử chỉ
đòi ném lỗi — sửa phép thử khớp đúng thông điệp). Đã ghi đính chính #73 cho #71; mục đúng là `TD-20261215-v1-37` (sự kiện
#74). Giả lập cây chính sau khi gộp #669 #670 #671 + PR này: 0 lỗi đối chiếu (mã nền báo «TD-35: 2 sự kiện»).
**Luật rút ra:** trước khi lấy số TD, sổ tạm phải gom TD của MỌI PR yk đang mở (đọc `config/khoa_he_thong.json` từng nhánh,
kiểm dãy số liền mạch tới số lớn nhất ở vết), không chép sổ của một nhánh.
