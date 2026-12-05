# 05/12/2026 — Hòm việc không nói khi cây chính chậm, tín hiệu cũ đọc như tín hiệu tươi (kiểm toán hệ nghiên cứu, việc M6)

**Nguồn:** báo cáo kiểm toán toàn hệ nghiên cứu 05/12/2026, mục M6. Bác sĩ yêu cầu «Làm tiếp tục các bước đề xuất
nâng cấp».

## Triệu chứng đo được

Lúc kiểm toán: cây chính gốc chậm 6 commit (17 tệp bẩn), y khoa chậm 15 commit (6 tệp bẩn) so với nhánh chính trên
origin ⇒ `tu_keo_repo.py` không tua nhanh được; hook SessionStart, hòm việc và Governor trên Mac chạy MÃ CŨ. Ví dụ: hòm việc
04/12 18:49 còn báo Q5 COPE dù PR #507 đã gộp 17:14. `tu_keo_repo` có in lý do không kéo được lúc mở phiên nhưng dòng đó
trôi trong banner; hòm việc — nơi bác sĩ đọc — không có dòng nào nói «mã đang cũ».

## Nguyên nhân gốc

Cảm biến «mã đã đổi sau khi sinh bảng» (30/11) chỉ so HEAD cây chính lúc sinh bảng với HEAD hiện tại — cây KHÔNG kéo được
thì HEAD không đổi, cảm biến im. Không có phép đo nào so HEAD với origin trong đường đọc của hòm việc.

## Đã sửa (tại nguồn, repo gốc)

`tools/hom_viec_mot_cua.py`: `do_cay_cham` đo (git CỤC BỘ, ref của lần fetch gần nhất, không mạng, ~0,1 giây) mỗi cây chính
thiếu bao nhiêu LƯỢT GỘP của `origin/<nhánh chính>` (`kiem_cay_lam_viec.NHANH_CHINH`, theo tên repo từ remote) — lượt gộp
theo chuỗi cha-đầu nên ngày là lúc GỘP, không phải lúc viết commit con. `dong_cay_cham` in MỘT dòng ⚠ ĐẦU hòm khi lượt
thiếu cũ nhất quá 6 giờ (= `HAN_GIO`; gộp mới hơn thì phiên sau `tu_keo_repo` còn kịp kéo — không ồn mỗi lần vừa gộp PR),
kèm lệnh xem lý do và kéo. Không đo được (không remote, không ref, git chết giữa chừng) ⇒ im, không đoán; fetch cũ chỉ làm
báo THIẾU, không bao giờ báo thừa. Lỗi đo không làm hỏng hòm (mã thoát 0).

## Kiểm

11 test (`tools/test_hom_viec_cay_chinh_cham_20261205.py`), trong đó 4 test git thật (origin trần + clone): lượt gộp cũ bị
báo, lượt mới không, nhánh cũ gộp mới tính theo ngày gộp, kéo xong thì hết báo. 8/8 đột biến thủ công đỏ rồi phục hồi xanh;
một đột biến sống sót lần đầu (bỏ kiểm mã lỗi `git log`) vì git giả trả stdout rỗng khi lỗi — sửa fixture mô phỏng git in
một phần rồi chết, không nới assertion. 144 test hòm việc liên quan đạt. Đo thật 05/12 trên Mac: hai cây chính thiếu 0
commit (đã kéo kịp) ⇒ không có dòng ⚠, đúng.

## Bài học

Cảm biến «tươi» phải so với NGUỒN SỰ THẬT ở xa (origin), không chỉ với chính mình lúc trước — cây đứng yên thì so với chính
mình luôn «không đổi».
