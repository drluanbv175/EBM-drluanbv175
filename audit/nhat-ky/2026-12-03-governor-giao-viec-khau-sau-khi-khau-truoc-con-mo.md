# 03/12/2026 — Research Governor giao «hệ làm tiếp» một việc của khâu G4 trong khi khâu G2 còn mở

**Sự cố.** Lượt Research Governor rà ngày 03/12 cho đề tài BTM. `buoc_dang_mo` đo được:
- khâu đang mở và cần hoàn thiện: **G2**;
- G4, G6 thuộc diện «CHƯA ĐƯỢC LÀM TIẾP — sinh lại sau khi khâu mở được khoá».

Lượt vẫn ghi:
> 🤖 Hệ làm tiếp: SAP đã ĐỔI sau khi lập G4_SAP_CONTRACT… — chạy lại `hop_dong_sap.py ghi`

Một agent đọc lượt này sẽ lập lại hợp đồng SAP, tức sửa khâu SAU khi khâu trước chưa khoá. Việc đó trái NGUYÊN TẮC TỔNG
NGHIÊN CỨU (a), bác sĩ duyệt: «lỗi ở khâu nào sửa tại NGUỒN khâu đó → kiểm → đạt chuẩn thì khoá → mới sinh lại khâu
sau; không sửa cổng sau khâu cần hoàn thiện».

**Nguyên nhân gốc.**
- Mục ⑥ của `governor_nghien_cuu.do_mot_de_tai` chỉ chia hai nhóm: «G4 đã khoá ⇒ vỡ khoá», ngược lại ⇒ «việc hệ».
- Mục này không đọc `chua_lam_tiep`, dù `buoc_dang_mo` đã trả về đó và governor có lưu trong kết quả.
- Mục G5 của C1a không gặp lỗi này, vì `hoi_dong_cong` đã tự gắn «chưa tới lượt: chờ …».

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#485):
- G4 thuộc `chua_lam_tiep` và chưa khoá ⇒ vẫn là việc hệ (R-14 «hợp đồng SAP lệch SAP ⇒ việc hệ»). Mô tả gắn «chưa
  tới lượt: G4 chưa được làm tiếp; lập lại hợp đồng SAP sau khi <khâu đang mở> khoá và G4 được sinh lại».
- G4 đã khoá ⇒ vẫn VỠ KHOÁ, không hạ mức, không gắn nhãn chờ.

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_governor_khau_chua_toi_luot_20261203.py`: 3 ca.
- Đột biến 5/5 bị bắt. Lượt đầu có một đột biến lọt: gắn «chưa tới lượt» cho cả vỡ khoá, mà test chỉ kiểm nhóm. Đó là lỗi
  phép thử nên đã siết phép thử, không đổi mã.
- 456 test liên quan đạt.
- Dữ liệu thật BTM (công cụ đo cây chính) cho đúng dòng «chưa tới lượt … sau khi G2 khoá».

**Bài học.** Bộ điều phối thay bác sĩ phải áp NGUYÊN TẮC TỔNG trên TỪNG dòng việc nó phát ra. Một dòng «hệ làm tiếp»
không xét thứ tự khâu là lệnh làm sai thứ tự, dù nội dung việc đúng.

Cần bác sĩ kiểm chứng.
