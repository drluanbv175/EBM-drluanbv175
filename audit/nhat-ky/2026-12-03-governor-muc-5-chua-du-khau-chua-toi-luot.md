# 03/12/2026 — Research Governor tái diễn lỗi thứ tự khâu ở mục ⑤ (nhất quán xuyên cổng) sau khi mới vá mục ⑥

Bổ sung cho `2026-12-03-governor-giao-viec-khau-sau-khi-khau-truoc-con-mo.md` (PR y khoa #485).

**Sự cố.** #485 vá xong mục ⑥ (hợp đồng SAP), rồi lượt governor rà lại BTM vẫn đặt lên đầu «🤖 Hệ làm tiếp» dòng:
> chua_du: Alpha (α): chỉ có ≤ 1 nơi ghi — chưa đủ để so

Bối cảnh BTM khi đó:
- khâu đang mở là G2;
- G4 thuộc diện «chưa được làm tiếp»;
- hợp đồng SAP cũ nên phía SAP của trục Alpha rỗng.

Bổ sung nguồn thiếu lúc này chính là sửa khâu SAU khi khâu trước còn mở. Đây là cùng một lỗi với #485, chỉ khác là
nằm ở mục ⑤ của `governor_nghien_cuu.do_mot_de_tai`.

**Nguyên nhân gốc.**
- Mục ⑤ đưa mọi trục `lech_mem`/`chua_du` của `nhat_quan_xuyen_cong` vào «việc hệ» mà không đọc `chua_lam_tiep`.
- JSON của NQ không cho biết cổng nào chịu trách nhiệm trục, nên governor (đo qua tiến trình con, không import) không
  có căn cứ để xét thứ tự khâu.
- Lượt vá #485 chỉ sửa đúng chỗ đã thấy, không quét các mục khác của governor có cùng khuôn «việc của khâu X» để tìm
  chỗ bỏ qua thứ tự khâu.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#486):
- NQ kèm `cong_trach_nhiem` (= `TRUC_THEO_CONG`) cho từng trục trong JSON. Trường mới không ảnh hưởng `hoi_dong_cong`,
  vì nó chỉ đọc bốn khoá {ma, ten, muc, ghi_chu}.
- Governor ⑤ xét `chua_du` như sau:
  - mọi cổng chịu trách nhiệm còn thiếu nguồn có giá trị đều chưa tới lượt (chưa được làm tiếp, hoặc chưa có tài
    liệu và nằm sau khâu đang mở) ⇒ gắn «chưa tới lượt … sau khi <khâu> khoá»;
  - có một cổng thiếu đã tới lượt ⇒ giữ là việc hệ thường;
  - lệch mềm và lệch cứng giữ nguyên.

**Quét toàn governor** (03/12, đo bản vá trên dữ liệu cây chính, chỉ đọc):
- ② chỉ xét khâu cần hoàn thiện.
- ③ sổ khoá và ④ CAPA không gắn với khâu.
- ⑦ bỏ qua cổng chỉ bị chặn vì cổng tiền đề.
- ⑧ chỉ xét gói ký.
- Các mục G5 của C1a đã mang «chưa tới lượt: chờ …» từ `hoi_dong_cong`.
- Kết quả: không còn dòng việc nào của khâu chưa tới lượt bị giao làm ngay.

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_governor_nhat_quan_chua_toi_luot_20261203.py`: 10 ca.
- Đột biến 9/9 bị bắt, tệp phục hồi đúng byte.
- 305 test governor, nhất quán, hội đồng cổng và kiểm đề cương đạt.
- Dữ liệu thật BTM ra đúng «chưa tới lượt: nguồn còn thiếu ở G4, G10 … sau khi G2 khoá»; C1a không đổi.

**Bài học.** Vá một lỗi khuôn (ở đây là «bỏ qua thứ tự khâu») thì phải QUÉT mọi chỗ cùng khuôn trong cùng công cụ
trước khi báo xong. Vá đúng một chỗ đã thấy thì lỗi chỉ dời sang mục kế bên.

Cần bác sĩ kiểm chứng.
