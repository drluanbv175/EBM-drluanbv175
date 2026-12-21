# 22/12/2026 — Hòm việc trỏ bộ hồ sơ nộp Hội đồng Đạo đức đã cũ của C1a

**Hiện tượng.** Dòng 👤 «C1a: 0/6 cổng cứng có chữ ký — bước tiếp là hồ sơ G2 nộp IRB thật» chỉ bác sĩ mở
`HO-SO-NOP-IRB-G2_2026-10-03/`. Bộ đó dựng ngày 03/10 từ gói G2 ngày 27/09. Đề cương và biểu mẫu đã dựng lại nhiều lần
sau đó (19/12, 22/12), trong đó có phần ghép thời gian chờ từ HIS mà bộ cũ không có. Mở theo dòng việc là nộp nhầm bản cũ.

**Nguyên nhân.** `viec_cong_cung_c1a` viết cứng tên thư mục có ngày, và hai test khoá đúng chuỗi đó. Bộ hồ sơ mới ra đời
không làm đỏ chốt nào. Bộ chấm NTD chỉ hỏi «tệp có mở được không»; bộ cũ vẫn mở được nên luôn «đạt».

**Vá.** Hàm `goi_nop_irb(goc_mea, ma)` trong `tools/tu_de_xuat_viec.py` tìm gói trên đĩa: thư mục
`ho_so_hdd/ban_nop_<YYYYMMDD>/` mới nhất có tệp Quyển 2, rồi tới danh mục `DANH_MUC_HO_SO_HDD_<mã>.md`, không có thì nói
«chưa có gói nộp» kèm lệnh dựng. Không bao giờ lùi về bộ có tên ngày cố định. Hàm so băm đề cương Word trong gói với đề
cương nộp hiện hành: khác nhau ⇒ dòng việc kèm «⚠ … TRƯỚC khi nộp»; thiếu một trong hai tệp ⇒ «chưa đối chiếu được».

**Kiểm.** Test ở `tools/test_hom_viec_c1a_g2_theo_khau_20261203.py` và `tools/test_nguyen_tac_duyet_20261201.py`. Năm đột
biến đều bị bắt rồi phục hồi xanh: lấy gói cũ nhất · bỏ đối chiếu đề cương · nhận thư mục dở · im khi thiếu tệp · viết cứng
lại bộ cũ. Đo ngày 22/12 trên cây thật: dòng việc trỏ gói `ban_nop_20261222` và báo đề cương trong gói khác bản trong kho,
đúng thực tế (bản trong gói lấy từ PR đề cương chưa gộp).

**Bài học.** Căn cứ «mở được» chưa đủ; căn cứ còn phải là bản HIỆN HÀNH. Đường dẫn có ngày viết cứng trong mã là dấu hiệu
của lớp lỗi này.
