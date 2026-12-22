# 22/12/2026 — Sơ đồ lập luận Obsidian: đồng bộ OneDrive đã lành, còn 1.072 liên kết báo gãy giả và dây xuyên thẻ

**Bối cảnh.** Bác sĩ giao: «Sơ đồ lập luận Obsidian đã bị lỗi cho đồng bộ Onedrive hãy chỉnh sửa hoàn thiện giúp tôi;Obsidian
tiếp tục nâng cấp và hoàn thiện tốt nhất cho tôi». Đo trên vault thật (4.600 tệp, 176 sơ đồ) trước khi sửa.

**Hiện tượng đo được.**

| Mặt | Kết quả |
|---|---|
| Đồng bộ OneDrive | Lỗi gốc 20–21/12 (bộ sinh tạo lại đúng đường dẫn vừa dời) đã vá ở drluanbv175-byte/EBM-drluanbv175#846 và #850. Ngày 22/12: 4.600/4.600 tệp có bản ghi, 0 trùng tên, 176/176 sơ đồ ở trạng thái đã đồng bộ, tiến trình OneDrive không tự tắt lại |
| Liên kết | Obsidian đang mở báo 672 đích, 1.072 lượt «chưa phân giải» ở 26 sơ đồ; mọi tệp đích đều có |
| Bố cục | Dây từng mục cắt qua thẻ cột bên, dây ↺ chạy chéo qua sơ đồ, nhãn dây bị thẻ che; sơ đồ lớn nhất cao 8.446 px |

**Nguyên nhân gốc.**

1. Sau một lượt ghi lớn, Obsidian đang mở không tính lại liên kết của những sơ đồ được đọc trước khi trang đích xuất hiện.
2. Mỗi mục nối một dây riêng tới ô quyết định, trong khi thẻ mục xếp nhiều cột: dây của cột trái buộc phải đi qua cột phải.

**Vá.**

1. `tools/obsidian_ket_noi.py` (bố cục 2): thẻ mục nằm trong khung (thiết kế, quyết định), mỗi khung nối một dây; 2, 3 hoặc 4 cột
   theo số mục; dây ↺ đi dưới mọi thẻ; thẻ «chung nguồn» về cột trái, dưới thẻ vấn đề. Dựng lại 176 vấn đề thật: 0 dây xuyên thẻ,
   0 thẻ chồng, cao nhất 6.877 px.
2. `tools/obsidian_suc_khoe.py`: `kiem` đối chiếu vault với CSDL của OneDrive và liên kết trong ứng dụng (chỉ đọc); `lam-moi`
   nhờ Obsidian đang mở đọc lại đúng các tệp còn treo. `xuat_obsidian.py --ap-dung` tự gọi sau khi ghi. Lần đo tay: 1.072 → 0.
3. Manifest ghi `ket_noi.phien_ban`: đổi bố cục ⇒ vault tự thành cũ; mã cũ không ghi đè vault do mã mới dựng.
4. Sửa một test Bases đỏ sẵn trên master khi máy có PyYAML (CI không có PyYAML nên không thấy).

**Kiểm.** Đột biến 14/14 bị bắt đúng chốt, đối chứng xanh.

**Bẫy.**

- Lệnh `obsidian` chạy trên cửa sổ đang mở. Vault tạm trùng tên mà gọi thẳng thì tác động vault thật ⇒ hỏi `obsidian.json` trước.
- Ứng dụng tắt mà gọi `obsidian` thì nó tự mở ⇒ `pgrep` trước.
- Không đổi tên hàng loạt sơ đồ để «né» OneDrive: đổi tên là xoá cộng tạo, đúng điều kiện từng gây lỗi.
- CSDL chỉ cho biết điều OneDrive trên máy này ghi nhận; `fileStatus = 2` là «đã đồng bộ» suy từ quan sát, chưa có tài liệu của hãng.
- Ước chiều cao chữ bằng số ký tự báo tràn 679 thẻ; đo trong Obsidian ở một sơ đồ 46 thẻ thì 0 thẻ tràn.

Cần bác sĩ kiểm chứng.
