# 02/12/2026 — Research Governor đọc sai mã thoát của công cụ con: kết quả đo bị báo thành ⚪ «không đo được»

**Sự cố.** Ngày 02/12/2026 bác sĩ hỏi: «Tất cả những yêu cầu về xây dựng nguyên tắc cho hệ thống về Research Governor
Agent,Research Operating System đã được ghi nhớ và thực hiện đầy đủ cho tôi chưa…». Để trả lời, agent chạy một lượt
`medical-ebm-automation/tools/governor_nghien_cuu.py luot` (chỉ đo). Kết quả với đề tài BTM có dòng
«⚪ Chưa đo được: không đo được nhất quán (mã 2)».

Chạy riêng `tools/nhat_quan_xuyen_cong.py --study btm-dtd2-ngoai-tru-BVQY175` thì thấy công cụ đã đo xong: mã 2 = BLOCK,
JSON đầy đủ. Kết quả gồm ba trục chưa khớp:
- hợp đồng SAP máy đọc: lệch cứng (SAP đổi sau khi lập hợp đồng);
- α: chưa đủ nơi để so;
- kết cục chính: lệch mềm.

Governor chỉ đọc JSON khi mã là 0 hoặc 1, nên cả ba việc hệ biến thành một ô ⚪. `buoc_dang_mo.py` cũng có mã 2 («có chỗ
không đo được trên đường quyết định», JSON vẫn đủ) và bị bỏ toàn bộ thông tin khâu.

**Nguyên nhân gốc.** Test của governor dùng bộ chạy lệnh giả. Fixture cho ca «lệch cứng» trả mã 1, trong khi công cụ thật
trả mã 2 (lệch cứng ⇒ BLOCK). Test vì thế khẳng định đúng một hành vi không bao giờ xảy ra, và không bắt được lỗi đọc mã.

**Lệch thứ hai, tự phát hiện khi vá.** Bản vá đầu đưa trục «hợp đồng SAP» lệch cứng vào nhóm vỡ khoá. Điều này trái
nguyên văn R-14 của hiến chương: «lệch mềm hay hợp đồng SAP lệch SAP ⇒ việc hệ». Nó còn trùng với bước ⑥, vốn đo trực
tiếp hợp đồng SAP và chỉ tính vỡ khoá khi G4 đã khoá. Lệch này đã sửa trước khi gộp.

**Cách vá** (PR y khoa drluanbv175/medical-ebm-automation#482):
- Nhất quán: nhận mã 0/1/2. Mã phải khớp `trang_thai_g10` (PASS 0 · REVIEW 1 · BLOCK 2); lệch ⇒ ⚪.
- Trục `hop_dong_sap` theo R-14: không ghi trùng khi bước ⑥ chạy, ngược lại là việc hệ.
- Khâu đang mở: nhận mã 0/1/2. Mã phải khớp `ma_thoat`. Mã 2 ⇒ vẫn đọc khâu và ghi ⚪. Mã 3 ⇒ ⚪, kể cả khi JSON tự khai gì.
- Fixture sửa theo đúng hợp đồng thật; không nới assertion.

**Kiểm hồi quy.**
- `medical-ebm-automation/tests/test_governor_ma_thoat_con_20261202.py`: 12 test, trong đó có test chạy `main()` THẬT của
  `nhat_quan_xuyen_cong` và `buoc_dang_mo` rồi đưa (mã, đầu ra) vào governor. Công cụ con đổi hợp đồng mã thoát mà
  governor không theo ⇒ đỏ.
- Đột biến 11/11 bị bắt, phục hồi xanh.
- Trên dữ liệu thật (chỉ đo), BTM: chưa đo được 1 → 0; vỡ khoá 3 (G0/G1/G3 bị CAPA chặn, đúng thực tế); việc hệ có thêm
  α, kết cục chính và hợp đồng SAP, mỗi mục một lần.

**Bài học.**
- Bộ chạy lệnh giả phải trả đúng mã thoát mà công cụ thật trả cho cùng tình huống. Với mỗi công cụ con, ít nhất một test
  phải đi qua `main()` thật.
- Mã thoát khác 0 chưa chắc là «không đo được». Đọc hợp đồng mã của từng công cụ, rồi đối chiếu mã với nội dung đầu ra.
- Vá xong phải đối chiếu lại với NGUYÊN VĂN hiến chương trước khi gộp. Ở đây bước đó đã bắt được một lệch do chính bản
  vá đầu gây ra.

Cần bác sĩ kiểm chứng.
